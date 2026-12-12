---
name: halo-plugin-ncm
description: "Halo 网抑云（plugin-ncm）插件契约：/music 多音源路由、musicFinder、小播放器槽位、MusicPlayer/NcmThemePlayer JS SDK、Swup 4 续播桥接、CSS 变量与文章音乐卡片。"
---

# Halo `plugin-ncm` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

- **版本选择**：目标站点或主题版本与当前基线不一致时，遵循 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)，优先读取 `references/history/` 历史快照或对应版本的固定源码证据；禁止将文档基线写成“站点已安装版本”或“已通过实测”。
- **源码维护**：更新 `SOURCE.md` 与契约前须核查固定 Tag/Commit 的 `plugin.yaml`、发布说明与受影响接口；无人值守巡检保持 `policy: report-only`，仅在用户明确授权时修改基线。
- **主题兼容与自动印章**：主题适配与实测矩阵遵循 `halo-theme-plugin-contract`，记录保留在目标主题仓库中。新建或修改 `plugin-ncm` 相关主题源码时，在受影响的模板（`<!--/* @halo-contract ... */-->`）或 CSS/JS 源码（`/* @halo-contract ... */`）写入 `plugin=plugin-ncm surface=<已用切面> contract=<采用基线X.Y.Z>`，规范见 [源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
- v1.0.0 起 Thymeleaf Finder 由 ncmFinder 更名为 musicFinder（旧 ncmFinder 已移除），强制匿名或已发布 Showcase 只读查询；v0.1.x 升级至 v1.0.0 不自动迁移设置与绑号，且小播放器 player.enabled 默认关闭。
- v1.0.2 起 NAS 源歌单／曲目在 Finder 中仅在已发布 Showcase 能唯一确定服务器时解析，否则必须改用 `trackOnServer` / `playlistOnServer` 或 `trackByRef` / `playlistByRef`；私有云盘 `CLOUD_TRACK` 引用须原样透传，不得当公开 `TRACK` 处理。
