---
name: halo-plugin-ai-page-builder
description: "Halo AI 页面工坊 (ai-page-builder) 适配契约：动态发布路由、主题 layout 模板签名、独立页模板、访问权限与超管脚本禁用。"
---

# Halo `ai-page-builder` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 默认 `ai-page-builder.html` 强依赖主题 `layout :: html(head=~{::pageHead}, content=~{::pageBody})` 片段签名；签名不匹配时主题须提供 `templates/ai-page-builder.html` 覆盖并保留 `th:id="${aiPageBuilder.rootId}"`。
- 超级管理员访问已发布页面时自定义 JS 会被自动禁用（`aiPageBuilder.scriptBlocked == true`）；未授权访问受限页面返回 404（`NoResourceFoundException`）。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
