# plugin-bilibili-bangumi Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-bilibili-bangumi` |
| Documentation baseline | `1.4.1` |
| Source | `https://github.com/Roozenlz/plugin-bilibili-bangumi` |
| Evidence | Git tag `1.4.1` at commit `87bcd65`; pinned theme docs cover `/bangumis`, query parameters, template variables, and Finder APIs |
| Skill policy | `report-only` |

## Theme Contract

- Route: `/bangumis`.
- Template: `bangumis.html`.
- Optional route/query parameters: `page`, `typeNum`, `status`, `size`.
- Route variable: `bangumis`.
- Route variable type: `BangumiListResult`.
- Finder API: `bangumiFinder`.
- Finder methods to preserve: `list(typeNum, status, page, size)`, `list({...})`, `getBiliData(typeNum, status, ps, pn)`, and `getBiliDataAll(typeNum, status)`.
- Bilibili setup caveat: user configuration and upstream Bilibili data availability can affect rendered results.

## Latest Upstream Delta

- `1.4.0 -> 1.4.1`: invalid route or API request parameters are now validated and return `404` instead of continuing with an invalid request.
- Valid route variables and Finder method signatures documented for theme use are unchanged.
- Theme impact is limited to error-state behavior: custom pages must not assume every malformed query still returns a renderable list.

## Validation

- Check `/bangumis`, `/bangumis?page=1`, `/bangumis?typeNum=1`, `/bangumis?status=2`, and custom `size`.
- Check invalid `page`, `typeNum`, `status`, and `size` values and confirm the theme handles the resulting `404` coherently.
- Check empty results, long titles, missing cover images, and pagination URLs.
- If raising the baseline, inspect release notes and Finder changes before updating `SOURCE.md`.

## Sources

- Theme and Finder API guide (`1.4.1`): https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
- Release `1.4.1`: https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.4.1
- Version comparison: https://github.com/Roozenlz/plugin-bilibili-bangumi/compare/1.4.0...1.4.1
