# ai-foundation Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录基于 `v1.4.0` 固定源码与开发者文档审查，不代表真实 Provider 凭据连通性或目标站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `ai-foundation` |
| Documentation baseline | `1.4.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | `v1.4.0` / `1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82`；2026-12-08 核对 `app/src/main/resources/plugin.yaml`、`sdk-core`、`@halo-dev/ai-foundation-sdk`、`aiModelSelector` 与 `v1.4.0` 发行说明 |
| Skill policy | `report-only` |

Canonical runtime plugin ID 为 `ai-foundation`；仓库名 `plugin-ai-foundation` 与应用市场 `app-acslk9nu` 仅作检索别名。

## 主题侧与访客安全边界（核心）

- **无直接主题模板、Finder 或匿名推理端点**：`ai-foundation` 是底座能力插件，**不提供任何 Thymeleaf `@Finder`、公开页面路由或面向匿名访客的 `/apis/...` 模型直连端点**。插件自带的 `*ConsoleEndpoint` 全部位于后台管理权限边界内，API Key 存于 Halo Secret。
- **主题接入 AI 能力的唯一合法链路**：
  1. 由上层**业务插件**（如智能搜索、评论审核、文章摘要或 `plugin-ncm` 音乐 AI）在后端通过 `ExtensionGetter.getEnabledExtension(AiModelService.class)` 调模型，并自行暴露带鉴权／配额／限流的前台或 UC Endpoint（通常输出 `UIMessageStreamResponse` SSE 或业务 JSON）。
  2. 主题模板与前端脚本只对接**业务插件的前台能力接口**，严禁在主题前端硬编码 Provider Key 或尝试请求 `ai-foundation` 的 Console 接口。
- **可用性判断陷阱**：`pluginFinder.available('ai-foundation')` 为 `true` **仅代表插件已启用，不代表管理员已配置有效 Provider、默认模型槽位或剩余配额**。主题展示 AI 入口时，应同时以业务插件的能力探测接口（如 `capabilities` 状态）为准，并在未配置模型或超额时平滑隐藏或降级。

## 前端流式协议与 SDK UI (`@halo-dev/ai-foundation-sdk`)

- **包版本独立于插件版本**：在插件 `v1.4.0` 提交点，`ui/packages/sdk/package.json` 的 npm 包 `@halo-dev/ai-foundation-sdk` 版本号为 **`1.1.0`**（切勿盲目写 `1.4.0`）。`vue`（`^3.5.x`）为 peer dependency，`zod` 为可选 peer dependency。
- **非 Vue 主题与 Vue 组件双入口**：
  - **原生 JS / 任意框架主题**：可直接导入框架无关的 `Chat` 控制器、`DefaultChatTransport`（消费 Halo UI Message SSE）、`TextStreamChatTransport`（纯文本流）、`readUIMessageStream`（脱离 Chat 直接聚合流）、`validateUIMessages`／`assertValidUIMessages` 与 `pruneMessages`，包在无全局 `fetch` 或 SSR 阶段可安全导入。
  - **Vue 3 应用／插件 UI**：提供 `useChat`、`useCompletion`、`experimental_useObject` 组合式入口及 `1.4.0` 新增的决策请求客户端。
- **`UIMessage` 与 `ModelMessage` 分离**：前端渲染与本地持久化使用 `UIMessage`（`parts` 含文本、推理、工具调用／审批、source、file、自定义 data 与 step marker）；后端通过 `UIMessageChatHandlers`／`UIMessageConverters` 转换为模型输入 `ModelMessage`，多轮与工具续跑必须保留后端返回的权威消息结构，不能只拼接纯文本。

## 下游插件集成契约（SDK Core 与 `aiModelSelector`）

- **依赖声明与 Classloader 铁律**：
  - `plugin.yaml` 声明 `spec.pluginDependencies.ai-foundation`（或按可选依赖仅在运行时通过 `ExtensionGetter` 查询）。
  - Gradle 必须使用 `compileOnly "run.halo.aifoundation:api:<version>"`（`v1.4.0` 标签发布 `1.4.0` 至 Maven Central），**严禁使用 `implementation` 将 API 打入调用方 JAR**，否则会导致跨插件 Classloader 类型冲突。
- **模型解析 (`AiModelService`)**：
  - 通过 `extensionGetter.getEnabledExtension(AiModelService.class)` 响应式获取，支持 `languageModel([modelName])`、`embeddingModel([modelName])`、`rerankingModel([modelName])`、`imageGenerationModel([modelName])` 及 `1.4.0` 新增的 `decisionModel([modelName])`。
  - 参数 `modelName` 必须是 Halo 资源 `AiModel.metadata.name`（空值回退对应默认模型槽位），**不是** OpenAI／DeepSeek 等供应方原始模型字符串。
- **设置表单组件 (`$formkit: aiModelSelector`)**：
  - `modelType` 支持 `language`、`embedding`、`rerank`、`image-generation`、`decision`（`1.4.0` 新增服务商筛选栏）。
  - `requiredFeatures`（如 `vision`、`audio-input`）仅对不满足能力的模型显示警告提示、**不会隐藏或禁止选中**；需要硬性过滤不兼容模型时必须使用 `requiredCapabilities`。

## 1.4.0 关键增量

- **决策模型 (`DecisionModel`, #129)**：新增供应商中立的封闭问题决策契约，支持 `DecisionQuestion.yesNo`（返回“是”的概率 `probability`，不自动转布尔）、`choice`、`score`（区间 `[0, 等级数 - 1]`，允许小数）；请求 `metadata` 仅作本地审计，不发往外部服务商；未知 token 用量保持 `null` 而非填 `0`。
- **模型能力补全与运行环境边界 (#128, #130)**：支持基于内置 `models.dev` v2 快照精确补全发现模型的能力；内置 SQLite 原生库裁剪为仅保留 `macOS / Linux / Linux Musl / Windows` 的 `ARM64` 与 `AMD64`，非主流架构部署需留意该原生库范围。

## 验证边界

检查 `ai-foundation` 未安装／已启用但未配默认模型／模型欠费或超时三类降级；主题消费业务插件 UI Message SSE 流时验证中断取消（Abort）、工具审批续跑、暗黑／移动端长流式渲染与无密钥泄露；下游插件构建时验证 `compileOnly` 未打入重复 `run.halo.aifoundation` 类。本记录未执行真实大模型联网调用测试。

## 固定来源

- [开发者文档总览（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/dev/zh-CN/README.md)、[SDK Core 单页指南](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/dev/zh-CN/dev.md)
- [SDK UI (`@halo-dev/ai-foundation-sdk` `1.1.0`)](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/dev/zh-CN/sdk-ui/README.md)、[`ui/packages/sdk/package.json`](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/ui/packages/sdk/package.json)
- [FormKit `aiModelSelector`](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/dev/zh-CN/model-selector.md)、[决策模型 `DecisionModel`](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/dev/zh-CN/sdk-core/decision-models.md)
- [插件清单 `plugin.yaml`](https://github.com/halo-dev/plugin-ai-foundation/blob/1f671e3516d6ebbe2dc64d5196fbcd6947bb2a82/app/src/main/resources/plugin.yaml)、[`v1.4.0` 发行说明](https://github.com/halo-dev/plugin-ai-foundation/releases/tag/v1.4.0)
