# PluginCommentWidget Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginCommentWidget` |
| Documentation baseline | `3.3.2` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-dev/plugin-comment-widget` |
| Evidence | Git tag `v3.3.2` at commit `1bb6bec`; pinned documentation, plugin manifest and release notes checked on 2026-09-22; target-theme runtime not tested |
| Skill policy | `report-only` |

## Theme Contract

- Theme responsibility: explicitly integrate the comment widget where comments should appear.
- Integration source: use the plugin's documented custom tag / integration docs for the exact markup and content identity.
- Availability: guard optional comment blocks when the plugin may be absent or disabled.
- Styling: theme can set CSS variables such as `--halo-cw-primary-1-color`, text colors, muted colors, rounded values, avatar size, base font size, and font family.

## Changes since 3.2.2

- 3.3.0 adds image uploads, local drafts, frontend moderation/pinning, Turnstile/ALTCHA and verification scopes. Preserve permission checks; documentation does not authorize uploads or moderation. ALTCHA requires HTTPS. Check drafts/storage failure, content-target switching, focus and upload limits on affected surfaces.
- 3.3.1 adds keyboard/click image enlargement and fixes private-comment visibility for moderators. Check privacy and focus/overlay behavior.
- 3.3.2 supports configurable anonymous avatars and fixes mixed-version cached assets breaking editor initialization. Release guidance calls for refreshing the plugin static asset cache after a separately authorized deployment.
- Theme integration docs moved from README details to `dev/theme-integration.md`; CSS variables and Halo custom-tag integration remain documented.

## Earlier installed versions

For 3.2.2 use [its source and contract snapshot](../3.2.2/contract.md); do not assume 3.3.x features exist there. Runtime certification is separate for both versions.

## Validation

- Check posts, pages, moments/link pages if the theme attaches comments there, and disabled-comment states.
- Check unauthenticated, authenticated, submitting, error, empty, and moderation/pending states if available.
- Check light/dark CSS variable overrides and mobile layout.
- If raising the baseline, inspect custom tag docs and release notes before updating `SOURCE.md`.

## Sources

- Theme integration guide (`v3.3.2`): https://github.com/halo-dev/plugin-comment-widget/blob/1bb6becf499d3f23f3bf9c8ab08b71bb8e078b74/dev/theme-integration.md
- Halo comment template tag: https://docs.halo.run/developer-guide/theme/template-tag#halocomment
- Releases: https://github.com/halo-dev/plugin-comment-widget/releases
