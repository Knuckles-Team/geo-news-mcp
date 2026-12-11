"""Tests of the geo-news client logic and its declarations. SDK behavior is tested by the SDK plugin."""

from __future__ import annotations

import asyncio
import io
import json
import zipfile
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastmcp import FastMCP
from scion_sdk.exceptions import RefusalError

from geo_news_mcp.api_client import Api, reference_document
from geo_news_mcp.connector_contracts import LOCATIONS
from geo_news_mcp.connector_sources import SOURCES
from geo_news_mcp.tools import register_reference_tools

PKG = Path(__file__).resolve().parents[1] / "geo_news_mcp"

#: Synthetic placeholder names in the actor NAME columns (6 and 16): the
#: connector must never read them, so they must never reach an answer.
PERSON_ONE = "John Doe"
PERSON_TWO = "Jane Doe"

STORY_ONE = "https://example.com/three-children-die-in-peshawar-cylinder-exp"
STORY_TWO = "https://example.com/an-attack-on-a-base-in-khan"


def event_row(
    *,
    event_id: str = "1",
    code: str = "190",
    quad: str = "4",
    mentions: int = 1,
    geo_type: str = "4",
    place: str = "Kharkiv, Kharkivs'ka Oblast', Ukraine",
    lat: str = "49.9935",
    lon: str = "36.2304",
    added: str = "20261105114500",
    url: str = STORY_ONE,
    actor1_code: str = "RUS",
    actor2_code: str = "UKR",
    goldstein: str = "-6.5",
) -> str:
    """One events row as the export carries it (61 tab-separated columns)."""
    fields = [""] * 61
    fields[0] = event_id
    fields[5] = actor1_code
    fields[6] = PERSON_ONE  # the actor NAME column: never read
    fields[15] = actor2_code
    fields[16] = PERSON_TWO  # the actor NAME column: never read
    fields[26] = code
    fields[28] = code[:2]
    fields[29] = quad
    fields[30] = goldstein
    fields[31] = str(mentions)
    fields[51] = geo_type
    fields[52] = place
    fields[56] = lat
    fields[57] = lon
    fields[59] = added
    fields[60] = url
    return "\t".join(fields)


def gkg_row(url: str, title: str) -> str:
    """One GKG 2.1 row: an article's address and its page title (27 columns)."""
    fields = [""] * 27
    fields[4] = url
    fields[26] = (
        "<PAGE_PRECISEPUBTIMESTAMP>20261105114500</PAGE_PRECISEPUBTIMESTAMP>"
        f"<PAGE_TITLE>{title}</PAGE_TITLE>"
    )
    return "\t".join(fields)


def zip_bytes(rows: str, name: str = "table.export.CSV") -> bytes:
    """A single-entry zip of `rows`, as a GDELT export carries it."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(name, rows)
    return buffer.getvalue()


def _download(content: bytes, status: int = 200) -> MagicMock:
    response = MagicMock()
    response.status_code = status
    response.content = content
    return response


def _story(stories: list[dict[str, Any]], url: str) -> dict[str, Any]:
    return next(story for story in stories if story["article_url"] == url)


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_coded_events_reads_the_window_and_merges_stories() -> None:
    http = MagicMock()
    http.get.side_effect = [
        _download(
            zip_bytes(
                "\n".join(
                    [
                        event_row(event_id="1", mentions=3, url=STORY_ONE),
                        event_row(
                            event_id="2",
                            mentions=1,
                            added="20261105114501",
                            # another outlet's copy: same address words, another address
                            url="https://example.org/three-children-die-in-peshawar-cylinder-exp",
                        ),
                        event_row(
                            event_id="3",
                            code="194",
                            mentions=2,
                            added="20261105120000",
                            place="Khan Shaykh, Al Muhafazah, Syria",
                            lat="35.0",
                            lon="36.5",
                            url=STORY_TWO,
                        ),
                    ]
                )
            )
        ),
        *[_download(b"", status=404)] * 3,  # only the newest quarter hour is published
    ]

    out = Api(http).get_coded_events(hours=1)

    assert len(out["stamps"]) == 1  # the one published quarter hour, newest first
    assert http.get.call_count == 4  # the whole hour was queried
    assert all(stamp.endswith("00") and len(stamp) == 14 for stamp in out["stamps"])
    assert all(path.args[0].startswith("/gdeltv2/") for path in http.get.call_args_list)
    assert out["source"]["name"] == "GDELT Project"
    assert len(out["stories"]) == 2
    merged = _story(out["stories"], STORY_ONE)
    assert merged["event_id"] == "1"  # the earliest copy's id and time
    assert merged["title"] is None  # titles come from the page-titles read
    assert merged["event_code"] == "190"
    assert merged["root_code"] == "19"
    assert merged["category"] == "ground"
    assert merged["goldstein_scale"] == -6.5
    assert merged["place"] == "Kharkiv, Kharkivs'ka Oblast', Ukraine"
    assert merged["precision"] == "city"
    assert merged["actor_codes"] == ["RUS", "UKR"]
    assert merged["mentions"] == 4  # the copies' mentions summed
    assert merged["copies"] == 2
    assert merged["added_at"] == "2026-11-05T11:45:00Z"
    struck = _story(out["stories"], STORY_TWO)
    assert struck["category"] == "strike"  # 194 names a strike
    assert struck["precision"] == "city"


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_only_the_physical_violence_coding_is_kept() -> None:
    http = MagicMock()
    http.get.return_value = _download(
        zip_bytes(
            "\n".join(
                [
                    event_row(
                        event_id="1", quad="3", code="190", url=STORY_ONE
                    ),  # verbal conflict
                    event_row(
                        event_id="2", code="170", url=STORY_TWO
                    ),  # coercion, not violence
                    event_row(event_id="3", code="180", url=STORY_ONE),  # assault: kept
                    event_row(
                        event_id="4", code="200", url=STORY_TWO
                    ),  # mass violence: kept
                ]
            )
        )
    )

    out = Api(http).get_coded_events(hours=1)

    assert len(out["stories"]) == 2
    assault = _story(out["stories"], STORY_ONE)
    assert assault["root_code"] == "18"
    assert assault["category"] == "other"
    mass = _story(out["stories"], STORY_TWO)
    assert mass["root_code"] == "20"
    assert mass["category"] == "casualties"


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_a_row_without_a_place_or_a_link_is_skipped() -> None:
    http = MagicMock()
    http.get.return_value = _download(
        zip_bytes(
            "\n".join(
                [
                    event_row(event_id="1", lat="", url=STORY_ONE),  # no coordinates
                    event_row(
                        event_id="2", lat="0", lon="0", url=STORY_ONE
                    ),  # the null island
                    event_row(
                        event_id="3", geo_type="9", url=STORY_ONE
                    ),  # an unknown place type
                    event_row(
                        event_id="4", added="20261105", url=STORY_ONE
                    ),  # no parseable time
                    "too\tfew\tcolumns",  # a short row
                    event_row(
                        event_id="5",
                        url="http://example.com/an-http-address-upgraded-to-https",
                    ),  # kept, upgraded
                ]
            )
        )
    )

    out = Api(http).get_coded_events(hours=1)

    assert len(out["stories"]) == 1
    kept = out["stories"][0]
    assert (
        kept["article_url"] == "https://example.com/an-http-address-upgraded-to-https"
    )


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
@pytest.mark.parametrize(
    ("hours", "error", "reason"),
    [
        (0, RefusalError, "BAD_WINDOW"),
        (-1, RefusalError, "BAD_WINDOW"),
        (73, RefusalError, "BAD_WINDOW"),
        (True, TypeError, None),
        ("24", TypeError, None),
        (24.5, TypeError, None),
        (None, TypeError, None),
    ],
)
def test_the_window_guard_refuses(
    hours: Any, error: type[Exception], reason: str | None
) -> None:
    http = MagicMock()
    with pytest.raises(error) as caught:
        Api(http).get_coded_events(hours)  # type: ignore[arg-type]
    if reason is not None:
        assert caught.value.reason == reason
    http.get.assert_not_called()


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_an_unpublished_quarter_hour_is_skipped() -> None:
    http = MagicMock()
    http.get.return_value = _download(b"", status=404)
    out = Api(http).get_coded_events(hours=1)
    assert out["stamps"] == []
    assert out["stories"] == []
    assert http.get.call_count == 4

    http = MagicMock()
    http.get.side_effect = [
        _download(b"", status=404),
        _download(zip_bytes(event_row())),
        _download(zip_bytes(event_row())),
        _download(zip_bytes(event_row())),
    ]
    out = Api(http).get_coded_events(hours=1)
    assert len(out["stamps"]) == 3  # the unpublished quarter hour is skipped
    assert len(out["stories"]) == 1


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_an_export_over_the_limit_or_unreadable_refuses() -> None:
    http = MagicMock()
    http.get.return_value = _download(
        b"Z" * (8 * 1024 * 1024 + 1)
    )  # one byte over the cap
    with pytest.raises(RefusalError) as caught:
        Api(http).get_coded_events(hours=1)
    assert caught.value.reason == "ACQUISITION_LIMIT"

    http = MagicMock()
    http.get.return_value = _download(b"not a zip at all")
    with pytest.raises(RefusalError) as caught:
        Api(http).get_coded_events(hours=1)
    assert caught.value.reason == "ACQUISITION_LIMIT"

    http = MagicMock()
    http.get.return_value = _download(b"", status=500)
    with pytest.raises(ValueError, match="500"):
        Api(http).get_coded_events(hours=1)


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_page_titles_reads_the_gkg_of_one_quarter_hour() -> None:
    http = MagicMock()
    http.get.return_value = _download(
        zip_bytes(
            "\n".join(
                [
                    gkg_row(
                        STORY_ONE, "Three children die in Peshawar cylinder explosion"
                    ),
                    gkg_row("not-a-url", "A row whose address is not a link"),
                    gkg_row(STORY_TWO, "   "),  # an empty title is skipped
                ]
            ),
            name="table.gkg.csv",
        )
    )

    out = Api(http).get_page_titles("20261105114500")

    assert http.get.call_args.args[0] == "/gdeltv2/20261105114500.gkg.csv.zip"
    assert out["titles"] == {
        STORY_ONE: "Three children die in Peshawar cylinder explosion"
    }
    assert out["stamp"] == "20261105114500"
    assert out["source"]["name"] == "GDELT Project"

    http = MagicMock()
    http.get.return_value = _download(b"", status=404)
    out = Api(http).get_page_titles("20261105114500")
    assert out["titles"] == {}  # not published yet reads as no titles


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
@pytest.mark.parametrize(
    "stamp",
    [
        "",
        "202611051145",
        "202611051145001",
        "20261105114599",
        "2026110511450x",
        " 20261105114500",
    ],
)
def test_the_stamp_guard_refuses(stamp: str) -> None:
    http = MagicMock()
    with pytest.raises(RefusalError) as caught:
        Api(http).get_page_titles(stamp)
    assert caught.value.reason == "BAD_STAMP"
    http.get.assert_not_called()


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_the_codebook_document_carries_the_cameo_roots() -> None:
    document = reference_document("gdelt-codebook.json")
    json.loads((PKG / "reference" / "gdelt-codebook.json").read_text(encoding="utf-8"))

    roots = {entry["code"]: entry["name"] for entry in document["cameo_root_codes"]}
    assert len(roots) == 20
    assert roots["18"] == "Assault"
    assert roots["19"] == "Fight"
    assert roots["20"] == "Engage in unconventional mass violence"
    assert document["violence_roots"] == ["18", "19", "20"]
    assert len(document["quad_class"]) == 4
    assert len(document["place_types"]) == 5
    assert set(document["read_columns"]["events_2_0"]) == {
        "0",
        "5",
        "15",
        "26",
        "28",
        "29",
        "30",
        "31",
        "51",
        "52",
        "56",
        "57",
        "59",
        "60",
    }
    assert "6" not in document["read_columns"]["events_2_0"]  # the actor NAME column
    assert "16" not in document["read_columns"]["events_2_0"]  # the actor NAME column


# spec: CONN-GEO-NEWS-MCP-R001
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R001")
def test_the_codebook_is_served_as_a_data_resource() -> None:
    async def served_uris() -> set[str]:
        server = FastMCP("geo-news-mcp")
        register_reference_tools(server)
        resources = await server.list_resources()
        return {str(resource.uri) for resource in resources}

    assert asyncio.run(served_uris()) == {"reference://gdelt-codebook"}


# spec: CONN-GEO-NEWS-MCP-R002
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R002")
def test_the_declared_sources_stay_empty() -> None:
    assert SOURCES == ()


# spec: CONN-GEO-NEWS-MCP-R003
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R003")
def test_the_ontology_declares_only_sync_bookkeeping() -> None:
    body = (PKG / "ontology" / "geo-news.ttl").read_text(encoding="utf-8")

    assert ":GeoNewsSyncRun a owl:Class" in body
    assert "rdfs:subClassOf core:Event" in body
    assert "owl:imports" not in body
    for domain_class in (
        ":CodedEvent a",
        ":NewsEvent a",
        ":Event a",
        ":Person a",
    ):
        assert domain_class not in body, f"the connector redeclares {domain_class}"


# spec: CONN-GEO-NEWS-MCP-R004
@pytest.mark.spec("CONN-GEO-NEWS-MCP-R004")
def test_the_connector_never_tracks_a_person() -> None:
    http = MagicMock()
    http.get.return_value = _download(
        zip_bytes(
            "\n".join(
                [
                    event_row(event_id="1", mentions=3, url=STORY_ONE),
                    event_row(event_id="2", code="194", url=STORY_TWO),
                ]
            )
        )
    )
    out = Api(http).get_coded_events(hours=1)
    served = json.dumps(out)
    assert PERSON_ONE not in served
    assert PERSON_TWO not in served
    codes = {code for story in out["stories"] for code in story["actor_codes"]}
    assert codes == {"RUS", "UKR"}  # the codes are served, the names are not

    for location in LOCATIONS:
        assert all("person" not in held.lower() for held in location.holds)
    body = (PKG / "ontology" / "geo-news.ttl").read_text(encoding="utf-8")
    assert ":Person" not in body
    for prompt in sorted((PKG / "prompts").glob("*.json")):
        document = json.loads(prompt.read_text(encoding="utf-8"))
        assert any(
            "never" in rule.lower() for rule in document["agent"]["guardrails"]["never"]
        )
    skill = (PKG / "skills" / "geo-news-operations" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "never" in skill.lower()
