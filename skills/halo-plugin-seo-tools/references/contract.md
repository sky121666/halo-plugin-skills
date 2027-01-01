# seo-tools Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方发行说明、商店附件元数据和当前文档，未在目标站点实测；上一版 `1.12.0` 见 [history/1.12.0/contract.md](history/1.12.0/contract.md)，Halo `2.26 / 2.27` 站点见 [history/1.11.1/contract.md](history/1.11.1/contract.md)。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `seo-tools` |
| Documentation baseline | `1.12.1` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | 2027-01-01 核对官方发行 `1.12.1`（`app-release-zrh0oir9`）、商店附件元数据（`plugin-seo-tools-1.12.1.jar`）与当前文档；无公开固定源码与 `compareUrl` |
| Skill policy | `report-only` |

## 主题接口

- 主题可用 `pluginFinder.available('seo-tools')` 区分插件可用与禁用。核对服务端输出的 canonical、description、Open Graph、X 卡片与 Schema.org 结构化数据字段。主题仅补所缺字段，保留插件已给出的规范链接和分享信息。
- 局部导航（Swup / PJAX / Turbo）时同时核对新页面的标题、链接、图片与摘要。删除上一页残留的主题回退值，避免产生多条互相冲突的 canonical 或同名元数据。
- 微信分享脚本仅在微信、QQ 浏览器中异步加载。插件启动或微信分享凭据变更后，要等后台刷新成功才能启用自定义分享。不要依赖未公开的内部全局变量或固定加载时刻。

## 1.12.0 → 1.12.1（含闭源人工复核项）

- **最低 Halo 要求维持 `>=2.28.0`**：`1.12.1`（`plugin-seo-tools-1.12.1.jar`，`metadataName: seo-tools`）延续 Halo `2.28.0` 及以上要求；Halo `2.26 / 2.27` 站点请继续使用 [1.11.1 快照](history/1.11.1/contract.md)。
- **控制台规范对齐与 FreeBSD 兼容修复**：
  - 控制台页面布局对齐 Halo 控制台规范，统一页面边距。
  - 修复 FreeBSD 平台下 SQLite 原生库缺失导致插件无法加载的问题。
- **需人工复核的前台接口细节（闭源发行无 `compareUrl`）**：官方发行说明未声明前台 `<head>` 元数据、重定向匹配或微信分享脚本协议变更；因闭源制品无公开源码差异，升级至 `1.12.1` 仍须人工复核：
  1. 文章页、独立页与列表页的服务端 `<head>`（`canonical`、`meta[name="description"]`、`og:*`、`twitter:*`、JSON-LD）实际输出是否与主题兜底标签无重复；
  2. 局部导航（Swup / PJAX）与忽略大小写重定向规则联动时的响应跟随与地址栏同步；
  3. 微信与 QQ 客户端内的异步分享脚本加载及自定义分享卡片预览。

## 1.11.1 → 1.12.0（含闭源人工复核项）

- **最低 Halo 要求提升至 `>=2.28.0`**：`1.12.0`（`plugin-seo-tools-1.12.0.jar`）要求 Halo `2.28.0` 及以上版本，软授权需 Halo 应用市场插件 `>=1.19.0`；Halo 2.26 / 2.27 站点请继续使用 [1.11.1 快照](history/1.11.1/contract.md)。
- **链接重定向忽略大小写匹配与控制台适配**：
  - 链接重定向规则新增按规则独立开启**忽略大小写匹配**（未开启时保持原有区分大小写行为），并在设置页支持内联展开对照编辑。
  - 控制台界面迁移至 Halo 2.28 组件与设计令牌（支持浅色／深色主题），修复页面切换或容器缩放后图表尺寸异常及仪表盘爬虫组件默认宽度截断问题。
- **需人工复核的前台接口细节（闭源发行无 `compareUrl`）**：官方发行说明与在线文档未声明 `<head>` 元数据标签结构或微信分享注入协议变更；因闭源制品无公开源码差异，站点升级至 Halo 2.28 + `1.12.0` 时须人工复核：
  1. 文章页、独立页与列表页的服务端 `<head>`（`canonical`、`meta[name="description"]`、`og:*`、`twitter:*`、JSON-LD）实际输出是否与主题兜底标签无重复；
  2. 开启忽略大小写重定向规则后，客户端无刷新路由（Swup / PJAX）预取或跳转命中重定向路径时的响应跟随与地址栏同步；
  3. 微信与 QQ 客户端内的异步分享脚本加载及自定义分享卡片预览。

## 验证边界

确认站点满足 Halo `>=2.28.0`（软授权另需应用市场插件 `>=1.19.0`）；对照插件启用和停用时的直达、换页、忽略大小写重定向与后退结果，检查空摘要和无封面页面。微信聊天、朋友圈及 QQ 分享预览需要在相应客户端另验，浏览器中的元数据检查无法代替分享结果。

## 来源与时效

- [1.12.1 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-FNGbT/releases/app-release-zrh0oir9)、[1.12.0 发行说明](https://www.halo.run/store/apps/app-FNGbT/releases/app-release-63iqzv7w)、[1.11.1 发行说明](https://www.halo.run/store/apps/app-FNGbT/releases/app-release-mbl4krsp)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-FNGbT)。核对 `application.status.artifactIdentity.metadataName` 与发行附件 `latestRelease.assets[].spec.artifact.metadataName` 是否一致，再检查附件的 `version` 和 `requires`。该接口随上游更新，只有附件版本与本基线一致时才可作为本版证据。
- [官方文档](https://www.halo.run/docs/plugin-seo-tools)和下列指南随版本更新。无公开固定源码，升级前须复核实际注入条件、资源路径及切页行为。
- [社交媒体优化](https://www.halo.run/docs/plugin-seo-tools/usage/smo)
