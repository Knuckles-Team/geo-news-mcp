# CONN-GEO-NEWS-MCP — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Entry point: `pyproject.toml:21` binds the console script `geo-news-mcp` to `scion_sdk.cli:serve`.
- Entry point: `pyproject.toml:25` binds the connector entry point to `geo_news_mcp/__init__.py:8` (`connector`).
- Caller: the SDK serves each `Api` method of `geo_news_mcp/api_client.py:336` as one tool.
- Caller: `geo_news_mcp/auth.py:18` (`get_client`) builds the `Api` over the SDK client from `geo_news_mcp/auth.py:10`.
- Caller: `geo_news_mcp/tools.py:19` (`register_reference_tools`) registers the codebook resource at `geo_news_mcp/tools.py:22`.
- Data store: none at runtime. `geo_news_mcp/api_client.py:98` points at the bundled `geo_news_mcp/reference/` codebook.
- Data store: `geo_news_mcp/ontology/geo-news.ttl:22` declares `GeoNewsSyncRun`.
- Contract: `geo_news_mcp/connector_contracts.py:30`, `:34`, `:45` and `:49` declare the refusals `BAD_WINDOW`, `ACQUISITION_LIMIT` and `BAD_STAMP`.
- Contract: `geo_news_mcp/connector_contracts.py:68` declares the data location and `:77` the role.
- Contract: `geo_news_mcp/connector_sources.py:22` declares `SOURCES = ()`.
- Contract: `contracts/geospatial-mapping.md:1` and `contracts/source-ingest-resolver.md:1` name the two seams.
- Guard: `geo_news_mcp/api_client.py:40` (`_MAX_WINDOW_HOURS`), `:96` (`_STAMP`) and `:342` (`_fetch_export`).
- Guard: `geo_news_mcp/api_client.py:58` and `:59` name the only actor columns read.
- Existing row: `CONN-GEO-NEWS-MCP-R001`, `CONN-GEO-NEWS-MCP-R002`, `CONN-GEO-NEWS-MCP-R003` and `CONN-GEO-NEWS-MCP-R004`.
- Cross-repo row: `MEDULLA-GEOSPATIAL-R001` (vocabulary and ethics line) and `MEDULLA-GEOSPATIAL-R003` (engine-side maths).
- Cross-repo row: `SCION-SOURCE-INGEST-R018` (class resolver) and `SCION-SOURCE-INGEST-R001` (source lifecycle).
- Cross-repo row: `PIPE-GATES-R014` (at least one declared data resource).

## Assumptions

- A-1: GDELT exports need no key. Status: resolved-by-fact `geo_news_mcp/auth.py:12`. Decision: the SDK client uses `NoAuth`.
- A-2: A 404 means the quarter hour is not published yet. Status: resolved-by-fact `geo_news_mcp/api_client.py:350`. Decision: skip it, and raise on any other non-200.
- A-3: Coded news events have no geospatial-v1 class. Status: resolved-by-fact `geo_news_mcp/connector_sources.py:22` and `tests/test_api_client.py::test_the_declared_sources_stay_empty`. Decision: declare no stream.
- A-4: GDELT actor names are machine-coded and often wrong. Status: decided D-1. Decision: read codes from columns 5 and 15 only, never names.
- A-5: The download caps follow the source project. Status: resolved-by-fact `geo_news_mcp/api_client.py:43`. Decision: refuse an export over its cap.
- A-6: A window beyond 72 hours exceeds the read budget. Status: resolved-by-fact `geo_news_mcp/api_client.py:40`. Decision: raise a ValueError that the contract names `BAD_WINDOW`.

## Gap sweep

- crud: n/a: the surface is read-only and has no create, update or delete path
- consumers: CONN-GEO-NEWS-MCP-R001
- config: CONN-GEO-NEWS-MCP-R001
- docs: CONN-GEO-NEWS-MCP-R001
- observability: n/a: the SDK serves traces and metrics for each tool call, and the connector adds none
- security-privacy: CONN-GEO-NEWS-MCP-R004
- performance: CONN-GEO-NEWS-MCP-R001
- deploy: n/a: the SDK serves the connector and the service repository path deploys it
- non-goals: CONN-GEO-NEWS-MCP-R002

## Contradictions

- same-repo: none found against the rows of this repository
- cross-repo-index: none found; the index is absent locally, so the cited rows are checked by name only
- constitution: none found
- ecosystem-boundaries: none found; the engine owns severity weighing and the SDK owns paging
- C-1: The service deploy note names `GEO_NEWS_TOKEN`, while the code uses no credential. Resolution: decided D-2. Decision: the code is the fact, and the service note needs a fix in its own repository.
- C-2: A non-integer `hours` raises a type error, and the contract declares no typed code for it. Resolution: decided D-3. Decision: the code is the fact; the caller sees a type error, and the contract may add a code later.
- C-3: Any non-200 other than 404 refuses, and the contract declares no code for it. Resolution: decided D-4. Decision: the code is the fact, and the read raises a value error.

## Alternatives

- Force the events onto a geospatial-v1 class. Rejected: no class fits, and a forced class misstates the data.
- Read the actor name columns. Rejected: names are often wrong and would name natural persons.
- Weigh severity in the connector. Rejected: the engine owns domain maths and one computation avoids drift.
- Page past one window in the read. Rejected: paging belongs to the SDK source lifecycle with durable receipts.
- Serve the codebook only in the tool results. Rejected: the connector surface standard needs one declared data resource.

## Decisions

- D-1: The connector reads actor codes from columns 5 and 15 only, never names.
- D-2: The code is the fact for the token, and the service note needs its own fix.
- D-3: The caller sees a type error for a non-integer window, and the contract may add a code later.
- D-4: The code is the fact, and the read raises a value error for any other non-200.
- D-5: The connector keeps the contract codes as declared names and raises plain exceptions, because the SDK offers no code mapping. (Partly superseded by CONN-GEO-NEWS-MCP-R005: SDK 0.16 ships `RefusalError`, so the three declared refusals now ride the typed-refusal exception and carry their codes; D-4 stands — the unnamed non-200 refusal stays a plain ValueError.)
- D-6: The resolver claim rests on the connector source docstring and the cross-repo row, and the cross-repo index checks it later.

## SDK refusal mapping

Fact: the SDK invokes an `Api` method with no exception handler (`scion_sdk/mcp/_method_invoke.py:98-137`). The served middleware stack puts `TypedRefusalErrorHandlingMiddleware` first (`scion_sdk/mcp/middleware.py:125-128`). That class passes through only an exception with an integer `code` and a string `reason`, or a `PermissionError` (`scion_sdk/mcp/middleware.py:59-78`). A plain ValueError or TypeError falls to the stock handler, which returns the MCP error `-32602 Invalid params: <message>` (`fastmcp/server/middleware/error_handling.py:105-106`). The SDK reads `Refusal(code=...)` entries only to render the contract graph and to count declared refusals (`scion_sdk/surface_contracts/__init__.py:335-341`, `:565-570`). It maps no code onto a raised exception. The caller sees the message text and the invalid-params code, and never the contract code.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent
- R-1: The contract declares three refusal codes, yet the code raises plain ValueError or TypeError and the SDK never maps the codes. Closed by: decided D-5.
- R-2: The `BAD_WINDOW` contract text covers a non-whole number of hours, while the code raises a TypeError for it. Closed by: decided D-3.
- R-3: A non-200 answer other than 404 raises a ValueError that no declared code names. Closed by: decided D-4.
- R-4: The rows said the SDK client sets the request timeout and retries, and no cited code shows either. Closed by: CONN-GEO-NEWS-MCP-R001.
- R-5: The contract text names `scion_sdk.geospatial.resolve_ontology_class`, which the installed SDK 0.15.1 does not contain. Closed by: decided D-6.
- The hosting rule and the digest reference implementation are owned in pipelines (PIPE-PAGES-R071): CONN-GEO-NEWS-MCP-R006 and CONN-GEO-NEWS-MCP-R007 consume them by reference; this connector commits the scene sources, the digest record and the README embed.
