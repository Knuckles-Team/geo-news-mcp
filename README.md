# geo-news-mcp

MCP connector for the GDELT geopolitical news events feed. The SDK serves
everything over MCP: tools, prompts, skills, ontology resources and the
data-source declaration (`connector://resources`).

    pip install geo-news-mcp
    geo-news-mcp --transport stdio

Settings: `GEO_NEWS_BASE_URL` — the GDELT exports base (e.g.
`https://data.gdeltproject.org`). No key: GDELT's 15-minute exports are plain
downloads (GEV reads the same files keyless); the SDK sends no credential.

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
connector declares no ingest stream, never re-declares a domain class, and
leaves bounded sweeps, durable receipts and the retention window to the SDK
and the engine. Licences ride the evidence spine: the GDELT Terms of Use —
unrestricted use with citation and a link to the GDELT Project; linked
articles keep their publishers' terms. See `specs/geo-news-mcp/`.
