"""Declared data sources: typed data the SDK reads with `load_declaration`.

This connector declares no ingest stream. The SDK's geospatial resolver
(`scion_sdk.geospatial.resolve_ontology_class`, SCION-SOURCE-INGEST-R018)
accepts only the twenty geospatial-v1 classes, and GDELT coded events have no
class there: a coded news event is not an aircraft, a vessel, an earthquake or
any of the other twenty — the vocabulary owns no class for it — so the
connector declares no stream rather than forcing one (CONN-GEO-NEWS-MCP-R002).
The rollup seam is named, not forced, and the connector never re-declares a
domain class (CONN-GEO-NEWS-MCP-R003). The served reads carry their licence
terms (the GDELT Terms of Use, with citation and a link to the GDELT Project)
and provenance on the evidence spine per the mapping contract's rule 5.
Bounded sweeps and durable receipts are the SDK source lifecycle
(SCION-SOURCE-INGEST-R001); the connector holds no retention code of its own.
See the binding contracts: medulla
specs/geospatial-world-model/contracts/connector-geospatial-mapping.md and
scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.
"""

SCHEMA_VERSION = 1

SOURCES = ()
