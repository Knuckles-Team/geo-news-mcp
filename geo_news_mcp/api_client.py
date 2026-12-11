"""The GDELT geopolitical-news operations. The SDK serves one MCP tool per public method.

GDELT (data.gdeltproject.org) publishes its machine-coded world-event feed as
15-minute export files — no key, plain downloads: each quarter hour is one
zipped tab-separated table of coded events (the events export) and one zipped
table of per-article codings (the GKG export, which carries the page titles).
This connector reads the two reads the source project (GEV) makes: the coded
events of a window, filtered to GDELT's own physical-violence coding (quad
class 4, CAMEO roots 18/19/20) and merged to one record per story; and the
page titles of one quarter hour, by article address.

GDELT's actor fields are machine-coded and often wrong, so this surface serves
actor CODES only (columns 5 and 15) and NEVER reads the actor NAME columns
(6 and 16): no record names a natural person as its subject
(CONN-GEO-NEWS-MCP-R004). A report is the story — its article and its place —
never who did what.

Coded events have no class in the medulla geospatial-v1 vocabulary, so the
connector declares no ingest stream (CONN-GEO-NEWS-MCP-R002) and never
redeclares a domain class (CONN-GEO-NEWS-MCP-R003). Categories and severity
are rules over GDELT's own fields and its Goldstein scale; nothing reads the
articles themselves.
"""

from __future__ import annotations

import io
import json
import math
import re
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from scion_sdk.exceptions import RefusalError

#: One GDELT quarter hour, in milliseconds.
_STEP_MS = 15 * 60_000
#: The longest window a single read covers: GEV reads a day; three days is the ceiling.
_MAX_WINDOW_HOURS = 72
#: An events export runs to about 100 KB zipped and 500 KB unzipped; a GKG
#: export to about 6 MB and 18 MB. The caps hold the source project's.
_MAX_ZIP_BYTES = 8 * 1024 * 1024
_MAX_TABLE_BYTES = 8 * 1024 * 1024
_MAX_GKG_ZIP_BYTES = 32 * 1024 * 1024
_MAX_GKG_TABLE_BYTES = 32 * 1024 * 1024
#: The most words an address's words make a story key of.
_MAX_STORY_WORDS = 24

EXPORTS_PATH = "/gdeltv2/"
_EVENTS_EXPORT = ".export.CSV.zip"
_GKG_EXPORT = ".gkg.csv.zip"

EVENT_COLUMNS = 61
#: The columns of the 2.0 events table this surface reads (0-based). The actor
#: NAME columns (6 and 16) are never read: no record names a natural person.
COL_ID = 0
COL_ACTOR1_CODE = 5
COL_ACTOR2_CODE = 15
COL_EVENT_CODE = 26
COL_ROOT_CODE = 28
COL_QUAD_CLASS = 29
COL_GOLDSTEIN = 30
COL_MENTIONS = 31
COL_GEO_TYPE = 51
COL_PLACE = 52
COL_LAT = 56
COL_LON = 57
COL_ADDED = 59
COL_URL = 60
#: The GKG 2.1 table (27 columns): the article's address and its page-title tags.
COL_GKG_URL = 4

#: GDELT's own physical-violence coding: quad class 4 (material conflict) and
#: the CAMEO roots 18 (assault), 19 (fight), 20 (unconventional mass violence).
_VIOLENT_QUAD = "4"
_VIOLENT_ROOTS = frozenset({"18", "19", "20"})

#: GDELT's place types (ActionGeo_Type) as the source project reads them:
#: 1 country, 2 US state, 3 US city, 4 world city, 5 world region.
_PRECISION = {"1": "country", "2": "region", "3": "city", "4": "city", "5": "region"}

#: Categories as rules over GDELT's own event codes (the source project's
#: mapping, mirrored): the code names the kind, nothing reads the articles.
_CATEGORY_RULES = (
    (re.compile(r"^19[45]|^183"), "strike"),
    (re.compile(r"^186|^185"), "casualties"),
    (re.compile(r"^181"), "humanitarian"),
    (re.compile(r"^20"), "casualties"),
    (re.compile(r"^19"), "ground"),
    (re.compile(r"^18"), "other"),
)

_ADDED = re.compile(r"^(\d{4})(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)$")
_TITLE = re.compile(r"<PAGE_TITLE>(.*?)</PAGE_TITLE>", re.DOTALL)
_STAMP = re.compile(r"\d{12}00")

REFERENCE_DIR = Path(__file__).resolve().parent / "reference"

#: The citation GDELT's terms of use ask for, carried on every read.
_SOURCE = {
    "name": "GDELT Project",
    "terms": "GDELT Terms of Use (https://www.gdeltproject.org/about.html#termsofuse): unrestricted academic, commercial and governmental use, with citation and a link to the GDELT Project.",
}


def _article_link(value: str) -> str | None:
    """An article's address as https, or None when it is not a web link.

    GDELT keeps the address as it found it, so an http address is upgraded to
    https (the source project's `articleLink`); a non-web identifier or a
    credential-bearing URL is not a link.
    """
    text = value.strip()
    if text.startswith("http://"):
        text = "https://" + text[len("http://") :]
    if not text.startswith("https://"):
        return None
    try:
        parts = urlsplit(text)
    except ValueError:
        return None
    return text if parts.netloc and not parts.username and not parts.password else None


def _story_words(url: str) -> str | None:
    """The words an article's address is written in, or None.

    News addresses carry the story in their longest hyphenated segment
    ("three-children-die-in-peshawar-cylinder-exp"); a segment of ids and
    digits is not a story. The source project's `addressWords`, mirrored.
    """
    try:
        path = urlsplit(url).path
    except ValueError:
        return None
    segments = [segment for segment in path.split("/") if re.search(r"[-_]", segment)]
    if not segments:
        return None
    segment = max(segments, key=len)
    segment = re.sub(r"\.(?:s?html?|php|aspx?)$", "", segment, flags=re.IGNORECASE)
    words = [word for word in re.split(r"[-_]+", segment) if word]
    lettered = [word for word in words if word.isalpha()]
    if len(lettered) < 4 or len(lettered) < 0.7 * len(words):
        return None
    return " ".join(words[:_MAX_STORY_WORDS]).lower() or None


def _story_key(url: str) -> str:
    """The story an event belongs to: its address words, else its address."""
    return _story_words(url) or url


def _quarter_hours(hours: int, now: datetime) -> list[str]:
    """The quarter-hour stamps of the exports covering the window, newest first.

    GDELT publishes one export per 15 minutes; the stamps run back from the
    current quarter hour to the window's edge (the source project's
    `exportsOfDay`).
    """
    floored = now.replace(minute=now.minute - now.minute % 15, second=0, microsecond=0)
    limit = now - timedelta(hours=hours)
    stamps: list[str] = []
    stamp = floored
    while stamp > limit:
        stamps.append(stamp.strftime("%Y%m%d%H%M") + "00")
        stamp -= timedelta(minutes=15)
    return stamps


def _added_at(value: str) -> str | None:
    """GDELT's DATEADDED as an ISO instant, or None when it is not one."""
    match = _ADDED.match(value)
    if not match:
        return None
    year, month, day, hour, minute, second = match.groups()
    return f"{year}-{month}-{day}T{hour}:{minute}:{second}Z"


def _category(event_code: str) -> str:
    """The category a GDELT event code names, as a rule over GDELT's own codes."""
    for pattern, category in _CATEGORY_RULES:
        if pattern.match(event_code):
            return category
    return "other"


def _event_number(event: dict[str, Any]) -> int:
    """The event's id as a number for ordering, or 0 when it is not one."""
    try:
        return int(event["event_id"])
    except ValueError:
        return 0


def reference_document(name: str) -> dict[str, Any]:
    """One bundled reference document, read from the package (no network).

    Public because the connector's :mod:`geo_news_mcp.tools` registrar serves
    the same document as an MCP data resource beside the event reads.
    """
    return json.loads((REFERENCE_DIR / name).read_text(encoding="utf-8"))


def _parse_events(table: str) -> list[dict[str, Any]]:
    """The placed physical-violence event rows of one export's table.

    A row is read when GDELT coded physical violence in it (quad class 4,
    CAMEO roots 18/19/20) and placed it: a known place type, finite
    coordinates within their ranges and not the null island, an article
    address, and a parseable DATEADDED. The actor NAME columns are never read.
    """
    events: list[dict[str, Any]] = []
    for line in table.split("\n"):
        fields = line.split("\t")
        if len(fields) < EVENT_COLUMNS:
            continue
        if (
            fields[COL_QUAD_CLASS] != _VIOLENT_QUAD
            or fields[COL_ROOT_CODE] not in _VIOLENT_ROOTS
        ):
            continue
        precision = _PRECISION.get(fields[COL_GEO_TYPE])
        if not precision or not fields[COL_LAT] or not fields[COL_LON]:
            continue
        try:
            lat, lon = float(fields[COL_LAT]), float(fields[COL_LON])
        except ValueError:
            continue
        if (
            not all(math.isfinite(value) for value in (lat, lon))
            or abs(lat) > 90
            or abs(lon) > 180
            or (lat == 0 and lon == 0)
        ):
            continue
        url = _article_link(fields[COL_URL])
        added = _added_at(fields[COL_ADDED])
        if not url or not added:
            continue
        try:
            goldstein = float(fields[COL_GOLDSTEIN]) if fields[COL_GOLDSTEIN] else None
        except ValueError:
            goldstein = None
        try:
            mentions = int(fields[COL_MENTIONS])
        except ValueError:
            mentions = 1
        events.append(
            {
                "event_id": fields[COL_ID],
                "event_code": fields[COL_EVENT_CODE],
                "root_code": fields[COL_ROOT_CODE],
                "goldstein_scale": goldstein
                if goldstein is not None and math.isfinite(goldstein)
                else None,
                "mentions": max(1, mentions),
                "place": fields[COL_PLACE].strip() or None,
                "lat": lat,
                "lon": lon,
                "precision": precision,
                "actor_codes": [
                    code.strip()
                    for code in (fields[COL_ACTOR1_CODE], fields[COL_ACTOR2_CODE])
                    if code.strip()
                ],
                "added_at": added,
                "article_url": url,
            }
        )
    return events


def _parse_titles(table: str) -> dict[str, str]:
    """The page titles of one GKG export's table, by article address.

    The GKG table is 27 tab-separated columns: the article's address at
    column 4 and the page-title tags in the last column (the source
    project's `parseTitles`). A row whose address is not a web link, or whose
    title tag is empty, is skipped. The title is served as GDELT carries it;
    cleaning it is the engine's.
    """
    titles: dict[str, str] = {}
    for line in table.split("\n"):
        fields = line.split("\t")
        if len(fields) < 5:
            continue
        url = _article_link(fields[COL_GKG_URL])
        if not url:
            continue
        match = _TITLE.search(fields[-1])
        if match and match.group(1).strip():
            titles[url] = match.group(1)
    return titles


def _merge_stories(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One record per story: the copies of one agency story merged.

    The story key is the words the article's address is written in (the
    copies other outlets ran under the same address words share them), else
    the address itself (the source project's `storyKey`). A story's code,
    category, place and actors come from its most-mentioned violent event;
    its id, address and time from its earliest copy.
    """
    groups: dict[str, list[dict[str, Any]]] = {}
    for event in events:
        groups.setdefault(_story_key(event["article_url"]), []).append(event)
    stories: list[dict[str, Any]] = []
    for group in groups.values():
        lead = min(group, key=lambda event: (-event["mentions"], event["added_at"]))
        first = min(group, key=lambda event: (event["added_at"], _event_number(event)))
        stories.append(
            {
                "event_id": first["event_id"],
                "title": None,
                "event_code": lead["event_code"],
                "root_code": lead["root_code"],
                "category": _category(lead["event_code"]),
                "goldstein_scale": lead["goldstein_scale"],
                "place": lead["place"],
                "lat": lead["lat"],
                "lon": lead["lon"],
                "precision": lead["precision"],
                "actor_codes": lead["actor_codes"],
                "mentions": sum(event["mentions"] for event in group),
                "copies": len({event["article_url"] for event in group}),
                "article_url": first["article_url"],
                "added_at": first["added_at"],
            }
        )
    stories.sort(key=lambda story: story["added_at"], reverse=True)
    return stories


class Api:
    """One method per GDELT geopolitical-news operation."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def _fetch_export(self, path: str, max_zip: int, max_table: int) -> bytes | None:
        """One export's table, or None while GDELT has not published it yet.

        The download is bounded (the zip and the unzipped table each have a
        cap, the source project's); a 404 is GDELT's "not published yet", not
        a failure, and any other non-200 refuses.
        """
        response = self._http.get(path)
        if response.status_code == 404:
            return None
        if response.status_code != 200:
            raise ValueError(f"the GDELT export answered {response.status_code}")
        content = response.content
        if len(content) > max_zip:
            raise RefusalError(
                "ACQUISITION_LIMIT", "the GDELT export exceeds the acquisition limit"
            )
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                names = archive.namelist()
                table = archive.read(names[0]) if names else b""
        except (zipfile.BadZipFile, KeyError, IndexError, RuntimeError):
            raise RefusalError(
                "ACQUISITION_LIMIT", "the GDELT export is unreadable"
            ) from None
        if len(table) > max_table:
            raise RefusalError(
                "ACQUISITION_LIMIT",
                "the GDELT export expands beyond the acquisition limit",
            )
        return table

    def get_coded_events(self, hours: int = 24) -> dict[str, Any]:
        """GET /gdeltv2/<stamp>.export.CSV.zip per quarter hour in the window: read the GDELT coded events.

        `hours` is how far back the read reaches (a whole number from 1 to 72,
        default 24): the quarter-hour stamps run back from the current one,
        and each export is fetched, unzipped and filtered to GDELT's own
        physical-violence coding (quad class 4, CAMEO roots 18/19/20), merged
        to one record per story. A quarter hour GDELT has not published yet (a
        404) is skipped; an export over the acquisition limit refuses. Read-only:
        the surface has no write or delete path. Story titles come from
        `get_page_titles`, never from the articles themselves.
        """
        if isinstance(hours, bool) or not isinstance(hours, int):
            raise TypeError(f"hours {hours!r} is not a whole number of hours")
        if not 1 <= hours <= _MAX_WINDOW_HOURS:
            raise RefusalError(
                "BAD_WINDOW",
                f"hours {hours} is outside the admitted window of 1 to {_MAX_WINDOW_HOURS}",
            )
        stamps = _quarter_hours(hours, datetime.now(UTC))
        events: list[dict[str, Any]] = []
        read: list[str] = []
        for stamp in stamps:
            table = self._fetch_export(
                f"{EXPORTS_PATH}{stamp}{_EVENTS_EXPORT}",
                _MAX_ZIP_BYTES,
                _MAX_TABLE_BYTES,
            )
            if table is None:
                continue
            read.append(stamp)
            events.extend(_parse_events(table.decode("utf-8", errors="replace")))
        return {
            "hours": hours,
            "stamps": read,
            "stories": _merge_stories(events),
            "source": _SOURCE,
        }

    def get_page_titles(self, stamp: str) -> dict[str, Any]:
        """GET /gdeltv2/<stamp>.gkg.csv.zip: read the page titles of one quarter hour.

        `stamp` is a GDELT quarter-hour stamp: twelve digits and "00"
        (`YYYYMMDDHHMM00`). The GKG export of that quarter hour is fetched,
        unzipped and its PAGE_TITLE tags read by article address — the titles
        the coded-events read pairs with. A quarter hour GDELT has not
        published yet reads as no titles. The export is bounded like the events
        export. Read-only.
        """
        if not _STAMP.fullmatch(stamp):
            raise RefusalError(
                "BAD_STAMP", f"stamp {stamp!r} is not a GDELT quarter-hour stamp"
            )
        table = self._fetch_export(
            f"{EXPORTS_PATH}{stamp}{_GKG_EXPORT}",
            _MAX_GKG_ZIP_BYTES,
            _MAX_GKG_TABLE_BYTES,
        )
        titles = (
            _parse_titles(table.decode("utf-8", errors="replace"))
            if table is not None
            else {}
        )
        return {"stamp": stamp, "titles": titles, "source": _SOURCE}
