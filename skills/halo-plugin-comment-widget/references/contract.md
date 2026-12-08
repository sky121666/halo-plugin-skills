# PluginCommentWidget Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginCommentWidget` |
| Documentation baseline | `3.5.1` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | `v3.5.1` / `46b91be1d5cbbbd0bb1720b65b322f599639c35f`；2026-12-08 核对 manifest、主题指南与 `v3.5.0...v3.5.1` 源码差异 |
| Skill policy | `report-only` |

## 主题接口

- 主题在目标内容页显式放置 `<halo:comment>`，按 Halo 自定义标签规则传入准确的 `group`、`kind`、`name`，并保留评论启用状态判断；插件不自动在每页添加评论区域。
- 内建组件承担评论、回复、验证、草稿、上传、权限和讨论定位。主题复用组件时配置公开 CSS 变量；完全自建客户端时必须重新核对 Halo 2.27 的评论 API 和权限，不能只复制 DOM。
- 评论固定链接与分页 URL 状态：组件识别 `#halo-comment=…&reply=…`，且 3.5.1 起评论分页与 URL 查询参数 `comment-page` 双向同步并支持浏览器前进／后退。主题路由（含 Swup／Turbo／PJAX）、canonical／清理查询逻辑、目录锚点和延迟挂载逻辑必须同时保留该 hash 与 `comment-page` 参数，不能在路由钩子中误清查询串或只滚到评论区外壳。
- 当前主色对比变量 `--halo-cw-primary-contrast-color` 默认 `#ffffff`；`--halo-cw-content-img-max-width` 默认 `100%`，直接由内容 CSS 使用。其他公开变量覆盖文字、弱化色、圆角、头像、字体；旧 `--halo-comment-widget-*` 变量不能作为新适配基础。
- 明暗模式支持 `color-scheme-*`、`dark/light` 或 `data-color-scheme`；主题自定义模式属性需映射或传递 CSS 变量。

## 3.5.0 → 3.5.1

- **分页 URL 同步与卸载保护（#263）**：评论列表分页与 URL `comment-page` 参数同步，响应浏览器前进／后退；同时修复组件卸载后未完成分页请求仍可能改写新页面 URL 的竞态，并在存在未保存评论草稿离开页面时触发提示。
- **无刷新导航（Swup／Turbo／PJAX）清理（#266）**：修复表情面板在客户端切页后重新浮现且无法关闭的问题。使用 PJAX／Swup 的主题升级后无需再保留针对残留表情浮层的私有 DOM 强删补丁，但仍需验证切页销毁与重新挂载。
- **懒加载、无障碍与本地化（#263, #265）**：评论正文图片启用懒加载；点赞、回复、回复折叠提供读屏状态与数量／加载播报，引用徽标支持键盘聚焦；修复 `zh-TW` 下表情选择器显示简体标签。

3.4.0／3.5.0 的最低 Halo `>=2.27.0`、私密回复可见性、`basic.showIpLocation` 与 `basic.allowNotificationConfigurable` 规则延续不变，详见 [3.5.0 快照](history/3.5.0/contract.md)；更早版本见 [3.3.2](history/3.3.2/contract.md) 与 [3.2.2](history/3.2.2/contract.md)。

## 验证边界

覆盖文章、独立页及实际使用的瞬间／友链／文档评论来源；检查禁用状态、匿名与登录、未保存草稿离开提示、`comment-page` 分页前进／后退、Swup／PJAX 切页后表情面板销毁、固定链接首次加载和 hash 切换、私密与管理权限、移动端和明暗配色。此记录未执行站点实测。

## 固定来源

- [3.5.1 发布说明](https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.5.1)、[3.5.0 → 3.5.1 源码对比](https://github.com/halo-dev/plugin-comment-widget/compare/v3.5.0...v3.5.1)
- [主题指南](https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/dev/theme-integration.md)、[Halo comment 标签](https://docs.halo.run/developer-guide/theme/template-tag#halocomment)
- [评论列表分页与 URL 同步](https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/packages/comment-widget/src/comment-list.ts)、[SPA 表情面板生命周期](https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/packages/comment-widget/src/emoji-button.ts)
- [配置与默认值](https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/src/main/resources/extensions/settings.yaml)、[内容图片 CSS](https://github.com/halo-dev/plugin-comment-widget/blob/46b91be1d5cbbbd0bb1720b65b322f599639c35f/packages/comment-widget/src/styles/content.css)
