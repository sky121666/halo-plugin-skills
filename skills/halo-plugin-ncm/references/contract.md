# plugin-ncm Contract

版本、来源与适用范围见 [SOURCE.md](../SOURCE.md)。本文覆盖 `v1.0.13`，上一份已归档契约见 [v1.0.12](history/1.0.12/contract.md)（Halo `2.27.x` 站点请保留 [v1.0.6](history/1.0.6/contract.md)）。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-ncm` |
| Documentation baseline | `1.0.13` |
| Baseline Halo requirement | `>=2.28.1` |
| Evidence | `v1.0.13` / `77131e2e4f0eb8a2b162accfda9a44c7ac0484f1`，2026-12-31 核对固定 `plugin.yaml`、`v1.0.13` 发行说明和 [v1.0.12...v1.0.13 源码差异](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.12...v1.0.13) |
| Skill policy | `report-only` |

Canonical runtime plugin ID 为 `plugin-ncm`；仓库名 `halo-plugin-ncm` 与应用市场 `app-lsaaxitg` 仅用于检索定位。支持 5 音源（`netease`、`qq`、`kugou`、`subsonic`、`fnmusic`），可选依赖 `ai-foundation: ">=1.4.0 & <2.0.0"`（未安装时 AI 接口静默降级 `503`）。

## 从 `v1.0.12` 升级

- **平滑升级与零契约变更**：要求 Halo `>=2.28.1`，可从 `v1.0.12` 直接平滑升级；界面功能、视觉样式、路由、`musicFinder`、小播放器、文章卡片与对外接口契约零变化。
- **全仓深度缺陷修复（57 项，含 10 项 P1）**：修复 `MusicFrontstageRouter` 歌单卡片空标题 NPE、`PreflightJobService` 并发映射递归更新、`AccountPoolService` 配额为 `0` 时的限额绕过与 `REBIND` 失配清理、`QqProvider` 主页账号串号异常被 `catch` 吞掉、`haloAuthFlows` 跨号描述符缓存守卫、`haloConfigSync` 切号状态同步、`haloFeaturedStore` 失败误锁 `loaded` 状态、`ConsoleProvidersView` 批量保存半提交，以及管理台／个人中心弹窗防重入、轮询错误退避、失败缓存毒化与小播放器监听器生命周期等 47 项 P2 稳定性问题。
- **全仓代码精简与死代码清理（161 项）**：移除 `HierarchicalCache`、`ui/src/api/client.ts` 遗留生成包装层、`haloPrivacyScope` 死队列封装等未引用代码，合并 `MusicUcEndpoint`、`haloConfigSync` 等重复逻辑（全量 2,189 项自动化测试通过）。

## 从 `v1.0.10` 升级（含 `v1.0.11`–`v1.0.12`）

- **`musicFinder` 同源封面票据签名修复（`v1.0.11`，`MusicFinder.java`）**：为 `featuredPlaylists()`（`access.withFeaturedCoverUrl`）、`track*`（`access.withCoverUrl`）、`playlist*` 与 `searchTracks`（`access.withCoverUrls`）补齐同源代理封面票据签名，修复 NAS Showcase 等代理封面音源在主题 Thymeleaf 模板直出时封面无法加载的问题。
- **公开配置只读接口按 IP 限流与权限文档对齐（`v1.0.11`，`MusicPublicEndpoint.java`、`docs/开发与接口.md`）**：为 `GET /apis/api.music.5ee.net/v1alpha1/{branding,providers,config-defaults}` 补齐按 IP 公开限流（与其它公开只读接口保持一致）；`docs/开发与接口.md` 将 `PUT /config-defaults/{client}` 与 `POST /config-defaults/{client}/rollback` 权限说明对齐为 `plugin-music-v1-role-manage-providers` 或超级管理员。
- **QQ 音乐 v3.4.0 同步与 Folia Web `v0.8.6` 修复（`v1.0.12`）**：QQ 音乐兼容 30 天偏好过期 `code == 1` 回退，并对专辑／歌手／歌单／榜单简介执行单次 HTML `<br>` 与命名／数字实体清理；Folia Web（基于 AGPL-3.0 `folia-major v0.8.6` `4bae38ec993a` 基线）改用 Unicode 码点提取首字形占位封面，修复 Emoji／生僻扩展汉字标题触发 `URIError` 导致 Navidrome/Subsonic 歌单白屏，并支持 LRC 整秒 `[00:01]`、双括号 `[[00:01]]` 与重复前导时间戳解析。
- **构建与依赖瘦身（`v1.0.11`）**：清理 102 个生成 OpenAPI 客户端文件与冗余编译依赖（插件包约 9.6 MB），前台 UI、`card.css` / `card.js`、小播放器与配置契约零破坏变更。

## 从 `v1.0.9` 升级

- **文章卡片 CSS 选择器统一与 CLS 消除（`static/card.css`）**：新格式卡片选择器由 `.ncm-card[data-music-card]` 统一扩展为 `:is(.ncm-card, .music-card)[data-music-card]`，使编辑器原始 `<div class="music-card" data-music-card>` 在 `card.js` 水合前即生效布局与盒模型，消除布局抖动（CLS）；就绪态规则同步统一为 `:is(.ncm-card, .music-card)[data-music-card-state="ready"]` 并彻底移除已废弃的旧 `.ncm-pc__*` 规则。主题若有自定义卡片变量或覆盖样式，需核对与 `:is(.ncm-card, .music-card)[data-music-card]` 的优先级。
- **小播放器兼容、状态提示与监听优化（`frontstage/mini-player/index.ts`、`player.css`）**：移除初始化偏好刷新中的 `AbortSignal.timeout(2500)` 以兼容旧版 Safari；为祖先 `MutationObserver` 增加 `attributeFilter`（`class`、`style`、`data-theme`、`data-color-scheme`、`data-ncm-site-color-scheme`）并对 `document.body` 接管监听按相关节点过滤与 `requestAnimationFrame` 合批；恢复 Shadow DOM 面板 `.panel > .status` 可见状态/错误提示条（空时 `hidden`，错误态附 `data-error`）。
- **Halo `2.28.1` `site.darkLogo` 暗色图标与 Folia `bfcache`／登录态同步**：`MusicSettings.siteDarkLogo()` 读取站点 `system` ConfigMap 的 `basic.darkLogo`（且与 `pageIcon` 不同时生效），`/music` SSR 注入 `<link rel="icon" media="(prefers-color-scheme: dark)" ...>` 并在 `#halo-music-config` 与 `GET /apis/api.music.5ee.net/v1alpha1/branding` 返回可选 `darkIcon` 字段；`haloSiteTheme.ts` 优先读取父文档 `data-ncm-site-color-scheme`，`haloSiteTheme.ts` 与 `haloAuthRevocation.ts` 在 `pageshow`（`event.persisted`）`bfcache` 恢复后重连 `BroadcastChannel`；`haloMusicAi.ts` 改为按动态 `getActivePrivacyScope()` 判定登录态而非仅读初始 SSR 标记。
- **Finder 搜索受众门禁、历史路由限流与安全/管理端加固**：`musicFinder.searchTracks` 改为遵循 `frontstage.publicSearchAudience`（非 `ALL` 时对游客返回空）；历史兼容路由 `GET /music/lyric/{numericId}` 与 `GET /music/card/{song|playlist|album}/{numericId}` 接入统一公开限流；`PUT /config-defaults/{client}` 与 `POST /config-defaults/{client}/rollback` 权限从硬编码超管改为对齐 `role-templates.yaml` 的可委派 RBAC，`POST /link-resolve` 请求体上限 16 KiB；`MusicFrontstageRouter` 启动期缓存 `folia/index.html` 消除请求期阻塞 IO；`SafeNetworkGuard` 重构为零阻塞 IP 解析并拦截混淆/畸形 IP；Console/UC 样式 100% 归入 `@layer halo-plugins.plugin-ncm` 并迁移至 `VPageShell`/`VPopover`/Reka UI。

## 从 `v1.0.6` 升级（含 `v1.0.7`–`v1.0.9`）

- **最低 Halo 版本提升至 `>=2.28.1`（`v1.0.7`）**：Halo `2.28.0` 存在宿主富文本编辑器预览弹窗清空自定义 `NodeView` 的回归，升级本版本前须先将 Halo 升至 `2.28.1+`；Halo `2.27.x` 站点请保留 [v1.0.6](history/1.0.6/contract.md)。升级前请备份 Halo 数据库并保留原加密密钥，多实例站点统一升级，升级后刷新个人中心与音乐页，无需重绑已有账号。
- **前台主题切面零破坏变更**：`/music` 路由、`musicFinder` 只读方法、`MiniPlayerHeadProcessor` / `CardHeadProcessor`、`frontstage/mini-player/`、`static/card.js` 与 `card.css`、双全局 JS API、公开 CSS 变量名及 `/music/v1/**` 只读路径均保持不变。`GET /music/v1/providers` 与 `GET /apis/api.music.5ee.net/v1alpha1/providers` 在存在有效绑定时于 `effective` 新增 `bindingStatus`、`authFlowId`（覆盖 `cookie`、`qr`、`qqmusic`、`qq`、`wechat`、`ptlogin`、`sms`、`password`、`apikey`）与 `verifiedAt`；个人身份访问前台资源遇到不可自动续期的 `REBIND_REQUIRED` 时仅单次将绑定转为 `REBIND_REQUIRED` 并按开关发送 Halo 原生通知，不影响游客或已发布 Showcase 只读访问。
- **网易云 Cookie 导入与免解绑更新（`v1.0.8`–`v1.0.9`）**：复用 `/apis/uc.api.music.5ee.net/v1alpha1/providers/{p}/binding/{risk-ack,start,confirm,cancel}`，新增 `flowId=cookie`（`kind=COOKIE`，单行可打印 ASCII，必填 `MUSIC_U`、可选 `__csrf`，总长 `<=8192`、单值 `<=4096`，返回 `immediateConfirmReady=true` 无需轮询）。对 `ACTIVE` 绑定在 `start` 顶层传 `expectedBindingId` 走 `kind=REBIND` 原账号免解绑更新（账号不符、目标变化或已有占位返回 `409 conflict`，验证失败保留原绑定，成功后返回新 `bindingId`；`confirm` 以原 `opId` 重试时已被替换返回 `409 conflict`、已解绑或记录过期返回 `410 gone`）。`GET /providers/{p}/binding/status?refreshProfile=true` 须先检查 `denied`、`bound` 与 `binding.status`，恢复中、已解绑、受限或未完成验证不再误报有效，旧请求亦不会误认后续新绑定；重连优先选中上次登录方式，重开弹窗或切号/切源不再意外发起扫码，切号清空未提交 Cookie 并增大移动端输入字号与触控区。
- **五音源失效通知与管理自检（`v1.0.8`）**：全部 5 个音源接入 Halo 原生通知事件 `plugin-ncm-binding-expired`（声明于 `extensions/notification-templates.yaml`），仅在绑定首次从有效转为失效时去重提醒一次；插件 `notifications` 设置组提供 `expiryNotificationsEnabled`（默认开启）与 `backgroundProbeIntervalHours`（默认 `0` 关闭，建议 VPS 站点保持关闭以防固定 IP 触发上游 `429`）。Console 新增单条绑定立即验活 `POST /providers/{p}/accounts/verify`（10 次/分钟限流，不回传明文凭据；`GET /providers/{p}/accounts` 同步返回 `authFlowId` 与 `verifiedAt`）及测试通知 `POST /notifications/test`（5 次/分钟限流）。
- **Halo `2.28.1` 管理端与构建修复（`v1.0.7`–`v1.0.8`）**：按 Halo `2.28.1` OpenAPI 重新生成管理端客户端，适配 Halo `2.28` 设计令牌、FormKit、`<VTag>` / `<InfoTip>` 与角色模板 `description` 注解，修复音源列表请求取消信号传递、开发模式 `META-INF/plugin-components.idx` 同步及增量构建 `plugin.yaml` 版本注入。

## 从 `v1.0.5` 升级

- `/music` 路由、`musicFinder` 方法、文章模板白名单、播放器注入开关、双全局 API 方法和公开 CSS 变量名保持不变。升级后刷新各设备的文章页和音乐页。
- **文章卡片与禁用音乐页安全降级（`CardHeadProcessor`、`card.js`、`card.css`）**：
  - `CardHeadProcessor` 在注入 `card.js` 时新增 `data-music-page-enabled="true|false"` 属性；当站点关闭独立音乐页（`frontstage.pageEnabled=false`）时，`card.js` 保留外部 `http(s)` 原始链接（自动补充 `rel="noopener noreferrer"`），并将站内 `/music...` 卡片标题与失败回退降级为 `<span class="ncm-card__title">`，不再渲染 `.ncm-card__open` 站内详情链接或跳转 `404 /music`（无可用播放器时直接就地提示 `unavailable`）。主题若在 Swup／PJAX 导航中自管 `card.js` 标签，应保留 `data-music-page-enabled` 属性。
  - `card.css` 为新格式文章卡片（`.ncm-card[data-music-card]`）补齐与旧卡片一致的 `@supports (color: color-mix(...))` 自适应底色／边框／阴影、`box-sizing: inherit`、原始加载链接样式，以及 `@media (prefers-color-scheme: dark)` 与 `html.dark`、`html[data-theme='dark']`、`html[data-color-scheme='dark']`、`html[data-ncm-site-color-scheme='dark']`、`body.dark`（及对应 `light`）明暗选择器。主题若有覆盖 `.ncm-card` 的自定义样式，需复核暗色对比度与选择器优先级。
- **`/music` 前台与播放稳定性**：当配置非空 `pageSubtitle` 时，`MusicFrontstageRouter` 自动剥离壳模板原有的 `<meta name="description">`，避免 SSR 输出重复描述标签；补齐 `zh-CN` / `zh-TW` / `en` / `in` / `vi` 精选页签本地化；对齐 Folia 并发起播保护与跨平台／切歌在线歌词候选隔离，修复移动端速记簿长按与按键提示框闪烁。
- **媒体代理与多音源协议加固**：音频长流每 15 秒轮询与可撤销封面二次复核通过 `RequestGuard.refreshCaller` 实时回查 Halo 用户存在性、代次（`ownerKey`）、禁用状态与最新角色权限（保留 PAT 角色交集与超时／空信号保护）；`Range` 与 `Content-Range` 的 `bytes` 单位改为大小写不敏感匹配，避免合法分段请求被误拒 `416` / `502`；五家音源同步修复密钥缓存、尾页补读、错误码分类与编辑器卡片搜索／还原。
- **升级前备份** Halo 数据库，保留原插件和加密密钥。多实例需停止旧版写入并统一升级，再刷新各设备打开的音乐页和文章页。更早版本的暂停预览定位、逐行歌词与资料库迁移见 [v1.0.5](history/1.0.5/contract.md) 与 [v1.0.4](history/1.0.4/contract.md)，回退说明见[构建与发布](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/%E6%9E%84%E5%BB%BA%E4%B8%8E%E5%8F%91%E5%B8%83.md)。

## 升级破坏性变化（从 `v0.1.x` 升级）

- **配置与权限代际隔离**：`settingName` / `configMapName` 切换为 `plugin-ncm-v1-settings` / `plugin-ncm-v1-configmap`（`music.5ee.net/generation: v1`），不自动迁移 `v0.1.x` 设置与绑号；凭据密钥环境变量由 `NCM_SECRET_KEY` 改为 `MUSIC_SECRET_KEYRING` / `MUSIC_SECRET_KEY` / `MUSIC_SECRET_FILE`；RBAC 角色模板变更为 `plugin-music-v1-role-*`。
- **默认收紧策略**：小播放器 `player.enabled` 默认为 `false`（按需开启）；个人绑号、AI 辅助、资料库云同步默认受众均为 `ADMIN_ONLY`。
- **命名与网关变更**：Thymeleaf Finder 由 `ncmFinder` 变更为 `musicFinder`（旧 `ncmFinder` 已移除）；移除旧版 `api.ncm.halo.run` 970 项原始透传接口，同源写校验头由 `X-NCM-Request` 变更为 `X-Music-Request: 1`。

## 路由与模板查询 (`musicFinder`)

- **内置独立音乐页与资源路由（`MusicFrontstageRouter`）**：
  - SPA 页面：`/music`、`/music/`、`/music?view=lyrics`（歌词界面）、`/music/{library|search|explore|settings}`、`/music/r/{ref}`、`/music/{provider}/{track|album|artist|playlist}/{itemId}`（SSR 按后台设置注入标题、去重后的副标题 `description`、Favicon 及 `#halo-music-config` 运行时配置，响应 `Cache-Control: private, no-store`）；兼容时轴歌词 JSON：`/music/lyric/{ref}`（`TRACK` 或 `LYRIC` 的编码引用，云盘曲目使用 `/music/v1/lyrics/{ref}?view=timed`）。
  - 旧版只读兼容（`LegacyNcmCardAdapter`，固定映射 `netease`）：`GET /music/card/{song|playlist|album}/{numericId}`、`GET /music/lyric/{numericId}`、`GET /music/play/{numericId}`（解析成功后 `302` 跳转）；旧分享链接 `GET /music/{song|playlist|album}/{numericId}` 自动 `301` 跳转至 `/music/netease/{track|playlist|album}/{numericId}`。
  - 统一资源编码 `ResourceRef`：无 `=` 填充的严格 Base64URL 二进制编码（解码上限 512 字节，编码最长 683 字符），包含 `kind`、`provider`、`serverId`、`itemId`。类型字节：`TRACK=1`、`ALBUM=2`、`ARTIST=3`、`PLAYLIST=4`、`COVER=5`、`LYRIC=6`、`MEDIA=7`、`CLOUD_TRACK=8`。
- **可用性守卫与 `musicFinder` 方法（`@Finder("musicFinder")`）**：
  - 模板调用前必须判断 `pluginFinder.available('plugin-ncm')`；所有 `trackId` / `playlistId` 一律按字符串传入。
  - 有效只读方法（强制走匿名游客或已发布 Showcase 展柜态，单次超时 6 秒并降级返回空值／空列表）：
    - `musicFinder.providers()`：注册表音源描述符列表，按最近一次异步快照剔除已禁用音源（首次刷新前可能短暂包含未确认项）。
    - `musicFinder.featuredPlaylists()`：已发布跨音源精选歌单（按 `sortOrder` 排序，过滤已删除条目）。
    - `musicFinder.track(providerId, trackId)`：查询单曲详情（`Mono<Track>`）。
    - `musicFinder.playlist(providerId, playlistId, limit)`：查询歌单与曲目列表（`limit` 夹紧至 `1..200`）。
    - `musicFinder.searchTracks(providerId, query, limit)`：公开曲目搜索（`limit` 夹紧至 `1..50`，仅对无需账号搜索的音源生效，且 `v1.0.10` 起遵循 `frontstage.publicSearchAudience`，非 `ALL` 时对游客返回空）。
    - `musicFinder.trackOnServer(providerId, serverId, trackId)` / `musicFinder.playlistOnServer(providerId, serverId, playlistId, limit)`：显式指定 NAS 服务器读取其已发布 Showcase 资源。
    - `musicFinder.trackByRef(encodedRef)` / `musicFinder.playlistByRef(encodedRef, limit)`：按完整编码 `ResourceRef` 读取，`encodedRef` 必须分别对应 `TRACK` / `PLAYLIST` 类型；NAS 引用须带 `serverId` 并由发布范围复核，可直接使用 `featured.encodedRef`。
  - NAS 解析规则：`track` / `playlist` 不传 `serverId` 时，仅在**恰好一个**已发布 Showcase 能唯一确定服务器时自动解析；出现歧义返回空，必须改用 `*OnServer` 或 `*ByRef`。NAS 源在 `searchTracks` 中始终返回空（全库检索只走本人绑定流程，不借展示态开放）。
  - 性能边界：模板必须做判空兜底，禁止在 `th:each` 循环内逐条触发远程 Finder 查询。`v1.0.11` 起以上方法返回的代理封面 URL 均已自动附带同源签名票据。

## 主题小播放器、JS SDK 与 Swup 4 桥接

- **`MiniPlayerHeadProcessor` 分段注入（全资源带 `?v=<version>-<8hex>` SHA-256 指纹）**：
  - `appearance.js` 纳入小播放器资源的联合摘要。主题合并 head 或用 Swup 切页时保留 `?v=` 参数。
  - `frontstage.pageEnabled` 关闭时，`/music` 页面返回 `404`，不注入外观脚本和小播放器资源。开启后注入 `mini-player/appearance.js`（`type="module"`、`data-ncm-appearance-source="true"`）。
  - 仅当 `frontstage.pageEnabled` 与 `player.enabled`（默认关闭）同时为真时，注入 `mini-player/theme.css` 与 `mini-player/index.js`（`type="module"`），同时写入标准属性（`data-position`、`data-position-compact`、`data-show-vinyl`、`data-auto-play`、`data-resume`、`data-brand-title`）与 `v0.1.x` 兼容属性（`data-ncm-mini-player="true"`、`data-ncm-floating`、`data-ncm-autoplay-on-entry`、`data-ncm-resume`、`data-ncm-position-wide`、`data-ncm-position-compact`）。
  - `pluginFinder.available('plugin-ncm')` 只反映插件可用性。主题自绘控件应先检查 `window.MusicPlayer` 或 `window.NcmThemePlayer`，尚未就绪时监听 `ncm:theme-player-ready`。缺少播放器时隐藏或禁用控件，独立页关闭时也要隐藏音乐页入口。
- **挂载槽位与主题让位协议**：
  - 默认自动向 `document.body` 挂载带 `data-floating` 的 Shadow DOM `<ncm-mini-player>`（支持拖拽、方向键微调与避让浮层），按需以 `<dialog data-ncm-folia-view><iframe>` 承载音频管线。
  - **显式内联槽**：放置 `<ncm-mini-player th:if="${pluginFinder.available('plugin-ncm')}"></ncm-mini-player>`（无 `data-floating`）时以 `44×44px` 行内嵌入并取消默认悬浮实例，多余实例自动带 `data-duplicate` 隐藏。
  - **主题自绘接管**：页面输出 `[data-ncm-floating-owner="theme"]` 让出默认悬浮黑胶；自定义控件容器标记 `[data-ncm-player-controls]` 可防止点击时误收起面板。
- **双全局 JS API（就绪事件 `window` 派发 `ncm:theme-player-ready`）**：
  - **`window.MusicPlayer`（推荐）**：`playTrack(ref, meta?)`、`playQueue(items, startIndex?)`、`playPlaylist(playlistRef, startIndex?)`、`toggle()`、`pause()`、`next()`、`prev()`、`seek(seconds)`、`setVolume(0..1)`、`setLoopMode('off'|'all'|'one')`、`setExpanded(boolean)`、`clear()`、`getState()`、`subscribe(listener)`（返回退订函数）。
  - **`window.NcmThemePlayer`（`v0.1.x` 兼容桥，`version: 1`）**：保留 12 项控制接口 `getSnapshot()`、`subscribe(listener)`、`play()`、`toggle()`、`step(-1|1)`、`seek(seconds)`、`prepare()`、`getQueue()`、`playAt(index)`、`setVolume(0..1)`、`setLoopMode('off'|'all'|'one')`、`setLiked(boolean)`，以及 `showFloating`、`playingElsewhere`、`needsUserGesture`、`bindingRequired`、`queueRevision` 等状态位。
  - `MusicPlayer.subscribe` 只通知后续变化，初值读 `getState()`。`NcmThemePlayer.subscribe` 会立即传入首份快照。替换主题组件时退订并移除待触发的就绪监听，保留页面级播放器。
  - **暂停预览与定位** 同标签页刷新后，暂停预览可显示进度、音量与循环模式，此时 `NcmThemePlayer` 的 `canSeek`、`canSetVolume`、`canSetLoopMode` 均为 `false`。用户主动展开队列时可调用 `prepare()`，处理加载失败并按最新快照启用控件。队列就绪且允许定位后，在暂停状态下调用两个主题接口的 `seek(seconds)` 都不会起播。尚未取得播放地址的曲目会等到用户点播放再请求地址。完整音乐页有自己的点击跳转行为。
  - `v1.0.4` 起内置 `MusicPlayer.playTrack`、`playQueue`、`playPlaylist` 从 `Promise<void>` 改为 `Promise<'success' | 'cancelled' | 'error'>`。`success` 表示命令完成，实际出声还取决于音频加载和浏览器策略。`cancelled` 静默处理。`error` 时可读 `getState().failureReason`（`auth-required`、`unavailable`、`rate-limited`、`network` 或 `unknown`）。旧主题实现可能返回 `void`，不要据此判为失败。
  - `playPlaylist(ref, startIndex)` 的起始索引从 0 开始。歌单分页使用 `GET /music/v1/catalog/{ref}`。读到目标曲目就起播，按 `nextOffset` 在后台追加后续页（最多 101 页，偏移量上限 10,000）。通过 `subscribe` 观察队列增长，按位置区分重复曲目。手动改队列会停止追加，后续页失败时保留已加载的曲目。
- **Swup 4 共用音频引擎与多标签页协同**：
  - **`SwupHeadPlugin` `persistTags` 约束**：使用 `SwupHeadPlugin` 管理 `<head>` 标签切换时，必须将 `mini-player/theme.css` 及首次加载的 `appearance.js`、`mini-player/index.js`、`card.js` 纳入 `persistTags`；否则软路由切页时插件样式可能被误移除、或模块脚本被卸载重跑导致小播放器样式丢失、明暗同步中断或文章卡片无法扫描。
  - 主题初始化 Swup 后派发 `document.dispatchEvent(new CustomEvent('ncm:swup-ready', { detail: swup }))`，并监听 `ncm:request-swup` 重发；同时 `index.ts` 监听 `swup:page:view` 重新同步主题接管槽位。
  - 宿主页与新建的同源播放帧可在 5 秒内复用一次 `/music/v1/providers` 响应。过期或身份不匹配时重新请求。主题无需自行缓存音源列表。
  - 隐藏的同源播放帧先启动音频，首次打开音乐弹窗时才挂载完整界面。`setExpanded` 只同步展开标记，打开音乐页请导航到 `/music`。首次等待播放帧最多 25 秒，加载失败后可手动重试。界面模块失败时保留音频和队列，避免重新创建播放器。
  - `FoliaPlayer.attachSwup` 识别音乐路由且目标文档含 `#halo-music-config` 时令 `visit.containers = []` 并置 `visit.meta.ncmMusic = true`，仅打开 `<dialog data-ncm-folia-view>`；返回博客仅关闭弹窗而不销毁 `<iframe>`。主题若有自定义容器清理钩子，**必须在 `visit.meta.ncmMusic === true` 时跳过销毁**。
  - 另一标签正在播放时按 `playingElsewhere`、`canToggle` 禁用播放控件。原标签暂停、结束或离开并释放播放权后，允许手动起播。浏览器前进或后退恢复页面时重新读取状态，避免自动抢播。
  - 跨页存储与广播键：`halo_music_shared_playback_v1`（共享队列，上限 300 首并按已启用音源 `scopeTag` 校验）、`halo-music-audio-owner-v1`（独占音频锁）、`halo-music-auth-change-v1` 与 `halo_music_last_owner_v1`（切号／登出即时清理）。
  - 同一标签页的队列快照有效期为 1 小时。暂停换页后保留曲目位置和进度，关闭 `resumeAcrossPages` 时忽略旧快照。云盘与同 ID 公开曲目分开缓存，恢复私有曲目时复核音源和绑定。

## 文章卡片、CSS 变量与明暗配色

- **文章音乐卡片（`CardHeadProcessor` + `card.js` + `card.css`）**：
  - `CardHeadProcessor` 仅在 `_templateId` 为 `post`、`page`、`single-page`、`single_page`、`singlePage`、`singlepage` 时注入 `card.css` 与 `card.js`（带 `defer`、`data-music-card-api="/music/v1/cards/"`、`data-legacy-card-api="/music/card/"`，以及 `v1.0.6` 新增的 `data-music-page-enabled="true|false"`）。
  - **新旧 DOM 协议**：新版编辑器输出 `<div class="music-card" data-music-card="" data-ref="<ResourceRef>" data-provider="<providerId>">`，由 `card.js` 请求 `GET /music/v1/cards/{ref}`；旧版 `<div class="ncm-card" data-ncm-card data-type="song|playlist|album" data-id="数字ID">` 请求 `GET /music/card/{type}/{id}`。
  - **播放与禁用音乐页回退**：歌单标题区的播放按钮优先调用 `playPlaylist(ref, 0)`。卡片 `tracks` 仅供预览，最多显示 5 行。带 `ref` 的曲目行是原生按钮，可用 Tab 聚焦、Enter 或空格播放单曲，优先调用 `playTrack`。仅有 `playQueue` 时传预览队列或选中单曲，预览不完整时标注首数。`v1.0.6` 起，当 `data-music-page-enabled="false"` 时，站内标题与禁用回退均渲染为 `<span class="ncm-card__title">`（保留外部 `http(s)` 链接并附 `rel="noopener noreferrer"`），缺少可用播放方法时就地展示 `unavailable` 状态而不跳转 `/music`。
  - **加载与播放失败**：卡片取数失败保留原链接（禁用音乐页时站内回退降级为文本）并标记 `data-music-card-state="error"`。渲染成功后标记 `.ncm-card.is-ready` 和 `data-music-card-state="ready"`。起播失败在 `.ncm-card__feedback[role="status"]` 内提供重试按钮（以及存在有效目标地址时的详情／登录入口，需绑定时指向 `/uc/music?provider=<音源ID>`）。取消或被新选择替换时不报错。
  - **Swup 换页**：从非文章页首次进入时也要确保载入 `card.js`（含 `data-music-page-enabled`）与 `card.css`。替换文章 DOM 后确保 `document` 收到 `swup:page:view`，仅当导航框架未派发时补发。再次执行脚本会调用 `window.__haloMusicCard()` 扫描新旧标记，同一节点只初始化一次。同轮扫描中相同 URL 共用一次请求，重复派发事件不会重试已取数失败的原节点。
  - **云盘与 NAS 卡片**：`GET /music/v1/cards/{ref}` 对本人云盘与 NAS 卡片按当前查看者绑定加载（个人响应 `private, no-store`），游客仅可读已发布 NAS Showcase 范围；`CLOUD_TRACK` 卡片引用须原样保留 `encodedRef` 与 `opaqueIds.haloBindingId`，主题不得自行拆解、重编码或按公开 `TRACK` 处理。
- **公开 CSS 变量**：
  - 小播放器（`ncm-mini-player` 或 `:root`，Shadow DOM 仅认暴露变量）：`--ncm-player-accent`（默认 `#395f91` / dark `#acc9fc`）、`--ncm-player-glass-tint`、`--ncm-player-z-index`（默认 `20`）、`--ncm-player-right`（默认 `23px`）、`--ncm-player-bottom`（默认 `22px`）、`--ncm-player-color-scheme`。
  - 新旧文章卡片（`:is(.ncm-card, .music-card)[data-music-card]`、`.ncm-card[data-ncm-card]`）：`--ncm-card-accent`、`--ncm-card-bg`、`--ncm-card-text`、`--ncm-card-muted`、`--ncm-card-line`、`--ncm-card-hover`、`--ncm-card-radius`、`--ncm-card-shadow`、`--ncm-card-cover`。
  - `card.css` 已对 `:is(.ncm-card, .music-card)[data-music-card]` 与 `.ncm-card[data-ncm-card]` 统一应用 `color-mix` 自适应底色／阴影及亮暗主色（dark `#f05a5a` / light `#ec4141`，识别 `html.dark`、`html[data-theme='dark']`、`html[data-color-scheme='dark']`、`html[data-ncm-site-color-scheme='dark']`、`body.dark` 等）。升级时核对原主题补丁的优先级，保留键盘焦点样式；`v1.0.10` 已彻底移除废弃的 `.ncm-pc__*` 规则。
  - 小播放器与新旧卡片将悬停反馈限定在 `@media (hover: hover)`。启用 `prefers-reduced-motion: reduce` 时停用唱片旋转和按钮缩放，保留按压底色与键盘焦点。自绘控件及主题覆盖样式需单独遵循该偏好。
- **6 级明暗模式探测（`appearance.ts` + `theme.css`）**：
  - 优先级：① `--ncm-player-color-scheme` → ② `html/body[data-color-scheme]` → ③ `html/body` 的 `.dark`/`.light`/`color-scheme-*` 类 → ④ `html/body[data-theme="light|dark"]` → ⑤ 继承 CSS `color-scheme` → ⑥ 曾移除 `.dark` 则判 `light`，否则读 `prefers-color-scheme`。
  - 实时写入 `html[data-ncm-site-color-scheme]` 并通过 `halo_music_site_scheme_v1` / `halo-music-site-scheme-v1` 同步至 `<dialog data-ncm-folia-view>` 与 `/music` 独立页。

## HTTP 接口与权限边界

- **前台产品 API（`/music/v1/**`，OpenAPI `musicApis` 分组，未命中一律返回 JSON `404`）**：
  - `GET /music/v1/providers`、`GET /music/v1/featured`、`GET /music/v1/explore/{provider}`、`GET /music/v1/search/{provider}`、`GET /music/v1/suggest/{provider}`、`GET /music/v1/catalog/{ref}`（含 `X-Music-Access-Scope: public | private` 头）、`GET /music/v1/play/{ref}`、`GET /music/v1/lyrics/{ref}`（支持 `?view=timed`）、`GET /music/v1/media/{ref}?ticket=...`（受签票据流媒体／图片代理，可附 `renewCover=1` 续签封面；`v1.0.6` 对大小写 `Range` / `Content-Range` `bytes` 单位兼容并在音频长流每 15 秒及可撤销封面代理时实时回查 Halo 用户状态与角色）、`GET /music/v1/cards/{ref}`。
  - **逐行歌词** `GET /music/v1/lyrics/{ref}?view=timed` 返回 `instrumental`、`formats` 和按时间升序排列的 `lines`。用播放进度（秒）乘 1000 对照 `lines[].t`（毫秒），展示 `lines[].text`。优先取 `lrc`，缺少时取 `enhanced-lrc`，若未得到有效行则按 `yrc`、`qrc`、`krc` 顺序取首个能生成时间轴的格式。`formats` 保留原始主轨，避免重复拼接。空行列表或 `502` 时保留播放控件，仅凭 `instrumental: true` 标记纯音乐。切歌、切平台或切换账号时丢弃旧请求结果与候选预览。
  - **扩展只读路由**：`GET /music/v1/explore/{provider}/{view}`（`view` 为 `feed`、`section`、`charts`、`category-playlists`，其中 `feed` / `section` 使用 `cursor` 续页）、`GET /music/v1/catalog/{ref}/{view}`（`view=tracks` 支持 `ALBUM` / `ARTIST` 分页，`view=albums` 仅 `ARTIST`，`offset` 取 0 至 10,000，`limit` 取 1 至 200，优先按响应 `nextOffset` 续读）、`GET /music/v1/tracks/{provider}?id=...`（`TRACK_DETAILS` 批量，最多 50 项，保留顺序、重复与 `null` 占位，NAS 可附 `serverId`）、`GET /music/v1/tracks/{ref}/{view}`（`replacement`、`catalog-refs`、`lyric-alias`、`chorus` 等，要求 `TRACK` 引用）、`GET /music/v1/hot-keywords/{provider}`（需 `SEARCH_HOT_KEYWORDS`，当前无音源声明，固定 `404 unsupported_operation`，仅保留兼容路由）。
  - **私有云盘曲目（`CLOUD_TRACK`）**：经 `catalog` / `play` / `lyrics` / `media` 读取，只用本人有效绑定并按源核对云盘归属，响应 `private, no-store`；可附当前 `expectedBindingId`，必要时附 `X-Music-Expected-Owner`。当前网易云与酷狗声明私有云盘能力，QQ 云盘返回已匹配的公开 `TRACK`。
  - Folia 跨源自动匹配歌词默认优先可用在线音源，并跳过 `availabilityHint: TAKEN_DOWN` 的候选。手动搜索仍可显示这些结果，主题无需重复发起跨源搜索。
  - 酷狗云盘上游音频返回 `403` 或 `410` 时，本次取件失败，插件只清除本次命中的缓存地址。下一次通过授权的 Range 请求重新取链，主题无需缓存临时地址。
  - **音源与播放策略** 音源列表可返回 `trackDelivery`（`DIRECT` 或 `PROXY`）、`cloudTrackDelivery` 和 `cloudPlaybackEnabled`。字段缺失时不要从封面代理推断音频路径，单曲以 `GET /music/v1/play/{ref}` 的 `deliveryType`（`direct` 或 `proxy`）为准。即使声明 `CLOUD_PLAYBACK`，网易云和酷狗仍可单独关闭云盘播放。有效绑定调用时返回 `403 cloud_playback_disabled`，浏览、歌词和普通曲目播放不受影响。
- **公开与配置同步／可选 AI API（`/apis/api.music.5ee.net/v1alpha1/**`）**：
  - 浏览器会话写请求（`PUT`、`POST`、`DELETE`）需同源并携带 `X-Music-Request: 1`。个人配置和资料库支持可选 `X-Music-Expected-Owner` 会话一致头，切号时返回 `401 auth_expired`。
  - 端点：`GET /branding`（`v1.0.10` 起返回可选 `darkIcon` 字段，源自站点 `basic.darkLogo` 且与 `pageIcon` 不同时生效；`v1.0.11` 起 `GET /branding`、`/providers`、`/config-defaults` 均接入按 IP 公开限流）、`GET /providers`、`GET /config-defaults?client=<id>`、`PUT /config-defaults/{client}`（`v1.0.10` 起对齐 `role-templates.yaml` 可委派 RBAC `plugin-music-v1-role-manage-providers` 或超级管理员）、`POST /config-defaults/{client}/rollback`（同上可委派 RBAC）、`GET|PUT|DELETE /my-configs/{client}`（`config` 上限 64 KiB，完整写入请求体上限 65 KiB）、`POST /link-resolve`（`v1.0.10` 起请求体上限 16 KiB）、`GET /ai-status`、`POST /ai-themes`、`POST /ai-segmentations`。
  - `PUT /config-defaults/{client}` 和 `PUT /my-configs/{client}` 请求体必填非负整数 `expectedRevision` 与对象 `config`，首次保存传 `0`。个人配置清除后读取到空配置和 `revision: 0`，重新保存后沿用响应中的实际修订号。
  - 偏好同步按 `ownerKey` 保留关闭同步期间的草稿。离线重启后先核对草稿原始修订号和云端 `revision`。读取失败或缺号时保留草稿并暂停上传，不能假设为 `0`。其他设备已修改或清空偏好、草稿无有效基线时，需用户确认使用本机或云端设置。
  - `DELETE /my-configs/{client}` 和 `POST /config-defaults/{client}/rollback` 必须携带 `X-Music-Expected-Revision`，值取自用户确认时看到的对应配置 `revision`。缺失、重复或格式错误返回 `400`，版本冲突返回 `409`，需重读并重新确认。
- **个人中心与资料库（`/apis/uc.api.music.5ee.net/v1alpha1/**`）**：
  - 个人绑定与曲库：`/providers/{p}/servers/list`、`/providers/{p}/binding/{status|start|poll|confirm|cancel|unbind|risk-ack|reset-device}`、`/providers/{p}/me/{view|action}`、`/library/status/me`、`/library/{manifest|playlists/{id}|scratchpad|notes/{shard}}/doc`（`Cache-Control: private, no-store`，写上限 200 KiB，支持自清豁免）。
  - **网易云 Cookie 导入与免解绑更新（`v1.0.8`–`v1.0.9`）**：`flowId=cookie`（`kind=COOKIE`）经 `risk-ack` 取得一次性令牌后调用 `start`（首次或失效重连仅传 `flowId`；对 `ACTIVE` 绑定免解绑更新时在 `start` 顶层另传 `expectedBindingId`，仅接受 `kind=REBIND` 预留），核对 `immediateConfirmReady=true` 后直接向 `confirm` 提交 `opId`、`riskToken` 与 `input.cookie`（两次均带 `X-Music-Expected-Owner`，无需轮询）。仅接受单行可打印 ASCII 的 `MUSIC_U`（必填）与 `__csrf`（可选），总长 `<=8192`、单值 `<=4096`；格式错误返回 `400 invalid_argument`，登录失效返回 `403 rebind_required`，限流返回 `429 rate_limited`，账号不符/目标变化/已有占位返回 `409 conflict`。原 `opId` 重试 `confirm` 仅返回该操作创建的当前绑定（被替换返回 `409 conflict`，已解绑或过期返回 `410 gone`）。
  - 绑定轮询为 `GET /providers/{p}/binding/poll?opId=...`。`GET /providers/{p}/binding/status` 默认读本地摘要，同源请求可附 `refreshProfile=true` 核对资料；客户端须先检查 `denied`、`bound` 与 `binding.status`（恢复中、已解绑、受限或已失效均不可提示验证成功），`profileUnavailable: true` 表示暂时无法核对并可能仍返回旧昵称和头像。`/providers/{p}/me/{action}` 注册了 `POST`、`PUT`、`DELETE`，按具体操作选择。
  - 每份文档 PUT 使用自身的 `expectedRevision`，新文档传 `0`。排序与标签先读清单，再用清单的 `revision` 更新。歌单、速记簿和笔记分片还应提交同步基线的 `expectedGeneration`。仅第 0 代兼容省略，清空后省略或沿用旧代号会返回 `409`，须保留本机待同步内容并暂停上传。
  - 四类文档的 DELETE 请求同样要求 `X-Music-Expected-Revision`。单份用文档修订号，`DELETE /library/manifest/doc` 会清空整库并暂停备份，用确认时的 `manifestRevision`。冲突时禁止自动换号重删。
  - `GET /library/status/me` 返回 `clearing: true` 时停止常规读写。`cleared: true` 时保持暂停，经用户确认后才可 `PUT /library/manifest/doc`，传最新 `manifestRevision` 作为 `expectedRevision`，同时传 `resumeAfterClear: true` 和空的 `playlists`、`tags` 数组。恢复后使用响应的 `generation`。详见[配置同步与恢复协议](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/%E9%85%8D%E7%BD%AE%E5%90%8C%E6%AD%A5%E5%BF%AB%E9%80%9F%E6%8E%A5%E5%85%A5.md)。
- **管理端（`/apis/console.api.music.5ee.net/v1alpha1/**`）**：
  - `GET /traffic/summary` 需登录并具备 `traffic/summary` 的 `get` 权限。统计站点转发的音频、云盘与封面正文，直连流量不计。`PUT /providers/{p}/policy` 可用 `cloudPlaybackEnabled` 和 `expectedPoolVersion` 单独切换云盘播放策略。
  - `POST /providers/{p}/accounts/verify` 对指定单条绑定执行立即验活（10 次/分钟限流，不回传明文凭据），`GET /providers/{p}/accounts` 同步返回 `authFlowId` 与 `verifiedAt`；`POST /notifications/test` 仅向当前管理员本人发送测试通知（5 次/分钟限流）。全 5 个音源接入 Halo 原生通知事件 `plugin-ncm-binding-expired`，默认开启失效通知、默认关闭后台自动巡检（`backgroundProbeIntervalHours=0`）。匿名主题脚本不得直接调用 UC 或 Console 接口。

## 验证边界

本次只核对固定源码和发行说明，未执行站点实测。升级时按以下场景回归。

1. 分别禁用插件、关闭独立页（重点验证文章页新旧卡片不产生 `404 /music` 跳转且外部 `http(s)` 链接保留）或仅关闭播放器，核对入口、脚本注入和自绘控件降级。验证 `musicFinder` 空值、超时、音源启停快照及 NAS 同 ID 多服务器歧义。
2. 核对悬浮、内联和主题接管互斥，双全局 API 就绪与明暗切换。检查 `/music` SSR 无重复 `<meta name="description">` 及英文等界面精选页签文案。Swup 进出 `/music` 时保留音频 iframe，暂停后检查重复曲目的位置，关闭续播后检查旧预览已消失。
3. 从非文章页连续切换到新旧卡片文章，检查加载次数、明暗模式（`data-music-card` 的 `color-mix` 与暗色变量）、键盘焦点、整单与预览回退。长歌单从非首屏曲目起播，再切歌、暂停、模拟后续页失败，核对取消静默和失败重试。打开减少动态效果，检查触屏按压反馈和 Tab 焦点。
4. 验证云盘与公开同 ID 曲目隔离、云盘播放关闭、NAS 游客降级及被禁用／撤权用户在媒体长流期间的断流与封面复核保护。自定义同步客户端还需覆盖缺少修订号、版本冲突、清空暂停、跨代写入和确认恢复。
5. 暂停后拖动进度并刷新，检查预览值和禁用状态，再准备队列、手动播放。两标签同时起播时只留一处音频，暂停后在另一页手动接续。弱网下分别检查播放帧重试和首次展开时的界面加载失败。
6. 核对增强 LRC、仅有 YRC、整秒 `[00:01]`／双括号 `[[00:01]]`／重复前导时间戳 LRC、OpenSubsonic 时间偏移、飞牛 `lyrics`、切平台／切歌候选隔离及读取失败时的歌词显示；核对 `musicFinder` 在 NAS Showcase 下返回的代理封面签名票据可正常加载、公开接口 `/branding`／`/providers`／`/config-defaults` 按 IP 限流生效，以及 Folia Web 在 Emoji／扩展汉字曲目标题下的占位封面不触发 `URIError` 白屏。离线重开后模拟另一设备已清空偏好，确认未自动覆盖云端。

## 固定来源

- [`v1.0.13` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.13)、[`v1.0.12...v1.0.13` 源码差异](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.12...v1.0.13)、[`v1.0.12` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.12)、[`v1.0.11` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.11)、[`v1.0.10...v1.0.12` 源码差异](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.10...v1.0.12)、[`v1.0.10` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.10)、[`v1.0.9...v1.0.10` 源码差异](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.9...v1.0.10)、[`v1.0.9` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.9)、[`v1.0.8` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.8)、[`v1.0.7` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.7)、[`v1.0.6...v1.0.9` 源码差异](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.6...v1.0.9)
- [开发与接口（`v1.0.13`）](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md)、[站点管理（`v1.0.13`）](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/%E7%AB%99%E7%82%B9%E7%AE%A1%E7%90%86.md)、[站点小播放器接入（`v1.0.13`）](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/%E7%AB%99%E7%82%B9%E5%B0%8F%E6%92%AD%E6%94%BE%E5%99%A8%E6%8E%A5%E5%85%A5.md)
- [插件清单 `plugin.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/plugin.yaml)、[设置清单 `settings.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/extensions/settings.yaml)、[通知模板 `notification-templates.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/extensions/notification-templates.yaml)
- [`MusicFinder.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicFinder.java)、[`MusicFrontstageRouter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicFrontstageRouter.java)、[`MusicSettings.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicSettings.java)、[`MusicHeadProcessors.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicHeadProcessors.java)、[`LegacyNcmCardAdapter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/legacy/LegacyNcmCardAdapter.java)
- [`MusicPublicEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicPublicEndpoint.java)、[`MusicUcEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicUcEndpoint.java)、[`MusicConsoleEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicConsoleEndpoint.java)、[`BindingNotificationService.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/BindingNotificationService.java)、[`BindingProfileService.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/BindingProfileService.java)
- [Cookie 登录适配 `haloCookieLogin.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloCookieLogin.ts)、[播放列表分页与追加](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloPlaylistPlayback.ts)、[音源能力与策略](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MusicAccessService.java)、[修订号请求头](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/HttpSupport.java)、[资料库版本校验](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/UserLibraryService.java)
- [`foliaPlayer.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/mini-player/foliaPlayer.ts)、[`index.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/mini-player/index.ts)、[`appearance.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/mini-player/appearance.ts)、[`player.css`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/mini-player/player.css)、[`card.js`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/static/card.js)、[`card.css`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/resources/static/card.css)
- [`haloSiteTheme.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloSiteTheme.ts)、[`haloAuthRevocation.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloAuthRevocation.ts)、[`haloMusicAi.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloMusicAi.ts)
- [暂停定位](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloEmbeddedPlayback.ts)、[播放权交接](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/frontstage/folia/adapter/haloAudioOwnership.ts)、[身份刷新与媒体代理](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/RequestGuard.java)、[`MediaProxyHandler.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/app/MediaProxyHandler.java)、[`MediaProxyValidator.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/core/media/MediaProxyValidator.java)、[`SafeNetworkGuard.java`](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/src/main/java/cn/sky/music/core/security/SafeNetworkGuard.java)
- [Folia-Web 适配验收（`v1.0.13`）](https://github.com/sky121666/halo-plugin-ncm/blob/77131e2e4f0eb8a2b162accfda9a44c7ac0484f1/docs/Folia-Web-%E9%80%82%E9%85%8D%E9%AA%8C%E6%94%B6.md)、[Halo 应用市场 `app-lsaaxitg`](https://www.halo.run/store/apps/app-lsaaxitg)
