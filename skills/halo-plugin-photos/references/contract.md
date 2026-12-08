# PluginPhotos Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginPhotos` |
| Documentation baseline | `2.1.2` |
| Baseline Halo requirement | `>=2.22.0` |
| Source | `https://github.com/halo-sigs/plugin-photos` |
| Evidence | Git tag `v2.1.2` at commit `64e3b2f`; pinned theme API, generated OpenAPI, and release notes inspected on 2026-07-11 |
| Skill policy | `report-only` |

## Theme Contract

- Routes: `/photos` and `/photos/{name}`.
- Templates: `photos.html` and `photo.html`.
- Finder API: `photoFinder`.
- Public API: anonymous read-only REST API is available for client-rendered gallery pages.
- Data shape: photos can expose name, description, link, cover, tags, group, EXIF/camera fields, shooting parameters, and dimensions when available.

## Latest Upstream Delta

- `2.1.1 -> 2.1.2`: PhotoRouter now resolves list/detail titles before rendering instead of wrapping titles in lazy context variables.
- The change targets non-blocking title handling; route names, templates, Finder API, and public data shape are otherwise unchanged in the inspected diff.

## Adaptation Decision

- This shared plugin skill records the source baseline only; update target-theme contract versions in the target theme evidence after validation.

## Navigation and error boundaries

- `photoUrl` is the documented URL builder; `detail(photo)` carries only `group/page/size` context. Prefer it over manual query concatenation.
- Detail variables include `neighbors`, nullable `prev/next`, `position`, `total`, `backUrl`, and `photo`. Preserve the return-to-list context and guard null neighbors.
- Legacy `/photos/page/{page}` redirects with 301 to query pagination. Missing/deleted images return 404; a mismatched group redirects with 302 after removing the wrong group context.
- No `photo.html` means Halo's missing-template behavior; the plugin has no detail fallback. Test this explicitly rather than claiming automatic detail support.
- Finder methods include `groupBy`, `listAll`, `listBy(group)`, and paged `list` with/without group. Photo comments use group `core.halo.run`, kind `Photo`, metadata name per the pinned guide.

## Validation

- Check that `/photos` and a real `/photos/{name}` detail page render.
- Check empty galleries, missing cover images, missing EXIF metadata, and grouped/tagged photos.
- Check that custom detail templates do not assume every photo has camera metadata.
- If raising the theme baseline, compare upstream route behavior and the target theme templates before updating the target theme contract evidence.

## Sources

- Theme API (`v2.1.2`): https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/dev/theme-api.md
- OpenAPI (`v2.1.2`): https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/api-docs/openapi/v3_0/photosApi.json
- Release `v2.1.2`: https://github.com/halo-sigs/plugin-photos/releases/tag/v2.1.2
