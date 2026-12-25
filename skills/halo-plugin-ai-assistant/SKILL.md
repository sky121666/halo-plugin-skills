---
name: halo-plugin-ai-assistant
description: "核对 Halo AI 助手 ai-assistant 的 RAG 搜索、悬浮入口、路径限制和异步文章总结。"
---

# Halo `ai-assistant` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或对应版本的官方发行证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对发行包元数据、版本专属发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与发行证据；以上共用规则以链接文档为准。

## 插件专属边界

- RAG 和文章总结分别配置。未出现总结时保留正常正文，不根据任一入口推断模型或许可证状态。
- 文章总结组件 `<ai-summary-widget>` 通过 `--halo-asw-*` CSS 变量暴露样式覆盖面；在 Halo `2.28.1` 搭配 `ai-foundation` `1.5.0` 组合下存在 `NoClassDefFoundError: JsonSchema$Builder` 启动阻塞，主题须对组件未注入场景优雅降级。
