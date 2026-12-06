# CONN-GEO-NEWS-MCP — Plan

## Architecture

`geo_news_mcp/api_client.py` holds one method per GDELT operation: the
coded-events read with the window guard, the physical-violence filter, the
story merge and the bounded export fetch, and the page-titles read with the
stamp guard. `geo_news_mcp/auth.py` builds the client from SDK components
(`NoAuth` — GDELT's exports are plain downloads, no key).
`geo_news_mcp/connector_sources.py` declares no ingest stream.
`geo_news_mcp/tools.py` is the connector's own registrar module: it declares
the bundled GDELT codebook as an MCP data resource with `@<server>.resource`,
the connector-surface standard's at-least-one-data-resource. The SDK `Connector`
and `run` entry serve one tool per method, the prompts, skills, ontology
resources, the source declaration and that data resource.

## Interfaces

Entry point `scion_sdk.connector`: `geo-news-mcp = "geo_news_mcp:connector"`.
Settings: `GEO_NEWS_BASE_URL`. Tools: `geo_news_get_coded_events`,
`geo_news_get_page_titles`. Resource: `reference://gdelt-codebook`. Source:
none declared (R002).

## Reuse

Auth, TLS, delegation and retries: `scion_sdk.auth.client_factory`. Paging,
bounded sweeps and durable receipts: the SDK source lifecycle
(SCION-SOURCE-INGEST-R001). The CAMEO root codes, quad classes and place
types: GDELT's own published taxonomy, bundled as the codebook document.
Categories and severity: rules over GDELT's own fields and its Goldstein
scale; the weighing is the engine's (MEDULLA-GEOSPATIAL-R003).

## Decisions

- Two read tools, not a dispatch surface: the coded-events read is one
  operation over the window, and the page-titles read is the other over one
  quarter hour, mirroring the source project's two GDELT reads.
- The codebook is also a data resource: `geo_news_mcp/tools.py` declares it
  with `@<server>.resource`, so the connector satisfies the connector-surface
  standard's at-least-one-data-resource without declaring an ingest stream
  (the geospatial resolver has no class for coded events, R002).
- The honest gap stays open: `SOURCES` is empty. The resolver
  (SCION-SOURCE-INGEST-R018) accepts only the geospatial-v1 classes; coded
  events have none, and the connector neither re-declares nor re-points a
  domain class (R002/R003).
- Actor CODES only, never names: the actor NAME columns (6 and 16) are never
  read, so no record can name a natural person (R004, hard). A report is the
  story, never who did what.
- Bounded exports, not paging: one quarter hour per export, the source
  project's zip and table caps, a 404 is "not published yet" (skipped), any
  other non-200 refuses; paging beyond the window belongs to the SDK source
  lifecycle.
- No key, no credential: GDELT's exports are plain downloads; the SDK sends
  no credential and nothing credential-shaped sits in source or config.
