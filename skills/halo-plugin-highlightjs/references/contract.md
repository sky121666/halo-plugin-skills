# PluginHighlightJS 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginHighlightJS` |
| Aliases / Store App | `plugin-highlightjs`、`highlightjs`；应用市场 `app-sqpgf` |
| Documentation baseline | `1.4.0` |
| Baseline Halo requirement | `>=2.27.0` |
| Bundled highlight.js | `@highlightjs/cdn-assets` `11.10.0` |
| Upstream status | 上游 `README.md` 提示即将进入维护状态（仅修复问题），新项目官方推荐 [Shiki 代码高亮](https://www.halo.run/store/apps/app-kzloktzn) |
| Evidence | Git tag `v1.4.0` / `ccfa480d6da12b36736f349d16f278488bfe47f8`；2026-12-08 核对 `plugin.yaml`、`settings.yaml`、`reverseProxy.yaml`、`HighlightJSHeadProcessor.java`、`override.css`、`github-auto.min.css`、`static/package.json` 与发行说明 |
| Skill policy | `report-only` |

> 注：源码中 `src/main/resources/plugin.yaml` 的 `spec.version` 为构建占位值 `1.0.0`，实际发行版本由 Git tag `v1.4.0` 决定；`v1.4.0` 将最低 Halo 版本提升至 `>=2.27.0`（Java 21）。

## 主题接口

### 1. `<head>` 条件注入（`script-injection`）

- 静态资源代理：`reverseProxy.yaml`（`plugin-highlightjs-reverse-proxy`）将 `/static/**` 映射至 `static`，对外前缀为 `/plugins/PluginHighlightJS/assets/static/`。
- 实现类：`run.halo.highlightjs.HighlightJSHeadProcessor`（实现 `TemplateHeadProcessor`），读取 `plugin-highlightjs-settings`（ConfigMap `plugin-highlightjs-configMap`）的 `basic` 分组：
  - `enableThemeSideRender`（默认 `true`）：关闭时仅在后台编辑器高亮，不向主题注入。
  - **触发条件**（满足其一即注入）：
    1. 模板变量 `_templateId` 为 `post` 或 `page`（文章或独立页）；或
    2. 当前请求路径匹配 `rules[].pathPattern`（使用 Spring `PathPatternParser` / `PathPatternRouteMatcher` 匹配，如 `/archives/**`；非法 pattern 记录 warn 并跳过）。
  - 首次安装提示：`README.md` 明确要求首次安装后须在后台保存一次插件设置（`ReactiveSettingFetcher.fetch("basic", ...)` 依赖已落库配置）。
- 注入内容（外层带 `PluginHighlightJS start` / `end` 注释标记）：
  - 主题样式表：`/plugins/PluginHighlightJS/assets/static/styles/<style>?version=<version>`（默认 `default.min.css`；`v1.4.0` 新增 Catppuccin Mocha/Macchiato/Frappe/Latte、Gruvbox Material 深浅色与 Dracula）。
  - 核心脚本：`<script defer src="/plugins/PluginHighlightJS/assets/static/highlight.min.js?version=<version>"></script>`。
  - 可选复制按钮（`showCopyButton`，默认 `false`）：额外注入 `plugins/highlightjs-copy.css` 与 `plugins/highlightjs-copy.js`（初始化参数固定 `{ lang: "zh" }`）。
  - 样式覆写：`plugins/override.css`（隐藏默认 `.hljs-copy-button` 至 hover/focus，引用 `--hljs-theme-background`）。

### 2. 代码块 DOM 与初始化（`code-dom`）

- 内联初始化脚本监听 `DOMContentLoaded`，对全页 `document.querySelectorAll("pre code")` 执行 `hljs.highlightElement(el)`；若 `showCopyButton` 为 `true`，先调用 `hljs.addPlugin(new CopyButtonPlugin({ lang: "zh" }))`。
- 主题应保留标准 `<pre><code>` 结构，避免同时启用主题自带代码高亮或 `shiki` 插件造成双重渲染与样式冲突。
- `override.css` 涉及类名：`.hljs-copy-wrapper`、`.hljs-copy-button`（含 `[data-copied="true"]`）、`.hljs-copy-alert`。

### 3. 明暗配色响应（`color-scheme`）

- 选用 `github-auto.min.css` 时，固定源码中的深色选择器为：
  - `.dark, html[data-theme='dark']`
  - `@media (prefers-color-scheme: dark)`（配合 `[data-theme='light']` 强制浅色回退）
- 其余配色（如 `a11y-dark.min.css`、`atom-one-light.min.css` 等）为静态单色主题，不随站点明暗切换自动变化。

## 验证边界

- **Halo 版本门槛**：确认站点已升级至 `>=2.27.0`；避免与 `shiki` 或主题内置 Prism/highlight.js 同时生效。
- **非文章/独立页**：瞬间、归档、文档页等 `_templateId` 非 `post`/`page` 的路由，需在插件设置 `rules[].pathPattern` 中显式配置路径规则。
- **PJAX/Swup 换页**：内联脚本仅绑定 `DOMContentLoaded` 且无 `data-pjax` 属性；软路由切换后主题需自行判断并重新触发 `hljs.highlightElement`（注意防止重复注册 `CopyButtonPlugin`）。
- **复制按钮与 CSP**：启用 `showCopyButton` 时核查移动端无 hover 状态下按钮可操作性（`override.css` 默认 `display: none`，仅 hover/focus 显示）以及内联 `<script>` 与严格 CSP 的兼容性。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/plugin.yaml)
- [HighlightJSHeadProcessor.java（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/java/run/halo/highlightjs/HighlightJSHeadProcessor.java)
- [settings.yaml（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/extensions/settings.yaml)
- [reverseProxy.yaml（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/extensions/reverseProxy.yaml)
- [override.css（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/static/plugins/override.css)
- [github-auto.min.css（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/src/main/resources/static/styles/github-auto.min.css)
- [README.md（`v1.4.0`）](https://github.com/halo-sigs/plugin-highlightjs/blob/ccfa480d6da12b36736f349d16f278488bfe47f8/README.md)
- [v1.4.0 发行说明](https://github.com/halo-sigs/plugin-highlightjs/releases/tag/v1.4.0)
- 可变网页：[Halo 应用市场页（`app-sqpgf`）](https://www.halo.run/store/apps/app-sqpgf)
