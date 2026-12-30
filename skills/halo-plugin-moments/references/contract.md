# PluginMoments 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginMoments` |
| Documentation baseline | `1.20.1` |
| Baseline Halo requirement | `>=2.28.0` |
| Source | `https://github.com/halo-sigs/plugin-moments` |
| Evidence | Git tag `v1.20.1` / `8b6231a6ce77b27d8bcbc39f4f36656aa507a725`；2026-12-30 核对固定 `plugin.yaml`、`v1.20.0...v1.20.1` 源码差异与发行说明 |
| Skill policy | `report-only` |

## 主题接口

- 路由与模板：`/moments`（`moments.html`）、`/moments/page/{page}` 与 `/moments/{name}`（`moment.html`）。详情页模型注入 `ModelConst.RESOURCE_REFERENCE`（`Ref.of(momentName, Moment.GVK)`）；列表分页 `nextUrl` / `prevUrl` 经 `ResourcePresentationService.presentUrl` 本地化并保留 `?tag=`。内置默认模板（`templates/moments.html`、`templates/moment.html`）已国际化（`*.properties` / `*_en.properties`）并渲染 `.moment-emotion` 与 `.moment-follow-ups`。
- Finder API：`momentFinder`，包含 `listAll()`、`listBy(tag)`、`list(page, size)`、`list({...})`、`listByTag(page, size, tag)`、`get(name)` 与 `listAllTags()`；底层切至 `ReactivePresentationExtensionClient` / `ResourcePresentationService` 支持 Halo 2.28 多语言呈现，`listAllTags()` 对标签路径使用 `UriUtils.encodeQueryParam` 并经 `presentUrl` 本地化。
- `MomentVo.spec.emotion`（可选对象，可能缺失或为 `null`，字段均可选）：`mood`（≤32 字符）、`location`（≤100 字符，不含经纬度）、`weather`（≤64 字符）、`weatherSource`（自动获取时为 `open-meteo`，手动可省略）。仅返回保存时快照，查看时不会重新定位或刷新天气；展示时须判空并用 `th:text` 转义。
- `MomentVo.spec.followUps`（可选数组，可能缺失、`null` 或为空数组，按追加顺序排列，单条瞬间最多 100 条）：每项含 `id`（服务端生成编号）、`content`（1～1000 字符纯文本，**必须使用 `th:text` 或 `textContent` 转义，严禁作为原始 HTML 渲染**）、`createdAt`（`Instant` / ISO 8601，不覆盖 `releaseTime`）。写入仅限登录作者调用受保护接口 `POST /apis/{console|uc}.api.moment.halo.run/v1alpha1/moments/{name}/follow-ups`，公共 API 与 Finder 不开放匿名写入。
- 公开接口、订阅与站点地图：匿名只读 REST API（`/apis/api.moment.halo.run/v1alpha1/moments` 与 `/{name}`）同步返回 `spec.emotion` 与 `spec.followUps`；可选依赖 `PluginFeed >=1.4.0`（存在 `RssRouteItem` 时注册，订阅地址 `/feed/moments/rss.xml`，旧订阅 GET 返回 `308` 跳转）、`PluginSitemap >=1.4.0 & <2.0.0`（新增 `MomentSitemapSource`，仅输出未删除且 `spec.approved=true` 与 `spec.visible=PUBLIC` 的 `/moments/{name}`）及 `mcp-server >=1.0.0 & <2.0.0`。
- 多语言与搜索同步：新增 `extensions/localization-manifest.yaml`（`ConfigMap/plugin-moments-localization-manifest`）声明 `content.html`、`content.raw`、`emotion.{mood,location,weather}` 与 `followUps[].content` 可翻译；同步至 Halo 搜索，类型为 `moment.moment.halo.run`，支持多语言呈现；支持文本、图片、视频、音频与标签。

## 版本变化

- **`1.20.0 → 1.20.1`**：纯控制台更新（前台路由、模板、`momentFinder`、公开 REST API、RSS 与 Sitemap 零变化，上一基线快照见 [history/1.20.0/contract.md](history/1.20.0/contract.md)）：新增控制台仪表盘「发布瞬间」小组件（`console:dashboard:widgets:create`，需 `plugin:moments:manage` 权限，#214）；按瞬间隔离行内评论与回复的 Vue Query 缓存，修复同时展开多条瞬间时的评论／回复串台与跨瞬间批量审核问题（#217）。
- **`1.19.0 → 1.20.0`**：最低 Halo 要求从 `>=2.26.0` 提升至 `>=2.28.0`（Halo 2.26 / 2.27 站点请保留 [history/1.19.0/contract.md](history/1.19.0/contract.md)）；新增可选 `spec.emotion`（心情／位置／天气快照）与 `spec.followUps`（纯文本后续记录）；接入 Halo 2.28 多语言呈现（`MomentRouter`、`MomentFinderImpl`、`localization-manifest.yaml` 与内置模板 i18n）；新增可选 `PluginSitemap` 数据源（`>=1.4.0 & <2.0.0`）；同步重设计控制台与个人中心（支持本地媒体直传与拖拽排序、层级标签与媒体筛选）。
- **`1.18.0 → 1.19.0`**：新增可编辑发布时间、日期筛选改进与 MCP 删除工具（不代表授权内容修改或删除）。对比显示 `dev/theme-api.md` 与 `momentsApi.json` 字节一致；快照见 [history/1.19.0/contract.md](history/1.19.0/contract.md) 与 [history/1.18.0/contract.md](history/1.18.0/contract.md)。
- **`1.18.0`**：引入插件内置默认模板与查询／读取／创建 MCP 工具。
- **`1.16.0 → 1.16.1`**：修复瞬间作者账号已删除时的 RSS 输出与主题渲染异常。

## 验证边界

确认站点 Halo 满足 `>=2.28.0`；核查自定义 `moments.html` / `moment.html` 列表页、详情页、空态、按标签筛选与富媒体瞬间；重点验证 `spec.emotion`（含空值与 `weatherSource == 'open-meteo'` 悬停来源提示）与 `spec.followUps`（`th:text` 纯文本转义，不作为 HTML 渲染）；核对多语言下分页 `nextUrl` / `prevUrl`、标签 `permalink` 与详情页本地化呈现；验证可选 `PluginSitemap` 仅收录公开且已审核瞬间，并测试**作者账号缺失／已删除**时的列表、详情与 RSS 兜底渲染。本记录未执行站点实测。

## 固定来源

- [主题 API（`v1.20.1`）](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/dev/theme-api.md)、[REST API（`v1.20.1`）](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/dev/rest-api.md)、[OpenAPI（`v1.20.1`）](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/api-docs/openapi/v3_0/momentsApi.json)
- [`plugin.yaml`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/resources/plugin.yaml)、[`localization-manifest.yaml`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/resources/extensions/localization-manifest.yaml)、[`templates/moments.html`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/resources/templates/moments.html)、[`templates/moment.html`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/resources/templates/moment.html)
- [`MomentRouter.java`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/java/run/halo/moments/MomentRouter.java)、[`MomentFinderImpl.java`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/java/run/halo/moments/finders/impl/MomentFinderImpl.java)、[`MomentSitemapSource.java`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/java/run/halo/moments/sitemap/MomentSitemapSource.java)、[`RssAutoConfiguration.java`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/java/run/halo/moments/rss/RssAutoConfiguration.java)、[`OldRssRouteRedirectionFilter.java`](https://github.com/halo-sigs/plugin-moments/blob/8b6231a6ce77b27d8bcbc39f4f36656aa507a725/src/main/java/run/halo/moments/rss/OldRssRouteRedirectionFilter.java)
- [`v1.20.1` 发布说明](https://github.com/halo-sigs/plugin-moments/releases/tag/v1.20.1)、[`v1.20.0 → v1.20.1` 对比](https://github.com/halo-sigs/plugin-moments/compare/v1.20.0...v1.20.1)、[`v1.20.0` 发布说明](https://github.com/halo-sigs/plugin-moments/releases/tag/v1.20.0)、[`v1.19.0 → v1.20.0` 对比](https://github.com/halo-sigs/plugin-moments/compare/v1.19.0...v1.20.0)、[`v1.16.0 → v1.16.1` 对比](https://github.com/halo-sigs/plugin-moments/compare/v1.16.0...v1.16.1)
