# plugin-friends Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-friends` |
| Documentation baseline | `1.4.6` |
| Source | `https://github.com/chengzhongxue/plugin-friends` |
| Evidence | Git tag `1.4.6` at commit `edb65d5`; pinned theme docs and generated OpenAPI describe the route, Finder methods, result types, and REST surface |
| Skill policy | `report-only` |

## Theme Contract

- Route: `/friends`.
- Template: `friends.html`.
- Route variable: `friends`.
- Route variable type: `UrlContextListResult<FriendPostVo>`.
- Finder API: `friendFinder`.
- Finder methods: `listAll()`, `list(page,size)`, `list(Map)` with `page/size/linkName/sort`, `getByName(name)` and `linkGroupBy()`, confirmed in the 1.4.6 source interface. The pinned README lists only the first two; use source to resolve that incomplete documentation.
- The online guide documents `linkName` filtering and path pagination; validate route behavior separately from Finder availability. Its examples contain malformed quoting, so do not copy them without syntax checks.
- Feature scope: RSS friend-feed aggregation and optional editor/page RSS display blocks.
- Compatibility caveat: the upstream README notes a `1.3.4` data refactor; do not assume pre-`1.3.4` data compatibility.

## Validation

- Check `/friends` with empty feed, populated feed, and pagination.
- Check missing logos, missing author URLs, external post links, and long titles.
- Check custom templates with both route variable access and `friendFinder`.
- If raising the baseline, inspect docs and releases for template/Finder changes before updating `SOURCE.md`.

## Sources

- Theme and Finder guide (`1.4.6`): https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
- OpenAPI (`1.4.6`): https://github.com/chengzhongxue/plugin-friends/blob/edb65d56dfa07d0cfe7fa7e670e3c172bcf9e4ea/api-docs/openapi/v3_0/pluginFriendsApi.json
- Maintainer documentation: https://docs.kunkunyu.com/docs/plugin-friends
- Tags: https://github.com/chengzhongxue/plugin-friends/tags

- Finder interface (1.4.6): https://github.com/chengzhongxue/plugin-friends/blob/1.4.6/src/main/java/la/moony/friends/finders/FriendFinder.java
