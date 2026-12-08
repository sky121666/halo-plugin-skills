# PluginLinks Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginLinks` |
| Documentation baseline | `2.5.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | `v2.5.0` / `489c0528f7b4d4ec6fb9f71f72581348f073804d`；2026-11-06 核对 manifest、主题与 REST 文档、2.4/2.5 发布说明 |
| Skill policy | `report-only` |

## 主题接口

- `/links` 支持 `group` 查询；主题模板为 `links.html`。2.4.0 起主题未提供模板时使用插件内置友情链接页。
- 主要变量：`links`、`simpleGroups`、`groups`、`group`、`linksTitle`、`pluginName`、`csrfToken`、`linkApplicationEnabled`、`_templateId`。`groups` 可含名为 `ungrouped` 的虚拟分组。
- `linkFinder.groupBy()`、`listBy(group)`、`random(maxSize)`、`count()` 查询链接；`random` 范围为 1–100。模板内状态为 Java enum，字符串判断应取 `name()`；REST JSON 中相同状态序列化为字符串。
- `linkFeedFinder.list(params)`、`groupBy(limit)` 查询 RSS。必须尊重 `rss.publicEnabled`：关闭时返回空分页／空列表；公开结果排除隐藏条目及订阅源地址。`groupName` 与 `linkName` 同时传入时，当前实现优先按分组聚合；`ungrouped` 不在 RSS list 参数中自动转换。
- 友链评论使用 `<halo:comment group="plugin.halo.run" kind="Plugin" ...>`，`name` 是当前 `pluginName`；保留评论启用条件。
- 公共 REST 基础路径 `/apis/api.link.halo.run/v1alpha1`，涵盖 `/links`、`/links/-/random`、`/links/-/count`、`/linkgroups`、`/linkfeeds`；管理接口不属于匿名主题读取接口。

## 申请流程与迁移

- 2.3.0 已加入访客友链申请、审核流程和 RSS SQLite 存储。原生同源表单使用 Cookie CAPTCHA、CSRF 和 303；JSON REST 使用 `POST /link-applications/captcha` 的显式 `challengeId` 与 `captchaCode`，再 `POST /link-applications`，成功为 201。
- 两套申请协议不能混用；REST 使用不带 Cookie 的请求。一次提交尝试会消费对应 challenge，失败后也要刷新；错误以 `status + type` 判断，不能只匹配展示文案。匿名接口不提供申请查询、修改、取消或审核。
- **2.4.0**：新增默认页面，修复依赖插件使用 Halo Jackson API 的类加载冲突，最低 Halo 从 2.25 提高到 2.26。已有主题模板仍需独立验收，默认模板不会自动替换它。
- **2.5.0**：新增管理链接／分组、审核申请、读取和管理 RSS 的 MCP 工具。依赖可选的 MCP Server `>=1.3.0 & <2.0.0`，且访问密钥启用对应工具；这是管理能力，不是主题必装依赖，也不产生写入授权。

旧基线与早期迁移见 [2.3.0 快照](history/2.3.0/contract.md)。

## 验证边界

检查插件缺失／禁用、默认页与主题模板、分组与未分组、空数据、枚举及空状态、RSS 开关／隐藏条目／游标、表单成功失败与验证码更新、评论来源。只有实际实现新接口才调整主题契约版本；MCP 安装和使用、数据库迁移均需独立授权并记录。

## 固定来源

- [主题 API](https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/dev/theme-api.md)
- [REST API](https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/dev/rest-api.md)、[OpenAPI](https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/api-docs/openapi/v3_0/linksV1alpha1Api.json)
- [2.4.0](https://github.com/halo-sigs/plugin-links/releases/tag/v2.4.0)、[2.5.0](https://github.com/halo-sigs/plugin-links/releases/tag/v2.5.0)、[依赖 manifest](https://github.com/halo-sigs/plugin-links/blob/489c0528f7b4d4ec6fb9f71f72581348f073804d/src/main/resources/plugin.yaml)
