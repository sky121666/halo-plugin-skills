# plugin-douban Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-douban` |
| Documentation baseline | `1.2.6` |
| Baseline Halo requirement | `>=2.22.1` |
| Distribution source | `https://www.halo.run/store/apps/app-srBOL/releases` |
| Public repository docs | Git tag `v1.2.0` at commit `a23caa8` |
| Evidence | Halo Store release `1.2.6` and Halo `>=2.22.1` checked on 2026-09-22; target-theme runtime not tested |
| Skill policy | `report-only` |

## Theme Contract

- Route: `/douban`.
- Route parameters since `1.2.4`: `dataType`, `genre`, `page`, and `size` in addition to the plugin's content-type/status selection.
- Built-in template: plugin can work without theme support.
- Custom template: themes may customize the Douban page.
- Finder API since `1.2.4`: `doubanFinder.list({...})` accepts `page`, `size`, `type`, `dataType`, `status`, and `genre`.
- Public types endpoint since `1.2.5`: `/apis/api.douban.moony.la/v1alpha1/doubanmovies/-/types`.
- Data scope: plugin provides data fetched from Douban.
- Management scope: Console Douban management.

## Latest Upstream Delta

- Halo Store explicitly marks 1.2.6 as a breaking update: API data structures change and data moves to SQLite. The maintainer 1.2.6 Finder guide was reviewed on 2026-09-22. Its current data contract is summarized below; older public GitHub v1.2.0 source is historical and cannot override it. The older REST types endpoint is still a historical fact, not a verified current endpoint. Do not mark any theme compatible or run a site migration from this metadata update.

### Earlier release history

- `1.2.3 -> 1.2.4`: added theme route filters and `doubanFinder.list({...})`.
- `1.2.4 -> 1.2.5`: added the public types endpoint used to build content-type filters from server data.
- The public GitHub repository has no tag newer than `v1.2.0`; use Halo Store releases for `1.2.1+` version facts and the public repository only for the older code/documentation baseline.

## Version 1.2.6 Finder and template evidence

- The maintainer guide exposes route variables `douban`, `genres`, `types` and the `douban.html` template. It shows composition of plugin style/content/script fragments.
- `doubanFinder.listAllGenres()` and `listAllType()` provide genres/types; `list({...})` accepts optional `page`, `size`, `type`, `dataType`, `status`, `genre`. The guide also documents positional overloads; prefer the map for new integrations.
- Listed item fields are flat (`name`, `link`, `poster`, `type`, `score`, etc.), using `DoubanMovieData`; do not assume an old `metadata/spec` wrapper. Personal fields include `favesRemark`, `favesCreateTime`, `favesScore`, `favesStatus`.
- The guide contains illustrative snippets (including an extra closing `main`); validate template syntax rather than copying verbatim. This is documentation evidence, not a running-site or database-migration test.

## Validation

- Check `/douban` with built-in behavior before adding custom templates.
- If custom template exists, check empty data, books/movies/music or other supported item groups, missing covers, ratings, long names, and external Douban links.
- Check `dataType`, `genre`, pagination, Finder output, and the types endpoint; preserve fallback behavior when filters or remote cover data are unavailable.
- If raising the baseline, inspect upstream docs, release notes, and API docs before updating `SOURCE.md`.

## Sources

- Halo Store release history: https://www.halo.run/store/apps/app-srBOL/releases
- Maintainer documentation: https://docs.kunkunyu.com/docs/plugin-douban/finder-api
- Public repository README (`v1.2.0`): https://github.com/chengzhongxue/plugin-douban/blob/a23caa804619eee190ef49ca03176468a37e0cd9/README.md
- Public repository tags: https://github.com/chengzhongxue/plugin-douban/tags
