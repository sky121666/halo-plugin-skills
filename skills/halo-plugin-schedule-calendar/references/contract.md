# schedule-calendar Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `schedule-calendar` |
| Documentation baseline | `3.6.0` |
| Baseline Halo requirement | `>=2.28.1` |
| Evidence | `v3.6.0` / `b0c16eea53fd852cc1da20a11ae17b9775491f74`；2026-12-25 核对 `plugin.yaml`、`SchedulePageRouter`、`ScheduleCalendarFinder`、`ScheduleApiController`、内置模板与编辑器扩展源码 |
| Skill policy | `report-only` |

> 版本演进提示：`3.5.0`（`requires: >=2.25.0`）起将 `/schedule-calendar` 与 `/schedule-calendar/cards/{name}` 委托给 Thymeleaf 模板并移除 `enablePublicPage` 开关；`3.6.0` 将最低 Halo 要求提高至 `>=2.28.1`，补充编辑器 AI 元数据、适配 Halo 2.28 控制台组件并修复编辑器预览暗色变量。若站点仍运行 `3.5.0`，公开路由、模板变量与 Finder 契约一致，仅 Halo 版本要求不同。

## 主题接口与切面

### 公开路由（`route`）

`SchedulePageRouter` 与 `ScheduleCalendarRoutes` 注册以下公开 `GET` 路由：

| 路径 | 查询/路径参数 | 响应说明 |
| --- | --- | --- |
| `/schedule-calendar` | 可选 `?start=YYYY-MM-DD`（非法日期返回 `400`） | 公开周历与事项页面（模板 `schedule-calendar`） |
| `/schedule-calendar/cards/{name}` | 路径变量 `name`（不存在时返回 `404`） | 单事项嵌入式卡片页面（模板 `schedule-calendar-card`） |
| `/schedule-calendar.ics` | 无 | `text/calendar; charset=UTF-8`，仅导出已启用的本地事项（不含外部 ICS 订阅） |

### 模板覆盖与文章卡片（`template`）

`SchedulePageRouter` 通过 `templateNameResolver.resolveTemplateNameOrDefault(exchange, template)` 解析模板；主题可在 `templates/` 下放置同名文件覆盖默认外观：

1. **`templates/schedule-calendar.html`**（`_templateId = "schedule-calendar"`）：
   - `title` (`String`)：公开页面标题（取自插件设置）
   - `view` (`WeekViewResponse`)：周视图对象（含 `days`、`summary`、`weekStart`、`serverTime`、`zoneId` 等）
   - `favicon` (`String`，可不存在)：仅在站点已配置 favicon 时写入，未配置时省略
2. **`templates/schedule-calendar-card.html`**（`_templateId = "schedule-calendar-card"`）：
   - `title` (`String`)、`color` (`String`，缺省 `#3b82f6`)、`summary` (`String`)、`summaryClass` (`String`)
   - 可空字段（空白转为 `null`）：`nextOccurrenceLabel`、`sourceLabel`、`location`、`description`
3. **文章正文日程卡片 DOM**：编辑器节点 `scheduleCard` 在已选事项时输出 `<div data-type="schedule-card" data-name="..."><iframe src="/schedule-calendar/cards/{name}" loading="lazy" ... onload="..."></iframe></div>`（通过 `onload` 读取同源 `.schedule-card` 高度自适应 iframe 高度）；未选事项时输出占位 `div`。内置 `schedule-calendar-card.html` 采用浅色硬编码配色（`#ffffff` 背景、`#111827` 文字、`#e5e7eb` 边框），深色主题需自行覆盖 `templates/schedule-calendar-card.html`。

### 主题 Finder 与可用性守卫（`finder`、`availability-guard`）

`ScheduleCalendarFinderImpl` 暴露 `@Finder("scheduleCalendarFinder")`，在主题普通页面调用前须先用 `pluginFinder.available('schedule-calendar')` 守卫：

| 方法签名 | 返回类型 | 说明 |
| --- | --- | --- |
| `scheduleCalendarFinder.week(String start)` | `Mono<WeekViewResponse>` | 指定周起始日期（`YYYY-MM-DD`，可空表示本周）的周视图 |
| `scheduleCalendarFinder.summary()` | `Mono<SummaryResponse>` | 当前状态与下一事项摘要 |
| `scheduleCalendarFinder.day(String date)` | `Mono<DayView>` | 指定日期（`YYYY-MM-DD`，可空表示今日）的占用与空闲时间块 |
| `scheduleCalendarFinder.range(String start, String end)` | `Flux<OccurrenceResponse>` | 指定日期区间内展开后的事项发生记录 |
| `scheduleCalendarFinder.upcoming(Integer limit)` | `Flux<OccurrenceResponse>` | 未来即将发生的事项列表 |
| `scheduleCalendarFinder.get(String name)` | `Mono<ScheduleCardResponse>` | 按资源名获取单个事项卡片数据 |
| `scheduleCalendarFinder.listAll()` | `Flux<ScheduleCardResponse>` | 获取全部事项卡片数据 |

### 公开 REST API（`rest-api`）

基础路径 `/apis/api.schedule.calendar.sunny.dev/v1alpha1`：

| 方法与路径 | 权限 | 用途 |
| --- | --- | --- |
| `GET /weeks?start=YYYY-MM-DD` | 公开匿名 | 获取周视图（含 `serverTime`、`zoneId`、`summary`） |
| `GET /summary` | 公开匿名 | 获取当前状态与下一事项摘要 |
| `GET /days?date=YYYY-MM-DD` | 公开匿名 | 获取单日占用与空闲时间块 |
| `GET /occurrences?start=...&end=...` | 公开匿名 | 获取区间内展开后的发生记录 |
| `GET /upcoming?limit=10` | 公开匿名 | 获取未来事项列表 |
| `GET /entrycards`、`GET /entrycards/{name}` | 公开匿名 | 获取基础事项卡片列表或单个卡片 |
| `GET /public-meta` | 公开匿名 | 返回经 `ExternalLinkProcessor` 处理的 `publicPagePath` 与 `publicIcalPath` |
| `POST /external-calendar-validations`、`POST /external-calendar-refreshes` | 管理权限（`plugin:schedule-calendar:manage`） | 校验与刷新外部 ICS 订阅，前端主题不得匿名调用 |

## 验证边界

- 覆盖验证：分别检查未覆盖与覆盖 `templates/schedule-calendar.html`、`templates/schedule-calendar-card.html` 时的渲染结果，核对 `?start=` 非法日期 400 处理、未知卡片名 404 处理及无事项空态。
- 守卫与暗色验证：停用插件后验证带 `pluginFinder.available('schedule-calendar')` 守卫的模板不报错；检查文章内嵌 `div[data-type="schedule-card"]` 的同源 iframe 高度同步与明暗配色。
- 外部 ICS 订阅合并、循环展开、控制台权限与备份恢复未在本静态审查中执行站点实测。

## 固定来源

- [README 与主题/Finder/API 文档](https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/README.md)
- [plugin.yaml 清单与 Halo 要求](https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/src/main/resources/plugin.yaml)
- [3.6.0 发行说明](https://github.com/hyrchen/halo-plugin-schedule-calendar/releases/tag/v3.6.0)
- [SchedulePageRouter.java](https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/src/main/java/run/halo/schedule/calendar/SchedulePageRouter.java)、[ScheduleCalendarFinder.java](https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/src/main/java/run/halo/schedule/calendar/ScheduleCalendarFinder.java)、[ScheduleApiController.java](https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/src/main/java/run/halo/schedule/calendar/ScheduleApiController.java)
- [schedule-card-extension.ts](https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/ui/src/editor/schedule-card-extension.ts)
