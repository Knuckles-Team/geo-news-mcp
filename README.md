# geo-news-mcp

![PyPI - Version](https://img.shields.io/pypi/v/geo-news-mcp)
![PyPI - License](https://img.shields.io/pypi/l/geo-news-mcp)
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/geo-news-mcp)

> MCP connector for the GDELT geopolitical news events feed.

**Narrated overview:** [watch the video (about a minute)](https://github.com/Knuckles-Team/geo-news-mcp/releases/download/video-0.1.0/final.mp4) ·
[poster frame](https://github.com/Knuckles-Team/geo-news-mcp/releases/download/video-0.1.0/poster.png)

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

The connector reads the two reads the source project makes:
`get_coded_events` reads the events exports of a window, filtered to GDELT's
own physical-violence coding (quad class 4, CAMEO roots 18/19/20) and merged
to one record per story; `get_page_titles` reads the GKG export of one quarter
hour for the article page titles. The GDELT codebook (CAMEO roots, quad
classes, place types, the columns read) is bundled as a JSON document and
served as an MCP data resource, so the connector accounts for its whole
surface with at least one declared data resource.

GDELT's actor fields are machine-coded and often wrong: the connector serves
actor CODES only and never reads the actor NAME columns, so no record names a
natural person as its subject. A report is the story, never who did what.

Coded events have no class in the medulla geospatial-v1 vocabulary, so the
connector declares no ingest stream, never redeclares a domain class, and
leaves bounded sweeps, durable receipts and the retention window to the SDK
and the engine. Licences ride the evidence spine: the GDELT Terms of Use —
unrestricted use with citation and a link to the GDELT Project; linked
articles keep their publishers' terms. See `specs/geo-news-mcp/`.

## Tools

The SDK serves one tool per `Api` method of `geo_news_mcp/api_client.py`, named `<prefix>_<method>`. Every tool is read-only.

| Tool | What it does |
|---|---|
| `geo_news_get_coded_events` | GET /gdeltv2/<stamp>.export.CSV.zip per quarter hour in the window: read the GDELT coded events. |
| `geo_news_get_page_titles` | GET /gdeltv2/<stamp>.gkg.csv.zip: read the page titles of one quarter hour. |

Data resources served beside the tools: `reference://gdelt-codebook`.

## Data sources

This connector declares no ingest stream; its surface is the tools above. The reason is stated in `geo_news_mcp/connector_sources.py` and in the spec.

## Installation

```bash
pip install geo-news-mcp
geo-news-mcp --transport stdio
```

For HTTP, `geo-news-mcp --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind |
|---|---|
| `GEO_NEWS_BASE_URL` | Endpoint |

`GEO_NEWS_BASE_URL` — the GDELT exports base (e.g.
`https://data.gdeltproject.org`). No key: GDELT's 15-minute exports are plain
downloads (GEV reads the same files keyless); the SDK sends no credential.

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/geo-news-mcp/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
