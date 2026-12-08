# plugin-katex 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-katex` |
| Aliases / Store App | `katex`；应用市场 `app-ISCsX` |
| Documentation baseline | `3.0.0` |
| Baseline Halo requirement | `>=2.22.2` |
| Bundled KaTeX dependency | `katex ^0.16.25`（`console/package.json`） |
| Evidence | Git tag `v3.0.0` / `07c18d120c43dd680390aebe112bd7c6a9565278`；2026-12-08 核对 `plugin.yaml`、`settings.yaml`、`KaTeXHeadProcessor.java`、`KaTeXJSInjector.java`、`DefaultPostContentHandler.java`、`DefaultSinglePageContentHandler.java`、`console/src/editor/katex/*.ts` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. 默认富文本编辑器静态 MathML 输出（`dom-selector`）

- 实现文件：`console/src/editor/katex/index.ts` 与 `console/src/editor/katex/render-katex.ts`。
- 3.0.0 默认编辑器在**保存 HTML 时预渲染**公式，调用 `katex.renderToString(content, { throwOnError: false, strict: false, displayMode: !isInline, maxSize: 300, output: "mathml" })`：
  - **行内公式**（`katexInline`）：输出 `<span class="katex-inline">...MathML...</span>`；仅在渲染抛异常时降级为 `<span math-inline>...</span>`。`parseHTML` 兼容 `span[math-inline]` 与 `span.katex-inline`。
  - **块级公式**（`katexBlock`）：输出 `<div class="katex-block">...MathML...</div>`；仅在渲染抛异常时降级为 `<div math-display>...</div>`。`parseHTML` 兼容 `div[math-display]` 与 `div.katex-block`。
- 主题样式约束：
  - 因默认输出为 `mathml`，主题 CSS / Tailwind Typography reset 不应隐藏 `<math>`、`<semantics>` 或错误覆写 `<annotation>` 展示规则（默认依赖浏览器原生 MathML 与 `katex.min.css`）。
  - 宽块级公式 `div.katex-block` 建议提供横向滚动（如 `overflow-x: auto; max-width: 100%`），避免移动端撑破正文容器。

### 2. `<head>` 静态资源注入（`script-injection`）

- 静态资源代理：`reverseProxy.yaml`（`plugin-katex-reverse-proxy`）将 `/static/**` 映射至 `static` 目录，对外路径前缀为 `/plugins/plugin-katex/assets/static/`。
- 实现类：`run.halo.katex.KaTeXHeadProcessor`（实现 `TemplateHeadProcessor`），读取 `plugin-katex-settings`（ConfigMap `plugin-katex-configMap`）的 `basic` 分组：
  - 只要 `basic` 配置可读，始终向 `<head>` 注入 `<link rel="stylesheet" href="/plugins/plugin-katex/assets/static/katex.min.css?version=<pluginVersion>" />`（外层带 `plugin-katex start` / `end` 注释标记）。
  - 仅当 `enable_frontend_katex` 为 `true` 时，额外注入 `<script src="/plugins/plugin-katex/assets/static/katex.min.js?version=<pluginVersion>"></script>`。

### 3. 非默认编辑器客户端渲染注入（`script-injection`、`dom-selector`）

- 扩展点注册（`extensions.yaml`）：
  - `katex-post-injection` → `DefaultPostContentHandler`（`reactive-post-content-handler`）
  - `katex-singlepage-injection` → `DefaultSinglePageContentHandler`（`reactive-singlepage-content-handler`）
- **覆盖范围限制**：仅拦截**文章**与**独立页面**正文渲染；**不覆盖**瞬间（Moments）、评论区、Docsme 文档或主题自行拼接的其他 Finder 富文本字段。
- 当 `enable_frontend_katex` 为 `true` 时，在正文 HTML 末尾追加 `<script data-pjax>` 内联脚本（`KaTeXJSInjector.java`）：
  - 定义全局函数 `function renderMath(selector, displayMode)`，对 `document.body.querySelectorAll(selector)` 逐个执行 `katex.render(el.innerText, el, { displayMode })`。
  - 依次调用 `renderMath("<inline_selector>", false)` 与 `renderMath("<display_selector>", true)`。

### 4. 已核实的上游 `v3.0.0` 文档与源码差异／缺陷

- **`settings.yaml` 默认值尾引号缺陷**：`settings.yaml` 中 `inline_selector` 默认值为未加开头引号的 `.math-inline"`（尾部多出一个 `"`），`display_selector` 为 `.math-display`。而 `KaTeXJSInjector.getParsedKatexScript` 直接 `String.format` 拼进双引号字符串，未改配置直接开启客户端渲染会生成语法错误 `renderMath(".math-inline"",false);`！
- **README 与源码默认值冲突**：`README.md` 声称默认选择器为 `[math-inline]` / `[math-display]`，实际 `settings.yaml` 默认值分别为 `.math-inline"` / `.math-display`（以固定源码为准）。
- **无重入保护与全局命名污染**：`renderMath` 挂在全局作用域且扫描整个 `document.body`；若 Swup/PJAX 重复执行且节点未剔除或未做 `.katex` 判重，可能破坏已渲染公式。另一方面，若软路由主题**不**重新执行 `<script data-pjax>`，客户端渲染模式下切页后公式不会自动渲染。
- 本插件**不提供**公开 `@Finder`、公开路由、整页覆盖模板、CSS 变量或 `<halo:*>` 自定义标签。

## 验证边界

- **双模式核查**：分别核查默认编辑器（`enable_frontend_katex: false`，预渲染 `span.katex-inline` / `div.katex-block` MathML）与第三方 Markdown 编辑器（`enable_frontend_katex: true`，如 ByteMD `.math-inline`/`.math-display`、StackEdit `.katex--inline`/`.katex--display`），开启客户端渲染前确认已修正 `inline_selector` 末尾多余双引号。
- **排版与明暗配色**：核查深色/浅色主题下 MathML 与 KaTeX 字体继承 `color`、行内公式行高挤压、以及超宽块级公式在移动端的横向滚动。
- **PJAX/Swup 换页与 CSP**：核查无刷新换页后 `<script data-pjax>` 是否按预期单次执行；若站点开启严格 CSP，需注意客户端渲染模式依赖内联 `<script data-pjax>`（默认编辑器预渲染模式不注入内联脚本）。
- **非文章区域**：若主题需在瞬间、评论或列表摘要中渲染客户端公式，须知后端 Handler 不会自动注入。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/resources/plugin.yaml)
- [settings.yaml（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/resources/extensions/settings.yaml)
- [extensions.yaml（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/resources/extensions/extensions.yaml)
- [reverseProxy.yaml（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/resources/extensions/reverseProxy.yaml)
- [KaTeXHeadProcessor.java（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/java/run/halo/katex/KaTeXHeadProcessor.java)
- [KaTeXJSInjector.java（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/java/run/halo/katex/KaTeXJSInjector.java)
- [DefaultPostContentHandler.java（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/java/run/halo/katex/DefaultPostContentHandler.java)
- [DefaultSinglePageContentHandler.java（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/src/main/java/run/halo/katex/DefaultSinglePageContentHandler.java)
- [editor/katex/index.ts（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/console/src/editor/katex/index.ts)
- [editor/katex/render-katex.ts（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/console/src/editor/katex/render-katex.ts)
- [README.md（`v3.0.0`）](https://github.com/halo-sigs/plugin-katex/blob/07c18d120c43dd680390aebe112bd7c6a9565278/README.md)
- [v3.0.0 发行说明](https://github.com/halo-sigs/plugin-katex/releases/tag/v3.0.0)
- 可变网页：[Halo 应用市场页（`app-ISCsX`）](https://www.halo.run/store/apps/app-ISCsX)
