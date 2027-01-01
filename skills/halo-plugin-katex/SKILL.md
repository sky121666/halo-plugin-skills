---
name: halo-plugin-katex
description: "Halo KaTeX (plugin-katex) 数学公式插件适配契约：默认编辑器 MathML DOM、客户端渲染选择器、PJAX 注入与已知设置缺陷。"
---

# Halo `plugin-katex` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- `3.1.1` 最低要求 Halo `>=2.28.0`（Halo 2.22–2.27 站点保留 `3.0.0`），默认编辑器保存时预渲染 MathML（`span.katex-inline` / `div.katex-block`，新增默认内联间距 `style`）；从 `2.x` 升级的旧文章需重新保存，或开启 `enable_frontend_katex` 并配置选择器。仅文章与独立页会注入 `<script data-pjax>`，但注入后 `renderMath` 扫描整个 `document.body`。
- 上游 `v3.1.1`（#46）已修复 `settings.yaml` 中 `inline_selector` 默认值多余尾引号（改为 `".math-inline"`），但从 `<=3.1.0` 升级且曾保存过设置的站点仍须检查 ConfigMap 持久化值；且默认选择器 `.math-inline` / `.math-display` 仍与 README 声称的 `[math-inline]` / `[math-display]` 不一致，以固定源码审查为准并留意 PJAX 重入风险。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
