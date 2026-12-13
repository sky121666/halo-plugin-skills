# plugin-ncm Contract

版本、来源与适用范围见 [SOURCE.md](../SOURCE.md)。本文覆盖 `v1.0.4`，上一份已审查的契约为 [v1.0.2](history/1.0.2/contract.md)。`v1.0.3` 的变化一并列出，未单独建立基线。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-ncm` |
| Documentation baseline | `1.0.4` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | `v1.0.4` / `1db62390904195738683f3ebd16f6a84aae18e42`，2026-12-13 核对固定 `plugin.yaml`、两版发行说明和 `v1.0.2...v1.0.4` 源码差异 |
| Skill policy | `report-only` |

Canonical runtime plugin ID 为 `plugin-ncm`；仓库名 `halo-plugin-ncm` 与应用市场 `app-lsaaxitg` 仅用于检索定位。支持 5 音源（`netease`、`qq`、`kugou`、`subsonic`、`fnmusic`），可选依赖 `ai-foundation: ">=1.4.0 & <2.0.0"`（未安装时 AI 接口静默降级 `503`）。

## 从 `v1.0.2` 升级

- [v1.0.3](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.3) 支持从歌单卡片播放整单，Swup 切页后可扫描新增卡片。切歌、暂停、清空或更换绑定时会取消旧选择。多设备同步按账号保留待上传的修改，清空备份后暂停上传。
- [v1.0.4](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.4) 收紧小播放器注入条件，调整播放命令返回值和卡片样式，长歌单可以边播边加载。自定义客户端需更新配置、删除和资料库恢复请求。`/music` 路由、文章模板白名单、`musicFinder` 签名、小播放器 CSS 变量和明暗探测顺序保持不变。[完整差异](https://github.com/sky121666/halo-plugin-ncm/compare/v1.0.2...v1.0.4)
- **升级前备份** Halo 数据库，保留原插件和加密密钥。多实例需停止旧版写入并统一升级，再刷新各设备打开的音乐页和文章页。资料库建立新分片索引或产生新写入后，回退需同时恢复原数据库与对应插件。详见[升级与回退说明](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/docs/%E6%9E%84%E5%BB%BA%E4%B8%8E%E5%8F%91%E5%B8%83.md)。

## 升级破坏性变化（从 `v0.1.x` 升级）

- **配置与权限代际隔离**：`settingName` / `configMapName` 切换为 `plugin-ncm-v1-settings` / `plugin-ncm-v1-configmap`（`music.5ee.net/generation: v1`），不自动迁移 `v0.1.x` 设置与绑号；凭据密钥环境变量由 `NCM_SECRET_KEY` 改为 `MUSIC_SECRET_KEYRING` / `MUSIC_SECRET_KEY` / `MUSIC_SECRET_FILE`；RBAC 角色模板变更为 `plugin-music-v1-role-*`。
- **默认收紧策略**：小播放器 `player.enabled` 默认为 `false`（按需开启）；个人绑号、AI 辅助、资料库云同步默认受众均为 `ADMIN_ONLY`。
- **命名与网关变更**：Thymeleaf Finder 由 `ncmFinder` 变更为 `musicFinder`（旧 `ncmFinder` 已移除）；移除旧版 `api.ncm.halo.run` 970 项原始透传接口，同源写校验头由 `X-NCM-Request` 变更为 `X-Music-Request: 1`。

## 路由与模板查询 (`musicFinder`)

- **内置独立音乐页与资源路由（`MusicFrontstageRouter`）**：
  - SPA 页面：`/music`、`/music/`、`/music/{library|search|explore|settings}`、`/music/r/{ref}`、`/music/{provider}/{track|album|artist|playlist}/{itemId}`（SSR 按后台设置注入标题、副标题、Favicon 及 `#halo-music-config` 运行时配置，响应 `Cache-Control: private, no-store`）；兼容时轴歌词 JSON：`/music/lyric/{ref}`（非纯数字 Base64URL `ResourceRef`）。
  - 旧版只读兼容（`LegacyNcmCardAdapter`，固定映射 `netease`）：`GET /music/card/{song|playlist|album}/{numericId}`、`GET /music/lyric/{numericId}`、`GET /music/play/{numericId}`（解析成功后 `302` 跳转）；旧分享链接 `GET /music/{song|playlist|album}/{numericId}` 自动 `301` 跳转至 `/music/netease/{track|playlist|album}/{numericId}`。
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
  - `v1.0.4` 内置 `MusicPlayer.playTrack`、`playQueue`、`playPlaylist` 从 `Promise<void>` 改为 `Promise<'success' | 'cancelled' | 'error'>`。`success` 表示命令完成，实际出声还取决于音频加载和浏览器策略。`cancelled` 静默处理。`error` 时可读 `getState().failureReason`（`auth-required`、`unavailable`、`rate-limited`、`network` 或 `unknown`）。旧主题实现可能返回 `void`，不要据此判为失败。
  - `playPlaylist(ref, startIndex)` 的起始索引从 0 开始。歌单分页使用 `GET /music/v1/catalog/{ref}`。读到目标曲目就起播，按 `nextOffset` 在后台追加后续页（最多 101 页，偏移量上限 10,000）。通过 `subscribe` 观察队列增长，按位置区分重复曲目。手动改队列会停止追加，后续页失败时保留已加载的曲目。
- **Swup 4 共用音频引擎与多标签页协同**：
  - 主题初始化 Swup 后派发 `document.dispatchEvent(new CustomEvent('ncm:swup-ready', { detail: swup }))`，并监听 `ncm:request-swup` 重发；同时 `index.ts` 监听 `swup:page:view` 重新同步主题接管槽位。
  - `FoliaPlayer.attachSwup` 接管 `/music` 路由时令 `visit.containers = []` 并置 `visit.meta.ncmMusic = true`，仅打开 `<dialog data-ncm-folia-view>`；返回博客仅关闭弹窗而不销毁 `<iframe>`。主题若有自定义容器清理钩子，**必须在 `visit.meta.ncmMusic === true` 时跳过销毁**。
  - 跨页存储与广播键：`halo_music_shared_playback_v1`（共享队列，上限 300 首并按已启用音源 `scopeTag` 校验）、`halo-music-audio-owner-v1`（独占音频锁）、`halo-music-auth-change-v1` 与 `halo_music_last_owner_v1`（切号／登出即时清理）。
  - 同一标签页的队列快照有效期为 1 小时。暂停换页后保留曲目位置和进度，关闭 `resumeAcrossPages` 时忽略旧快照。云盘与同 ID 公开曲目分开缓存，恢复私有曲目时复核音源和绑定。

## 文章卡片、CSS 变量与明暗配色

- **文章音乐卡片（`CardHeadProcessor` + `card.js` + `card.css`）**：
  - `CardHeadProcessor` 仅在 `_templateId` 为 `post`、`page`、`single-page`、`single_page`、`singlePage`、`singlepage` 时注入 `card.css` 与 `card.js`（带 `defer`、`data-music-card-api="/music/v1/cards/"`、`data-legacy-card-api="/music/card/"`）。
  - **新旧 DOM 协议**：新版编辑器输出 `<div class="music-card" data-music-card="" data-ref="<ResourceRef>" data-provider="<providerId>">`，由 `card.js` 请求 `GET /music/v1/cards/{ref}`；旧版 `<div class="ncm-card" data-ncm-card data-type="song|playlist|album" data-id="数字ID">` 请求 `GET /music/card/{type}/{id}`。
  - **播放与回退** 歌单标题区的播放按钮优先调用 `playPlaylist(ref, 0)`。卡片 `tracks` 仅供预览，最多显示 5 行。带 `ref` 的曲目行是原生按钮，可用 Tab 聚焦、Enter 或空格播放单曲，优先调用 `playTrack`。仅有 `playQueue` 时传预览队列或选中单曲，预览不完整时标注首数，缺少可用播放方法时跳转详情。若独立页关闭，主题需处理详情链接失效的情况。
  - **加载与播放失败** 卡片取数失败保留原链接并标记 `data-music-card-state="error"`。渲染成功后标记 `.ncm-card.is-ready` 和 `data-music-card-state="ready"`。起播失败在 `.ncm-card__feedback[role="status"]` 内提供重试和详情入口，需登录绑定时指向 `/uc/music?provider=<音源ID>`。取消或被新选择替换时不报错。
  - **Swup 换页** 从非文章页首次进入时也要确保载入 `card.js` 与 `card.css`。替换文章 DOM 后向 `document` 派发 `swup:page:view`。再次执行脚本会调用 `window.__haloMusicCard()` 扫描新旧标记，同一节点只初始化一次。同轮扫描中相同 URL 共用一次请求，重复派发事件不会重试已取数失败的原节点。
  - **云盘与 NAS 卡片**：`GET /music/v1/cards/{ref}` 对本人云盘与 NAS 卡片按当前查看者绑定加载（个人响应 `private, no-store`），游客仅可读已发布 NAS Showcase 范围；`CLOUD_TRACK` 卡片引用须原样保留 `encodedRef` 与 `opaqueIds.haloBindingId`，主题不得自行拆解、重编码或按公开 `TRACK` 处理。
- **公开 CSS 变量**：
  - 小播放器（`ncm-mini-player` 或 `:root`，Shadow DOM 仅认暴露变量）：`--ncm-player-accent`（默认 `#395f91` / dark `#acc9fc`）、`--ncm-player-glass-tint`、`--ncm-player-z-index`（默认 `20`）、`--ncm-player-right`（默认 `23px`）、`--ncm-player-bottom`（默认 `22px`）、`--ncm-player-color-scheme`。
  - 新旧文章卡片（`.ncm-card[data-music-card]`、`.ncm-card[data-ncm-card]`）：`--ncm-card-accent`、`--ncm-card-bg`、`--ncm-card-text`、`--ncm-card-muted`、`--ncm-card-line`、`--ncm-card-hover`、`--ncm-card-radius`、`--ncm-card-shadow`、`--ncm-card-cover`。
  - `card.css` 已覆盖新卡片容器和 `.ncm-card[data-music-card-state="ready"]` 下的 `.ncm-card__head`、`.ncm-card__play`、`.ncm-card__row`、`.ncm-card__retry` 等。升级时核对原主题补丁的优先级，保留键盘焦点样式。旧 `.ncm-pc__*` 选择器无法匹配当前脚本生成的控件。
- **6 级明暗模式探测（`appearance.ts` + `theme.css`）**：
  - 优先级：① `--ncm-player-color-scheme` → ② `html/body[data-color-scheme]` → ③ `html/body` 的 `.dark`/`.light`/`color-scheme-*` 类 → ④ `html/body[data-theme="light|dark"]` → ⑤ 继承 CSS `color-scheme` → ⑥ 曾移除 `.dark` 则判 `light`，否则读 `prefers-color-scheme`。
  - 实时写入 `html[data-ncm-site-color-scheme]` 并通过 `halo_music_site_scheme_v1` / `halo-music-site-scheme-v1` 同步至 `<dialog data-ncm-folia-view>` 与 `/music` 独立页。

## HTTP 接口与权限边界

- **前台产品 API（`/music/v1/**`，OpenAPI `musicApis` 分组，未命中一律返回 JSON `404`）**：
  - `GET /music/v1/providers`、`GET /music/v1/featured`、`GET /music/v1/explore/{provider}`、`GET /music/v1/search/{provider}`、`GET /music/v1/suggest/{provider}`、`GET /music/v1/catalog/{ref}`（含 `X-Music-Access-Scope: public | private` 头）、`GET /music/v1/play/{ref}`、`GET /music/v1/lyrics/{ref}`（支持 `?view=timed`）、`GET /music/v1/media/{ref}?ticket=...`（受签票据流媒体／图片代理，可附 `renewCover=1` 续签封面）、`GET /music/v1/cards/{ref}`。
  - **`v1.0.2` 新增只读路由**：`GET /music/v1/explore/{provider}/{view}`（`view` 为 `feed`、`section`、`charts`、`category-playlists`，其中 `feed` / `section` 使用 `cursor` 续页）、`GET /music/v1/catalog/{ref}/{view}`（`view=tracks` 支持 `ALBUM` / `ARTIST` 分页，`view=albums` 仅 `ARTIST`，`offset` 取 0 至 10,000，`limit` 取 1 至 200，优先按响应 `nextOffset` 续读）、`GET /music/v1/tracks/{provider}?id=...`（`TRACK_DETAILS` 批量，最多 50 项，保留顺序、重复与 `null` 占位，NAS 可附 `serverId`）、`GET /music/v1/tracks/{ref}/{view}`（`replacement`、`catalog-refs`、`lyric-alias`、`chorus` 等，要求 `TRACK` 引用）、`GET /music/v1/hot-keywords/{provider}`（需 `SEARCH_HOT_KEYWORDS`，当前无音源声明，固定 `404 unsupported_operation`，仅保留兼容路由）。
  - **私有云盘曲目（`CLOUD_TRACK`）**：经 `catalog` / `play` / `lyrics` / `media` 读取，只用本人有效绑定并按源核对云盘归属，响应 `private, no-store`；可附当前 `expectedBindingId`，必要时附 `X-Music-Expected-Owner`。当前网易云与酷狗声明私有云盘能力，QQ 云盘返回已匹配的公开 `TRACK`。
  - **音源与播放策略** 音源列表可返回 `trackDelivery`（`DIRECT` 或 `PROXY`）、`cloudTrackDelivery` 和 `cloudPlaybackEnabled`。字段缺失时不要从封面代理推断音频路径，单曲以 `GET /music/v1/play/{ref}` 的 `deliveryType`（`direct` 或 `proxy`）为准。即使声明 `CLOUD_PLAYBACK`，网易云和酷狗仍可单独关闭云盘播放。有效绑定调用时返回 `403 cloud_playback_disabled`，浏览、歌词和普通曲目播放不受影响。
- **公开与配置同步／可选 AI API（`/apis/api.music.5ee.net/v1alpha1/**`）**：
  - 浏览器会话写请求（`PUT`、`POST`、`DELETE`）需同源并携带 `X-Music-Request: 1`。个人配置和资料库支持可选 `X-Music-Expected-Owner` 会话一致头，切号时返回 `401 auth_expired`。
  - 端点：`GET /branding`、`GET /providers`、`GET /config-defaults?client=<id>`、`PUT /config-defaults/{client}`（超管）、`POST /config-defaults/{client}/rollback`、`GET|PUT|DELETE /my-configs/{client}`（`config` 上限 64 KiB，完整写入请求体上限 65 KiB）、`POST /link-resolve`、`GET /ai-status`、`POST /ai-themes`、`POST /ai-segmentations`。
  - `PUT /config-defaults/{client}` 和 `PUT /my-configs/{client}` 请求体必填非负整数 `expectedRevision` 与对象 `config`，首次保存传 `0`。个人配置清除后读取到空配置和 `revision: 0`，重新保存后沿用响应中的实际修订号。
  - `DELETE /my-configs/{client}` 和 `POST /config-defaults/{client}/rollback` 必须携带 `X-Music-Expected-Revision`，值取自用户确认时看到的对应配置 `revision`。缺失、重复或格式错误返回 `400`，版本冲突返回 `409`，需重读并重新确认。
- **个人中心与资料库（`/apis/uc.api.music.5ee.net/v1alpha1/**`）**：
  - 个人绑定与曲库：`/providers/{p}/servers/list`、`/providers/{p}/binding/{status|start|poll|confirm|cancel|unbind|risk-ack|reset-device}`、`/providers/{p}/me/{view|action}`、`/library/status/me`、`/library/{manifest|playlists/{id}|scratchpad|notes/{shard}}/doc`（`Cache-Control: private, no-store`，写上限 200 KiB，支持自清豁免）。
  - 绑定轮询为 `GET /providers/{p}/binding/poll?opId=...`。`GET /providers/{p}/binding/status` 默认读本地摘要，同源请求可附 `refreshProfile=true` 核对资料。`profileUnavailable: true` 表示暂时无法核对，可能仍返回旧昵称和头像。`/providers/{p}/me/{action}` 注册了 `POST`、`PUT`、`DELETE`，按具体操作选择。
  - 每份文档 PUT 使用自身的 `expectedRevision`，新文档传 `0`。排序与标签先读清单，再用清单的 `revision` 更新。歌单、速记簿和笔记分片还应提交同步基线的 `expectedGeneration`。仅第 0 代兼容省略，清空后省略或沿用旧代号会返回 `409`，须保留本机待同步内容并暂停上传。
  - 四类文档的 DELETE 请求同样要求 `X-Music-Expected-Revision`。单份用文档修订号，`DELETE /library/manifest/doc` 会清空整库并暂停备份，用确认时的 `manifestRevision`。冲突时禁止自动换号重删。
  - `GET /library/status/me` 返回 `clearing: true` 时停止常规读写。`cleared: true` 时保持暂停，经用户确认后才可 `PUT /library/manifest/doc`，传最新 `manifestRevision` 作为 `expectedRevision`，同时传 `resumeAfterClear: true` 和空的 `playlists`、`tags` 数组。恢复后使用响应的 `generation`。详见[配置同步与恢复协议](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/docs/%E9%85%8D%E7%BD%AE%E5%90%8C%E6%AD%A5%E5%BF%AB%E9%80%9F%E6%8E%A5%E5%85%A5.md)。
- **管理端（`/apis/console.api.music.5ee.net/v1alpha1/**`）**：
  - `GET /traffic/summary` 需登录并具备 `traffic/summary` 的 `get` 权限。统计站点转发的音频、云盘与封面正文，直连流量不计。`PUT /providers/{p}/policy` 可用 `cloudPlaybackEnabled` 和 `expectedPoolVersion` 单独切换云盘播放策略。匿名主题脚本不得直接调用 UC 或 Console 接口。

## 验证边界

本次只核对固定源码和发行说明，未执行站点实测。升级时按以下场景回归。

1. 分别禁用插件、关闭独立页或仅关闭播放器，核对入口、脚本注入和自绘控件降级。验证 `musicFinder` 空值、超时、音源启停快照及 NAS 同 ID 多服务器歧义。
2. 核对悬浮、内联和主题接管互斥，双全局 API 就绪与明暗切换。Swup 进出 `/music` 时保留音频 iframe，暂停后检查重复曲目的位置，关闭续播后检查旧预览已消失。
3. 从非文章页连续切换到新旧卡片文章，检查加载次数、键盘焦点、整单与预览回退。长歌单从非首屏曲目起播，再切歌、暂停、模拟后续页失败，核对取消静默和失败重试。
4. 验证云盘与公开同 ID 曲目隔离、云盘播放关闭和 NAS 游客降级。自定义同步客户端还需覆盖缺少修订号、版本冲突、清空暂停、跨代写入和确认恢复。

## 固定来源

- [开发与接口（`v1.0.4`）](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md)、[站点小播放器接入（`v1.0.4`）](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/docs/%E7%AB%99%E7%82%B9%E5%B0%8F%E6%92%AD%E6%94%BE%E5%99%A8%E6%8E%A5%E5%85%A5.md)
- [插件清单 `plugin.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/resources/plugin.yaml)、[设置清单 `settings.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/resources/extensions/settings.yaml)
- [`MusicFinder.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicFinder.java)、[`MusicFrontstageRouter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicFrontstageRouter.java)、[`MusicHeadProcessors.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicHeadProcessors.java)、[`LegacyNcmCardAdapter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/legacy/LegacyNcmCardAdapter.java)
- [`MusicPublicEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicPublicEndpoint.java)、[`MusicUcEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicUcEndpoint.java)、[`MusicConsoleEndpoint.java`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicConsoleEndpoint.java)
- [播放列表分页与追加](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/frontstage/folia/adapter/haloPlaylistPlayback.ts)、[音源能力与策略](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/MusicAccessService.java)、[修订号请求头](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/HttpSupport.java)、[资料库版本校验](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/java/cn/sky/music/app/UserLibraryService.java)
- [`foliaPlayer.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/frontstage/mini-player/foliaPlayer.ts)、[`index.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/frontstage/mini-player/index.ts)、[`appearance.ts`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/frontstage/mini-player/appearance.ts)、[`player.css`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/frontstage/mini-player/player.css)、[`card.js`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/resources/static/card.js)、[`card.css`](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/src/main/resources/static/card.css)
- [Folia-Web 适配验收（`v1.0.4`）](https://github.com/sky121666/halo-plugin-ncm/blob/1db62390904195738683f3ebd16f6a84aae18e42/docs/Folia-Web-%E9%80%82%E9%85%8D%E9%AA%8C%E6%94%B6.md)、[`v1.0.4` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v1.0.4)、[Halo 应用市场 `app-lsaaxitg`](https://www.halo.run/store/apps/app-lsaaxitg)
