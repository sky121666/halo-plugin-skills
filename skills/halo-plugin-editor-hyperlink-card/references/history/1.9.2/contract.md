# editor-hyperlink-card 契约（1.9.2 历史快照）

版本、来源和适用范围见 [SOURCE.md](SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `editor-hyperlink-card` |
| Aliases / Store App | `plugin-editor-hyperlink-card`；应用市场 `app-UpUJA` |
| Documentation baseline | `1.9.2` |
| Baseline Halo requirement | `>=2.22.0` |
| Evidence | Git tag `v1.9.2` / `dbec29e91fb22863b6baee03db8ae5509eded8e0`；2026-12-08 核对 `plugin.yaml`、`HyperLinkHeadProcessor.java`、`HyperLinkCardEndpoint.java`、`roleTemplate.yaml`、`reverseProxy.yaml`、`settings.yaml`、`packages/hyperlink-card/src/HyperlinkCard.svelte`、`HyperlinkInlineCard.svelte`、`var.css` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. `<head>` 全局 Web Component 注入（`script-injection`）

- 静态资源代理：`reverseProxy.yaml`（`plugin-editor-hyperlink-card-reverse-proxy`）将 `/static/**` 映射至 `static`，对外前缀 `/plugins/editor-hyperlink-card/assets/static/`。
- 实现类：`run.halo.editor.hyperlink.HyperLinkHeadProcessor`（实现 `TemplateHeadProcessor`），**无条件**向所有 Thymeleaf 页面 `<head>` 注入（外层带 `plugin-editor-hyperlink-card start` / `end` 注释标记）：
  - `<script src="/plugins/editor-hyperlink-card/assets/static/index.iife.js?version=<version>"></script>`
  - `<link rel="stylesheet" href="/plugins/editor-hyperlink-card/assets/static/index.css?version=<version>" />`
- 主题可直接书写或由默认编辑器输出以下两个 Svelte Custom Element（Web Component）：
  - **`<hyperlink-card>`**（块级卡片）：属性 `href`、`target`（`_blank` / `_self`，默认 `_self`）、`theme`（`regular` / `small` / `grid`，默认 `regular`），以及源码支持的可选覆盖属性 `custom-title`、`custom-description`、`custom-image`。
  - **`<hyperlink-inline-card>`**（行内卡片）：属性 `href`、`target`（`_blank` / `_self`，默认 `_self`），以及源码支持的可选覆盖属性 `custom-title`、`custom-image`（同时提供时可跳过远端抓取）。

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

- `packages/hyperlink-card/src/var.css` 内置深色主题选择器（同时作用于 `hyperlink-card` 与 `hyperlink-inline-card`）：
  - **显式深色**：`.color-scheme-dark`、`.dark`、`[data-color-scheme="dark"]` 后代选择器。
  - **跟随系统**：`@media (prefers-color-scheme: dark)` 下的 `.color-scheme-auto`、`[data-color-scheme="auto"]` 后代选择器。
- 若主题使用其他暗黑标记（如 `[data-theme="dark"]`），需在主题 CSS 中为 `hyperlink-card, hyperlink-inline-card` 覆写上述变量与 `color-scheme: dark`。

### 4. 匿名元数据解析接口（`rest-api`）

- 实现类：`HyperLinkCardEndpoint`（`groupVersion: api.hyperlink.halo.run/v1alpha1`）。
- 端点：`GET /apis/api.hyperlink.halo.run/v1alpha1/link-detail?url=<target>`，返回 `HyperLinkBaseDTO` JSON；支持相对路径（通过 `ExternalUrlSupplier` 补全为绝对 URI），无效 URL 返回 400（`ServerWebInputException`）。
- 权限：`roleTemplate.yaml`（`role-template-hyperlink-card-default`）带 `rbac.authorization.halo.run/aggregate-to-anonymous: "true"`，匿名访客可调用。
- 后台代理设置：`plugin-editor-hyperlink-card-settings`（ConfigMap `plugin-editor-hyperlink-card-configs`，`group: proxy`：`host`、`port`、`hosts[]`）。

## 验证边界

- **三种卡片风格与行内卡片**：核查 `regular`、`small`、`grid` 块级卡片及 `hyperlink-inline-card` 在正文排版（Tailwind Prose / 移动端窄屏）中的边距、行高与骨架屏加载态。
- **自定义属性与降级**：核查目标站点抓取超时/失败时的回退展示，以及 `custom-title` / `custom-description` / `custom-image` 与相对链接解析行为。
- **明暗配色选择器**：若主题使用 `data-theme="dark"` 而非 `.dark` / `data-color-scheme="dark"`，确认已映射 11 个 `--halo-hyperlink-card-*` 变量。
- **SSR/PJAX 与安全**：`index.iife.js` 无条件全局注入；确认 Shadow DOM 样式隔离未被全局 reset 破坏，且严格 CSP 允许同源 `/apis/api.hyperlink.halo.run/v1alpha1/link-detail` 请求与外链缩略图域名（`img-src`）。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/src/main/resources/plugin.yaml)
- [HyperLinkHeadProcessor.java（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/src/main/java/run/halo/editor/hyperlink/HyperLinkHeadProcessor.java)
- [HyperLinkCardEndpoint.java（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/src/main/java/run/halo/editor/hyperlink/HyperLinkCardEndpoint.java)
- [roleTemplate.yaml（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/src/main/resources/extensions/roleTemplate.yaml)
- [HyperlinkCard.svelte（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/packages/hyperlink-card/src/HyperlinkCard.svelte)
- [HyperlinkInlineCard.svelte（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/packages/hyperlink-card/src/HyperlinkInlineCard.svelte)
- [var.css（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/packages/hyperlink-card/src/var.css)
- [README.md（`v1.9.2`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/dbec29e91fb22863b6baee03db8ae5509eded8e0/README.md)
- [v1.9.2 发行说明](https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases/tag/v1.9.2)
- 可变网页：[Halo 应用市场页（`app-UpUJA`）](https://www.halo.run/store/apps/app-UpUJA)
