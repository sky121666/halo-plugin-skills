# PluginMoments 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginMoments` |
| Documentation baseline | `1.19.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-sigs/plugin-moments` |
| Evidence | Git tag `v1.19.0` / `0f631c3`；2026-09-22 核对固定文档、`plugin.yaml`、OpenAPI 与发布说明 |
| Skill policy | `report-only` |

## 主题接口

- 路由与模板：`/moments`（`moments.html`）与 `/moments/{name}`（`moment.html`）。
- Finder API：`momentFinder`，包含 `listAll()`、`list({...})` 与 `list(page, size)`；具体筛选与返回类型见固定 `dev/theme-api.md`。
- 公开接口与订阅：提供匿名只读 REST API 供客户端渲染瞬间列表；启用 Feed 集成时，订阅地址为 `/feed/moments/rss.xml`。
- 搜索同步与内容类型：同步至 Halo 搜索，类型为 `moment.moment.halo.run`；支持文本、图片、视频、音频与标签。

## 版本变化

- **`1.18.0 → 1.19.0`**：新增可编辑发布时间、日期筛选改进与 MCP 删除工具（不代表授权内容修改或删除）。对比显示 `dev/theme-api.md` 与 `momentsApi.json` 字节一致；`1.18.0` 完整快照见 [history/1.18.0/contract.md](history/1.18.0/contract.md)。
- **`1.18.0`**：引入插件内置默认模板与查询／读取／创建 MCP 工具。
- **`1.16.0 → 1.16.1`**：修复瞬间作者账号已删除时的 RSS 输出与主题渲染异常。

## 验证边界

核查列表页、详情页、空态、按标签筛选与富媒体瞬间；重点测试**作者账号缺失／已删除**时的列表、详情与 RSS 兜底渲染；若主题暴露搜索或 RSS 入口则一并验证。本记录未执行站点实测。

## 2026-12-18 源码复核

存在 Halo Feed 的 `RssRouteItem` 时才会注册 RSS 提供器与兼容过滤器。此时旧订阅 GET 返回 308，跳转到 `/feed/moments/rss.xml`。列表翻页还要保留 `tag`。

[RssAutoConfiguration.java 22–51](https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/src/main/java/run/halo/moments/rss/RssAutoConfiguration.java#L22-L51)、[OldRssRouteRedirectionFilter.java 22–34](https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/src/main/java/run/halo/moments/rss/OldRssRouteRedirectionFilter.java#L22-L34)、[MomentRouter.java 84–106](https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/src/main/java/run/halo/moments/MomentRouter.java#L84-L106)。

## 固定来源

- [主题 API（`v1.19.0`）](https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/dev/theme-api.md)、[OpenAPI（`v1.19.0`）](https://github.com/halo-sigs/plugin-moments/blob/0f631c3f6ab9526c656b4210cb00014ff41bf9c6/api-docs/openapi/v3_0/momentsApi.json)
- [`v1.19.0` 发布说明](https://github.com/halo-sigs/plugin-moments/releases/tag/v1.19.0)、[`v1.16.0 → v1.16.1` 对比](https://github.com/halo-sigs/plugin-moments/compare/v1.16.0...v1.16.1)
