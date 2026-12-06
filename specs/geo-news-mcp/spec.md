# CONN-GEO-NEWS-MCP — Geo News connector

Owner: geo-news-mcp.

## Outcome

The geo-news connector serves the GDELT geopolitical-news surface over MCP:
one read tool per public operation — the coded-events read of a window and the
page-titles read of one quarter hour — with the bundled GDELT codebook (CAMEO
roots, quad classes, place types, the columns read) served as reference facts.
It declares no ingest stream: GDELT coded events have no class in the medulla
geospatial-v1 vocabulary, so the honest seam is stated and left open (R002),
the connector's own ontology carries only its sync-lifecycle bookkeeping
(R003), and GDELT's actor coding is never expanded to natural persons (R004).

## Caller chain

A caller reads the coded events through the served tool
`geo_news_get_coded_events` (`geo_news_mcp/api_client.py`); the SDK serves one
tool per `Api` method — `geo_news_get_page_titles` reads the GKG export of one
quarter hour for the article page titles — plus the prompts, skills, ontology
resources and the source declaration through `connector://resources`. The
bundled GDELT codebook is declared as an MCP data resource
(`reference://gdelt-codebook`) by `geo_news_mcp/tools.py`, so the connector
accounts for its whole surface with at least one declared data resource even
though it declares no ingest stream (R002). Ingestion, bounded sweeps and
durable receipts are the SDK source lifecycle (SCION-SOURCE-INGEST-R001);
categories and severity are rules over GDELT's own fields and its Goldstein
scale — the connector holds no editorial judgement and no retention code of
its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R003 engine-side
  domain maths): the connector maps onto no geospatial-v1 class, never
  re-declares a domain class, and weighs no severity.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the resolver accepts only the geospatial-v1
  classes, so a domain without one declares no stream rather than forcing
  one.

## Scope

In scope: the event and title operations, the (empty) source declaration, the
prompts, skills and ontology bookkeeping of the geo-news surface.
Out of scope: server start, tests of SDK behavior, version files, container
rendering and gates (the SDK and pipelines own them); the geospatial
vocabulary itself (medulla); severity weighing, retention and the news
layer's own editorial rules (the engine).

## Why a new spec

No spec in this repository owns the geo-news operations, and no connector
spec owns the GDELT surface. The vocabularies this connector reads against
are owned by medulla (MEDULLA-GEOSPATIAL); the source-ingest family convention
is owned by scion-sdk (SCION-SOURCE-INGEST-R018). This spec owns this
connector's behavior against those contracts, including the honest gap it
leaves open.
