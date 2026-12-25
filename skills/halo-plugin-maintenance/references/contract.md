# maintenance Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `maintenance` |
| Aliases / Store App | `plugin-maintenance`；应用市场 `app-umgvtji6` |
| Documentation baseline | `1.1.0` |
| Baseline Halo requirement | `>=2.22.10` |
| Evidence | Git tag `1.1.0` / `38ceb3af4ff07348c075f555490074ded2f43cd8`；2026-12-25 核对 `plugin.yaml`、`settings.yaml`、`BasicConfig.java`、`MaintenanceFilter.java`、`MaintenanceRouter.java`、`templates/maintenance.html` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. 维护页路由与模板覆盖（`route`、`template`）

- 实现类：`com.kunkunyu.maintenance.theme.MaintenanceRouter`。
- 公开路由：`GET /maintenance`，始终返回 `200 OK` 并通过 `TemplateNameResolver.resolveTemplateNameOrDefault(exchange, "maintenance")` 解析模板（即使未开启维护模式也可直接访问 `/maintenance` 预览）。
- 主题覆盖路径：`templates/maintenance.html`（若主题未提供，则回退至插件内置 `src/main/resources/templates/maintenance.html`）。
- 注入的模板模型变量：
  - `title`（`String`）：来自 `basic.title`（默认 `"维护中"`），内置模板以 `th:text="${title}"` 渲染。
  - `description`（`String`）：来自 `basic.description`（HTML 代码编辑器字段），内置模板以 `th:utext="${description}"` 输出原始 HTML。
  - `_templateId`（`ModelConst.TEMPLATE_ID`）：固定为 `"maintenance"`。
- 注意：`MaintenanceRouter` 不向模型注入维护结束时间或倒计时字段（`startTime`/`endTime`/`cycle*` 仅用于服务端过滤器判断，未暴露给模板）。

### 2. 全局请求拦截与白名单规则（`MaintenanceFilter`）

- 实现类：`com.kunkunyu.maintenance.MaintenanceFilter`（实现 Halo `AdditionalWebFilter`）。
- 拦截条件：同时满足 `GET`（`/**`、`/`）、`Accept` 明确匹配 `text/html`（忽略 `*/*` 通配）且不在排除列表中。
- 排除路径：`/maintenance`、`/favicon.*`、`/login`、`/login/**`、`/logout`、`/signup`、`/signup/**`、`/password-reset/**`、`/challenges/**`、`/oauth2/**`、`/social/**`、`/console/**`、`/uc/**`、`/apis/**`、`/themes/{themeName}/assets/{*resourcePaths}`、`/plugins/{pluginName}/assets/**`、`/webjars/**`、`/js/**`、`/styles/**`、`/halo-tracker.js`、`/images/**`。
- 触发条件（配置组 `basic`，`maintenance-settings` / `maintenance-configMap`）：
  - `enabled` 为 `true`（默认 `false`）。
  - 白名单判断从会话 `SPRING_SECURITY_CONTEXT` 提取用户名（未登录为 `anonymousUser`）：
    - `whitelistMode = "login"`（默认）：任意已登录用户放行。
    - `whitelistMode = "user"`：仅 `whitelist` 列表内用户名放行。
  - 时间判断（使用服务端本地时区 `LocalDateTime.now()`）：
    - `maintenanceType = "always"`（默认）：始终拦截。
    - `maintenanceType = "timing"` 且 `repetitionCycle = false`：`now` 介于 `startTime` 与 `endTime` 之间时拦截。
    - `maintenanceType = "timing"` 且 `repetitionCycle = true`：当前星期（`1..7`）命中 `cycle` 且当前时间介于 `cycleStartTime` 与 `cycleEndTime` 之间时拦截。
- 重定向行为：命中拦截时返回 `302 Found`，`Location` 经 `externalLinkProcessor.processLink("/maintenance")` 解析。

## 验证边界

- **主题模板覆盖**：主题若提供 `templates/maintenance.html`，须同时处理 `title` 与 `description` 为空时的版面，且 `description` 含 HTML 段落/强调标签时在浅色与深色模式下保持可读。
- **静态资源与独立性**：`maintenance.html` 加载的样式/脚本应位于 `/themes/{themeName}/assets/**` 或内联，避免请求自定义非排除 HTML 路由导致重定向循环；若主题使用 PJAX/局部导航，需确认遭遇 `302 -> /maintenance` 时的整页回退行为。
- **白名单与定时边界**：核查未登录访客、普通已登录用户与白名单用户在 `login`/`user` 两种模式下的访问结果，以及 `repetitionCycle` 跨午夜时间段（源码使用 `isAfter(start) && isBefore(end)`，不支持跨日区间）的边界。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/resources/plugin.yaml)
- [settings.yaml（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/resources/extensions/settings.yaml)
- [BasicConfig.java（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/java/com/kunkunyu/maintenance/BasicConfig.java)
- [MaintenanceFilter.java（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/java/com/kunkunyu/maintenance/MaintenanceFilter.java)
- [MaintenanceRouter.java（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/java/com/kunkunyu/maintenance/theme/MaintenanceRouter.java)
- [templates/maintenance.html（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/resources/templates/maintenance.html)
- [README.md（`1.1.0`）](https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/README.md)
- [1.1.0 发行说明](https://github.com/chengzhongxue/plugin-maintenance/releases/tag/1.1.0)
- 可变网页：[Halo 应用市场页（`app-umgvtji6`）](https://www.halo.run/store/apps/app-umgvtji6)
