---
name: halo-plugin-schedule-calendar
description: "Halo 日程日历插件（schedule-calendar）契约：公开周历与卡片路由、Thymeleaf 模板覆盖、scheduleCalendarFinder、编辑器卡片嵌入与公开 REST/iCal 接口。"
---

# Halo `schedule-calendar` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
- 在任意普通主题模板中调用 `scheduleCalendarFinder` 前，必须以 `pluginFinder.available('schedule-calendar')` 守卫，防止插件停用或卸载时引发模板渲染异常。
- 文章正文中的编辑器日程卡片输出 `div[data-type="schedule-card"]` 与同源 `<iframe src="/schedule-calendar/cards/{name}">`；主题正文样式与安全策略须保留该容器与同源 iframe 高度自适应，内置卡片模板默认浅色配色，暗色主题需通过覆盖 `templates/schedule-calendar-card.html` 适配。
