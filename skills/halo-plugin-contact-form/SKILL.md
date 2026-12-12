---
name: halo-plugin-contact-form
description: "核对 Halo 联系表单 PluginContactForm 的嵌入、自动展示规则和已发布表单读取接口。"
---

# Halo `PluginContactForm` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或对应版本的官方发行证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对发行包元数据、版本专属发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与发行证据；以上共用规则以链接文档为准。

## 插件专属边界

- 自动展示、手动嵌入和 API 提交分开核对。页面有跟踪脚本只说明加载了资源，不能证明表单已经展示或提交成功。
