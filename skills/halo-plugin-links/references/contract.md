# PluginLinks Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginLinks` |
| Documentation baseline | `2.6.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | `v2.6.0` / `047c226b926cba032a83e05103e72faaa3e3ea6d`；2026-12-20 核对 manifest、`v2.5.0...v2.6.0` 差异、主题与 REST 文档及 2.6.0 发布说明 |
| Skill policy | `report-only` |

## 主题接口

- `/links` 支持 `group` 查询；主题模板为 `links.html`。2.4.0 起主题未提供模板时使用插件内置友情链接页。
- 主要变量：`links`、`simpleGroups`、`groups`、`group`、`linksTitle`、`pluginName`、`csrfToken`、`linkApplicationEnabled`、`_templateId`。`groups` 可含名为 `ungrouped` 的虚拟分组。
- `linkFinder.groupBy()`、`listBy(group)`、`random(maxSize)`、`count()` 查询链接；`random` 范围为 1–100。模板内状态为 Java enum，字符串判断应取 `name()`；REST JSON 中相同状态序列化为字符串。
- `linkFeedFinder.list(params)`、`groupBy(limit)` 查询 RSS。必须尊重 `rss.publicEnabled`：关闭时返回空分页／空列表；公开结果排除隐藏条目及订阅源地址。`groupName` 与 `linkName` 同时传入时，当前实现优先按分组聚合；`ungrouped` 不在 RSS list 参数中自动转换。若站点 RSS SQLite 存储未能启动，链接管理保持可用，RSS 查询将返回空数据直至管理员手工修复或恢复数据库。
- 友链评论使用 `<halo:comment group="plugin.halo.run" kind="Plugin" ...>`，`name` 是当前 `pluginName`；保留评论启用条件。
- 公共 REST 基础路径 `/apis/api.link.halo.run/v1alpha1`，涵盖 `/links`、`/links/-/random`、`/links/-/count`、`/linkgroups`、`/linkfeeds`；管理接口不属于匿名主题读取接口。

## 申请流程与版本迁移

- 2.3.0 已加入访客友链申请、审核流程和 RSS SQLite 存储。原生同源表单使用 Cookie CAPTCHA、CSRF 和 303；JSON REST 使用 `POST /link-applications/captcha` 的显式 `challengeId` 与 `captchaCode`，再 `POST /link-applications`，成功为 201。
- 两套申请协议不能混用；REST 使用不带 Cookie 的请求。一次提交尝试会消费对应 challenge，失败后也要刷新；错误以 `status + type` 判断，不能只匹配展示文案。匿名接口不提供申请查询、修改、取消或审核。
- **2.4.0**：新增默认页面，修复依赖插件使用 Halo Jackson API 的类加载冲突，最低 Halo 从 2.25 提高到 2.26。已有主题模板仍需独立验收，默认模板不会自动替换它。
- **2.5.0**：新增管理链接／分组、审核申请、读取和管理 RSS 的 MCP 工具（可选依赖 `mcp-server?: ">=1.3.0 & <2.0.0"`，另有可选 `ai-foundation?: ">=1.0.0-beta.4 & <2.0.0"`）；这是管理能力，不是主题必装依赖，也不产生写入授权。
- **2.6.0**：
  - **最低 Halo 版本提升至 `>=2.28.0`（#175）**：Halo 2.26 / 2.27 站点请继续使用 [2.5.0 快照](history/2.5.0/contract.md)。
  - **Console 样式层隔离与 Halo 2.28 组件迁移（#176–#178）**：后台界面迁移至 Halo 2.28 组件、Wind4 设计令牌与 CSS Cascade Layers，不影响前台 `/links` 与 `links.html` 模板接口。
  - **RSS SQLite 生命周期简化与原生库裁剪（#172, #174）**：SQLite 连接保持 `journal_mode=WAL`、`synchronous=FULL`、`busy_timeout=5000`，移除插件内置的每日自动快照与启动自动回滚／重建，统一交由 Halo 备份机制管理；内置 SQLite 原生库仅保留 `Mac / Linux / Linux-Musl / Windows` 的 `aarch64` 与 `x86_64`（包体积缩减约 42%），非主流架构站点需验证 RSS 存储可用性与空状态回退。

旧基线与早期迁移见 [2.5.0 快照](history/2.5.0/contract.md) 与 [2.3.0 快照](history/2.3.0/contract.md)。

## 验证边界

确认站点满足 Halo `>=2.28.0`；检查插件缺失／禁用、默认页与主题模板、分组与未分组、空数据、枚举及空状态、RSS 开关／隐藏条目／游标／SQLite 不可用时的空态回退、表单成功失败与验证码更新、评论来源。只有实际实现新接口才调整主题契约版本；MCP 安装和使用、数据库备份与恢复均需独立授权并记录。

## 2026-12-21 源码复核

RSS 公开开关同时控制列表和分组。即使模板传入隐藏状态，公开查询也会将 `hidden` 设为 `false`。自助申请入口另看 `linkApplicationEnabled`，不要用有无 RSS 数据推断能否申请。

[LinkFeedFinderImpl.java 55–79](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/java/run/halo/links/finders/impl/LinkFeedFinderImpl.java#L55-L79)、[LinkFeedFinderImpl.java 141–152](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/java/run/halo/links/finders/impl/LinkFeedFinderImpl.java#L141-L152)、[LinkRouter.java 258–280](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/java/run/halo/links/route/LinkRouter.java#L258-L280)。

## 固定来源

- [2.6.0 发布说明](https://github.com/halo-sigs/plugin-links/releases/tag/v2.6.0)、[2.5.0 → 2.6.0 源码对比](https://github.com/halo-sigs/plugin-links/compare/v2.5.0...v2.6.0)
- [主题 API](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/dev/theme-api.md)
- [REST API](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/dev/rest-api.md)、[OpenAPI](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/api-docs/openapi/v3_0/linksV1alpha1Api.json)
- [SQLite 存储实现](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/java/run/halo/links/sqlite/LinksSqliteDatabase.java)、[依赖 manifest `plugin.yaml`](https://github.com/halo-sigs/plugin-links/blob/047c226b926cba032a83e05103e72faaa3e3ea6d/src/main/resources/plugin.yaml)
