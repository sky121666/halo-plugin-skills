# plugin-online 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `online` |
| Documentation baseline | `1.0.5` |
| Baseline Halo requirement | `>=2.23.0` |
| Source | `https://github.com/Zyx-2012/plugin-online` |
| Evidence | Git tag `1.0.5` / `b8e9a17`；固定 README 核实页脚脚本注入、WebSocket、REST API 与主题示例 |
| Skill policy | `report-only` |

规范运行时插件 ID 为 `online`；仓库与技能名 `plugin-online` 仅作检索别名。

## 主题接口

- 注入方式：插件通过 `TemplateFooterProcessor` 向页面注入前端脚本。
- 实时连接与阅读进度：前端建立 WebSocket 上报当前页面路径与滚动进度，并可展示同页其他匿名读者位置。
- 公开 REST 基础路径：`/apis/online-user.zyx2012.cn/v1alpha1`，涵盖 `/stats`、`/stats/summary` 与 `/stats/reading-progress?uri=...`；主题可选拉取 `/stats/summary` 展示总在线人数。
- **Swup／PJAX 离页请求取消约束（`rest-api`）**：在 Swup／PJAX 软路由中主动请求 `/apis/online-user.zyx2012.cn/v1alpha1/stats`（含 `/stats/summary` 等统计端点）时，必须通过 `AbortController` 传入 `AbortSignal`，并在 Swup 离页钩子中调用 `abort()` 取消未完成的在途请求，避免慢响应在切页后回写至新页面 DOM 或引发连续切页时的无效请求堆积。
- 隐私边界：匿名标识不得当作真实用户身份，主题输出禁止暴露 IP、真实身份或原始会话 ID。

## 验证边界

核查脚本未注入、WebSocket 不可用与接口失败时的降级；检查阅读进度指示点与固定顶栏、侧栏及移动端安全区是否遮挡冲突；启用 Swup／PJAX 时，核查快速切页后 `/v1alpha1/stats` 在途请求能经 `AbortSignal` 取消且不回写旧页状态。本记录未执行站点实测。

## 2026-12-18 源码复核

自定义组件可监听 `online-monitor:progress-updated`，用 `detail.progressList` 显示剔除自己的读者列表。`fullProgressList` 保留全量。服务端尚未绑定 token 时会忽略进度，首条消息为空不代表同页无其他读者。

[PageOnlineHandler.java 110–128](https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/src/main/java/cn/zyx2012/online/handler/PageOnlineHandler.java#L110-L128)、[PageOnlineHandler.java 146–156](https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/src/main/java/cn/zyx2012/online/handler/PageOnlineHandler.java#L146-L156)、[client.js 313–330](https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/src/main/resources/static/js/client.js#L313-L330)。

## 固定来源

- [API 与主题示例（`1.0.5`）](https://github.com/Zyx-2012/plugin-online/blob/b8e9a1721716b7154280eb50199305e5c8207f74/README.md#api)、[Git Tags](https://github.com/Zyx-2012/plugin-online/tags)
