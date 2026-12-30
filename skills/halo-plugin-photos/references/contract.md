# PluginPhotos 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginPhotos` |
| Documentation baseline | `2.2.1` |
| Baseline Halo requirement | `>=2.28.0` |
| Source | `https://github.com/halo-sigs/plugin-photos` |
| Evidence | Git tag `v2.2.1` / `c834c34a43fbd1075085ba5fd621de70026570d1`；2026-12-30 核对 `plugin.yaml`、`v2.2.0...v2.2.1` 源码差异与发行说明 |
| Skill policy | `report-only` |

## 从 [2.2.0](history/2.2.0/contract.md) 升级

- **纯控制台界面修复（前台路由、内置默认模板、主题同名覆写、`group` 上下文、`photoFinder` 与公开 REST API 零变化）**：图库网格与列表视图（`PhotoGridItem.vue`、`PhotoTable.vue`）为外部图片缩略图补充 `@error="utils.attachment.handleThumbnailError(...)"` 失败自动回退原图（#95）；列表视图标签 `VTag` 尺寸由 `xs` 调整为 `md`（#94）。

## 从 [2.1.2](history/2.1.2/contract.md) 升级

- **最低 Halo 版本提升至 `>=2.28.0`**：Halo `2.22–2.27` 站点请继续使用 [2.1.2 快照](history/2.1.2/contract.md)。Console 迁移至 Vite 与 Halo 2.28 组件／设计令牌；修复仅具 `plugin:photos:manage` 权限用户的图片上传权限问题。
- **内置 `/photos` 与 `/photos/{name}` 默认模板（`template`）**：`PhotoRouter` 改为通过 `TemplateNameResolver.resolveTemplateNameOrDefault` 解析 `photos` / `photo` 模板，主题未提供同名模板时自动回退插件内置模板（改变 `2.1.2` 无 `photo.html` 兜底的行为）；内置模板通过 `th:replace="~{layout :: html(head = ~{::head}, content = ~{::content})}"` 复用主题页面布局契约，提供零优先级 `:where(...)` 基础样式、稳定 BEM 类名（`.photos-page` / `.photos-groups` / `.photos-grid` / `.photos-card` / `.photos-pagination` 与 `.photo-page` / `.photo-back` / `.photo-figure` / `.photo-details` / `.photo-exif` / `.photo-navigation` / `.photo-neighbors` / `.photo-comments`）和 `data-*` 属性，便于主题仅通过 CSS 定制，同时保留同名模板覆写能力。
- **`/photos` 上下文新增 `group` 变量（`route`, `template`）**：`PhotoRouter` 在列表页模型中新增 `group`（`String | null`，对应 URL 的 `group` 查询参数）。
- **公开 REST API 新增可选 `language` 参数（`rest-api`）**：OpenAPI 公开图库与分组只读列表接口新增可选 `language`（BCP 47 语言标签）查询参数；`PhotoVo` 继续剥离 `exif.gpsLatitude`、`exif.gpsLongitude`、`exif.gpsAltitude` 以保护隐私。

## 主题接口

- 路由与模板：`/photos`（`photos.html`）与 `/photos/{name}`（`photo.html`），优先命中主题同名模板，未提供时回退内置默认模板。
- 列表上下文：`groups`（`List<PhotoGroupVo>`）、`photos`（`UrlContextListResult<PhotoVo>`）、`group`（`String | null`）、`photoUrl`（`PhotoUrlBuilder`）、`title`（`String`）。
- Finder API：`photoFinder`，支持 `groupBy`、`listAll`、`listBy(group)` 及带／不带分组的分页 `list`；另提供匿名只读 REST API（支持可选 `language` 查询参数）。
- 数据字段：支持名称、描述、链接、封面、标签、分组、EXIF／相机参数与尺寸（均需判空，勿假设每张图都有 EXIF）。
- 评论对象：按固定指南使用 `group="core.halo.run"`、`kind="Photo"` 及 `metadata.name`。

## 导航上下文与错误边界

- 优先使用 `photoUrl` 构建链接；`detail(photo)` 仅携带 `group/page/size` 上下文，避免手拼查询串。
- 详情页变量包括 `neighbors`（最多 5 张滑动窗口，靠近首尾时会移动，不可用固定下标识别当前图）、可空 `prev/next`、`position`、`total`、`backUrl` 与 `photo`，须保留返回列表上下文并对相邻项判空。
- 旧路径 `/photos/page/{page}` `301` 重定向到查询分页；缺失／已删图片返回 `404`；分组不匹配时剥离错误分组并 `302` 重定向。
- 源码 `plugin.yaml` 中 `spec.version` 仍为 `1.0.0`，不能代替发行标签 `v2.2.1` 判断部署版本。

## 验证边界

核查 Halo `>=2.28.0`（`2.22–2.27` 保留 `2.1.2`）、`/photos` 与 `/photos/{name}` 主题同名模板覆写优先级、`group` 上下文变量、若使用内置默认模板则核对 `layout :: html(head, content)` 契约及 `:where(...)` / BEM 样式兼容性；同时验证 `photoFinder` 与公开 REST API（含可选 `language`）、空相册、缺封面、无 EXIF 判空、隐私 GPS 字段剥离及 `neighbors`/`backUrl` 上下文。本记录未执行站点实测。

## 固定来源

- [主题 API（`v2.2.1`）](https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/dev/theme-api.md)、[OpenAPI（`v2.2.1`）](https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/api-docs/openapi/v3_0/photosApi.json)
- [plugin.yaml（`v2.2.1`）](https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/src/main/resources/plugin.yaml)
- [PhotoRouter.java（`v2.2.1`）](https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/src/main/java/run/halo/photos/PhotoRouter.java)
- [内置默认模板 `photos.html`](https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/src/main/resources/templates/photos.html)、[`photo.html`](https://github.com/halo-sigs/plugin-photos/blob/c834c34a43fbd1075085ba5fd621de70026570d1/src/main/resources/templates/photo.html)
- [`v2.2.1` 发布说明](https://github.com/halo-sigs/plugin-photos/releases/tag/v2.2.1)、[`v2.2.0 → v2.2.1` 源码对比](https://github.com/halo-sigs/plugin-photos/compare/v2.2.0...v2.2.1)、[`v2.2.0` 发布说明](https://github.com/halo-sigs/plugin-photos/releases/tag/v2.2.0)、[`v2.1.2 → v2.2.0` 源码对比](https://github.com/halo-sigs/plugin-photos/compare/v2.1.2...v2.2.0)
