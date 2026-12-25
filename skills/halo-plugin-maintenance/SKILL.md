---
name: halo-plugin-maintenance
description: "Halo 站点维护 (maintenance) 插件适配契约：/maintenance 路由、maintenance.html 主题覆盖模板、title/description 上下文变量与全局 HTML 请求拦截边界。"
---

# Halo `maintenance` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 规范 ID 为 `maintenance`（不是仓库名 `plugin-maintenance`）；主题可通过 `templates/maintenance.html` 覆盖维护页，模板接收 `title`、`description`（HTML 内容）与 `_templateId = "maintenance"`。
- 维护拦截器返回 `302 Found` 重定向至 `/maintenance`，仅拦截 `Accept: text/html` 的 `GET` 请求并排除 `/console/**`、`/uc/**`、`/login/**`、`/apis/**` 及主题/插件静态资源路径。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
