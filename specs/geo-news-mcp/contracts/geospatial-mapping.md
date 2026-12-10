# Contract — Geospatial vocabulary mapping

Provider: medulla MEDULLA-GEOSPATIAL-R001
Consumer: geo-news-mcp CONN-GEO-NEWS-MCP-R002

## Wire shape

The connector declares no ingest stream, so no record crosses this seam. The connector serves coded news events through its read tool. The engine owns the vocabulary and the severity weighing.

## Refusal codes

none. The connector declares no stream and so has nothing to refuse at this seam.

## Authoritative types

- `geo_news_mcp/connector_sources.py::SOURCES` is the empty declaration.
- `geo_news_mcp/ontology/geo-news.ttl` holds the sync-run class only.

## Test vectors

- `tests/test_api_client.py::test_the_declared_sources_stay_empty`
- `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping`
