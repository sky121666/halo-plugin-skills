# plugin-ncm Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录基于 `v0.1.1` 固定源码审查，不代表目标站点账号绑定或主题运行时实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-ncm` |
| Documentation baseline | `0.1.1` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | `v0.1.1` / `14dfa178eae647e444eb93bf7f59761d12e72678`；2026-12-08 核对 `plugin.yaml`、`NcmFinder`、3 个页面 Router、2 个 `TemplateHeadProcessor` 与主题接入文档 |
| Skill policy | `report-only` |

Canonical runtime plugin ID 为 `plugin-ncm`；仓库名 `halo-plugin-ncm` 与应用市场 `app-lsaaxitg` 仅用于检索定位。

## 路由与模板查询 (`ncmFinder`)

- **内置音乐页路由**：插件自带打包的 Folia Web 页面（非主题 Thymeleaf 覆盖模板），挂载 `/music`、`/music/library`、`/music/search`、`/music/song/{id}`、`/music/playlist/{id}`、`/music/album/{id}`、`/music/artist/{id}`（及 `/{section:profile|songs|albums}`）。公开详情与 `/music` 支持 `?format=json` 读取数据（如 `/music?format=json` 返回 `featuredPlaylists` 与 `leadPlaylist`）。
- **可用性守卫与参数约定**：模板调用前必须判断 `pluginFinder.available('plugin-ncm')`；网易云 ID 可能超出 32 位 `int`，**一律按字符串传入**（如 `ncmFinder.song('186016')`）。
- **有效公开方法**：
  - 曲目与歌词：`song(id)`、`songs(ids)`（英文逗号分隔，上限 200）、`lyric(id)`、`playUrl(id)`、`playUrl(id, level)`（302 音频地址，`id` 无效返回空串）。
  - 歌单／专辑／歌手：`playlist(id)`（含前 50 首）、`playlist(id, limit)`（`limit=0` 仅元信息，上限 200）、`playlistTracks(id, offset, limit)`、`album(id)`、`artist(id)`、`artist(id, limit)`。
  - 搜索与图片：`search(keyword, type, page, size)`（`type` 为 `song|playlist|album|artist`，`page` 从 `1` 开始，`size` 默认 30／上限 100，最多翻至 1000 条）、`suggest(keyword)`、`hotKeywords(limit)`、`thumbnail(url, size)`（`16..1024`，非网易云图片原样返回）。
- **空值与性能边界**：参数无效、上游报错或 6 秒超时时，`Mono` 方法返回 `null`、`Flux` 方法返回空列表（默认缓存 600 秒）；模板必须做判空兜底，且禁止在 `th:each` 循环内逐条触发远程查询。
- **固定源码纠偏（文档与代码差异）**：`docs/开发与接口.md` 表格仍列出 `siteProfile()`、`sitePlaylists(limit)`、`siteWeekRank(limit)`、`siteAllRank(limit)`，但 `v0.1.1` 的 `NcmFinder.java` 已将全部 `site*` 方法标为 `@Deprecated` 默认空实现，且 `NcmFinderImpl` 未重写它们（调用恒返回空值／空列表）。主题读取站长发布的精选歌单应改读 `GET /music?format=json` 的 `featuredPlaylists`。

## 主题小播放器、JS SDK 与 Swup 4 桥接

- **挂载槽位与让位协议**（`MiniPlayerHeadProcessor` 仅在「音乐页」与「启用主题播放器」同时开启时注入脚本）：
  - **显式挂载位**：模板放置 `<ncm-mini-player th:if="${pluginFinder.available('plugin-ncm')}"></ncm-mini-player>` 时，插件移除自动悬浮黑胶并挂载到首个显式节点（即使后台关闭「显示悬浮黑胶」仍显示）。
  - **主题自绘悬浮控件**：页面输出 `<div data-ncm-floating-owner="theme" data-ncm-player-controls hidden></div>` 让出默认黑胶；收到首个快照且 `state.showFloating === true` 时再显示自绘悬浮控件。普通控件容器加 `data-ncm-player-controls` 可防止点击时收起黑胶面板。
- **`window.NcmThemePlayer`（`v0.1.1` 共享会话接口）**：
  - 就绪事件：`window` 触发 `ncm:theme-player-ready`；挂载时先检查 `window.NcmThemePlayer`，兼容旧版时按 `typeof player?.play === 'function'`、`typeof player?.getQueue === 'function'` 渐进探测。
  - 状态与控制：`getSnapshot()`、`subscribe(listener)`（返回退订函数，组件卸载必调；队列仅在 `state.queueRevision` 变化时调 `getQueue()`）、`prepare()`、`play()`、`toggle()`、`step(-1|1)`、`seek(seconds)`、`playAt(index)`、`setVolume(0..1)`、`setLoopMode('off'|'all'|'one')`、`setLiked(boolean)`。
  - 关键状态位：`playingElsewhere === true`（同源其他标签页占用音源，按 `!state.canToggle` 禁用并提示）、`needsUserGesture === true`（浏览器拦截自动有声播放，保留播放态等待用户点击回调内直接调用 `play()`）、`bindingRequired === true`（引导至 `/music/library` 绑定）。
- **Swup 4 共用音频引擎**：
  - 主题初始化 Swup 后派发 `document.dispatchEvent(new CustomEvent('ncm:swup-ready', { detail: swup }))`，并监听 `ncm:request-swup` 重发（`swup.hooks.once('disable', ...)` 解绑）。
  - 插件接管 `/music` Swup 访问时会标记 `visit.meta.ncmMusic === true` 并保留主题容器；主题若有自定义容器校验或清理钩子，**必须在该标记为真时跳过销毁**，以确保博客与 `/music` 往返复用同一 `Audio` 实例不断流。

## 文章卡片、CSS 变量与明暗配色

- **文章音乐卡片（`CardHeadProcessor`）**：
  - 编辑器插入的 `.ncm-card[data-ncm-card]`（`data-type="song|playlist|album"`、`data-id`）由 `card.js` 请求 `GET /music/card/{type}/{id}` 渲染（`200` 缓存 600s；`/music` 关闭时省略站内 `path` 回退外链；`404`/`429`/`503` 不缓存）。
  - **局部换页注意**：`CardHeadProcessor` 仅在 `_templateId` 为 `post`、`page`、`single-page`、`single_page`、`singlePage`、`singlepage` 时向 `<head>` 注入 `card.css` 与 `card.js`。启用 Swup／PJAX 的主题从首页（`index`）无刷新切入含卡片的文章页时，需通过 head 同步插件或脚本确保卡片资源加载。
- **公开 CSS 变量**：
  - 小播放器（`ncm-mini-player` 或 `:root`）：`--ncm-player-accent`、`--ncm-player-color-scheme`、`--ncm-player-right`、`--ncm-player-bottom`、`--ncm-player-z-index`（默认 `20`）、`--ncm-player-glass-tint`。
  - 文章卡片（`.ncm-card[data-ncm-card]`）：`--ncm-card-accent`、`--ncm-card-bg`、`--ncm-card-text`、`--ncm-card-muted`、`--ncm-card-line`、`--ncm-card-hover`、`--ncm-card-radius`、`--ncm-card-shadow`、`--ncm-card-cover`。
- **明暗模式优先级**：依次读取挂载处 `--ncm-player-color-scheme` → `html/body[data-color-scheme]` → `color-scheme-*`／`.light`／`.dark` 类 → `data-theme="light|dark"` → 继承 `color-scheme` → 系统偏好。主题切色推荐同步更新 `<html data-color-scheme="light|dark|auto">`。

## HTTP 接口与权限边界

- 公开只读：`GET /music/play/{id}`（`?format=json&level=standard&fresh=1`）、`GET /music/lyric/{id}`（`?view=timed`）、`GET /music/chorus/{id}`、`GET /music/card/{type}/{id}`、`GET /apis/api.ncm.halo.run/v1alpha1/public/{name}`、`GET /apis/api.ncm.halo.run/v1alpha1/config-defaults/{clientId}`（`folia`、`mini-player`）。
- 登录与个人绑定：`/apis/api.ncm.halo.run/v1alpha1/personal/{name}`（写入需 Halo 权限、本人绑定及 `X-NCM-Request: 1` 头）、`/my-configs/{clientId}`、`/apis/uc.api.ncm.halo.run/v1alpha1/binding` 与 `/me/-/`。切勿在匿名主题脚本中无守卫调用个人或 Console 接口。

## 验证边界

检查插件禁用／音乐页关闭／主题播放器关闭三档降级；核对 `ncmFinder` 空返回与超长 ID；验证默认悬浮黑胶、显式 `<ncm-mini-player>` 与 `data-ncm-floating-owner="theme"` 互斥、多标签页 `playingElsewhere`、手动暂停后刷新不误播、Swup 4 进出 `/music` 同一音频连续播放、首页无刷新进文章页的音乐卡片渲染，以及浅色／深色切换。本记录未执行目标站点实测。

## 固定来源

- [开发与接口（`v0.1.1`）](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/docs/%E5%BC%80%E5%8F%91%E4%B8%8E%E6%8E%A5%E5%8F%A3.md)、[站点小播放器接入（`v0.1.1`）](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/docs/%E7%AB%99%E7%82%B9%E5%B0%8F%E6%92%AD%E6%94%BE%E5%99%A8%E6%8E%A5%E5%85%A5.md)
- [插件清单 `plugin.yaml`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/resources/plugin.yaml)、[`NcmFinder.java`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/java/cn/sky/ncm/finder/NcmFinder.java)
- [`MusicPageRouter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/java/cn/sky/ncm/page/MusicPageRouter.java)、[`PlayerRouter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/java/cn/sky/ncm/page/PlayerRouter.java)、[`CardRouter.java`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/java/cn/sky/ncm/page/CardRouter.java)
- [`CardHeadProcessor.java`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/java/cn/sky/ncm/page/CardHeadProcessor.java)、[`card.css`](https://github.com/sky121666/halo-plugin-ncm/blob/14dfa178eae647e444eb93bf7f59761d12e72678/src/main/resources/static/card.css)
- [`v0.1.1` 发布说明](https://github.com/sky121666/halo-plugin-ncm/releases/tag/v0.1.1)、[Halo 应用市场 `app-lsaaxitg`](https://www.halo.run/store/apps/app-lsaaxitg)
