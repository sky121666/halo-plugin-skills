# PluginCommentWidget Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginCommentWidget` |
| Documentation baseline | `3.5.2` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | `v3.5.2` / `60b794569167149f50110127b28fbc1d1c1f9a0c`；2026-12-10 核对 manifest、主题指南与 `v3.5.1...v3.5.2` 源码差异 |
| Skill policy | `report-only` |

## 主题接口

- 主题在目标内容页显式放置 `<halo:comment>`，按 Halo 自定义标签规则传入准确的 `group`、`kind`、`name`，并保留评论启用状态判断；插件不自动在每页添加评论区域。
- 内建组件承担评论、回复、验证、草稿、上传、权限和讨论定位。主题复用组件时配置公开 CSS 变量；完全自建客户端时必须重新核对 Halo 2.27 的评论 API 和权限，不能只复制 DOM。
- 评论固定链接与分页 URL 状态：组件识别 `#halo-comment=…&reply=…`，且 3.5.1 起评论分页与 URL 查询参数 `comment-page` 双向同步并支持浏览器前进／后退。主题路由（含 Swup／Turbo／PJAX）、canonical／清理查询逻辑、目录锚点和延迟挂载逻辑必须同时保留该 hash 与 `comment-page` 参数，不能在路由钩子中误清查询串或只滚到评论区外壳。
- 当前主色对比变量 `--halo-cw-primary-contrast-color` 默认 `#ffffff`；`--halo-cw-content-img-max-width` 默认 `100%`，直接由内容 CSS 使用。其他公开变量覆盖文字、弱化色、圆角、头像、字体；旧 `--halo-comment-widget-*` 变量不能作为新适配基础。
- 明暗模式支持 `color-scheme-*`、`dark/light` 或 `data-color-scheme`；主题自定义模式属性需映射或传递 CSS 变量。

## 3.5.1 → 3.5.2

- **前台回复管理可见计数刷新修复（#269）**：修复管理员在前台对回复执行通过、取消通过、隐藏、取消隐藏、删除或编辑后刷新回复数触发 HTTP 500 并误报评论列表加载失败的问题。插件移除对 `/apis/api.console.halo.run/v1alpha1/replies` 携带 `!metadata.deletionTimestamp`（Halo 不支持 `NotExist` 筛选运算符）的计数请求，改为通过 `getVisibleReplyCountDelta` 按状态变更计算本地可见回复数增量并更新 `comment.status.visibleReplyCount`。复用 `<halo:comment>` 的主题无需改动模板、样式或 CSS 变量；自建前台评论管理客户端同样不得向该接口传入 `!` 取反 `fieldSelector`。

3.5.1 的 `comment-page` 分页 URL 同步、草稿离开提示、Swup／PJAX 表情面板清理与无障碍增强延续不变，详见 [3.5.1 快照](history/3.5.1/contract.md)；3.4.0／3.5.0 规则见 [3.5.0](history/3.5.0/contract.md)，更早版本见 [3.3.2](history/3.3.2/contract.md) 与 [3.2.2](history/3.2.2/contract.md)。

## 验证边界

覆盖文章、独立页及实际使用的瞬间／友链／文档评论来源；检查禁用状态、匿名与登录、未保存草稿离开提示、`comment-page` 分页前进／后退、Swup／PJAX 切页后表情面板销毁、固定链接首次加载和 hash 切换、私密与管理权限、前台管理回复（通过／隐藏／删除／编辑）后可见回复数刷新无 500 报错、移动端和明暗配色。此记录未执行站点实测。

## 固定来源

- [3.5.2 发布说明](https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.5.2)、[3.5.1 → 3.5.2 源码对比](https://github.com/halo-dev/plugin-comment-widget/compare/v3.5.1...v3.5.2)
- [主题指南](https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/dev/theme-integration.md)、[Halo comment 标签](https://docs.halo.run/developer-guide/theme/template-tag#halocomment)
- [回复管理可见计数增量](https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/packages/comment-widget/src/utils/comment-management.ts)、[评论列表刷新与分页](https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/packages/comment-widget/src/comment-list.ts)、[管理组件事件派发](https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/packages/comment-widget/src/comment-management.ts)
- [配置与默认值](https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/src/main/resources/extensions/settings.yaml)、[内容图片 CSS](https://github.com/halo-dev/plugin-comment-widget/blob/60b794569167149f50110127b28fbc1d1c1f9a0c/packages/comment-widget/src/styles/content.css)
