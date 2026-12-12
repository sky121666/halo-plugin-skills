# ai-assistant Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店元数据和当前文档，未在目标站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `ai-assistant` |
| Documentation baseline | `3.1.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-12-13 核对官方发行 `3.1.0` 与当前主题文档；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口

- RAG 可将原搜索弹窗替换为带智能问答和传统搜索的组合弹窗，也可显示悬浮气泡。两种入口分别按全部页面或指定路径（如 `/docs/**`）检查。局部导航跨过路径边界时清理旧入口，避免一次操作打开两个弹窗。
- 文章总结独立启用，生成可能晚于正文。允许总结未生成、关闭和空结果，正文渲染不应等待总结。当前官方页面可见 `/plugins/ai-assistant/assets/static/ai-summary/` 下的 `index.js` 和 `index.css`，文件名仅作为排查线索。
- 3.1.0 免费版新增文章总结、文章属性生成和 Copilot 补全。已有 RAG 服务在许可证失效后继续使用，要求应用市场插件至少为 1.19.0。此条件与 Halo 核心版本要求分别核对。

## 验证边界

核对冷启动、进入和离开指定路径、后退及重复挂载。分别验证搜索回退、气泡位置和无总结的版面。RAG 应用默认仅超级管理员可访问，验证匿名访问前先核对应用允许的角色。模型调用、问答内容及授权可用性需要在目标环境单独验证。

## 来源与时效

- [3.1.0 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-riNgb/releases/app-release-6orwsoce)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-riNgb)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/ai-assistant)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [RAG 智能问答](https://www.halo.run/docs/ai-assistant/rag)
- [文章总结](https://www.halo.run/docs/ai-assistant/ai-summary)
