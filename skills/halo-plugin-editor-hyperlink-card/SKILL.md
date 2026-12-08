---
name: halo-plugin-editor-hyperlink-card
description: "Halo 编辑器超链接卡片 (editor-hyperlink-card) 适配契约：Web Component 标签、CSS 变量、明暗配色与匿名元数据接口。"
---

# Halo `editor-hyperlink-card` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

- **版本选择**：目标站点或主题版本与当前基线不一致时，遵循 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)，优先读取 `references/history/` 历史快照或对应版本的固定源码证据；禁止将文档基线写成“站点已安装版本”或“已通过实测”。
- **源码维护**：更新 `SOURCE.md` 与契约前须核查固定 Tag/Commit 的 `plugin.yaml`、发布说明与受影响接口；无人值守巡检保持 `policy: report-only`，仅在用户明确授权时修改基线。
- **主题兼容与自动印章**：主题适配与实测矩阵遵循 `halo-theme-plugin-contract`，记录保留在目标主题仓库中。新建或修改 `editor-hyperlink-card` 相关主题源码时，在受影响的模板（`<!--/* @halo-contract ... */-->`）或 CSS/JS 源码（`/* @halo-contract ... */`）写入 `plugin=editor-hyperlink-card surface=<已用切面> contract=<采用基线X.Y.Z>`，规范见 [源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)。

## 插件专属边界

- `HyperLinkHeadProcessor` 无条件向所有页面注入 `<hyperlink-card>` / `<hyperlink-inline-card>` Web Component 资产；源码 `var.css` 实际包含 11 个 `--halo-hyperlink-card-*` 变量（含 README 未列出的 `--halo-hyperlink-card-skeleton-color`）。
- 内置暗黑选择器为 `.dark` / `.color-scheme-dark` / `[data-color-scheme="dark"]` 及 `auto` 媒体查询；`GET /apis/api.hyperlink.halo.run/v1alpha1/link-detail?url=...` 对匿名访客开放。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
