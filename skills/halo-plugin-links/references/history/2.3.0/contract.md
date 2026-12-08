# PluginLinks Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginLinks` |
| Documentation baseline | `2.3.0` |
| Baseline Halo requirement | `>=2.25.0` |
| Source | `https://github.com/halo-sigs/plugin-links` |
| Evidence | Git tag `v2.3.0` at commit `54abc95`; pinned documentation, plugin manifest and release notes checked on 2026-09-05; target-theme runtime not tested |
| Skill policy | `report-only` |

## Theme Contract

- Route: `/links`.
- Template: `links.html`.
- Query support: `group` can filter link groups.
- Finder API: `linkFinder`.
- Finder methods to preserve: `groupBy()`, `listBy(group)`, `random(maxSize)`, `count()`.
- Public API: anonymous read-only REST API is available for client-rendered link pages.
- Comments: link pages can be wired to Halo comment components.
- Data caveat: `LinkVo.status` can expose RSS fetch state, link check state, and backlink check state.

## Latest Upstream Delta

- Release 2.3.0 adds visitor link applications and review workflows. Same-origin forms require Cookie CAPTCHA plus CSRF and use 303 redirects; the JSON REST flow uses challengeId/captchaCode and separate endpoints. Preserve existing read-only link/RSS rendering and keep RSS privacy guards. Storage migrates RSS data to SQLite. Revalidate target-theme optional application forms; no site upgrade or migration is implied.

### Earlier release history

- `2.0.0 -> 2.1.0`: added RSS subscriptions, unread/status UI, and link status/verification state in theme-visible `LinkVo.status`.
- `2.1.0 -> 2.2.0`: added public RSS feed Finder/REST API for themes through `linkFeedFinder`, gated by the plugin setting `rss.publicEnabled`.
- `2.2.1`: fixed possible template exceptions when themes call `linksTitle`; link create/edit now supports changing groups.
- Theme-facing API now has two Finder objects: `linkFinder` for links/groups and `linkFeedFinder` for RSS feed entries.
- RSS feed data is intentionally private unless the plugin setting exposes it; public responses omit feed source URLs.

## Adaptation Decision

- This shared plugin skill records the source baseline only; update target-theme contract versions in the target theme evidence after validation.
- Do not raise the theme contract to `2.3.0` until `/links`, `linksTitle`, `group` filtering, `LinkVo.status` enum handling, and optional `linkFeedFinder` rendering are tested in the target theme.

## Validation

- Check that the theme gates optional UI with `pluginFinder.available('PluginLinks')` or an equivalent availability guard.
- Check that `/links` renders with and without `group`.
- Check empty link groups, missing logos, external URLs, and pagination/list state if the theme adds paging.
- If raising the theme baseline, compare upstream theme API docs, generated OpenAPI docs, and the target theme templates before updating the target theme contract evidence.

## Sources

- Theme API (`v2.3.0`): https://github.com/halo-sigs/plugin-links/blob/54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6/dev/theme-api.md
- OpenAPI (`v2.3.0`): https://github.com/halo-sigs/plugin-links/blob/54abc9582bd3bee41a7e4241afdb21bcc0c7c8c6/api-docs/openapi/v3_0/linksV1alpha1Api.json
- Release `v2.3.0`: https://github.com/halo-sigs/plugin-links/releases/tag/v2.3.0
