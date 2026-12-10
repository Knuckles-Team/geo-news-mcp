# CONN-GEO-NEWS-MCP — Quickstart

Governing spec: [spec.md](spec.md). The served proof is `tests/test_api_client.py::test_coded_events_reads_the_window_and_merges_stories`.

## Configure

1. Install the package with `uv sync`.
2. Set `GEO_NEWS_BASE_URL` to the GDELT data base URL. GDELT needs no key.

## Serve

The console script `geo-news-mcp` starts the connector. It serves `geo_news_get_coded_events` and `geo_news_get_page_titles`. It also serves the resource `reference://gdelt-codebook`.

## Prove

Run `uv run pytest -q tests/test_api_client.py`. The tests use a mock HTTP client and need no network.
