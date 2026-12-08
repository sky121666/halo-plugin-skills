# PluginMoments Contract

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginMoments` |
| Source baseline | `1.18.0` |
| Historical baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-sigs/plugin-moments` |
| Evidence | Git tag `v1.18.0` at commit `326343c`; pinned documentation, plugin manifest and release notes checked on 2026-09-05; target-theme runtime not tested |
| Skill policy | `report-only` |

## Theme Contract

- Routes: `/moments` and `/moments/{name}`.
- Templates: `moments.html` and `moment.html`.
- Finder API: `momentFinder`.
- Public API: anonymous read-only REST API is available for client-rendered moment lists.
- RSS: `/moments/rss.xml`.
- Search integration: syncs to Halo search with type `moment.moment.halo.run`.
- Content: moments can include text, image, video, audio, and tags.

## Latest Upstream Delta

- Release 1.18.0 adds built-in list/detail templates and MCP tools for querying, reading and creating moments. Verify default-template fallback and custom moments.html/moment.html overrides, list/detail/RSS and missing-author behavior. A source baseline does not authorize creating content or prove a theme is adapted.

### Earlier release history

- `1.16.0 -> 1.16.1`: fixes RSS output and theme rendering when a moment's author no longer exists.
- The remaining `1.16.1` changes affect Console list styling, search-index completeness beyond 200 moments, attachment-dialog state, and notification-setting visibility.
- No route, Finder method, or public OpenAPI shape change is documented for this patch release; theme impact is the missing-author fallback path.

## Adaptation Decision

- Keep each theme's existing `contractVersion` until its own matrix and tests are updated.
- A theme may raise only `testedVersion` after list/detail/RSS behavior passes against `1.18.0`; raise `contractVersion` only if theme code changes to handle a newly adopted contract.

## Validation

- Check list, detail, empty state, tag-filtered state, and media-rich moments.
- Check a moment whose author account is missing or deleted; list/detail and RSS must not fail.
- Check RSS route if the theme exposes RSS links.
- Check search integration only when the search widget or Halo search path is part of the theme flow.
- If raising the baseline, compare upstream theme API docs and generated OpenAPI docs before updating `SOURCE.md`.

## Sources

- Theme API (`v1.18.0`): https://github.com/halo-sigs/plugin-moments/blob/326343c52c330fdbf67ad8aaf36087312f257346/dev/theme-api.md
- OpenAPI (`v1.18.0`): https://github.com/halo-sigs/plugin-moments/blob/326343c52c330fdbf67ad8aaf36087312f257346/api-docs/openapi/v3_0/momentsApi.json
- Release `v1.18.0`: https://github.com/halo-sigs/plugin-moments/releases/tag/v1.18.0
- Version comparison: https://github.com/halo-sigs/plugin-moments/compare/v1.16.0...v1.16.1
