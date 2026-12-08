# PluginLightGallery Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginLightGallery` |
| Documentation baseline | `1.2.1` |
| Source | `https://github.com/halo-sigs/plugin-lightgallery` |
| Evidence | Git tag `v1.2.1` at commit `d0fb02e`; pinned README documents automatic script injection and DOM selector settings |
| Skill policy | `report-only` |

## Theme Contract

- Primary behavior: integrates `lightgallery.js` for image zoom on content pages.
- Theme responsibility: usually no active theme integration is required.
- Setting dependency: plugin setting `DOM 节点选择` controls which image containers are bound.
- Injection behavior: plugin injects dependencies and initialization code into content pages.

## Validation

- Check article/page content images with the configured DOM selector.
- Check galleries, lazy-loaded images, images inside links, captions, and mobile zoom.
- Check that theme CSS does not hide injected gallery controls or break fixed overlays.
- If raising the baseline, inspect release notes and selector behavior before updating `SOURCE.md`.

## Sources

- Theme behavior guide (`v1.2.1`): https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
- Releases: https://github.com/halo-sigs/plugin-lightgallery/releases
- lightGallery project: https://github.com/sachinchoolur/lightgallery.js
