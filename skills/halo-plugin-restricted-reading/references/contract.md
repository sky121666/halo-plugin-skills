# restricted-reading Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店元数据、当前文档及发行制品／运行态观测整理（无公开固定源码）。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `restricted-reading` |
| Documentation baseline | `1.9.4` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-12-25 核对官方发行 `1.9.4`、当前主题文档及发行制品／运行态观测（`body` 挂载宿主与暗色模式类行为）；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口

- 本基线对应文章限制阅读 Pro。正文使用 `<separator></separator>` 分隔可见与受限部分，局部限制使用成对的 `<separator-start></separator-start>` 和 `<separator-end></separator-end>`。默认编辑器支持插入这些标记。其他编辑器可能转义标记，发布前用无敏感内容的样例核对实际渲染结果。
- 登录、口令、评论及 Pro 的微信验证和付费阅读由插件与服务端判定。保留插件返回的提示和交互组件，主题不要用客户端显隐承担授权。
- 当前官方发行与运行态可观察到 `/plugins/restricted-reading/assets/static/` 下的 `content-restrict-widget.iife.js` 与 `var.css`。资源名仅供排查，加载由插件负责。
- **Body 宿主清单与离页清理**：插件会在 `body` 下直接挂载 7 个自定义元素宿主：`body > content-restrict-answer-modal`、`body > content-restrict-base-modal`、`body > content-restrict-loading`、`body > content-restrict-mp-modal`、`body > content-restrict-pay-modal`、`body > content-restrict-toast`、`body > content-restrict-toast-container`。使用局部导航 / PJAX 切页离页时，应遍历这 7 个宿主并依次执行 `.close?.()` 与 `.remove()`，防止旧页弹窗、遮罩、加载态或提示跨页残留，并检查新页面组件是否正常挂载。
- **暗色模式缺陷与适配**：运行态观测表明，当前基线组件不识别 `html[data-color-scheme="dark"]` 属性，仅识别 `.color-scheme-dark` 类。采用 `data-color-scheme` 切换明暗模式的主题，需在初始化时立即同步并通过 `MutationObserver` 监听 `document.documentElement` 的 `data-color-scheme` 变化，将暗色状态同步为 `.color-scheme-dark` 类。
- 1.9.4 修复首页等页面引用受限文章或自定义页面时可能发生的白屏。除详情页外也要检查列表与引用片段。

## 验证边界

对照匿名、已授权、未授权三种状态，核对正文、摘要、引用卡片与返回导航。确认空片段不影响页面其他内容。支付、微信、口令和评论的实际授权结果需分别验证。

在局部导航／PJAX 场景下，验证离开受限页面时上述 7 个 `body > content-restrict-*` 宿主是否通过 `.close?.()` 与 `.remove()` 清理干净；在暗色模式切换场景下，核对 `MutationObserver` 同步 `.color-scheme-dark` 后受限卡片、弹窗与提示的对比度与可读性。

## 来源与时效

- [1.9.4 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-TzRqd/releases/app-release-cpmg1563)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-TzRqd)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/plugin-restricted-reading)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [内容限制方式与分隔标记](https://www.halo.run/docs/plugin-restricted-reading/usage/content-restrict-usage)
