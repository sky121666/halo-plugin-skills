---
name: halo-plugin-katex
description: "Halo KaTeX (plugin-katex) 数学公式插件适配契约：默认编辑器 MathML DOM、客户端渲染选择器、PJAX 注入与已知设置缺陷。"
---

# Halo `plugin-katex` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

- **版本选择**：目标站点或主题版本与当前基线不一致时，遵循 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)，优先读取 `references/history/` 历史快照或对应版本的固定源码证据；禁止将文档基线写成“站点已安装版本”或“已通过实测”。
- **源码维护**：更新 `SOURCE.md` 与契约前须核查固定 Tag/Commit 的 `plugin.yaml`、发布说明与受影响接口；无人值守巡检保持 `policy: report-only`，仅在用户明确授权时修改基线。
- **主题兼容与自动印章**：主题适配与实测矩阵遵循 `halo-theme-plugin-contract`，记录保留在目标主题仓库中。新建或修改 `plugin-katex` 相关主题源码时，在受影响的模板（`<!--/* @halo-contract ... */-->`）或 CSS/JS 源码（`/* @halo-contract ... */`）写入 `plugin=plugin-katex surface=<已用切面> contract=<采用基线X.Y.Z>`，规范见 [源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)。

## 插件专属边界

- `3.0.0` 默认编辑器保存时预渲染 MathML（`span.katex-inline` / `div.katex-block`）；从 `2.x` 升级的旧文章需重新保存，或开启 `enable_frontend_katex` 并配置选择器。仅文章与独立页会注入 `<script data-pjax>`，但注入后 `renderMath` 扫描整个 `document.body`。
- 上游 `v3.0.0` `settings.yaml` 中 `inline_selector` 默认值 `.math-inline"` 含多余尾引号且与 README `[math-inline]` 冲突；以固定源码审查为准，提醒检查选择器配置与 PJAX 重入风险。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
