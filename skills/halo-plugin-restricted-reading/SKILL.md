---
name: halo-plugin-restricted-reading
description: "核对 Halo 文章限制阅读 Pro 的正文分隔标记、受限内容渲染和阅读组件的权限边界。"
---

# Halo `restricted-reading` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或对应版本的官方发行证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对发行包元数据、版本专属发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与发行证据；以上共用规则以链接文档为准。

## 插件专属边界

- 服务端决定可见内容。列表、摘要、前端缓存和二次渲染都只能复用当前访问者获准读取的片段。
- `1.10.0` 最低要求 Halo `>=2.28.0`（Halo 2.26 / 2.27 站点保留 `1.9.4`）；闭源发行升级后需在运行态复核挂在 `body` 下的 7 个 `content-restrict-*` 弹窗、加载与提示宿主在局部导航离页时的清理，以及前台组件是否仍仅识别 `.color-scheme-dark` 类（未识别 `html[data-color-scheme="dark"]` 时继续同步 `.color-scheme-dark`）。
