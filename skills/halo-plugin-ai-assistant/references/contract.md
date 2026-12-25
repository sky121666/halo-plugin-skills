# ai-assistant Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店元数据、当前文档及发行制品／运行态观测整理（无公开固定源码）。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `ai-assistant` |
| Documentation baseline | `3.1.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-12-25 核对官方发行 `3.1.0`、当前主题文档及发行制品／运行态观测（`rag-ui.js`、`<ai-summary-widget>`、`--halo-asw-*` 与 `ai-foundation 1.5.0` 启动阻塞）；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口

- RAG 可将原搜索弹窗替换为带智能问答和传统搜索的组合弹窗，也可显示悬浮气泡。两种入口分别按全部页面或指定路径（如 `/docs/**`）检查。局部导航跨过路径边界时清理旧入口，避免一次操作打开两个弹窗。
- **RAG 前端脚本**：发行制品与运行态观测到的 RAG 交互脚本路径为 `/plugins/ai-assistant/assets/static/rag-ui/rag-ui.js`（仅供排查与去重参考，注入与加载由插件负责）。
- **文章总结组件与 CSS 变量**：文章总结独立启用，生成可能晚于正文。允许总结未生成、关闭和空结果，正文渲染不应等待总结。运行态与发行制品可见 `/plugins/ai-assistant/assets/static/ai-summary/` 下的 `index.js` 和 `index.css`，前端挂载自定义元素宿主 `<ai-summary-widget>`，并通过 `--halo-asw-*` 前缀的 CSS 变量暴露配色与外观定制能力；主题覆写 `--halo-asw-*` 时需兼顾明暗主题且不假设宿主必存在。
- 3.1.0 免费版新增文章总结、文章属性生成和 Copilot 补全。已有 RAG 服务在许可证失效后继续使用，要求应用市场插件至少为 1.19.0。此条件与 Halo 核心版本要求分别核对。
- **已知依赖启动阻塞（Halo `2.28.1` + `ai-foundation` `1.5.0`）**：在 Halo `2.28.1` 与 `ai-foundation` `1.5.0` 组合的运行态观测中，`ai-assistant` `3.1.0` 启动会因类缺失抛出 `NoClassDefFoundError: JsonSchema$Builder` 而阻塞启用。站点升级 `ai-foundation` 或 Halo 核心前须核对三方兼容组合；主题侧不得假定 `rag-ui.js` 或 `<ai-summary-widget>` 必定加载，需保证搜索回退与正文渲染在插件未启动时不受影响。

## 验证边界

核对冷启动、进入和离开指定路径、后退及重复挂载。分别验证搜索回退、气泡位置、`<ai-summary-widget>` 样式（含 `--halo-asw-*` 明暗适配）以及无总结或插件启动失败时的降级版面。RAG 应用默认仅超级管理员可访问，验证匿名访问前先核对应用允许的角色。模型调用、问答内容及授权可用性需要在目标环境单独验证。

## 来源与时效

- [3.1.0 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-riNgb/releases/app-release-6orwsoce)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-riNgb)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/ai-assistant)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [RAG 智能问答](https://www.halo.run/docs/ai-assistant/rag)
- [文章总结](https://www.halo.run/docs/ai-assistant/ai-summary)
