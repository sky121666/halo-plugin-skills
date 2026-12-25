---
name: halo-plugin-editor-hyperlink-card
description: "Halo 编辑器超链接卡片 (editor-hyperlink-card) 适配契约：Web Component 标签、CSS 变量、明暗配色与匿名元数据接口。"
---

# Halo `editor-hyperlink-card` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- `HyperLinkHeadProcessor` 无条件向所有页面注入 `<hyperlink-card>` / `<hyperlink-inline-card>` Web Component 资产（`1.10.0` 要求 Halo `>=2.28.0`，新增独立 `custom-icon` 属性并对 `/link-detail?url=` 执行 `encodeURIComponent`）；源码 `var.css` 实际包含 11 个 `--halo-hyperlink-card-*` 变量（含 README 未列出的 `--halo-hyperlink-card-skeleton-color`）。
- `1.10.0` 起内置暗黑规则包裹于 `@layer halo-plugins.editor-hyperlink-card`，选择器覆盖 `.dark` / `.color-scheme-dark` / `[data-color-scheme="dark"]` / `[data-theme="dark"]` 及 `auto` 媒体查询；`GET /apis/api.hyperlink.halo.run/v1alpha1/link-detail?url=...` 对匿名访客开放。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
