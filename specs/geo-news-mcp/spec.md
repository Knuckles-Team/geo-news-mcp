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

## Cross-connector use cases

The onboarding video family follows the fleet's shared video pattern: every connector commits its own narration source and digest record, the explainer-video production skill renders it offline, and the hosting rule owned in pipelines publishes it as a release asset. The competency questions below answer the family's own surface; no cross-connector join enters the source.

### CQ-1 What does the connector video state?

- Join keys: none — the narration source joins no ontology classes; the scene content digest is the family's only identity.
- OWL: none — the family declares no properties and enters no vocabulary; the words are prose, not triples.
- SHACL: none — no shapes are declared; the bound test holds the JSON shape and the sentence ceilings instead.
- UQL: none — no graph queries exist; the surface is the README embed and the release asset.
- Source: `docs/video/script.json` — one sentence per beat; every sentence echoes a beat of this repository's README and the bound test proves the grounding.

### CQ-2 Where does the video publish and who hosts it?

- Join keys: none — publication joins no classes; the release asset URL is the stable identity.
- OWL: none — the hosting rule declares no ontology; it is a publication policy.
- SHACL: none — the release procedure gates the assets, not a graph; the bound test holds the embed vectors.
- UQL: none — no graph queries exist; consumers read the README link.
- Hosting rule: pipelines' video hosting rule (cited in prose above) — the video publishes as a release asset of the dedicated immutable `video-<version>` release; the Pages deploy carries zero video bytes.

### CQ-3 When does the video re-render?

- Join keys: none — the re-render rule keys on the scene content digest alone.
- OWL: none — the digest is a hash of the committed JSON, not an ontology record.
- SHACL: none — the digest check in the bound test is the only shape the record holds.
- UQL: none — no graph queries exist; the suite reads the record directly.
- Digest: the scene content digest recorded in `docs/video/digest.json` is the SHA-256 of the canonical JSON of the two scene sources, hashed in name order.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R003 engine-side
  domain maths): the connector maps onto no geospatial-v1 class, never
  redeclares a domain class, and weighs no severity.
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

## User Scenarios & Testing

### User Story 1 - Read violent news events for a window (Priority: P1)

An analyst agent reads the geopolitical violence stories of the last hours. It uses the codebook and page titles to explain what happened and where.

**Given** a window of 1 to 72 whole hours, **When** the agent calls `geo_news_get_coded_events`, **Then** the result holds one merged story per article family, with place, category and actor codes.

**Given** a window outside 1 to 72 hours, **When** the agent calls the tool, **Then** the call raises the typed-refusal exception `RefusalError` that the contract names `BAD_WINDOW`, and it sends no request.

**Given** a stamp of twelve digits and `00`, **When** the agent calls `geo_news_get_page_titles`, **Then** the result holds the page titles by article address.

**Given** a malformed stamp, **When** the agent calls the tool, **Then** the call raises the typed-refusal exception `RefusalError` that the contract names `BAD_STAMP`, and it sends no request.

**Given** an export over its size cap, **When** the tool reads it, **Then** the call raises the typed-refusal exception `RefusalError` that the contract names `ACQUISITION_LIMIT`.

### User Story 2 - Keep the vocabulary seams honest (Priority: P2)

A graph owner checks that the connector forces no stream onto a class that does not exist. The owner wants the gap stated and the ontology free of domain classes.

**Given** the source declaration, **When** the SDK loads it, **Then** it holds no ingest stream.

**Given** the connector ontology, **When** the SDK serves it, **Then** it declares only the sync-run class and its stream property.

### User Story 3 - Code actors, never people (Priority: P2)

A privacy reviewer checks that the connector never expands GDELT actor coding to a natural person.

**Given** an export whose name columns hold personal names, **When** the connector serves the stories, **Then** the result holds actor codes and no name.

### Edge Cases

- A quarter hour answered with 404 is not published yet: the read skips it, and the titles read returns none.
- Any other non-200 answer raises a ValueError for the read.
- A row without a known place type, finite coordinates off the null island, an article address or a parseable date is skipped.
- An http article address is upgraded to https.
- A window that is not an integer, or is a boolean, raises a type error before any request.

## Requirements

- **FR-001**: The connector serves one tool per GDELT operation and the codebook as a data resource. Rows: CONN-GEO-NEWS-MCP-R001.
- **FR-002**: The connector declares no ingest stream. Rows: CONN-GEO-NEWS-MCP-R002.
- **FR-003**: The connector ontology declares sync bookkeeping only. Rows: CONN-GEO-NEWS-MCP-R003.
- **FR-004**: The connector serves actor codes and never actor names. Rows: CONN-GEO-NEWS-MCP-R004.

## Success Criteria

- **SC-001**: A valid window read returns merged stories, and an invalid window or stamp sends zero requests. Rows: CONN-GEO-NEWS-MCP-R001.
- **SC-002**: The declared source set holds 0 streams and the ontology holds 1 class. Rows: CONN-GEO-NEWS-MCP-R002, CONN-GEO-NEWS-MCP-R003.
- **SC-003**: Zero served stories carry an actor name, and zero declarations hold a person class. Rows: CONN-GEO-NEWS-MCP-R004.

## Assumptions

- GDELT publishes one events export and one GKG export per quarter hour, and needs no key.
- The SDK serves one tool per `Api` method and owns the client. The SDK also serves a ValueError or TypeError as an invalid-params error without the contract code.
- The engine weighs severity and owns retention; the connector applies GDELT's own fields only.

Cross-repo ID: PIPE-PAGES-R071 (pipelines' video hosting rule — the release-asset publication of CONN-GEO-NEWS-MCP-R007; it resolves against pipelines' main when its hosting PR merges).
