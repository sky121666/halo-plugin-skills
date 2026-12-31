# ai-foundation Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录基于 `v1.6.0` 固定源码与开发者文档审查，不代表真实 Provider 凭据连通性或目标站点实测；上一版 `1.5.0` 见 [history/1.5.0/contract.md](history/1.5.0/contract.md)，`1.4.0`（适用于 Halo 2.26 / 2.27）见 [history/1.4.0/contract.md](history/1.4.0/contract.md)。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `ai-foundation` |
| Documentation baseline | `1.6.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | `v1.6.0` / `4c772b582d977394d116c3e1a49bb3a679ad84a0`；2026-12-31 核对 `app/src/main/resources/plugin.yaml`、`v1.5.0...v1.6.0` 差异、`ui/packages/sdk/package.json`、`api/` 与 `v1.6.0` 发行说明 |
| Skill policy | `report-only` |

Canonical runtime plugin ID 为 `ai-foundation`；仓库名 `plugin-ai-foundation` 与应用市场 `app-acslk9nu` 仅作检索别名。

## 主题侧与访客安全边界（核心）

- **无直接主题模板、Finder 或匿名推理端点**：`ai-foundation` 是底座能力插件，**不提供任何 Thymeleaf `@Finder`、公开页面路由或面向匿名访客的 `/apis/...` 模型直连端点**。插件自带的 `*ConsoleEndpoint` 全部位于后台管理权限边界内，API Key 存于 Halo Secret。
- **主题接入 AI 能力的唯一合法链路**：
  1. 由上层**业务插件**（如智能搜索、评论审核、文章摘要或 `plugin-ncm` 音乐 AI）在后端通过 `ExtensionGetter.getEnabledExtension(AiModelService.class)` 调模型，并自行暴露带鉴权／配额／限流的前台或 UC Endpoint（通常输出 `UIMessageStreamResponse` SSE 或业务 JSON）。
  2. 主题模板与前端脚本只对接**业务插件的前台能力接口**，严禁在主题前端硬编码 Provider Key 或尝试请求 `ai-foundation` 的 Console 接口。
- **可用性判断陷阱**：`pluginFinder.available('ai-foundation')` 为 `true` **仅代表插件已启用，不代表管理员已配置有效 Provider、默认模型槽位或剩余配额**。主题展示 AI 入口时，应同时以业务插件的能力探测接口（如 `capabilities` 状态）为准，并在未配置模型或超额时平滑隐藏或降级。

## 前端流式协议与 SDK UI (`@halo-dev/ai-foundation-sdk`)

- **包版本独立于插件版本**：在插件 `v1.6.0` 提交点，`ui/packages/sdk/package.json` 的 npm 包 `@halo-dev/ai-foundation-sdk` 版本号仍为 **`1.1.0`**（切勿盲目写 `1.6.0`）。`vue`（`^3.5.x`）为 peer dependency，`zod` 为可选 peer dependency。
- **非 Vue 主题与 Vue 组件双入口**：
  - **原生 JS / 任意框架主题**：可直接导入框架无关的 `Chat` 控制器、`DefaultChatTransport`（消费 Halo UI Message SSE）、`TextStreamChatTransport`（纯文本流）、`readUIMessageStream`（脱离 Chat 直接聚合流）、`validateUIMessages`／`assertValidUIMessages` 与 `pruneMessages`，包在无全局 `fetch` 或 SSR 阶段可安全导入。
  - **Vue 3 应用／插件 UI**：提供 `useChat`、`useCompletion`、`experimental_useObject` 组合式入口及决策请求客户端。
- **`UIMessage` 与 `ModelMessage` 分离**：前端渲染与本地持久化使用 `UIMessage`（`parts` 含文本、推理、工具调用／审批、source、file、自定义 data 与 step marker）；后端通过 `UIMessageChatHandlers`／`UIMessageConverters` 转换为模型输入 `ModelMessage`，多轮与工具续跑必须保留后端返回的权威消息结构，不能只拼接纯文本。

## 下游插件集成契约（SDK Core 与 `aiModelSelector`）

- **依赖声明与 Classloader 铁律**：
  - `plugin.yaml` 声明 `spec.pluginDependencies.ai-foundation`（或按可选依赖仅在运行时通过 `ExtensionGetter` 查询）。
  - Gradle 必须使用 `compileOnly "run.halo.aifoundation:api:<version>"`（`v1.6.0` 标签对应 `1.6.0`），**严禁使用 `implementation` 将 API 打入调用方 JAR**，否则会导致跨插件 Classloader 类型冲突。
- **模型解析 (`AiModelService`)**：
  - 通过 `extensionGetter.getEnabledExtension(AiModelService.class)` 响应式获取，支持 `languageModel([modelName])`、`embeddingModel([modelName])`、`rerankingModel([modelName])`、`imageGenerationModel([modelName])` 及 `decisionModel([modelName])`。
  - 参数 `modelName` 必须是 Halo 资源 `AiModel.metadata.name`（空值回退对应默认模型槽位），**不是** OpenAI／DeepSeek 等供应方原始模型字符串。
- **设置表单组件 (`$formkit: aiModelSelector`)**：
  - `modelType` 支持 `language`、`embedding`、`rerank`、`image-generation`、`decision`（带服务商筛选栏）。
  - `requiredFeatures`（如 `vision`、`audio-input`）仅对不满足能力的模型显示警告提示、**不会隐藏或禁止选中**；需要硬性过滤不兼容模型时必须使用 `requiredCapabilities`。

## 1.5.0 → 1.6.0 关键增量

- **新增供应商、模型差异同步与控制台布局（#154, #155, #156, #157）**：新增 **OpenCode Zen** 与 **OpenCode Go** 内置供应商（支持模型发现、对话、嵌入与决策模型）；增强模型发现后同步流程（支持差异分类、保留手动配置、按需批量同步及批量启用／禁用／删除 API）；模型配置页改为整页滚动并固定供应商列表，修复高级设置折叠面板内边距与边框。
- **浏览器 SDK 与流式／RAG／后端修复（消费 UI Message SSE 的主题与下游插件重点关注）**：修复 `@halo-dev/ai-foundation-sdk`（`1.1.0`）流解析、消息归约与残缺 JSON 解析（#152）；修复公共 RAG 中间件与 UI Message API 的重排截断、请求可变性、取消与告警传播、编解码／校验／归约及工具入参上下文问题（#151）；修复 system 提示词 + 结构化输出多条 system 消息失败（#148）、流式生命周期回调／重复结束块去重／推理空白保留／工具聚合／结构化输出误脱敏／重试与结束原因映射（#149）、Ollama／Anthropic 流式空白与音频 MIME 及 OpenRouter 探测误报（#150）；完善控制台校验并完整统计失败、超时、取消和中止记录（#138），修复测试工作台并发状态串扰与中止监听泄漏（#139），恢复 FreeBSD 内置 SQLite 原生库（#153）。
- **主题安全边界不变**：仍不提供公开 Finder 或匿名推理端点；下游插件与主题升级后须重点复核流式解析、取消／告警传播与失败／超时降级表现。

## 1.4.0 → 1.5.0 关键增量

- **最低 Halo 版本升至 `>=2.28.0`（#142, #143）**：全面升级 Halo 2.28 依赖及 FormKit、Reka UI、Vue Router、UnoCSS Wind4；运行在 Halo 2.26 或 2.27 的站点须继续使用 [1.4.0](history/1.4.0/contract.md)。
- **控制台设计令牌与 CSS 层隔离（#144, #145, #146）**：Console 视图与 `aiModelSelector` 改用 Halo 2.28 内置组件和 `@halo-dev/design-tokens`（`--ui-color-*`，跟随宿主 `[data-theme="dark"]` 亮暗外观）；插件样式收敛至 `@layer halo-plugins.ai-foundation` / `halo-plugins.ai-foundation.*` 级联层，变量与关键帧统一加 `ai-foundation-` 前缀，避免污染宿主或其他插件样式。
- **主题与 SDK 兼容性**：`sdk-core` Java 接口（含 `1.4.0` 新增的 `DecisionModel`）与 `@halo-dev/ai-foundation-sdk`（`1.1.0`）UI Message 流式协议无破坏性变更；内置 SQLite 原生库仍仅保留 `macOS / Linux / Linux Musl / Windows` 的 `ARM64` 与 `AMD64`。

## 验证边界

确认目标站点 Halo 核心已升级至 `>=2.28.0`；检查 `ai-foundation` 未安装／已启用但未配默认模型／模型欠费或超时三类降级；主题消费业务插件 UI Message SSE 流时验证中断取消（Abort）、工具审批续跑、暗黑／移动端长流式渲染与无密钥泄露；下游插件构建时验证 `compileOnly` 未打入重复 `run.halo.aifoundation` 类，并在 Halo 2.28 控制台亮暗主题下核对 `aiModelSelector` 样式无层冲突。本记录未执行真实大模型联网调用测试。

## 固定来源

- [`v1.6.0` 发行说明](https://github.com/halo-dev/plugin-ai-foundation/releases/tag/v1.6.0)、[`v1.5.0...v1.6.0` 源码对比](https://github.com/halo-dev/plugin-ai-foundation/compare/v1.5.0...v1.6.0)、[`v1.5.0` 发行说明](https://github.com/halo-dev/plugin-ai-foundation/releases/tag/v1.5.0)、[`v1.4.0...v1.5.0` 源码对比](https://github.com/halo-dev/plugin-ai-foundation/compare/v1.4.0...v1.5.0)
- [开发者文档总览（`v1.6.0`）](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/README.md)、[SDK Core 单页指南](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/dev.md)、[模型目录文档](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/model-catalog.md)
- [SDK UI (`@halo-dev/ai-foundation-sdk` `1.1.0`)](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/sdk-ui/README.md)、[`ui/packages/sdk/package.json`](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/ui/packages/sdk/package.json)
- [FormKit `aiModelSelector`](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/model-selector.md)、[`ui/uno.config.mjs`](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/ui/uno.config.mjs)、[决策模型 `DecisionModel`](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/dev/zh-CN/sdk-core/decision-models.md)
- [插件清单 `plugin.yaml`](https://github.com/halo-dev/plugin-ai-foundation/blob/4c772b582d977394d116c3e1a49bb3a679ad84a0/app/src/main/resources/plugin.yaml)
