---
name: halo-plugin-umami
description: "Halo Umami (PluginUmami) 统计插件适配契约：head 脚本注入、去重守卫、CSP/iframe 策略与 RSS 遥测边界。"
---

# Halo `PluginUmami` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

- **版本选择**：目标站点或主题版本与当前基线不一致时，遵循 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)，优先读取 `references/history/` 历史快照或对应版本的固定源码证据；禁止将文档基线写成“站点已安装版本”或“已通过实测”。
- **源码维护**：更新 `SOURCE.md` 与契约前须核查固定 Tag/Commit 的 `plugin.yaml`、发布说明与受影响接口；无人值守巡检保持 `policy: report-only`，仅在用户明确授权时修改基线。
- **主题兼容与自动印章**：主题适配与实测矩阵遵循 `halo-theme-plugin-contract`，记录保留在目标主题仓库中。新建或修改 `PluginUmami` 相关主题源码时，在受影响的模板（`<!--/* @halo-contract ... */-->`）或 CSS/JS 源码（`/* @halo-contract ... */`）写入 `plugin=PluginUmami surface=<已用切面> contract=<采用基线X.Y.Z>`，规范见 [源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)。

## 插件专属边界

- 规范插件 ID 为 `PluginUmami`（`plugin-umami` 仅作仓库/JAR 别名）；主题若内置 Umami 统计项，须通过 `pluginFinder.available('PluginUmami')` 避免重复注入导致双倍 PV。
- `UmamiTrackerProcessor` 直接拼接 `<endpoint>/<scriptName>` 且不裁剪尾部 `/` 或过滤空白字段；Umami 2.x 需将默认的 `umami.js` 调整为 `script.js`。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
