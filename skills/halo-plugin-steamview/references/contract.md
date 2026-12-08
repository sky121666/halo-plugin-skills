# steamview Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录基于 Halo 应用市场 `1.2.0` 官方发行说明与关联 GitHub 仓库 `1.1.1` 参考源码（`6b5a88c235f6`）；**未取得 `1.2.0` 版本固定源码或发行包拆包**，不代表站点安装或主题实测。

> 注意：本插件与仓内 `steam`（`Tim0x0/halo-plugin-steam`）为两个独立插件，规范 ID 为 `steamview`（商店发行包名为 `pluginsteamview-1.2.0.jar`，勿将 JAR 前缀误作 `pluginFinder.available(...)` 参数）。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `steamview` |
| Documentation baseline | `1.2.0` |
| Baseline Halo requirement | `>=2.27.0` |
| Evidence | 2026-12-08 核对 Halo 商店 `1.2.0` 发行页（`app-release-dnhldbdi`），并参照 `sailtrack410/plugin-steamview@6b5a88c235f6`（`1.1.1`）；关联仓库无 `1.2.0` 固定 Tag |
| Skill policy | `report-only` |

## 主题接口（基于 `1.1.1` 公开源码核实，接入 `1.2.0` 时须复核）

- **可用性守卫**：主题在导航入口或自定义渲染前须使用 `pluginFinder.available('steamview')` 守卫（切勿写成 `pluginsteamview` 或 `steam`）。
- **页面路由与模板覆盖**：
  - 公开路由 `GET /steamview`（`SteamViewRouter`），通过 `templateNameResolver.resolveTemplateNameOrDefault(exchange, "steamview")` 解析；主题可提供 `templates/steamview.html` 整页覆盖。
  - 模型变量仅注入 `version`（插件版本号）；**未提供服务端 `@Finder` 对象**，游戏与玩家数据均由前端拉取公开 REST API 渲染。
- **Web Component 与静态资源**：
  - 默认模板挂载 `<steam-games-view>`（Lit Web Component），加载 `/plugins/steamview/assets/static/steam-games.umd.js`（`ReverseProxy` 映射 `/static/**` 与 `/console/**`）。
  - 组件属性：`api-base`（默认页面传 `/apis/api.steamview.halo.run/v1alpha1/games`）、`title`、`subtitle`、`mode`（`all` | `single`）、`app-id`、`show-profile`（布尔，URL 参数 `showProfile=false` 时关闭）、`embedded`（布尔，URL 参数 `embedded=1` 时启用）。
  - 富文本编辑器扩展（`steam-games-block`）渲染为 `<iframe data-steam-games-renderer="true" src="/steamview?embedded=1&mode=...&showProfile=...">`（`single` 高度 `440`，`all` 高度 `760`），主题样式需避免强制覆盖该 `iframe` 尺寸或破坏容器溢出。
- **公开与管理 REST API**：
  - 公开匿名读取：`GET /apis/api.steamview.halo.run/v1alpha1/games`（通过 `role-template-anonymous-steamview-public` 聚合给匿名角色），返回 `games`、`stats`（`totalGames`、`totalTime`、`twoWeekTime`、`activeGames`）、`player`（含 `steamId`、`personaName`、`avatar*`、`level`、`badgeCount`、`playerXp`、`badges[]`）与 `lastUpdated`。
  - 控制台接口位于 `console.api.steamview.halo.run`（需 `plugin:steamview:view` / `plugin:steamview:manage` 权限），主题前台不得调用。
- **明暗配色与 Shadow DOM CSS 变量**：
  - 组件通过 `MutationObserver` 监听 `document.documentElement` 与 `document.body` 的 `class` 及 `data-color-scheme`（`body` 优先，其次 `html`，缺省回退 `prefers-color-scheme: dark`），并在宿主写入 `data-color-scheme="dark" | "light"`。
  - Shadow DOM 样式令牌（`:host` / `:host([data-color-scheme='dark'])`）：`--font-body`、`--bg-page`、`--bg-page-alt`、`--surface`、`--surface-strong`、`--surface-muted`、`--border`、`--text`、`--text-subtle`、`--accent`、`--accent-strong`、`--success`、`--danger`、`--shadow-soft`、`--shadow-card`、`--radius-xl`、`--radius-lg`、`--radius-md`、`--radius-sm`。外部主题全局 CSS 无法直接穿透 Shadow DOM 内部节点，应通过宿主自定义属性定制。

## `1.1.1` → `1.2.0` 官方发行变更

- **Halo 最低版本抬升**：由 `>=2.22.0` 升级至 **`>=2.27.0`**。
- **前台与主题相关新特性**：
  - **暗色模式增强**：自动跟随站点主题切换；**嵌入 `iframe` 时与父页面双向同步**；编辑器块同步适配（`postMessage` 协议或属性细节未在公开源码中发布，须以实际 `1.2.0` 制品核实）。
  - **前台脚本缓存失效**：静态脚本地址携带版本号查询参数；主题若自定义覆盖 `templates/steamview.html`，建议同步引用模型变量 `version` 拼接版本号（如 `?v=...`），避免升级后命中旧 CDN／浏览器缓存。
  - **玩家在线状态与徽章墙**：资料头部实时展示在线／正在游玩状态（约 1 分钟同步）；新增徽章墙（空间不足横向滚动，Console 可一键开关），自定义覆盖或窄屏布局需预留横向滚动空间。
- **安全与后台改动**：Steam API Key 迁移至 Halo Secret 加密存储（兼容旧配置迁移）；新增出站请求校验（强制 HTTPS、拒绝内网地址、限制响应大小）；Console 仪表盘新增概览小组件；游戏中文名持久缓存与超时收敛。

## 验证边界

- 核对插件禁用时 `pluginFinder.available('steamview')` 守卫与空数据／未配置 API Key 降级显示。
- 核对 `/steamview` 默认页与主题覆盖 `templates/steamview.html` 在亮／暗切换、文章内嵌 `iframe[data-steam-games-renderer="true"]`（`all` 与 `single` 模式）及 Swup/PJAX 无刷新切换下的渲染与配色同步。
- 核对 `1.2.0` 实际安装包内 `plugin.yaml` 的 `metadata.name`、`steam-games.umd.js` 版本查询参数与 `player` 新增在线状态／徽章字段结构。本次未执行运行站点实测。

## 来源

- [1.2.0 官方发行说明（`app-release-dnhldbdi`）](https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-dnhldbdi)
- [1.1.1 官方发行说明（`app-release-zbzfyqnh`）](https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-zbzfyqnh)
- [Halo 应用市场主页与发行历史](https://www.halo.run/store/apps/app-hq8t1vfs/releases)
- [关联 GitHub `1.1.1` 参考源码（无 `1.2.0` Tag）](https://github.com/sailtrack410/plugin-steamview/tree/6b5a88c235f6258d933a425ff6460c63304ca308)
