# editor-hyperlink-card 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。旧版 `1.9.2`（`requiresHalo: >=2.22.0`）快照见 [history/1.9.2/contract.md](history/1.9.2/contract.md)。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `editor-hyperlink-card` |
| Aliases / Store App | `plugin-editor-hyperlink-card`；应用市场 `app-UpUJA` |
| Documentation baseline | `1.10.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | Git tag `v1.10.0` / `d3b99d4d672a3ee9445e710920d623076b68edf0`；2026-12-25 核对 `v1.9.2...v1.10.0` 变更与 `plugin.yaml`、`HyperLinkHeadProcessor.java`、`HyperLinkCardEndpoint.java`、`roleTemplate.yaml`、`reverseProxy.yaml`、`settings.yaml`、`packages/hyperlink-card/src/HyperlinkCard.svelte`、`HyperlinkInlineCard.svelte`、`themes/Regular.svelte`、`var.css` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. `<head>` 全局 Web Component 注入（`script-injection`）

- 静态资源代理：`reverseProxy.yaml`（`plugin-editor-hyperlink-card-reverse-proxy`）将 `/static/**` 映射至 `static`，对外前缀 `/plugins/editor-hyperlink-card/assets/static/`。
- 实现类：`run.halo.editor.hyperlink.HyperLinkHeadProcessor`（实现 `TemplateHeadProcessor`），**无条件**向所有 Thymeleaf 页面 `<head>` 注入（外层带 `plugin-editor-hyperlink-card start` / `end` 注释标记）：
  - `<script src="/plugins/editor-hyperlink-card/assets/static/index.iife.js?version=<version>"></script>`
  - `<link rel="stylesheet" href="/plugins/editor-hyperlink-card/assets/static/index.css?version=<version>" />`
- 主题可直接书写或由默认编辑器输出以下两个 Svelte Custom Element（Web Component）：
  - **`<hyperlink-card>`**（块级卡片）：属性 `href`、`target`（`_blank` / `_self`，默认 `_self`）、`theme`（`regular` / `small` / `grid`，默认 `regular`），以及源码支持的可选覆盖属性 `custom-title`、`custom-description`、`custom-image`、**`custom-icon`**（`1.10.0` 新增）。当 `custom-title`、`custom-description` 与（`custom-image` 或 `custom-icon`）齐备时直接跳过远端抓取（`icon` 取 `custom-icon || custom-image`）；否则请求接口后分别用 `custom-image` / `custom-icon` 覆盖对应字段（仅设置 `custom-image` 时同步回退给 `icon`）。
  - **`<hyperlink-inline-card>`**（行内卡片）：属性 `href`、`target`（`_blank` / `_self`，默认 `_self`），以及源码支持的可选覆盖属性 `custom-title`、`custom-image`、**`custom-icon`**（`1.10.0` 新增；当 `custom-title` 与 `custom-image || custom-icon` 同时提供时可跳过远端抓取）。
- `1.10.0` 同时修复了 `Regular.svelte` 中描述文字截断类名模板语法缺陷（`line-clamp-1` / `line-clamp-2` 现已生效），并为 16:9 封面容器补充 `min-h-0`。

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

### 3. 明暗配色切换与 CSS 层级（`color-scheme`）

- `1.10.0` 将 `packages/hyperlink-card/src/var.css` 的全部内置暗黑规则包裹在 **`@layer halo-plugins.editor-hyperlink-card`** 中（对齐 Halo 2.28 插件样式层约定，主题未分层样式或高优先级层可直接覆写，无需提高选择器权重），同时作用于 `hyperlink-card` 与 `hyperlink-inline-card`：
  - **显式深色**：`.color-scheme-dark`、`.dark`、`[data-color-scheme="dark"]`、**`[data-theme="dark"]`**（`1.10.0` 新增）后代选择器。
  - **跟随系统**：`@media (prefers-color-scheme: dark)` 下的 `.color-scheme-auto`、`[data-color-scheme="auto"]` 后代选择器。
- 若主题使用上述之外的暗黑标记，仍需在主题 CSS 中为 `hyperlink-card, hyperlink-inline-card` 覆写上述变量与 `color-scheme: dark`。

### 4. 匿名元数据解析接口（`rest-api`）

- 实现类：`HyperLinkCardEndpoint`（`groupVersion: api.hyperlink.halo.run/v1alpha1`）。
- 端点：`GET /apis/api.hyperlink.halo.run/v1alpha1/link-detail?url=<target>`，返回 `HyperLinkBaseDTO` JSON；支持相对路径（通过 `ExternalUrlSupplier` 补全为绝对 URI），无效 URL 返回 400（`ServerWebInputException`）。`1.10.0` 起前端组件在调用该端点时对 `href` 执行 `encodeURIComponent(href)`，修复含 `&`、`#` 等特殊字符链接解析失败的问题。
- 权限：`roleTemplate.yaml`（`role-template-hyperlink-card-default`）带 `rbac.authorization.halo.run/aggregate-to-anonymous: "true"`，匿名访客可调用。
- 后台代理设置：`plugin-editor-hyperlink-card-settings`（ConfigMap `plugin-editor-hyperlink-card-configs`，`group: proxy`：`host`、`port`、`hosts[]`）。

## `1.9.2` → `1.10.0` 变更摘要

- **Halo 最低版本抬升**：`plugin.yaml` `spec.requires` 由 `>=2.22.0` 提升至 **`>=2.28.0`**。
- **独立 `custom-icon` 属性**：`<hyperlink-card>` 与 `<hyperlink-inline-card>` 均新增 `custom-icon`，小卡片与行内卡片可独立于封面图自定义图标，切换卡片类型无需重新拉取元数据。
- **暗黑样式层与 `[data-theme="dark"]`**：`var.css` 迁移至 `@layer halo-plugins.editor-hyperlink-card` 并原生支持 `[data-theme="dark"]`。
- **请求编码与样式修复**：前端请求 `/link-detail` 改为 `encodeURIComponent(href)`；修复 `regular` 卡片描述文字 `line-clamp-1`/`line-clamp-2` 截断失效与封面容器 `min-h-0`。
- **编辑器面板**：链接与属性编辑面板迁移至 Halo 2.28 组件并适配设计变量（`packages/ui`）。

## 验证边界

- **Halo 版本门槛**：确认站点已升级至 `>=2.28.0`；Halo 2.22–2.27 站点须停留在 `1.9.2` 契约（见 `references/history/1.9.2/contract.md`）。
- **三种卡片风格与行内卡片**：核查 `regular`（含修复后的描述 `line-clamp` 截断）、`small`、`grid` 块级卡片及 `hyperlink-inline-card` 在正文排版（Tailwind Prose / 移动端窄屏）中的边距、行高与骨架屏加载态。
- **自定义属性与特殊字符链接**：核查 `custom-title` / `custom-description` / `custom-image` / `custom-icon` 组合时的远端抓取短路与回退逻辑，以及含查询参数/特殊字符 URL 的 `/link-detail` 解析结果。
- **明暗配色与 CSS 层覆盖**：核查 `@layer halo-plugins.editor-hyperlink-card` 在主题使用 `@layer`（如 Tailwind v4）或 `[data-theme="dark"]` 时的级联优先级是否符合预期，确保 11 个 `--halo-hyperlink-card-*` 变量可正常覆写。
- **SSR/PJAX 与安全**：`index.iife.js` 无条件全局注入；确认 Shadow DOM 样式隔离未被全局 reset 破坏，且严格 CSP 允许同源 `/apis/api.hyperlink.halo.run/v1alpha1/link-detail` 请求与外链缩略图/图标域名（`img-src`）。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/resources/plugin.yaml)
- [HyperLinkHeadProcessor.java（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/java/run/halo/editor/hyperlink/HyperLinkHeadProcessor.java)
- [HyperLinkCardEndpoint.java（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/java/run/halo/editor/hyperlink/HyperLinkCardEndpoint.java)
- [roleTemplate.yaml（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/src/main/resources/extensions/roleTemplate.yaml)
- [HyperlinkCard.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/HyperlinkCard.svelte)
- [HyperlinkInlineCard.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/HyperlinkInlineCard.svelte)
- [Regular.svelte（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/themes/Regular.svelte)
- [var.css（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/packages/hyperlink-card/src/var.css)
- [README.md（`v1.10.0`）](https://github.com/halo-sigs/plugin-editor-hyperlink-card/blob/d3b99d4d672a3ee9445e710920d623076b68edf0/README.md)
- [v1.10.0 发行说明](https://github.com/halo-sigs/plugin-editor-hyperlink-card/releases/tag/v1.10.0)
- [v1.9.2 → v1.10.0 源码对比](https://github.com/halo-sigs/plugin-editor-hyperlink-card/compare/v1.9.2...v1.10.0)
- 可变网页：[Halo 应用市场页（`app-UpUJA`）](https://www.halo.run/store/apps/app-UpUJA)
