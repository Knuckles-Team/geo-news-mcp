# CONN-GEO-NEWS-MCP — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_coded_events_reads_the_window_and_merges_stories` |
| T-002 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_only_the_physical_violence_coding_is_kept` |
| T-003 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_a_row_without_a_place_or_a_link_is_skipped` |
| T-004 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_the_window_guard_refuses` |
| T-005 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_an_unpublished_quarter_hour_is_skipped` |
| T-006 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_an_export_over_the_limit_or_unreadable_refuses` |
| T-007 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_page_titles_reads_the_gkg_of_one_quarter_hour` |
| T-008 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_the_codebook_document_carries_the_cameo_roots` |
| T-009 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_the_codebook_is_served_as_a_data_resource` |
| T-010 | `CONN-GEO-NEWS-MCP-R002` | `tests/test_api_client.py::test_the_declared_sources_stay_empty` |
| T-011 | `CONN-GEO-NEWS-MCP-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-012 | `CONN-GEO-NEWS-MCP-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.
