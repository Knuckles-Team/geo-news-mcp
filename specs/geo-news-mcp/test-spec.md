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
| T-013 | `CONN-GEO-NEWS-MCP-R001` | `tests/test_api_client.py::test_the_stamp_guard_refuses` |
| T-014 | `CONN-GEO-NEWS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` |
| T-015 | `CONN-GEO-NEWS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_stays_inside_the_sentence_ceiling` |
| T-016 | `CONN-GEO-NEWS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_names_its_grounding` |
| T-017 | `CONN-GEO-NEWS-MCP-R006` | `tests/test_repo_video_source.py::test_the_video_source_holds_no_private_content` |
| T-018 | `CONN-GEO-NEWS-MCP-R007` | `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` |
| T-019 | `CONN-GEO-NEWS-MCP-R007` | `tests/test_repo_video_source.py::test_the_readme_links_the_video_by_release_asset_url` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-GEO-NEWS-MCP-R001` | `CONN-GEO-NEWS-MCP-R001` (a bad window raises the typed-refusal `RefusalError` that the contract names `BAD_WINDOW`, a bad stamp one named `BAD_STAMP`; rows without a place, coordinates, address or date are skipped) | `CONN-GEO-NEWS-MCP-R001` (a 404 means not published yet and the quarter hour is skipped; any other non-200 raises a ValueError) | n/a: each read is stateless and holds no shared state | `CONN-GEO-NEWS-MCP-R001` (an unpublished quarter hour is skipped and the stamps read are reported; an unreadable export raises and the whole read fails) | n/a: every read is a side-effect-free GET, safe to repeat | `CONN-GEO-NEWS-MCP-R001` (the zip and table caps raise a ValueError that the contract names `ACQUISITION_LIMIT`; the window is capped at 72 hours; the connector sets no timeout of its own) | n/a: the surface is read-only and GDELT needs no credential | n/a: the connector stores nothing; the bundled codebook ships with the package version |
| `CONN-GEO-NEWS-MCP-R002` | n/a: the declaration takes no input | n/a: the declaration is static data | n/a: the declaration is immutable | n/a: the declaration has one state, empty | n/a: loading is a pure read | n/a: no I/O | n/a: the declaration holds no credential | `CONN-GEO-NEWS-MCP-R002` (the empty source set stays until the geospatial vocabulary gains a class) |
| `CONN-GEO-NEWS-MCP-R003` | n/a: the ontology takes no input | n/a: the ontology is a bundled file | n/a: the ontology is immutable | n/a: the file loads whole or not at all | n/a: serving is a pure read | n/a: no I/O beyond the bundled file | n/a: the ontology holds no credential | `CONN-GEO-NEWS-MCP-R003` (the ontology declares no domain class, so a vocabulary move never changes stored data) |
| `CONN-GEO-NEWS-MCP-R004` | `CONN-GEO-NEWS-MCP-R004` (the actor name columns are never read, whatever the export holds) | n/a: the boundary needs no dependency | n/a: the declarations are immutable | n/a: a story carries codes or none, never a partial name | n/a: serving is a pure read | n/a: no I/O | `CONN-GEO-NEWS-MCP-R004` (no served declaration or story names a person) | n/a: the boundary holds in every version |
| `CONN-GEO-NEWS-MCP-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-GEO-NEWS-MCP-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-GEO-NEWS-MCP-R006` | `CONN-GEO-NEWS-MCP-R006` (an empty sentence or a broken palette color refuses, named by the bound test) | n/a: the bound test reads no external service | n/a: one test process reads the files | n/a: validation refuses before any upload | n/a: the suite reruns identically | n/a: the suite bounds the run | n/a: the test reads the checkout only | n/a: no state persists between releases |
| `CONN-GEO-NEWS-MCP-R007` | `CONN-GEO-NEWS-MCP-R007` (a stale digest refuses before any upload) | n/a: the README holds a plain release URL | n/a: one release cuts per version | n/a: a missing asset fails the release procedure | n/a: cutting the release is idempotent | n/a: the release procedure bounds the run | n/a: only the owner cuts a release | n/a: a removed release fails the embed check |

## Row test entries

- `CONN-GEO-NEWS-MCP-R006`: `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` (with the ceiling, grounding and privacy tests beside it): the committed source validates against its shape, stays inside the sentence ceiling, names the document each sentence echoes, and holds no private content.
- `CONN-GEO-NEWS-MCP-R007`: `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` (with the release-asset embed test beside it): the recorded scene content digest matches the committed scene sources, and the README links the video by release asset URL.

- `CONN-GEO-NEWS-MCP-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
