# plugin-ncm Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录基于 `v1.0.2` 固定源码与发行差异审查。`v1.0.1` 旧基线见 [history/1.0.1/contract.md](history/1.0.1/contract.md)，更早的 `v1.0.0` 见 [history/1.0.0/contract.md](history/1.0.0/contract.md)。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-ncm` |
| Documentation baseline | `1.0.2` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | `v1.0.2` / `ec21c4672b6995f91bd5691d64b667ed498d8ab8`，2026-12-12 核对固定 `plugin.yaml`、发行说明及 `v1.0.1...v1.0.2` 源码差异 |
| Skill policy | `report-only` |

Canonical runtime plugin ID 为 `plugin-ncm`；仓库名 `halo-plugin-ncm` 与应用市场 `app-lsaaxitg` 仅用于检索定位。支持 5 音源（`netease`、`qq`、`kugou`、`subsonic`、`fnmusic`），可选依赖 `ai-foundation: ">=1.4.0 & <2.0.0"`（未安装时 AI 接口静默降级 `503`）。

## `v1.0.2` 发行变化

- **Finder 新增 NAS 与完整引用读取方法**：`trackOnServer(providerId, serverId, trackId)`、`playlistOnServer(providerId, serverId, playlistId, limit)`、`trackByRef(encodedRef)`、`playlistByRef(encodedRef, limit)`。旧 `track` / `playlist` 对 NAS 源只在**已发布且启用 Showcase** 能唯一确定 `serverId` 时解析，同一歌单 ID 出现在多个服务器时一律返回空，不猜测服务器；固定上游源（网易云、QQ、酷狗）语义不变。
- **Finder 可见性语义收紧**：`providers()` 按 `ProviderAccountPool` 非阻塞异步快照过滤已禁用音源（首次刷新完成前按注册表显示，刷新窗口约 30 秒、失败 5 秒后重试）；`featuredPlaylists()` 过滤已删除条目。模板必须容忍空列表。
- **只读 REST 新增 5 条路由**（原有路由未移除、未改名）：`GET /music/v1/explore/{provider}/{view}`（`feed`、`section`、`charts`、`category-playlists`）、`GET /music/v1/hot-keywords/{provider}`（当前无音源声明，固定 `404 unsupported_operation`）、`GET /music/v1/catalog/{ref}/{view}`（`tracks` 用于专辑／歌手分页、`albums` 用于歌手专辑分页，优先用 `nextOffset` 续读）、`GET /music/v1/tracks/{provider}?id=...&id=...`（`TRACK_DETAILS` 批量，最多 50 项，保留顺序、重复与 `null` 占位）、`GET /music/v1/tracks/{ref}/{view}`（`replacement`、`catalog-refs`、`lyric-alias`、`chorus` 等逐项富化）。
- **新增资源类型 `CLOUD_TRACK`**：`ResourceRef` 类型字节 `8`（`"cloud-track"`）。私有云盘曲目经 `GET /music/v1/catalog/{ref}`、`/play/{ref}`、`/lyrics/{ref}`、`/media/{ref}` 读取，分别要求 `CLOUD_TRACK_DETAIL`、`CLOUD_PLAYBACK`、`CLOUD_LYRICS` 与可撤销 `MEDIA` 票据，响应为本人私有缓存；主题必须原样保留 `encodedRef` 与 `opaqueIds.haloBindingId`，不得把云盘曲目按普通公开 `TRACK` 处理。
- **卡片与封面票据**：`GET /music/v1/cards/{ref}` 对本人云盘与 NAS 卡片按当前查看者绑定读取（个人响应 `private, no-store`），游客只读已发布 NAS Showcase 范围；旧网易云卡片继续返回历史字段与按需播放地址；`GET /music/v1/media/{ref}?ticket=...` 支持 `renewCover=1` 重新核验并续签封面。
- **主题侧无破坏性变化**：`/music` SPA 入口与旧兼容路由、`MusicHeadProcessors` 注入属性、公开 CSS 变量、`card.js` / `card.css`、`appearance.ts`、`window.MusicPlayer` / `window.NcmThemePlayer` 接口均未改动；`plugin.yaml` 与 `requires: ">=2.27.0"` 保持 `v1.0.1` 原样，上游声明可从 `v1.0.x` 直接升级。[版本对比](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.1...v1.0.2) · [发行说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.2)

## `v1.0.1` 发行变化

- Halo 模式下的 `/music`「选项 → 帮助」保留 GitHub Issues，新增「安装与更新」入口，指向 Halo 官方应用市场。原 Folia 的 QQ 交流群、Discord、「遇到问题？」和桌面版更新日志卡片在 Halo 模式下隐藏，启动时也跳过桌面版更新日志弹窗。[帮助页组件](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/frontstage/folia/adapter/HaloHelpAbout.tsx) · [Folia 补丁](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/frontstage/folia/upstream.patch)
- 主题可沿用 `v1.0.0` 的路由、模板与 Head 注入、`musicFinder`、CSS 变量、播放器 JS SDK 和 REST API。上游支持从 `v1.0.0` 直接升级。[版本对比](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.0...v1.0.1) · [发行说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.1)

## 升级破坏性变化（从 `v0.1.x` 升级）

- **配置与权限代际隔离**：`settingName` / `configMapName` 切换为 `plugin-ncm-v1-settings` / `plugin-ncm-v1-configmap`（`music.5ee.net/generation: v1`），不自动迁移 `v0.1.x` 设置与绑号；凭据密钥环境变量由 `NCM_SECRET_KEY` 改为 `MUSIC_SECRET_KEYRING` / `MUSIC_SECRET_KEY` / `MUSIC_SECRET_FILE`；RBAC 角色模板变更为 `plugin-music-v1-role-*`。
- **默认收紧策略**：小播放器 `player.enabled` 默认为 `false`（按需开启）；个人绑号、AI 辅助、资料库云同步默认受众均为 `ADMIN_ONLY`。
- **命名与网关变更**：Thymeleaf Finder 由 `ncmFinder` 变更为 `musicFinder`（旧 `ncmFinder` 已移除）；移除旧版 `api.ncm.halo.run` 970 项原始透传接口，同源写校验头由 `X-NCM-Request` 变更为 `X-Music-Request: 1`。

## 路由与模板查询 (`musicFinder`)

- **内置独立音乐页与资源路由（`MusicFrontstageRouter`）**：
  - SPA 页面：`/music`、`/music/`、`/music/{library|search|explore|settings}`、`/music/r/{ref}`、`/music/{provider}/{track|album|artist|playlist}/{itemId}`（SSR 按后台设置注入标题、副标题、Favicon 及 `#halo-music-config` 运行时配置，响应 `Cache-Control: private, no-store`）；兼容时轴歌词 JSON：`/music/lyric/{ref}`（非纯数字 Base64URL `ResourceRef`）。
  - 旧版只读兼容（`LegacyNcmCardAdapter`，固定映射 `netease`）：`GET /music/card/{song|playlist|album}/{numericId}`、`GET /music/lyric/{numericId}`；旧分享链接 `GET /music/{song|playlist|album}/{numericId}` 自动 `301` 跳转至 `/music/netease/{track|playlist|album}/{numericId}`。
  - 统一资源编码 `ResourceRef`：无 `=` 填充的严格 Base64URL 二进制编码（解码上限 512 字节，编码最长 683 字符），包含 `kind`、`provider`、`serverId`、`itemId`。类型字节：`TRACK=1`、`ALBUM=2`、`ARTIST=3`、`PLAYLIST=4`、`COVER=5`、`LYRIC=6`、`MEDIA=7`、`CLOUD_TRACK=8`。
- **可用性守卫与 `musicFinder` 方法（`@Finder("musicFinder")`）**：
  - 模板调用前必须判断 `pluginFinder.available('plugin-ncm')`；所有 `trackId` / `playlistId` 一律按字符串传入。
  - 有效只读方法（强制走匿名游客或已发布 Showcase 展柜态，单次超时 6 秒并降级返回空值／空列表）：
    - `musicFinder.providers()`：注册表音源描述符列表，按最近一次异步快照剔除已禁用音源（首次刷新前可能短暂包含未确认项）。
    - `musicFinder.featuredPlaylists()`：已发布跨音源精选歌单（按 `sortOrder` 排序，过滤已删除条目）。
    - `musicFinder.track(providerId, trackId)`：查询单曲详情（`Mono<Track>`）。
    - `musicFinder.playlist(providerId, playlistId, limit)`：查询歌单与曲目列表（`limit` 夹紧至 `1..200`）。
    - `musicFinder.searchTracks(providerId, query, limit)`：公开曲目搜索（`limit` 夹紧至 `1..50`，仅对无需账号搜索的音源生效）。
    - `musicFinder.trackOnServer(providerId, serverId, trackId)` / `musicFinder.playlistOnServer(providerId, serverId, playlistId, limit)`：显式指定 NAS 服务器读取其已发布 Showcase 资源。
    - `musicFinder.trackByRef(encodedRef)` / `musicFinder.playlistByRef(encodedRef, limit)`：按完整编码 `ResourceRef` 读取，`encodedRef` 必须分别对应 `TRACK` / `PLAYLIST` 类型；NAS 引用须带 `serverId` 并由发布范围复核，可直接使用 `featured.encodedRef`。
  - NAS 解析规则：`track` / `playlist` 不传 `serverId` 时，仅在**恰好一个**已发布 Showcase 能唯一确定服务器时自动解析；出现歧义返回空，必须改用 `*OnServer` 或 `*ByRef`。NAS 源在 `searchTracks` 中始终返回空（全库检索只走本人绑定流程，不借展示态开放）。
  - 性能边界：模板必须做判空兜底，禁止在 `th:each` 循环内逐条触发远程 Finder 查询。

## 主题小播放器、JS SDK 与 Swup 4 桥接

- **`MiniPlayerHeadProcessor` 分段注入（全资源带 `?v=<version>-<8hex>` SHA-256 指纹）**：
  - 只要 `frontstage.pageEnabled` 为真，注入 `mini-player/appearance.js`（`type="module"`、`data-ncm-appearance-source="true"`），用于 6 级主题亮暗色探测与跨页广播。
  - 只要 `player.enabled` 为真（默认关闭），注入 `mini-player/theme.css` 与 `mini-player/index.js`（`type="module"`），同时写入标准属性（`data-position`、`data-position-compact`、`data-show-vinyl`、`data-auto-play`、`data-resume`、`data-brand-title`）与 `v0.1.x` 兼容属性（`data-ncm-mini-player="true"`、`data-ncm-floating`、`data-ncm-autoplay-on-entry`、`data-ncm-resume`、`data-ncm-position-wide`、`data-ncm-position-compact`）。
- **挂载槽位与主题让位协议**：
  - 默认自动向 `document.body` 挂载带 `data-floating` 的 Shadow DOM `<ncm-mini-player>`（支持拖拽、方向键微调与避让浮层），按需以 `<dialog data-ncm-folia-view><iframe>` 承载音频管线。
  - **显式内联槽**：放置 `<ncm-mini-player th:if="${pluginFinder.available('plugin-ncm')}"></ncm-mini-player>`（无 `data-floating`）时以 `44×44px` 行内嵌入并取消默认悬浮实例，多余实例自动带 `data-duplicate` 隐藏。
  - **主题自绘接管**：页面输出 `[data-ncm-floating-owner="theme"]` 让出默认悬浮黑胶；自定义控件容器标记 `[data-ncm-player-controls]` 可防止点击时误收起面板。
- **双全局 JS API（就绪事件 `window` 派发 `ncm:theme-player-ready`）**：
  - **`window.MusicPlayer`（推荐）**：`playTrack(ref, meta?)`、`playQueue(items, startIndex?)`、`playPlaylist(playlistRef, startIndex?)`、`toggle()`、`pause()`、`next()`、`prev()`、`seek(seconds)`、`setVolume(0..1)`、`setLoopMode('off'|'all'|'one')`、`setExpanded(boolean)`、`clear()`、`getState()`、`subscribe(listener)`（返回退订函数）。
  - **`window.NcmThemePlayer`（`v0.1.x` 兼容桥，`version: 1`）**：保留 12 项控制接口 `getSnapshot()`、`subscribe(listener)`、`play()`、`toggle()`、`step(-1|1)`、`seek(seconds)`、`prepare()`、`getQueue()`、`playAt(index)`、`setVolume(0..1)`、`setLoopMode('off'|'all'|'one')`、`setLiked(boolean)`，以及 `showFloating`、`playingElsewhere`、`needsUserGesture`、`bindingRequired`、`queueRevision` 等状态位。
- **Swup 4 共用音频引擎与多标签页协同**：
  - 主题初始化 Swup 后派发 `document.dispatchEvent(new CustomEvent('ncm:swup-ready', { detail: swup }))`，并监听 `ncm:request-swup` 重发；同时 `index.ts` 监听 `swup:page:view` 重新同步主题接管槽位。
  - `FoliaPlayer.attachSwup` 接管 `/music` 路由时令 `visit.containers = []` 并置 `visit.meta.ncmMusic = true`，仅打开 `<dialog data-ncm-folia-view>`；返回博客仅关闭弹窗而不销毁 `<iframe>`。主题若有自定义容器清理钩子，**必须在 `visit.meta.ncmMusic === true` 时跳过销毁**。
  - 跨页存储与广播键：`halo_music_shared_playback_v1`（共享队列，上限 300 首并按已启用音源 `scopeTag` 校验）、`halo-music-audio-owner-v1`（独占音频锁）、`halo-music-auth-change-v1` 与 `halo_music_last_owner_v1`（切号／登出即时清理）。

## 文章卡片、CSS 变量与明暗配色

- **文章音乐卡片（`CardHeadProcessor` + `card.js` + `card.css`）**：
  - `CardHeadProcessor` 仅在 `_templateId` 为 `post`、`page`、`single-page`、`single_page`、`singlePage`、`singlepage` 时注入 `card.css` 与 `card.js`（带 `defer`、`data-music-card-api="/music/v1/cards/"`、`data-legacy-card-api="/music/card/"`）。
  - **新旧 DOM 协议**：新版编辑器输出 `<div class="music-card" data-music-card="" data-ref="<ResourceRef>" data-provider="<providerId>">`，由 `card.js` 请求 `GET /music/v1/cards/{ref}`；旧版 `<div class="ncm-card" data-ncm-card data-type="song|playlist|album" data-id="数字ID">` 请求 `GET /music/card/{type}/{id}`。点击播放优先调用 `window.MusicPlayer.playTrack` / `playQueue`，未启用小播放器时跳站内 `/music/...`。
  - **固定源码实况与主题踩坑（`v1.0.2` 仍未变更）**：
    1. `card.js` 渲染时会为新旧卡片添加 `.is-ready`、`.ncm-card` 及 `data-music-card-state="ready"`，并创建内部类名 `.ncm-card__head` / `.ncm-card__cover` / `.ncm-card__meta` / `.ncm-card__badges` / `.ncm-card__badge` / `.ncm-card__title` / `.ncm-card__sub` / `.ncm-card__play` / `.ncm-card__tracks` / `.ncm-card__track`；但 `v1.0.2` 的 `card.css` 全部选择器仍仅限定在 `.ncm-card[data-ncm-card]` 与旧内部类 `.ncm-pc__*` 下。主题适配新版 `data-music-card` 时，切勿假设默认 `card.css` 已涵盖 `.music-card[data-music-card]` 与 `.ncm-card__*` 样式，需按需提供主题侧卡片样式覆盖。
    2. `card.js` 使用 `window.__haloMusicCard = true` 防重入且仅在脚本加载后执行一次 `scan(document)`，未暴露二次扫描接口；Swup／PJAX 主题从首页无刷新进入含卡片文章页或连续切换多篇含卡片文章时，需注意脚本重入限制或回退全页刷新。
  - **`v1.0.2` 云盘与 NAS 卡片**：`GET /music/v1/cards/{ref}` 对本人云盘与 NAS 卡片按当前查看者绑定加载（个人响应 `private, no-store`），游客仅可读已发布 NAS Showcase 范围；`CLOUD_TRACK` 卡片引用须原样保留 `encodedRef` 与 `opaqueIds.haloBindingId`，主题不得自行拆解、重编码或按公开 `TRACK` 处理。`card.js` / `card.css` 本身未改动。
- **公开 CSS 变量**：
  - 小播放器（`ncm-mini-player` 或 `:root`，Shadow DOM 仅认暴露变量）：`--ncm-player-accent`（默认 `#395f91` / dark `#acc9fc`）、`--ncm-player-glass-tint`、`--ncm-player-z-index`（默认 `20`）、`--ncm-player-right`（默认 `23px`）、`--ncm-player-bottom`（默认 `22px`）、`--ncm-player-color-scheme`。
  - 旧文章卡片（`.ncm-card[data-ncm-card]`）：`--ncm-card-accent`、`--ncm-card-bg`、`--ncm-card-text`、`--ncm-card-muted`、`--ncm-card-line`、`--ncm-card-hover`、`--ncm-card-radius`、`--ncm-card-shadow`、`--ncm-card-cover`。
- **6 级明暗模式探测（`appearance.ts` + `theme.css`）**：
  - 优先级：① `--ncm-player-color-scheme` → ② `html/body[data-color-scheme]` → ③ `html/body` 的 `.dark`/`.light`/`color-scheme-*` 类 → ④ `html/body[data-theme="light|dark"]` → ⑤ 继承 CSS `color-scheme` → ⑥ 曾移除 `.dark` 则判 `light`，否则读 `prefers-color-scheme`。
  - 实时写入 `html[data-ncm-site-color-scheme]` 并通过 `halo_music_site_scheme_v1` / `halo-music-site-scheme-v1` 同步至 `<dialog data-ncm-folia-view>` 与 `/music` 独立页。

## HTTP 接口与权限边界

- **前台产品 API（`/music/v1/**`，OpenAPI `musicApis` 分组，未命中一律返回 JSON `404`）**：
  - `GET /music/v1/providers`、`GET /music/v1/featured`、`GET /music/v1/explore/{provider}`、`GET /music/v1/search/{provider}`、`GET /music/v1/suggest/{provider}`、`GET /music/v1/catalog/{ref}`（含 `X-Music-Access-Scope: public | private` 头）、`GET /music/v1/play/{ref}`、`GET /music/v1/lyrics/{ref}`（支持 `?view=timed`）、`GET /music/v1/media/{ref}?ticket=...`（受签票据流媒体／图片代理，可附 `renewCover=1` 续签封面）、`GET /music/v1/cards/{ref}`。
  - **`v1.0.2` 新增只读路由**：`GET /music/v1/explore/{provider}/{view}`（`view` 为 `feed`、`section`、`charts`、`category-playlists`，其中 `feed` / `section` 使用 `cursor` 续页）、`GET /music/v1/catalog/{ref}/{view}`（`view=tracks` 支持 `ALBUM` / `ARTIST` 分页，`view=albums` 仅 `ARTIST`，参数 `offset`、`limit` 上限 200，优先按响应 `nextOffset` 续读）、`GET /music/v1/tracks/{provider}?id=...`（`TRACK_DETAILS` 批量，最多 50 项，保留顺序、重复与 `null` 占位，NAS 可附 `serverId`）、`GET /music/v1/tracks/{ref}/{view}`（`replacement`、`catalog-refs`、`lyric-alias`、`chorus` 等，要求 `TRACK` 引用）、`GET /music/v1/hot-keywords/{provider}`（需 `SEARCH_HOT_KEYWORDS`，当前无音源声明，固定 `404 unsupported_operation`，仅保留兼容路由）。
  - **私有云盘曲目（`CLOUD_TRACK`）**：经 `catalog` / `play` / `lyrics` / `media` 读取，只用本人有效绑定并按源核对云盘归属，响应 `private, no-store`；写／读均应携带当前 `expectedBindingId`，必要时附 `X-Music-Expected-Owner`。当前网易云与酷狗声明私有云盘能力，QQ 云盘返回已匹配的公开 `TRACK`。
- **公开与配置同步／可选 AI API（`/apis/api.music.5ee.net/v1alpha1/**`）**：
  - 写请求（`PUT`、`POST`、`DELETE`）必须携带 `X-Music-Request: 1`；支持 `expectedRevision` 并发冲突返回 `409` 及可选 `X-Music-Expected-Owner` 会话一致头（切号返 `401`）。
  - 端点：`GET /branding`、`GET /providers`、`GET /config-defaults?client=<id>`、`PUT /config-defaults/{client}`（超管）、`POST /config-defaults/{client}/rollback`、`GET|PUT|DELETE /my-configs/{client}`（上限 64 KiB）、`POST /link-resolve`、`GET /ai-status`、`POST /ai-themes`、`POST /ai-segmentations`。
- **个人中心与资料库云存储 API（`/apis/uc.api.music.5ee.net/v1alpha1/**`）与管理 API（`/apis/console.api.music.5ee.net/v1alpha1/**`）**：
  - 个人绑定与曲库：`/providers/{p}/servers/list`、`/providers/{p}/binding/{status|start|poll|confirm|cancel|unbind|risk-ack|reset-device}`、`/providers/{p}/me/{view|action}`、`/library/status/me`、`/library/{manifest|playlists/{id}|scratchpad|notes/{shard}}/doc`（`Cache-Control: private, no-store`，写上限 200 KiB，支持自清豁免）。
  - **固定源码纠偏（文档与代码差异）**：`docs/开发与接口.md` 表格将 `/providers/{p}/binding/poll` 写为 `POST`，但 `v1.0.2` 的 `MusicUcEndpoint.java` 实际注册为 `GET /providers/{p}/binding/poll`；且 `/providers/{p}/me/{action}` 在源码中同时注册了 `POST`、`PUT`、`DELETE`。
  - 匿名主题脚本切勿无守卫调用 UC 或 Console 接口。

## 验证边界

核查插件禁用／独立音乐页关闭／小播放器关闭三档降级（`player.enabled` 默认关闭）；验证 `musicFinder` 匿名／Showcase 空返回与 6 秒超时兜底、`providers()` 过滤禁用音源的异步快照空窗、NAS 歌单在 `track` / `playlist` 与 `*OnServer` / `*ByRef` 间的歧义返回空；核对默认悬浮黑胶、显式 `<ncm-mini-player>` 与 `[data-ncm-floating-owner="theme"]` 互斥、`window.MusicPlayer` 与 `window.NcmThemePlayer` 兼容、Swup 4 进出 `/music` 保持 `<dialog data-ncm-folia-view><iframe>` 不断流、新旧文章卡片（`data-music-card` 与 `data-ncm-card`）样式及 Swup 导航表现、`CLOUD_TRACK` 引用透传与云盘／NAS 卡片游客降级，以及 6 级明暗切换。本记录未执行目标站点实测。

## 固定来源

- [开发与接口（`v1.0.2`）](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md)、[站点小播放器接入（`v1.0.2`）](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/docs/%E7%AB%99%E7%82%B9%E5%B0%8F%E6%92%AD%E6%94%BE%E5%99%A8%E6%8E%A5%E5%85%A5.md)
- [插件清单 `plugin.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/resources/plugin.yaml)、[设置清单 `settings.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/resources/extensions/settings.yaml)
- [`MusicFinder.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/app/MusicFinder.java)、[`MusicFrontstageRouter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/app/MusicFrontstageRouter.java)、[`MusicHeadProcessors.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/app/MusicHeadProcessors.java)、[`LegacyNcmCardAdapter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/legacy/LegacyNcmCardAdapter.java)
- [`MusicPublicEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/app/MusicPublicEndpoint.java)、[`MusicUcEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/app/MusicUcEndpoint.java)、[`MusicConsoleEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/java/cn/sky/music/app/MusicConsoleEndpoint.java)
- [`foliaPlayer.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/frontstage/mini-player/foliaPlayer.ts)、[`index.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/frontstage/mini-player/index.ts)、[`appearance.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/frontstage/mini-player/appearance.ts)、[`player.css`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/frontstage/mini-player/player.css)、[`card.js`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/resources/static/card.js)、[`card.css`](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/src/main/resources/static/card.css)
- [Folia-Web 适配验收（`v1.0.2`）](https://github.com/sky121666/halo-plugin-ncm/blob/ec21c4672b6995f91bd5691d64b667ed498d8ab8/docs/Folia-Web-%E9%80%82%E9%85%8D%E9%AA%8C%E6%94%B6.md)、[`v1.0.2` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.2)、[Halo 应用市场 `app-lsaaxitg`](https://www.halo.run/store/apps/app-lsaaxitg)
