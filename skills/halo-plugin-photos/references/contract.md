# PluginPhotos 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginPhotos` |
| Documentation baseline | `2.1.2` |
| Baseline Halo requirement | `>=2.22.0` |
| Source | `https://github.com/halo-sigs/plugin-photos` |
| Evidence | Git tag `v2.1.2` / `64e3b2f`；核对固定主题 API、OpenAPI 与发布说明 |
| Skill policy | `report-only` |

## 主题接口

- 路由与模板：`/photos`（`photos.html`）与 `/photos/{name}`（`photo.html`）。
- Finder API：`photoFinder`，支持 `groupBy`、`listAll`、`listBy(group)` 及带／不带分组的分页 `list`；另提供匿名只读 REST API 供客户端渲染。
- 数据字段：支持名称、描述、链接、封面、标签、分组、EXIF／相机参数与尺寸（均需判空，勿假设每张图都有 EXIF）。
- 评论对象：按固定指南使用 `group="core.halo.run"`、`kind="Photo"` 及 `metadata.name`。

## 导航上下文与错误边界

- 优先使用 `photoUrl` 构建链接；`detail(photo)` 仅携带 `group/page/size` 上下文，避免手拼查询串。
- 详情页变量包括 `neighbors`、可空 `prev/next`、`position`、`total`、`backUrl` 与 `photo`，须保留返回列表上下文并对相邻项判空。
- 旧路径 `/photos/page/{page}` `301` 重定向到查询分页；缺失／已删图片返回 `404`；分组不匹配时剥离错误分组并 `302` 重定向。
- **无详情默认模板回退**：主题未提供 `photo.html` 时会触发 Halo 缺模板行为，插件不内置详情页兜底。
- **`2.1.1 → 2.1.2`**：`PhotoRouter` 改为渲染前解析列表／详情标题（非阻塞优化），路由、模板、Finder 与公开数据结构未变。

## 验证边界

核查 `/photos` 与真实 `/photos/{name}` 详情页渲染、空相册、缺封面、无 EXIF 字段、分组／标签筛选及缺失 `photo.html` 时的行为。本记录未执行站点实测。

## 2026-12-18 源码复核

详情的 `neighbors` 窗口最多 5 张，包含当前图片。窗口靠近首尾时会移动，不能用固定下标识别当前图片。列表和详情返回链接都保留分组与分页上下文。源码清单中的 `1.0.0` 不能代替发行标签 `v2.1.2` 判断部署版本。

[PhotoRouter.java 51–81](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/java/run/halo/photos/PhotoRouter.java#L51-L81)、[PhotoRouter.java 145–152](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/java/run/halo/photos/PhotoRouter.java#L145-L152)、[PhotoRouter.java 186–202](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/java/run/halo/photos/PhotoRouter.java#L186-L202)、[PhotoRouter.java 251–260](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/java/run/halo/photos/PhotoRouter.java#L251-L260)、[plugin.yaml 4–12](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/src/main/resources/plugin.yaml#L4-L12)。

## 固定来源

- [主题 API（`v2.1.2`）](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/dev/theme-api.md)、[OpenAPI（`v2.1.2`）](https://github.com/halo-sigs/plugin-photos/blob/64e3b2faf38e265e52666d76b96452254dbfa5a0/api-docs/openapi/v3_0/photosApi.json)
- [`v2.1.2` 发布说明](https://github.com/halo-sigs/plugin-photos/releases/tag/v2.1.2)
