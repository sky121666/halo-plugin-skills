---
name: halo-plugin-contact-form
description: "核对 Halo 联系表单 PluginContactForm 的嵌入、自定义元素宿主、CSS 变量、自动展示规则和已发布表单读取接口。"
---

# Halo `PluginContactForm` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或对应版本的官方发行证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对发行包元数据、版本专属发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与发行证据；以上共用规则以链接文档为准。

## 插件专属边界

- 自动展示、手动嵌入和 API 提交分开核对。页面有跟踪脚本只说明加载了资源，不能证明表单已经展示或提交成功。
- 样式与暗色模式适配需同时覆盖双代 CSS 变量（`--cf-*` 与 `--halo-contact-form-*`）与 `color-scheme`，覆盖全部 10 个 `halo-contact-form*` 自定义元素宿主，并用 `--halo-contact-form-stack-offset` 协调右下角浮层堆叠；局部导航离页时须清理残留浮层、弹窗与提示宿主。
- 注入全局变量真实拼写为 `var autoContactFrom`（`From` 非 `Form`），前端跟踪对象为 `window.contactFormTracking`，切勿按直觉改写拼写。
- `2.2.0` 最低 Halo 要求提升至 `>=2.28.0`（免费与授权功能需应用市场 `>=1.19.0`；Halo 2.26 / 2.27 站点请保留 `2.1.3`）。自动投放弹窗、内联触发按钮与公开表单组件改用 Halo 语义主题色，升级时须人工复核明暗模式对比度及双代 CSS 变量（`--cf-*` / `--halo-contact-form-*`）覆写优先级。
