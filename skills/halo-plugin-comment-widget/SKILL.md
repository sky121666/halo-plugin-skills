---
name: halo-plugin-comment-widget
description: "Halo 评论组件（PluginCommentWidget）插件契约：版本匹配、<halo:comment> 标签、CSS 变量、分页 URL 同步与发布变更。"
---

# Halo `PluginCommentWidget` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
- 插件不会自动在内容页插入评论区，主题必须显式挂载并保留评论开关判断；Swup/PJAX 场景须注意原生初始化器依赖 `IntersectionObserver` 且忽略 `?comment-page=`，手动挂载 `<comment-widget>` 时须传齐 `{ group, kind, name, version: "v1alpha1" }`。
