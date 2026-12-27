# plugin-bilibili-bangumi 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-bilibili-bangumi` |
| Documentation baseline | `1.5.1` |
| Baseline Halo requirement | `>=2.23.0` |
| Source | `https://github.com/Roozenlz/plugin-bilibili-bangumi` |
| Evidence | Git tag `1.5.1` / `1fd1fe057ddd6b6e704f715184f7c7ffc021ae95`；2026-12-27 核对 `plugin.yaml`、`1.4.1...1.5.1` 源码差异、`1.5.0`/`1.5.1` 发行说明、`/bangumis` 路由、`bangumiV2Finder` 与兼容 `bangumiFinder` |
| Skill policy | `report-only` |

## 从 [1.4.1](history/1.4.1/contract.md) 升级

- **最低 Halo 升至 `>=2.23.0`**：Halo `2.21–2.22` 站点请继续使用 [1.4.1 快照](history/1.4.1/contract.md)。
- **底层改为本地 SQLite 缓存快照**：数据库存放于插件目录（`plugin-bilibili-bangumi.sqlite`，启用 WAL 模式、外键约束与原子快照替换，同步失败自动保留上一次完整快照）。所有 Finder 与 `/bangumis` 页面仅查询本地缓存，不再在渲染链路中实时外呼 B 站接口。
- **后台管理与隐藏规则**：Console 新增 `/console/bangumi` 管理页，支持维护站主 `myScore`（个人评分）、`myRemark`（我的短评，同步不覆盖）与「前台隐藏」开关（隐藏条目从两个 Finder 与 `/bangumis` 自动排除）。
- **`1.5.1` 重要修复**：`1.5.0` 自定义 Gradle 任务误将 IIFE 前端产物放至 `ui/`，导致 Halo 生产模式聚合 `bundle.js` 缺失插件脚本、Console「追番」菜单不显示且 `/console/bangumi` 404；`1.5.1` 已修正输出至标准 `console/` 目录（已装 `1.5.0` 的站点须直升 `1.5.1`，升级后在 Console 按 `Ctrl+F5` 强制刷新）。
- **新增 `bangumiV2Finder` 并保留 `bangumiFinder` 兼容**：推荐新主题使用扁平响应式 `bangumiV2Finder`（参数自动收敛不抛 `404`）；旧版 `bangumiFinder` 签名与返回结构保持兼容，`BangumiSpec` 新增可选字段 `status`、`typeNum`、`myScore`、`myRemark`。

## 主题接口

### 1. `/bangumis` 页面路由与模板变量（`route`, `template`）

- 路由：`/bangumis` 与 `/bangumis/page/{page}`（`page` 为 `\d+`），渲染主题模板 `templates/bangumis.html`（插件不内置默认模板）。
- 查询参数：`page`（默认 `1`）、`typeNum`（`1` 追番 / `2` 追剧，默认 `1`）、`status`（`0` 全部 / `1` 想看 / `2` 在看 / `3` 已看，默认 `0`）、`size`（默认取插件设置 `base.pageSize`，并钳制在 `1..100`）。
- 模板上下文：`bangumis`（`BangumiListResult`，`items` 为 `Bangumi` 模型，字段位于 `item.spec.*`）。
- 封面防盗链：`i0.hdslb.com` 图片建议添加 `referrerpolicy="no-referrer"`。

### 2. 新版 `bangumiV2Finder`（`1.5.0+` 推荐，`finder`）

返回 `Mono` / `Flux`，模板中直接用于 `th:with` / `th:each` / `th:if` / `th:inline`（勿手写 `.block()`）。建议版本门控：`pluginFinder.available('plugin-bilibili-bangumi', '>=1.5.0') and bangumiV2Finder != null`。

| 方法签名 | 返回类型 | 说明与参数收敛 |
| --- | --- | --- |
| `list(int typeNum, int status, int page, int size)` | `Mono<BangumiPageVo>` | `typeNum` 非 `2` 收敛 `1`；`status` 非 `0..3` 收敛 `0`；`page >= 1`；`size` 收敛 `1..100` |
| `list(Map<String, Object> params)` | `Mono<BangumiPageVo>` | 支持 `page`/`size`/`typeNum`/`status`（缺省 `1`/`12`/`1`/`0`），支持数字字符串及 `null` |
| `listAll(int typeNum, int status)` | `Flux<BangumiItemVo>` | 获取全部可见条目 |
| `get(int typeNum, String mediaId)` | `Mono<BangumiItemVo>` | 按 `media_id` 查询单条，不存在返回空 `Mono` |
| `overview(int limit)` | `Mono<BangumiOverviewVo>` | 一次返回追番/追剧预览与总量，`limit` 收敛 `1..50`（`<1` 默认 `10`） |
| `stats()` | `Mono<BangumiStatsVo>` | 各类型与各状态计数 |
| `hasData()` | `Mono<Boolean>` | 缓存是否已有数据 |
| `isAvailable()` | `boolean` | 存储是否可用 |

主要扁平 VO：
- `BangumiItemVo`：`id`、`title`、`type`、`area`、`cover`、`totalCount`、`follow`、`view`、`danmaku`、`coin`、`score`、`des`、`url`、`status`、`typeNum`、`myScore`、`myRemark`（可空字段均需判空）。
- `BangumiPageVo`：`items`、`page`、`size`、`total`、`totalPages`（`getTotalPages()`）、`typeNum`、`status`、`hasPrevious()`、`hasNext()`、`prevUrl`、`nextUrl`。
- `BangumiOverviewVo`：`anime`、`tv`、`animeTotal`、`tvTotal`、`lastSyncAt`、`ready`（首次同步未完成时为 `false`，须渲染空态）。
- `BangumiStatsVo`：`animeTotal`、`tvTotal`、`animeWish`、`animeWatching`、`animeWatched`、`tvWish`、`tvWatching`、`tvWatched`、`lastSyncAt`，以及 `getStatusCount(typeNum, status)`、`getTypeCount(typeNum)`。

### 3. 兼容旧版 `bangumiFinder`（`finder`）

- 公开方法签名与 `BangumiListResult` 不变，数据改为只读本地 SQLite（带 5s 超时保护）：`getBiliData(typeNum, status, ps, pn)`、`getBiliDataAll(typeNum, status)`、`getDataTotal(typeNum, status)`、`list(params)`、`list(typeNum, status, page, size)`、`list(typeNum, status, page, size, sizeFromConfig)`。
- **参数校验差异**：`bangumiFinder.list` 仍要求 `typeNum` 为 `1`/`2`、`status` 为 `0..3`、`page >= 1`、`size >= 1`，越界返回 `404 ResponseStatusException`（而 `bangumiV2Finder` 自动收敛不抛异常）。
- 避免在首页全量内联调用 `getBiliDataAll`，建议改用 `bangumiV2Finder.list` 或 `overview`。

## 验证边界

核查 Halo `>=2.23.0`（已装 `1.5.0` 升级至 `1.5.1` 后 Console 强刷验证菜单与 `/console/bangumi`）；核查 `/bangumis` 与 `/bangumis/page/{page}` 的 `page`/`typeNum`/`status`/`size` 组合、非法参数 `404` 呈现、隐藏条目已排除、可选 `myScore`/`myRemark` 与 B 站封面 `referrerpolicy="no-referrer"`；若使用 `bangumiV2Finder`，核查门控条件、`overview.ready == false` 首次同步空态、无 `.block()` 及旧版 `bangumiFinder` 兼容无回归。本记录未执行站点实测。

## 固定来源

- [主题与 Finder API 指南（`1.5.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D)
- [plugin.yaml（`1.5.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/resources/plugin.yaml)
- [BangumiPluginConfig.java（`1.5.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/java/top/roozen/bangumi/config/BangumiPluginConfig.java)
- [BangumiV2Finder.java（`1.5.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/java/top/roozen/bangumi/finder/BangumiV2Finder.java)、[BangumiV2FinderImpl.java（`1.5.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/java/top/roozen/bangumi/finder/impl/BangumiV2FinderImpl.java)
- [BangumiFinder.java（`1.5.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/1fd1fe057ddd6b6e704f715184f7c7ffc021ae95/src/main/java/top/roozen/bangumi/finder/BangumiFinder.java)
- [`1.5.1` 发布说明](https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.5.1)、[`1.5.0` 发布说明](https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.5.0)、[`1.4.1 → 1.5.1` 源码对比](https://github.com/Roozenlz/plugin-bilibili-bangumi/compare/1.4.1...1.5.1)
