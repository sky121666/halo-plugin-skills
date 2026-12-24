# editor-hyperlink-card 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测；上一版 `1.9.2`（Halo `>=2.22.0`）历史快照见 [history/1.9.2/contract.md](history/1.9.2/contract.md)。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `editor-hyperlink-card` |
| Aliases / Store App | `plugin-editor-hyperlink-card`；应用市场 `app-UpUJA` |
| Documentation baseline | `1.10.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | Git tag `v1.10.0` / `d3b99d4d672a3ee9445e710920d623076b68edf0`；2026-12-24 核对 `plugin.yaml`、`v1.10.0` 发行说明、[v1.9.2...v1.10.0 源码对比](https://github.com/halo-sigs/plugin-editor-hyperlink-card/compare/v1.9.2...v1.10.0)、`HyperlinkCard.svelte`、`HyperlinkInlineCard.svelte`、`Regular.svelte`、`RegularLoading.svelte`、`var.css` 与 `README.md` |
| Skill policy | `report-only` |

## 从 `v1.9.2` 升级

- **最低 Halo 版本提升至 `>=2.28.0`**：Halo `<2.28.0` 站点请继续使用 [1.9.2 快照](history/1.9.2/contract.md)。编辑器 UI 迁至 `packages/ui`（Vite ESM + Halo `2.28` 组件与 `@layer halo-plugins.editor-hyperlink-card` 设计变量）；Java 后端类（`HyperLinkHeadProcessor.java`、`HyperLinkCardEndpoint.java`、`roleTemplate.yaml`、`reverseProxy.yaml`）与全局 `<head>` 注入路径均无改动。
- **新增 `custom-icon` 反射属性**：`<hyperlink-card>` 与 `<hyperlink-inline-card>` 新增 `custom-icon`，小卡片与行内卡片可独立于 `custom-image` 设置图标（切换卡片类型无需重新抓取）。块级卡片同时提供 `custom-title`、`custom-description` 与（`custom-image` 或 `custom-icon`），或行内卡片同时提供 `custom-title` 与（`custom-image` 或 `custom-icon`）时，直接跳过远端请求；`custom-image` 仍作为未提供 `custom-icon` 时的图标回退。
- **CSS Layer 隔离与 `[data-theme="dark"]` 内置支持**：`packages/hyperlink-card/src/var.css` 整体包裹至 `@layer halo-plugins.editor-hyperlink-card`，内置深色选择器新增 **`[data-theme="dark"]`**（与既有 `.color-scheme-dark`、`.dark`、`[data-color-scheme="dark"]` 并列，11 个 `--halo-hyperlink-card-*` 变量名保持不变）。未分层主题覆盖 CSS 仍具更高优先级，原有仅针对 `[data-theme="dark"]` 的兼容补丁可按需评估精简。
- **特殊字符 URL 抓取与常规卡片截断修复**：前端请求 `/apis/api.hyperlink.halo.run/v1alpha1/link-detail?url=` 改用 `encodeURIComponent(href)`，修复含特殊字符 URL 无法获取页面信息的问题；`Regular.svelte` 修复描述文本截断语法错误（`{isOnlyIcon ? 'line-clamp-1' : 'line-clamp-2'}`），`Regular.svelte` 与 `RegularLoading.svelte` 为 `aspect-16/9` 缩略图容器补充 `min-h-0`。

## 主题接口

### 1. `<head>` 全局 Web Component 注入（`script-injection`）

- 静态资源代理：`reverseProxy.yaml`（`plugin-editor-hyperlink-card-reverse-proxy`）将 `/static/**` 映射至 `static`，对外前缀 `/plugins/editor-hyperlink-card/assets/static/`。
- 实现类：`run.halo.editor.hyperlink.HyperLinkHeadProcessor`（实现 `TemplateHeadProcessor`），**无条件**向所有 Thymeleaf 页面 `<head>` 注入（外层带 `plugin-editor-hyperlink-card start` / `end` 注释标记）：
  - `<script src="/plugins/editor-hyperlink-card/assets/static/index.iife.js?version=<version>"></script>`
  - `<link rel="stylesheet" href="/plugins/editor-hyperlink-card/assets/static/index.css?version=<version>" />`
- 主题可直接书写或由默认编辑器输出以下两个 Svelte Custom Element（Web Component）：
  - **`<hyperlink-card>`**（块级卡片）：属性 `href`、`target`（`_blank` / `_self`，默认 `_self`）、`theme`（`regular` / `small` / `grid`，默认 `regular`），以及源码支持的可选覆盖属性 `custom-title`、`custom-description`、`custom-image`、`custom-icon`（`v1.10.0` 新增）。
  - **`<hyperlink-inline-card>`**（行内卡片）：属性 `href`、`target`（`_blank` / `_self`，默认 `_self`），以及源码支持的可选覆盖属性 `custom-title`、`custom-image`、`custom-icon`（`v1.10.0` 新增；提供 `custom-title` 与 `custom-image` / `custom-icon` 之一时可跳过远端抓取）。

### 2. CSS 自定义变量（`css-vars`）

- README 文档列出 10 个变量；固定源码 `packages/hyperlink-card/src/var.css` 实际额外包含 **`--halo-hyperlink-card-skeleton-color`**（共 11 个）：
  - `--halo-hyperlink-card-bg-color`
  - `--halo-hyperlink-card-inline-bg-color`
  - `--halo-hyperlink-card-inline-hover-bg-color`
  - `--halo-hyperlink-card-title-color`
  - `--halo-hyperlink-card-inline-title-color`
  - `--halo-hyperlink-card-description-color`
  - `--halo-hyperlink-card-link-color`
  - `--halo-hyperlink-card-bg-gradient`
  - `--halo-hyperlink-card-border-color`
  - `--halo-hyperlink-card-border-hover-color`
  - `--halo-hyperlink-card-skeleton-color`（骨架屏加载色，未写入 `README.md` 表格）

### 3. 明暗配色切换（`color-scheme`）

- `packages/hyperlink-card/src/var.css` 自 `v1.10.0` 起包裹于 **`@layer halo-plugins.editor-hyperlink-card`**，内置深色主题选择器（同时作用于 `hyperlink-card` 与 `hyperlink-inline-card`）：
  - **显式深色**：`.color-scheme-dark`、`.dark`、`[data-color-scheme="dark"]`、`[data-theme="dark"]`（`v1.10.0` 新增）后代选择器。
  - **跟随系统**：`@media (prefers-color-scheme: dark)` 下的 `.color-scheme-auto`、`[data-color-scheme="auto"]` 后代选择器。
- 若主题使用其他暗黑标记（如自定义 `data-*` 属性），需在主题 CSS 中为 `hyperlink-card, hyperlink-inline-card` 覆写上述 11 个变量与 `color-scheme: dark`；因插件规则已置于 `@layer halo-plugins.editor-hyperlink-card`，主题侧未分层覆写优先级高于插件默认值。

### 4. 匿名元数据解析接口（`rest-api`）

- 实现类：`HyperLinkCardEndpoint`（`groupVersion: api.hyperlink.halo.run/v1alpha1`）。
- 端点：`GET /apis/api.hyperlink.halo.run/v1alpha1/link-detail?url=<encodedTarget>`（`v1.10.0` 起前端统一使用 `encodeURIComponent(href)` 传参），返回 `HyperLinkBaseDTO` JSON；支持相对路径（通过 `ExternalUrlSupplier` 补全为绝对 URI），无效 URL 返回 400（`ServerWebInputException`）。
- 权限：`roleTemplate.yaml`（`role-template-hyperlink-card-default`）带 `rbac.authorization.halo.run/aggregate-to-anonymous: "true"`，匿名访客可调用。
- 后台代理设置：`plugin-editor-hyperlink-card-settings`（ConfigMap `plugin-editor-hyperlink-card-configs`，`group: proxy`：`host`、`port`、`hosts[]`）。

## 验证边界

- **Halo 版本与卡片样式**：核查站点满足 Halo `>=2.28.0`；检查 `regular`、`small`、`grid` 块级卡片及 `hyperlink-inline-card` 在正文排版（Tailwind Prose / 移动端窄屏）中的边距、行高、骨架屏加载态（`min-h-0`）与常规卡片描述文本截断（`line-clamp-1` / `line-clamp-2`）。
- **自定义属性与降级**：核查目标站点抓取超时/失败时的回退展示、`custom-icon` 独立图标覆盖（含跳过远端抓取条件）、`custom-title` / `custom-description` / `custom-image`，以及含查询参数或特殊字符 URL 的 `encodeURIComponent` 抓取与相对链接解析行为。
- **明暗配色与 CSS 层**：核查 `[data-theme="dark"]` 与 `.dark` / `[data-color-scheme="dark"]` 下的 11 个 `--halo-hyperlink-card-*` 变量显示，确认 `@layer halo-plugins.editor-hyperlink-card` 与主题自定义覆写的层级优先级符合预期。
- **SSR/PJAX 与安全**：`index.iife.js` 无条件全局注入；确认 Shadow DOM 样式隔离未被全局 reset 破坏，且严格 CSP 允许同源 `/apis/api.hyperlink.halo.run/v1alpha1/link-detail` 请求与外链缩略图域名（`img-src`）。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/resources/plugin.yaml)
- [HyperLinkHeadProcessor.java（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/java/run/halo/editor/hyperlink/HyperLinkHeadProcessor.java)
- [HyperLinkCardEndpoint.java（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/java/run/halo/editor/hyperlink/HyperLinkCardEndpoint.java)
- [roleTemplate.yaml（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/resources/extensions/roleTemplate.yaml)
- [HyperlinkCard.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/HyperlinkCard.svelte)
- [HyperlinkInlineCard.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/HyperlinkInlineCard.svelte)
- [Regular.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/themes/Regular.svelte)、[RegularLoading.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/themes/RegularLoading.svelte)
- [var.css（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/var.css)
- [README.md（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/README.md)
- [v1.10.0 发行说明](https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases/tag/v1.10.0)、[v1.9.2...v1.10.0 源码对比](https://github.com/halo-sigs/plugin-editor-hyperlink-card/compare/v1.9.2...v1.10.0)
- 可变网页：[Halo 应用市场页（`app-UpUJA`）](https://www.halo.run/store/apps/app-UpUJA)
