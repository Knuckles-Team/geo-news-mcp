# CONN-GEO-NEWS-MCP — Plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`geo_news_mcp/api_client.py` holds one method per GDELT operation: the coded-events read with the window guard, the physical-violence filter, the story merge and the bounded export fetch, and the page-titles read with the stamp guard. `geo_news_mcp/auth.py` builds the client from SDK components (`NoAuth`; GDELT exports are plain downloads). `geo_news_mcp/connector_sources.py` declares no ingest stream. `geo_news_mcp/tools.py` declares the bundled GDELT codebook as an MCP data resource with `@<server>.resource`. The SDK `Connector` and `run` entry serve one tool per method, the prompts, skills, ontology resources, the source declaration and that resource.

## Technical Context

- **Language/Version**: Python 3.12 or newer (the repository standard).
- **Primary Dependencies**: `scion-sdk` (connector, auth, surface contracts) and `fastmcp` through the SDK.
- **Storage**: none at runtime; one bundled JSON document, `geo_news_mcp/reference/gdelt-codebook.json`.
- **Testing**: `pytest` with a mock HTTP client in `tests/test_api_client.py`; 60 s per-test timeout in `pytest.ini`.
- **Target Platform**: Linux console script over stdio, plus the published container image.
- **Project Type**: connector library with a console entry point.
- **Performance Goals**: at most 288 export downloads per read (72 hours of quarter hours); the connector sets no timeout of its own.
- **Constraints**: read-only; zip cap 8 MiB and table cap 8 MiB per events export; 32 MiB each per GKG export; no credential.
- **Scale/Scope**: two tools, one resource, zero ingest streams, one ontology class.

## Constitution Check

- R-I. One external system: pass. The connector wraps GDELT and its bundled codebook only.
- R-II. One tool per API operation: pass. Each `Api` method is one tool; none dispatches by action.
- R-III. The SDK is the only dependency: pass. Auth and TLS come from SDK components.
- Organization limits: pass. The connector sets no numeric limit of its own beyond the source project's download caps.

## Project Structure

```text
geo_news_mcp/
  __init__.py            existing: the Connector value
  api_client.py          existing: Api, parsers, story merge, reference_document
  auth.py                existing: SDK client factory, NoAuth
  connector_contracts.py existing: tool contracts, refusals, data locations
  connector_sources.py   existing: SOURCES = ()
  tools.py               existing: codebook data resource
  ontology/geo-news.ttl  existing: sync bookkeeping ontology
  reference/gdelt-codebook.json  existing: bundled codebook
  prompts/ skills/       existing: served content
tests/test_api_client.py existing: all bound tests
```

## Phase 0: Research

Unknowns existed and are resolved in [research.md](research.md): the geospatial vocabulary gap, the actor-name boundary and the download limits.

## Phase 1: Design

Written to [quickstart.md](quickstart.md) (the served proof path) and [contracts/](contracts/) (the two seams).

1. **Owner.** This repository owns every row. Medulla owns the vocabulary and severity weighing; the SDK owns the resolver and the source lifecycle.
2. **Cohesion.** The window guard, filter, merge and bounded fetch live beside the read they serve. Ontology and sources change for other reasons and stay apart.
3. **Dependency direction.** Package code imports the SDK and the standard library only. `tools.py` imports `api_client.py`, never the reverse.
4. **Interface depth.** The public surface is the two `Api` methods and `reference_document`. The internals (`_fetch_export`, the parsers, the merge) stay private. Abstractions: none; the design uses concrete code.
5. **Special cases.** A 404 is one uniform "not published yet" case in `_fetch_export`. No branch patches one symptom.
6. **State.** none: the connector holds no lifecycle. The sync-run class in the ontology is bookkeeping the SDK owns.
7. **Environment.** The deployment varies `GEO_NEWS_BASE_URL`. `geo_news_mcp/auth.py` is the one configuration reader.

Decisions:

- Two read tools, not a dispatch surface. They mirror the source project's two GDELT reads.
- The codebook is also a data resource, so the connector meets the data-resource rule without an ingest stream.
- `SOURCES` stays empty. The resolver accepts only the geospatial-v1 classes, and coded events have none.
- Actor codes only. The actor name columns 6 and 16 are never read.
- Bounded exports, not paging. A 404 is skipped and any other non-200 refuses.
- No key. GDELT exports are plain downloads and the connector holds no credential.

## Phase 2: Task approach

Producer first: the tool surface (T001), then the source declaration (T002) and the ontology (T003), then the ethics boundary (T004). Each task lands with its bound test.

## Complexity Tracking

none. The check passed.

## Build contract

Gates: `ruff`, `pytest -q` with the 60 s per-test timeout, and the pre-commit wave of `.pre-commit-config.yaml`. Code shapes: one `Api` method per operation, declarations as data, no copy of an SDK capability.

## Production caller chain

Console script `geo-news-mcp` (`pyproject.toml:21`) starts `scion_sdk.cli:serve`. It loads `geo_news_mcp/__init__.py::connector` through the entry point at `pyproject.toml:25`. The SDK `run` serves one tool per `Api` method from `geo_news_mcp/api_client.py`. Each call builds the client through `geo_news_mcp/auth.py::get_client`. The resource comes from `geo_news_mcp/tools.py::register_reference_tools`.

## Cross-repo seams

- `MEDULLA-GEOSPATIAL-R001`, owned by medulla: the vocabulary seam. This repository's row is `CONN-GEO-NEWS-MCP-R002`. See [contracts/geospatial-mapping.md](contracts/geospatial-mapping.md).
- `SCION-SOURCE-INGEST-R018`, owned by scion-sdk: the resolver seam. This repository's row is `CONN-GEO-NEWS-MCP-R002`. See [contracts/source-ingest-resolver.md](contracts/source-ingest-resolver.md).
