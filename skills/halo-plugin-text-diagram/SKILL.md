---
name: halo-plugin-text-diagram
description: "Halo 文本绘图 (text-diagram) 插件适配契约：文章与独立页 Mermaid 正文注入、data-theme/暗黑模式选择器与 PJAX 边界。"
---

# Halo `text-diagram` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 在文章与独立页正文 HTML **开头**前置 `mermaid.min.js`（`v1.6.0` 随构建打包 `mermaid ^13.0.0`，无 `?version=`）与 `DOMContentLoaded` 内联脚本（无 `data-pjax`）；旧基线 `v1.5.2` 缺失 `DefaultSinglePageContentHandler`（详见 `references/history/1.5.2/contract.md`）。
- `v1.6.0` 优先读取根元素 `data-theme`（`dark` 判暗、`light` 判亮并覆盖选择器），仅在无该值时回退 `dark_class_selector`；两个选择器仍直接拼入 JS 单引号字符串（禁止含 `'`），且暗黑模式仅在首次 `DOMContentLoaded` 判定；主题若需动态切色重绘，须用 `WeakMap` 缓存原文本、移除 `data-processed` 并串行化 `mermaid.initialize` + `mermaid.run`。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
