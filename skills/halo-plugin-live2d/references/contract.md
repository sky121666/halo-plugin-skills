# PluginLive2d Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginLive2d` |
| Aliases / Store App | `plugin-live2d`、`live2d`；应用市场 `app-oPNFQ` |
| Documentation baseline | `2.2.0` |
| Baseline Halo requirement | `>=2.25.0`（可选插件依赖 `ai-foundation?: "*"`） |
| Evidence | Git tag `v2.2.0` / `0d76ce917abcdc26592cc1d09acf288b23cca11a`；2026-12-25 核对 `plugin.yaml`、`reverseProxy.yaml`、`roleTemplate.yaml`、`Live2dInitProcessor.java`、`AiChatEndpoint.java`、`packages/live2d/src/index.ts`、`agent-tool-runtime.ts` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. Head 自动注入与主题资源约定（`script-injection`）

- 实现类：`run.halo.live2d.Live2dInitProcessor`（实现 `TemplateHeadProcessor`）。
- 注入内容：在所有主题页面 `<head>` 中输出：
  - `<script id="plugin-live2d-config" type="application/json">...</script>`（包含公开配置与 `assetPath: "/plugins/PluginLive2d/assets/static/"`）。
  - `<script type="module">` 引导脚本，按 `advanced.loadTime`（默认 `defer`）动态 `import("/plugins/PluginLive2d/assets/static/live2d/live2d.js")`；开启前端调试模式时改为加载本地 Vite `/@vite/client` 与 `/src/halo.ts`。
- 静态资源映射（`reverseProxy.yaml`）：`/plugins/PluginLive2d/assets/static/**` 映射至插件 `static` 目录。
- **主题自定义提示词约定**：`Live2dInitProcessor` 通过 `ThemeFetcher` 自动检查当前激活主题的 `/themes/<activeTheme>/assets/live2d/tips.json`；主题可在该路径放置定制互动提示语，无需额外配置。
- `2.2.0` 变更：AI 对话结果支持 Markdown 渲染、新增移动端展示支持并优化右侧工具栏样式；注意与主题固定底栏、返回顶部按钮、悬浮 TOC 或其他右下/左下挂件的层级与位置避让。

### 2. 前端全局 JS 接口与 Agent 工具绑定（`js-api`）

- `window.live2d`（`packages/live2d/src/index.ts`）：默认导出的 `Live2dRuntime` 单例，提供看板娘运行时挂载与事件控制（配套 Web Component：`Live2dWidget`、`Live2dToggle`、`Live2dContext`）。
- `window.Live2DAI.registerTool(name, executor)`（`packages/live2d/src/api/agent-tool-runtime.ts`）：
  - 供主题脚本为站长在后台“自定义 Agent 工具 JSON”中声明的浏览器工具绑定执行器 `({ input, toolName }) => Promise<unknown> | unknown`。
  - `name` 必须满足正则 `/^[a-z][a-z0-9_]{2,63}$/`，且只有在后台配置中声明过的工具才会被模型可见并允许执行，前台脚本无法凭空向模型暴露未知工具。

### 3. AI 聊天与 Agent 流式端点（`rest-api`）

- 实现类：`run.halo.live2d.chat.AiChatEndpoint`（带 `@ConditionalOnHaloAiFoundation`，仅在安装并启用 `ai-foundation` 时注册）。
- 端点路径：`POST /apis/api.live2d.halo.run/v1alpha1/live2d/ai/chat-process`（接收 AI Foundation `UIMessageChatRequest` JSON，返回流式 `UIMessageChunk` 响应）。
- 权限与防护：
  - `roleTemplate.yaml`（`role-template-live2d`）带 `rbac.authorization.halo.run/aggregate-to-anonymous: "true"`，允许匿名请求进入端点，但实际访问由 `aiChatBaseSetting.accessMode`（及旧版 `isAnonymous` 兼容）与 `AgentAccessMode` 严格控制，Agent 能力不会随旧“公共聊天”自动放开。
  - 内置防盗链（`antiHotlinkEnabled` 默认 `true`、`allowMissingOrigin` 默认 `false`、`allowedOrigins`）与速率限制（`rateLimitEnabled` 默认 `true`，默认 `20` 次 / `60` 秒）。
  - 网络访问类 Agent 工具由后端执行并阻断 `localhost`、内网、链路本地地址与未授权 Origin。

## 验证边界

- **无 `ai-foundation` 降级**：核查未安装或停用 `ai-foundation` 时，看板娘本体仍正常渲染且前台不出现异常 AI 聊天入口或控制台报错。
- **移动端与悬浮元素避让**：`2.2.0` 新增移动端展示，需在窄屏视口核查看板娘与主题移动端导航栏、底栏、评论浮窗、返回顶部按钮的重叠与点击穿透。
- **局部导航（PJAX / Swup / Turbo）**：因脚本通过 `<head>` 注入，切页时核查看板娘实例不会重复挂载或丢失当前页面上下文（标题、路径、选中文本、评论入口探测）。
- **CSP 与 Origin 防护**：若站点启用严格 CSP，核查内联 `type="module"` 引导脚本与外部模型/一言接口是否被拦截；若使用独立前端域名调用 `chat-process`，核查 `allowedOrigins` 配置。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/resources/plugin.yaml)
- [reverseProxy.yaml（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/resources/extensions/reverseProxy.yaml)
- [roleTemplate.yaml（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/resources/extensions/roleTemplate.yaml)
- [Live2dInitProcessor.java（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/java/run/halo/live2d/Live2dInitProcessor.java)
- [AiChatEndpoint.java（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/src/main/java/run/halo/live2d/chat/AiChatEndpoint.java)
- [packages/live2d/src/index.ts（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/packages/live2d/src/index.ts)
- [packages/live2d/src/api/agent-tool-runtime.ts（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/packages/live2d/src/api/agent-tool-runtime.ts)
- [README.md（`v2.2.0`）](https://github.com/LIlGG/plugin-live2d/blob/0d76ce917abcdc26592cc1d09acf288b23cca11a/README.md)
- [v2.2.0 发行说明](https://github.com/LIlGG/plugin-live2d/releases/tag/v2.2.0)
- 可变网页：[Halo 应用市场页（`app-oPNFQ`）](https://www.halo.run/store/apps/app-oPNFQ)
