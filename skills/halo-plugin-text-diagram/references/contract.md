# text-diagram 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `text-diagram` |
| Aliases / Store App | `plugin-text-diagram`；应用市场 `app-ahBRi` |
| Documentation baseline | `1.5.2` |
| Baseline Halo requirement | `>=2.11.0` |
| Bundled Mermaid dependency | `mermaid ^11.6.0`（`console/package.json`） |
| Evidence | Git tag `v1.5.2` / `cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9`；2026-12-08 核对 `plugin.yaml`、`settings.yaml`、`extensions.yaml`、`reverseProxy.yaml`、`DefaultPostContentHandler.java`、`JSInjector.java`、`console/package.json` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. 正文前部脚本注入（`script-injection`）

- 静态资源代理：`reverseProxy.yaml`（`plugin-text-diagram-reverse-proxy`）将 `/static/**` 映射至 `static`，对外路径为 `/plugins/text-diagram/assets/static/mermaid.min.js`。
- 实现类：`run.halo.plugin.textdiagram.DefaultPostContentHandler`（扩展定义 `text-diagram-post-injection`，挂载 `reactive-post-content-handler`），读取 `plugin-text-diagram-settings`（ConfigMap `plugin-text-diagram-configMap`）的 `basic` 分组。
- 注入位置：在**文章正文 HTML 开头**前置两段脚本（`parsedScript + "\n" + contentContext.getContent()`），而非注入到 `<head>`：
  1. `<script defer src="/plugins/text-diagram/assets/static/mermaid.min.js"></script>`
  2. 监听 `DOMContentLoaded` 的内联 `<script>`：根据 `document.querySelector('<dark_class_selector>')` 初始化 `mermaid.initialize({ startOnLoad: false, theme: darkModel ? 'dark' : 'default' })`，随后调用 `mermaid.run({ querySelector: '<mermaid_selector>' })`。

### 2. DOM 选择器与暗黑模式（`dom-selector`、`color-scheme`）

- 设置项（`group: basic`，均在 `settings.yaml` 定义）：
  - `dark_class_selector`：默认值 `html[class~=dark]`（兼容 `theme-earth`）；支持逗号分隔多选择器（如 `html[class~=dark],html[data-color-scheme=dark]`）。
  - `mermaid_selector`：`settings.yaml` 默认值为 `text-diagram[data-type=mermaid]`（README 示例写作 `text-diagram[data-type="mermaid"]`）。
- 配色切换限制与动态重绘避坑：暗黑模式仅在 `DOMContentLoaded` 时一次性判定；若用户在不刷新页面的情况下动态切换主题明暗，Mermaid 图表**不会**自动重绘。主题若自行实现明暗动态重绘，须在首次渲染前用 `WeakMap` 缓存每个图表节点的原始 Mermaid 源码文本（渲染完成后节点内原文本已被替换为 SVG）；切色重绘时依次从 `WeakMap` 恢复原始文本、移除 `data-processed` 属性，并将 `mermaid.initialize(...)` 与 `mermaid.run(...)` 串行化执行（避免并发重绘引发 Mermaid 内部状态竞争或渲染错乱）。

### 3. 已核实的上游 `v1.5.2` 源码边界与缺陷

- **独立页扩展类缺失**：`extensions.yaml` 同时声明了 `text-diagram-singlepage-injection`（`reactive-singlepage-content-handler`），其 `className` 指向 `run.halo.plugin.textdiagram.DefaultSinglePageContentHandler`，但 `v1.5.2` 固定源码树中**不存在**该 Java 类，仅存在 `DefaultPostContentHandler.java`；不可假定独立页（SinglePage）会自动注入 Mermaid 渲染脚本。
- **脚本注入范围 vs DOM 扫描范围**：后端仅在文章正文前置脚本（不含瞬间、评论区、Docsme 等页面）；但注入后 `mermaid.run({ querySelector })` 作用于整个文档中命中该选择器的元素。
- **单引号未转义**：`JSInjector.java` 使用 `String.format` 将两个选择器直接填入 JS 单引号字符串（`document.querySelector('%s')`、`querySelector: '%s'`）；选择器中若包含单引号 `'` 会破坏脚本语法。
- **无版本查询参数与无 `data-pjax`**：`mermaid.min.js` URL 未附带 `?version=` 缓存破坏参数；内联脚本仅监听 `DOMContentLoaded` 且不带 `data-pjax`。
- **README 旧仓库链接**：`README.md` 下载链接仍指向旧路径 `xinkeng0/plugin-text-diagram`，实际官方托管仓库为 `halo-sigs/plugin-text-diagram`。
- 本插件**不提供**公开 `@Finder`、公开路由、整页覆盖模板、CSS 变量或 `<halo:*>` 自定义标签。

## 验证边界

- **文章 vs 独立页**：核查文章页 `text-diagram[data-type=mermaid]` SVG 渲染与移动端横向溢出；若独立页也需要 Mermaid，核实 `DefaultSinglePageContentHandler` 缺失带来的影响。
- **暗黑模式与动态切换**：确认 `dark_class_selector` 与主题暗黑标记匹配（不含单引号 `'`），并评估无刷新切换明暗后 SVG 对比度；若主题实现动态重绘，验证连续快速切换明暗时 `WeakMap` 原始文本恢复、`data-processed` 清理及串行化渲染无竞态错误。
- **PJAX/Swup 换页与 CSP**：软路由切换后 `DOMContentLoaded` 不会再次触发；若站点开启严格 CSP，注意内联 `<script>` 与正文前置脚本（同时检查 RSS 摘要/全文输出是否意外夹带前置 `<script>`）。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/resources/plugin.yaml)
- [settings.yaml（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/resources/extensions/settings.yaml)
- [extensions.yaml（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/resources/extensions/extensions.yaml)
- [reverseProxy.yaml（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/resources/extensions/reverseProxy.yaml)
- [DefaultPostContentHandler.java（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/java/run/halo/plugin/textdiagram/DefaultPostContentHandler.java)
- [JSInjector.java（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/java/run/halo/plugin/textdiagram/JSInjector.java)
- [README.md（`v1.5.2`）](https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/README.md)
- [v1.5.2 发行说明](https://github.com/halo-sigs/plugin-text-diagram/releases/tag/v1.5.2)
- 可变网页：[Halo 应用市场页（`app-ahBRi`）](https://www.halo.run/store/apps/app-ahBRi)
