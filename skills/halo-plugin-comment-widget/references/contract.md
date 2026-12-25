# PluginCommentWidget Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginCommentWidget` |
| Documentation baseline | `3.6.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | `v3.6.0` / `daa4fcfd11b518c27c59bb30dea9cac00da452da`；2026-12-20 核对 manifest、主题指南、`var.css`、`content.css` 与 `v3.5.2...v3.6.0` 源码差异 |
| Skill policy | `report-only` |

## 主题接口

- 主题在目标内容页显式放置 `<halo:comment>`，按 Halo 自定义标签规则传入准确的 `group`、`kind`、`name`，并保留评论启用状态判断；插件不自动在每页添加评论区域。
- 内建组件承担评论、回复、验证、草稿、上传、权限和讨论定位。主题复用组件时配置公开 CSS 变量；完全自建客户端时必须重新核对 Halo 2.28 的评论 API 和权限，不能只复制 DOM。
- 评论固定链接与分页 URL 状态：组件识别 `#halo-comment=…&reply=…`，且 3.5.1 起评论分页与 URL 查询参数 `comment-page` 双向同步并支持浏览器前进／后退。主题路由（含 Swup／Turbo／PJAX）、canonical／清理查询逻辑、目录锚点和延迟挂载逻辑必须同时保留该 hash 与 `comment-page` 参数，不能在路由钩子中误清查询串或只滚到评论区外壳。
- **脚本注入形态与 Swup／延迟挂载避坑（`script-injection`）**：
  - `<halo:comment>` 在服务端渲染为宿主容器 `<div id="comment-*">` 搭配模块初始化脚本 `script[type="module"][data-pjax]`。
  - 原生初始化器依赖 `IntersectionObserver` 懒挂载评论组件（以 `host.childElementCount === 0` 作为防重入条件），且在初始化逻辑中**忽略** `?comment-page=` 参数——若仅依赖原生延迟挂载，携带 `?comment-page=` 直达或经 Swup 跳转时可能无法自动立即实例化对应分页。
  - 主题在 Swup 切页、无 `IntersectionObserver` 触发或需在带 `?comment-page=` 时主动渲染的场景下手动实例化 `<comment-widget>` 时，须先检查 `host.childElementCount === 0` 防重入，并为元素提供完整属性 `{ group, kind, name, version: "v1alpha1" }`。
- 当前主色对比变量 `--halo-cw-primary-contrast-color` 默认 `#ffffff`；`--halo-cw-content-img-max-width` 默认 `100%`；`3.6.0` 起评论正文 `<mark>` 高亮背景改由 `--halo-cw-mark-bg-color` 控制（默认 `rgb(250 204 21 / 0.35)`）。其他公开变量覆盖文字、弱化色、圆角、头像、字体与表情面板；旧 `--halo-comment-widget-*` 变量不能作为新适配基础。
- 明暗模式原生支持 `.color-scheme-dark`、`.dark`、`[data-color-scheme="dark"]` 以及 `3.6.0` 新增的 `[data-theme="dark"]`；若主题使用非 `"dark"` 的自定义暗色 `data-theme` 名称（如自定义 DaisyUI 暗色主题名），仍须同步添加 `.dark` / `data-color-scheme="dark"` 或显式传递 `--halo-cw-*` 变量。

## 3.5.2 → 3.6.0

- **最低 Halo 版本提升至 `>=2.28.0`**：插件与独立 `@halo-dev/comment-widget` 组件包均要求 Halo `2.28.0` 或更高版本；Halo `2.27.x` 站点请继续使用 [3.5.2 快照](history/3.5.2/contract.md)。
- **暗色选择器与高亮文本变量更新（#267）**：
  - `packages/comment-widget/var.css` 在暗色规则中新增 `[data-theme="dark"]`，使用 `data-theme="dark"` 切换暗色模式的主题可直接触发内建暗色令牌。
  - `packages/comment-widget/src/styles/content.css` 将 `.content mark` 背景从固定亮黄 `#fff8c5` 改为 `var(--halo-cw-mark-bg-color, rgb(250 204 21 / 0.35))`，兼顾深浅色可读性并支持主题覆盖。
  - Console 端新增 `@layer halo-plugins.PluginCommentWidget` 设计令牌映射（`halo-design-tokens.css`），修复 Halo 2.28 Console 深色模式下评论正文、高亮文本、回复编辑框与 `document.body` 表情选择器的配色异常，不影响前台主题层优先级。

3.5.2 的前台回复管理可见计数本地增量修复见 [3.5.2 快照](history/3.5.2/contract.md)；3.5.1 的 `comment-page` 分页 URL 同步与 Swup／PJAX 表情面板清理见 [3.5.1](history/3.5.1/contract.md)，更早版本见 [3.5.0](history/3.5.0/contract.md)、[3.3.2](history/3.3.2/contract.md) 与 [3.2.2](history/3.2.2/contract.md)。

## 验证边界

确认站点满足 Halo `>=2.28.0`；覆盖文章、独立页及实际使用的瞬间／友链／文档评论来源；检查禁用状态、匿名与登录、未保存草稿离开提示、`comment-page` 分页前进／后退与直达加载、Swup／PJAX 切页后 `<div id="comment-*">` 防重入挂载与表情面板销毁、固定链接首次加载和 hash 切换、评论 `<mark>` 高亮文本在亮／暗模式（含 `[data-theme="dark"]` 与自定义主题属性）下的对比度、私密与前台回复管理操作及移动端布局。此记录未执行站点实测。

## 固定来源

- [3.6.0 发布说明](https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.6.0)、[3.5.2 → 3.6.0 源码对比](https://github.com/halo-dev/plugin-comment-widget/compare/v3.5.2...v3.6.0)
- [主题指南](https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/dev/theme-integration.md)、[Halo comment 标签](https://docs.halo.run/developer-guide/theme/template-tag#halocomment)
- [公开 CSS 变量与暗色选择器 `var.css`](https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/packages/comment-widget/var.css)、[内容与高亮样式 `content.css`](https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/packages/comment-widget/src/styles/content.css)、[Console 设计令牌层映射](https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/packages/ui/src/styles/halo-design-tokens.css)
- [配置与默认值](https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/src/main/resources/extensions/settings.yaml)、[插件清单 `plugin.yaml`](https://github.com/halo-dev/plugin-comment-widget/blob/daa4fcfd11b518c27c59bb30dea9cac00da452da/src/main/resources/plugin.yaml)
