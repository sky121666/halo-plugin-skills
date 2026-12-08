# halo-plugin-steam 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `steam` |
| Documentation baseline | `1.0.0` |
| Baseline Halo requirement | `>=2.22.1` |
| Source | `https://github.com/Tim0x0/halo-plugin-steam` |
| Evidence | Git tag `v1.0.0` / `7bba040`；核对固定使用指南、Finder/REST 参考与发布说明 |
| Skill policy | `report-only` |

规范运行时插件 ID 为 `steam`；仓库与技能名 `halo-plugin-steam` 仅作检索别名。

## 主题接口

- 路由：`/steam`。
- Finder API：`steamFinder`，方法包含 `getProfile()`、`getRecentGames(limit)`、`getOwnedGames(page, size)`、`getStats()`、`getBadges()`。
- 公开 REST 基础路径：`/apis/api.steam.timxs.com/v1alpha1`，包含 `/profile`、`/games`、`/recent`、`/stats`、`/achievements/{appId}`、`/badges`、`/game-detail/{appId}` 与 `/heatmap/records`。
- 降级与外部依赖：请求失败时 Finder 可能返回 `null`，模板必须对每个区块判空；Steam API Key、Steam ID、隐私设置、代理／CDN 与缓存新鲜度均影响可见数据。

## 1.0.0 关键变化

- 新增活动数据与游戏库后台缓存预热（资料／近期游玩与游戏／徽章独立刷新间隔）。
- 封面图字段调整：`headerImageUrl` 可能为 `null`，须配置占位图兜底；`realHeaderImage` 保留 Steam 原始源地址。
- 下架／不可用状态：游戏对象支持暴露 `delisted`／不可用态，内置 `/steam` 模板展示「不可用」徽章。
- REST 返回统一采用 VO（`OwnedGameVO`、`RecentGameVO`、`ProfileVO` 等），避免暴露内部渲染字段；文档示例推荐优先使用 `playtimeFormatted`。

## 验证边界

核查正常配置、未配置、缓存为空与 Steam API 失败四种状态；检查空资料、空列表、缺封面、分页、热力图，并确保主题模板不泄露 Steam API Key 或后端异常堆栈。本记录未执行站点实测。

## 固定来源

- [主题使用指南（`v1.0.0`）](https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/docs/usage-guide.md)、[Finder 与 REST 参考（`v1.0.0`）](https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/docs/steam-api-reference.md)
- [`v1.0.0` 发布说明](https://github.com/Tim0x0/halo-plugin-steam/releases/tag/v1.0.0)
