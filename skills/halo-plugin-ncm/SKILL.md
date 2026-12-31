---
name: halo-plugin-ncm
description: "Halo 网抑云（plugin-ncm）插件契约：/music 多音源路由、musicFinder、小播放器槽位、MusicPlayer/NcmThemePlayer JS SDK、Swup 4 续播桥接、CSS 变量与文章音乐卡片。"
---

# Halo `plugin-ncm` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
- v1.0.0 起 Thymeleaf Finder 由 ncmFinder 更名为 musicFinder（旧 ncmFinder 已移除），强制匿名或已发布 Showcase 只读查询；v0.1.x 升级至 v1.0.0 不自动迁移设置与绑号，且小播放器 player.enabled 默认关闭。
- v1.0.2 起 NAS 源歌单／曲目在 Finder 中仅在已发布 Showcase 能唯一确定服务器时解析，否则必须改用 `trackOnServer` / `playlistOnServer` 或 `trackByRef` / `playlistByRef`；私有云盘 `CLOUD_TRACK` 引用须原样透传，不得当公开 `TRACK` 处理。
- v1.0.4 起独立音乐页与小播放器都开启时才注入播放器。自绘控件需检查全局 API 是否就绪，并区分播放命令的成功、取消和失败。Swup 替换文章后确保 `document` 收到 `swup:page:view`，让卡片脚本扫描新节点；若启用 `SwupHeadPlugin`，须将 `mini-player/theme.css` 及首次加载的 `appearance.js` / `mini-player/index.js` / `card.js` 纳入 `persistTags`。
- v1.0.5 起，暂停预览可以显示音量、循环模式和进度。自绘控件按 `NcmThemePlayer` 的 `canSeek`、`canSetVolume`、`canSetLoopMode` 启用操作。队列就绪后，暂停时调用 `seek(seconds)` 会保持暂停。逐行歌词的 `lines[].t` 使用毫秒。
- v1.0.6 起，新格式文章卡片（`data-music-card`）同步明暗模式与 `color-mix` 变量；站点关闭音乐页（`frontstage.pageEnabled=false`）时 `card.js` 保留外部 `http(s)` 链接并将站内标题降级为文本，不再跳转 `404 /music`。
- v1.0.7 起最低 Halo 要求提升至 `>=2.28.1`（规避 Halo `2.28.0` 富文本编辑器预览弹窗清空自定义 `NodeView` 的回归，Halo `2.27.x` 站点请保留 `v1.0.6`）；v1.0.8–v1.0.9 新增网易云 Cookie 导入与免解绑更新、五音源失效 Halo 原生通知（`plugin-ncm-binding-expired`）及 `/music/v1/providers` 绑定状态元数据扩展，前台主题路由、Finder、小播放器与文章卡片协议保持不变。
- v1.0.10 维持 Halo `>=2.28.1`：`card.css` 统一为 `:is(.ncm-card, .music-card)[data-music-card]` 消除水合前 CLS 并移除废弃 `.ncm-pc__*` 规则；小播放器移除旧 Safari 不兼容的 `AbortSignal.timeout`、优化监听过滤并恢复 `.panel > .status` 可见状态/错误提示；适配 Halo `2.28.1` `site.darkLogo`（返回可选 `darkIcon`）；`musicFinder.searchTracks` 改为遵循 `frontstage.publicSearchAudience`；Folia 修复动态登录态判断与 `bfcache` 恢复后的 `BroadcastChannel` 重连。
- v1.0.11–v1.0.12 维持 Halo `>=2.28.1` 且前台路由／小播放器／文章卡片零破坏：`musicFinder` 全量补齐同源封面票据签名（修复 NAS Showcase 模板封面加载）；公开只读接口 `/branding`、`/providers`、`/config-defaults` 接入按 IP 限流；QQ 音乐对齐 v3.4.0 偏好过期回退与简介 HTML 清理；Folia Web 修复 Emoji／扩展汉字占位封面 `URIError` 白屏与整秒 `[00:01]`／双括号 `[[00:01]]` LRC 时间戳解析。
- v1.0.13 维持 Halo `>=2.28.1`，界面功能、视觉样式与对外接口契约零变化；完成 57 项缺陷修复（含空标题 NPE、跨号描述符缓存与配置同步隔离、配额 `0` 绕过、失败误锁及小播放器监听器生命周期）与 161 项死代码清理。
