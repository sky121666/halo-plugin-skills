# PluginMoments Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginMoments` |
| Documentation baseline | `1.19.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-sigs/plugin-moments` |
| Evidence | Git tag `v1.19.0` at commit `0f631c3`; pinned documentation, plugin manifest and release notes checked on 2026-09-22; target-theme runtime not tested |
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

- 1.19.0 adds editable publish times, date-filter improvements and an MCP deletion tool. This does not authorize content changes or deletion.
- The compared `dev/theme-api.md` and public `momentsApi.json` are byte-identical between 1.18.0 and 1.19.0; this limited comparison does not prove every internal behavior unchanged.
- 1.18.0 introduced built-in templates and query/read/create MCP tools. Check template overrides, list/detail/RSS and missing-author behavior when those surfaces are changed.
- Finder API includes `listAll()`, `list({...})` and `list(page,size)`; consult the pinned theme guide for filtering and returned data types.

For installed 1.18.0 use [its source and contract snapshot](history/1.18.0/contract.md).

### Earlier release history

- `1.16.0 -> 1.16.1`: fixes RSS output and theme rendering when a moment's author no longer exists.
- The remaining `1.16.1` changes affect Console list styling, search-index completeness beyond 200 moments, attachment-dialog state, and notification-setting visibility.
- No route, Finder method, or public OpenAPI shape change is documented for this patch release; theme impact is the missing-author fallback path.

## Adaptation Decision

- Keep each theme's existing `contractVersion` until its own matrix and tests are updated.
- A theme may raise only `testedVersion` after list/detail/RSS behavior passes against `1.19.0`; raise `contractVersion` only if theme code changes to handle a newly adopted contract.

## Validation

- Check list, detail, empty state, tag-filtered state, and media-rich moments.
- Check a moment whose author account is missing or deleted; list/detail and RSS must not fail.
- Check RSS route if the theme exposes RSS links.
- Check search integration only when the search widget or Halo search path is part of the theme flow.
- If raising the baseline, compare upstream theme API docs and generated OpenAPI docs before updating `SOURCE.md`.

## Sources

- Theme API (`v1.19.0`): https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/dev/theme-api.md
- OpenAPI (`v1.19.0`): https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/api-docs/openapi/v3_0/momentsApi.json
- Release `v1.19.0`: https://github.com/halo-sigs/plugin-moments/releases/tag/v1.19.0
- Version comparison: https://github.com/halo-sigs/plugin-moments/compare/v1.16.0...v1.16.1
