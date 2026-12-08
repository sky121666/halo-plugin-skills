# link-submit 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `link-submit` |
| Documentation baseline | `1.0.7` |
| Baseline Halo requirement | `>=2.22.1` |
| Source | `https://github.com/chengzhongxue/link-submit` |
| Evidence | Git tag `1.0.7` / `3a630b9`；固定主题指南与 OpenAPI 核实 `LinkSubmitWidget.open()`、CSS 变量与匿名提交接口 |
| Skill policy | `report-only` |

## 主题接口

- 可用性守卫：`pluginFinder.available('link-submit')`。
- 触发接口：`LinkSubmitWidget.open()`，提供访客自助友链申请与修改弹窗。
- 样式定制：支持 `--link-submit-widget-base-font-size`、`--link-submit-widget-base-font-family`、`--link-submit-widget-base-rounded` 及背景、遮罩层、表单、边框、标签与占位符颜色等 CSS 变量。
- 与 `PluginLinks` 的关系：常配合友链页使用，但除非目标项目明确确认，勿假定两者生命周期或启停状态绑定。

## 可选直连 REST API

维护者指南另提供匿名接口：`POST /apis/anonymous.link.submit.kunkunyu.com/v1alpha1/linksubmits/-/submit` 与 `GET /apis/anonymous.link.submit.kunkunyu.com/v1alpha1/linkgroups`。提交字段包含 `type`（`add`/`update`）、`displayName`、`url`、`logo`、`email`、`description`、`updateDescription`、`groupName`、`rssUrl`。自建表单前须核对当前校验与权限规则，勿静默替换既有可用弹窗或于审计期间提交真实数据。

## 验证边界

确认插件不可用时不渲染提交入口；核查弹窗开关、必填校验、错误与成功态、重复提交、移动端布局及浅色／深色模式下的 CSS 变量覆盖。本记录未执行站点实测。

## 固定来源

- [主题集成指南（`1.0.7`）](https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D)、[OpenAPI（`1.0.7`）](https://github.com/chengzhongxue/link-submit/blob/3a630b91323dbe0a4d3cd96802f6705c178df232/api-docs/openapi/v3_0/linkSubmitApi.json)
- [维护者文档（可变）](https://docs.kunkunyu.com/docs/link-submit/theme)、[Git Tags](https://github.com/chengzhongxue/link-submit/tags)
