# PluginCommentWidget Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginCommentWidget` |
| Documentation baseline | `3.5.0` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | `v3.5.0` / `82cf890f94821589e4231fb7fa874aee3ec48c76`；2026-11-06 核对 manifest、主题指南、3.4/3.5 发布变化及受影响组件 |
| Skill policy | `report-only` |

## 主题接口

- 主题在目标内容页显式放置 `<halo:comment>`，按 Halo 自定义标签规则传入准确的 `group`、`kind`、`name`，并保留评论启用状态判断；插件不自动在每页添加评论区域。
- 内建组件承担评论、回复、验证、草稿、上传、权限和讨论定位。主题复用组件时配置公开 CSS 变量；完全自建客户端时必须重新核对 Halo 2.27 的评论 API 和权限，不能只复制 DOM。
- 评论与回复固定链接使用服务端返回的 `permalink`；组件识别 `#halo-comment=…&reply=…`。主题路由、目录、锚点和延迟加载逻辑应保留该 hash，让目标讨论可挂载和定位，不能只滚到评论区外壳。
- 当前主色对比变量 `--halo-cw-primary-contrast-color` 默认 `#ffffff`；`--halo-cw-content-img-max-width` 默认 `100%`，直接由内容 CSS 使用。后者虽未列入主题指南变量表，已由固定源码和 3.4 发布说明确认。其他公开变量覆盖文字、弱化色、圆角、头像、字体；旧 `--halo-comment-widget-*` 变量不能作为新适配基础。
- 明暗模式支持 `color-scheme-*`、`dark/light` 或 `data-color-scheme`；主题自定义模式属性需映射或传递 CSS 变量。

## 3.3.2 → 3.5.0

- **3.4.0**：最低 Halo 升至 2.27；新增评论／回复固定链接、有管理权限用户在前台编辑评论／回复，以及私有回复；图片保持比例，并增加上述两个 CSS 变量。“私有”不能由主题仅靠隐藏 UI 实现，必须保留服务端可见性约束。
- **3.5.0**：可显示评论／回复的 IP 属地；配置键 `basic.showIpLocation` 默认关闭，开启后补充历史记录。关闭仅停止界面展示，已存储地区仍可能通过公共接口读取；不要将关闭显示描述成删除数据。
- **3.5.0**：`basic.allowNotificationConfigurable` 默认关闭。关闭时表单不显示选择框，但提交的 `allowNotification` 为 `true`；开启后选择框默认勾选，评论和回复按用户选择提交。这里“默认关闭”是自选开关关闭，不是通知默认关闭。
- 私密回复的查看者包括回复者、已登录的被回复者和有权限的管理员；匿名被回复者依赖已启用的邮件通知。主题应保持这些说明与实际权限一致。

3.3.x 已有的上传、草稿、前台管理、Turnstile／ALTCHA、图片放大与缓存修复见 [3.3.2 历史快照](history/3.3.2/contract.md)；更早版本见 [3.2.2](history/3.2.2/contract.md)。3.3.2 的 Halo 2.26 要求不适用于 3.4／3.5。

## 验证边界

覆盖文章、独立页及实际使用的瞬间／友链／文档评论来源；检查禁用状态、匿名与登录、提交失败与重试、私密与管理权限、固定链接首次加载和 hash 切换、通知选择、属地开关及未知属地、移动端和明暗配色。需要授权的数据写入、通知发送和账户测试分别执行；此记录未执行。

## 固定来源

- [3.4.0 发布说明](https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.4.0)、[3.5.0 发布说明](https://github.com/halo-dev/plugin-comment-widget/releases/tag/v3.5.0)
- [主题指南](https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/dev/theme-integration.md)、[Halo comment 标签](https://docs.halo.run/developer-guide/theme/template-tag#halocomment)
- [配置与默认值](https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/src/main/resources/extensions/settings.yaml)
- [表单通知行为](https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/packages/comment-widget/src/base-form.ts)、[评论项属地](https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/packages/comment-widget/src/base-comment-item.ts)
- [内容图片 CSS](https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/packages/comment-widget/src/styles/content.css)、[固定链接上游用例（仅阅读，未运行）](https://github.com/halo-dev/plugin-comment-widget/blob/82cf890f94821589e4231fb7fa874aee3ec48c76/packages/comment-widget/tests/comment-permalink.browser.test.js)
