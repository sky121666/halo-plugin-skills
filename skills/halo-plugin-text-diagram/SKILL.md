---
name: halo-plugin-text-diagram
description: "Halo 文本绘图 (text-diagram) 插件适配契约：Mermaid 正文注入、暗黑模式选择器、PJAX 边界与独立页扩展点源码缺口。"
---

# Halo `text-diagram` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

- **版本选择**：目标站点或主题版本与当前基线不一致时，遵循 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)，优先读取 `references/history/` 历史快照或对应版本的固定源码证据；禁止将文档基线写成“站点已安装版本”或“已通过实测”。
- **源码维护**：更新 `SOURCE.md` 与契约前须核查固定 Tag/Commit 的 `plugin.yaml`、发布说明与受影响接口；无人值守巡检保持 `policy: report-only`，仅在用户明确授权时修改基线。
- **主题兼容与自动印章**：主题适配与实测矩阵遵循 `halo-theme-plugin-contract`，记录保留在目标主题仓库中。新建或修改 `text-diagram` 相关主题源码时，在受影响的模板（`<!--/* @halo-contract ... */-->`）或 CSS/JS 源码（`/* @halo-contract ... */`）写入 `plugin=text-diagram surface=<已用切面> contract=<采用基线X.Y.Z>`，规范见 [源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)。

## 插件专属边界

- 仅在文章正文 HTML **开头**前置 `mermaid.min.js` 与 `DOMContentLoaded` 内联脚本（无 `data-pjax`）；`extensions.yaml` 虽声明了 `DefaultSinglePageContentHandler`，但 `v1.5.2` 源码树中**不存在**该类，不可假定独立页自动生效。
- `dark_class_selector` 与 `mermaid_selector` 直接拼入 JS 单引号字符串（禁止含 `'`），且暗黑模式仅在首次 `DOMContentLoaded` 时一次性判定。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
