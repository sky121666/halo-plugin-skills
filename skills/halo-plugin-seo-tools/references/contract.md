# seo-tools Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店元数据和当前文档，未在目标站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `seo-tools` |
| Documentation baseline | `1.11.1` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-12-13 核对官方发行 `1.11.1` 与当前主题文档；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口

- 主题可用 `pluginFinder.available('seo-tools')` 区分插件可用与禁用。核对服务端输出的 canonical、description、Open Graph 和 X 卡片字段。主题仅补所缺字段，保留插件已给出的规范链接和分享信息。
- 局部导航时同时核对新页面的标题、链接、图片与摘要。删除上一页残留的主题回退值，避免产生多条互相冲突的 canonical 或同名元数据。
- 1.11.1 优化元数据生成和重定向处理。微信分享脚本仅在微信、QQ 浏览器中异步加载。插件启动或微信分享凭据变更后，要等后台刷新成功才能启用自定义分享。不要依赖未公开的内部全局变量或固定加载时刻。

## 验证边界

对照插件启用和停用时的直达、换页与后退结果，检查空摘要和无封面页面。微信聊天、朋友圈及 QQ 分享预览需要在相应客户端另验，浏览器中的元数据检查无法代替分享结果。

## 来源与时效

- [1.11.1 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-FNGbT/releases/app-release-mbl4krsp)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-FNGbT)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/plugin-seo-tools)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [社交媒体优化](https://www.halo.run/docs/plugin-seo-tools/usage/smo)
