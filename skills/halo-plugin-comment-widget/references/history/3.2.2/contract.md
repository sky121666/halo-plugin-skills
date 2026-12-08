# PluginCommentWidget Contract

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginCommentWidget` |
| Source baseline | `3.2.2` |
| Historical baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-dev/plugin-comment-widget` |
| Evidence | Git tag `v3.2.2` at commit `1533205`; pinned documentation, plugin manifest and release notes checked on 2026-09-05; target-theme runtime not tested |
| Skill policy | `report-only` |

## Theme Contract

- Theme responsibility: explicitly integrate the comment widget where comments should appear.
- Integration source: use the plugin's documented custom tag / integration docs for the exact markup and content identity.
- Availability: guard optional comment blocks when the plugin may be absent or disabled.
- Styling: theme can set CSS variables such as `--halo-cw-primary-1-color`, text colors, muted colors, rounded values, avatar size, base font size, and font family.

## Validation

- Check posts, pages, moments/link pages if the theme attaches comments there, and disabled-comment states.
- Check unauthenticated, authenticated, submitting, error, empty, and moderation/pending states if available.
- Check light/dark CSS variable overrides and mobile layout.
- If raising the baseline, inspect custom tag docs and release notes before updating `SOURCE.md`.

## Sources

- Theme integration guide (`v3.2.2`): https://github.com/halo-dev/plugin-comment-widget/blob/15332051898bea13f9bd36a6a85a8f1b997efcf8/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
- Halo comment template tag: https://docs.halo.run/developer-guide/theme/template-tag#halocomment
- Releases: https://github.com/halo-dev/plugin-comment-widget/releases
