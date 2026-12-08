# PluginSearchWidget Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginSearchWidget` |
| Documentation baseline | `1.7.1` |
| Source | `https://github.com/halo-dev/plugin-search-widget` |
| Evidence | Git tag `v1.7.1` at commit `d78a04a`; pinned theme guide documents `SearchWidget.open()` options and CSS variables |
| Skill policy | `report-only` |

## Theme Contract

- Availability guard: `pluginFinder.available('PluginSearchWidget')`.
- Trigger API: `SearchWidget.open()`.
- Theme responsibility: render the search entry point; plugin will not add one automatically.
- Styling: theme can set CSS variables such as `--halo-search-widget-base-font-size`, `--halo-search-widget-base-font-family`, `--halo-search-widget-base-rounded`, `--halo-search-widget-base-bg-color`, `--halo-search-widget-primary-color`, and modal/result colors.

## Validation

- Check that no search button renders when the plugin is unavailable.
- Check the search trigger on desktop and mobile.
- Check modal open/close, keyboard focus, long queries, empty results, and result navigation.
- Check CSS variables in light and dark modes if the theme overrides widget styles.
- If raising the baseline, inspect upstream README and release notes before updating `SOURCE.md`.

## Sources

- Theme integration guide (`v1.7.1`): https://github.com/halo-dev/plugin-search-widget/blob/d78a04addcdaf4e4e37634015bd09932b5389c32/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
- Releases: https://github.com/halo-dev/plugin-search-widget/releases
