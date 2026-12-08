# PluginUmami 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginUmami` |
| Aliases / Store App | `plugin-umami`；应用市场 `app-KfOps` |
| Documentation baseline | `1.5.0` |
| Baseline Halo requirement | `>=2.20.11` |
| Evidence | Git tag `v1.5.0` / `196a36de74da490436fec7e09edef65f47d6f4d2`；2026-12-08 核对 `plugin.yaml`、`settings.yaml`、`UmamiTrackerProcessor.java`、`RssTelemetryUmamiRecorder.java` 与 `README.md` |
| Optional plugin dependency | `PluginFeed?: ">=1.4.0"`（用于 RSS 服务端遥测扩展点） |
| Skill policy | `report-only` |

> 注：源码中 `src/main/resources/plugin.yaml` 的 `spec.version` 为构建占位值 `1.0.0`，实际发行版本由 Git tag `v1.5.0` 决定。

## 主题接口

### 1. `<head>` 追踪脚本注入（`script-injection`）

- 实现类：`run.halo.umami.UmamiTrackerProcessor`（实现 `TemplateHeadProcessor`）。
- 触发条件：读取设置 `plugin-umami-settings`（ConfigMap `plugin-umami-configMap`）的 `basic` 分组；只要 `BasicProp.fetch(settingFetcher)` 产出配置对象，即向每个 Thymeleaf 页面模板的 `<head>` 注入：

```html
<script async defer data-website-id="<websiteId>" src="<endpoint>/<scriptName>"></script>
```

- 设置字段（`group: basic`，表单均标注 `validation: required`）：
  - `endpoint`：Umami 外部访问基地址（**不要**带末尾 `/`）。
  - `scriptName`：脚本文件名；`settings.yaml` 默认值为 `umami.js`（Umami 1.x），Umami 2.x 需手动改为 `script.js`。
  - `websiteId`：对应 `data-website-id`。
  - `url`：Umami 网站共享链接（供 Halo 后台页面 iframe 展示）。
- 已知源码边界：
  - `UmamiTrackerProcessor` **不会**去掉 `endpoint` 末尾的 `/`（末尾带 `/` 会拼出双斜杠 `https://host//script.js`），也**不会**跳过空白或 `null` 字段（已保存空字段时会输出字面量 `null`）。
  - 三个字段通过 `String.formatted` 直接拼入双引号 HTML 属性，未做额外 HTML 转义，仅应视为管理员可信配置。

### 2. 主题内置统计去重守卫（`availability-guard`）

- 若主题自身也提供 Umami 统计代码配置项，渲染前应使用 `pluginFinder.available('PluginUmami')` 做守卫或提示互斥，避免与 `UmamiTrackerProcessor` 重复注入导致 PV/事件双倍上报。
- 本插件**不提供**公开 `@Finder`、公开页面路由、整页覆盖模板、CSS 变量或 `<halo:*>` 自定义标签。

### 3. 可选跨插件 RSS 遥测与控制台权限（非主题直接调用）

- `ext-definitions.yaml` 注册扩展定义 `feed-rss-telemetry-umami-recorder`（扩展点 `feed-telemetry-recorder`），`RssTelemetryConfiguration` 通过 `@ConditionalOnClass(name = "run.halo.feed.TelemetryRecorder")` 在安装 `PluginFeed >=1.4.0` 时启用。
- `RssTelemetryUmamiRecorder` 在 `endpoint` 与 `websiteId` 非空时向 `removeEnd(endpoint, "/") + "/api/send"` 发送 JSON 事件（`type: "event"`，`tag: "RSS Telemetry"`）。
- `umami-role-template.yaml` 定义角色模板 `role-template-view-umami`（UI 权限 `plugin:umami:share-page:view`，授予读取 `plugin-umami-configMap` 的权限）。

## 验证边界

- **模板 `<head>` 钩子**：确认主题所有公开页面均保留标准 `<head>` 供 Halo `TemplateHeadProcessor` 注入，且禁用插件或未配置 `basic` 设置时不破坏页面结构。
- **单页/PJAX/Swup 主题**：确认软路由切换时未重复插入 `<script>` 节点，并与目标 Umami 版本的 `history.pushState` 自动追踪行为一致（避免漏报或双报）。
- **配置值边界**：核查 `endpoint` 无尾部斜杠、Umami 2.x 已将 `scriptName` 改为 `script.js`，且 `websiteId`/`endpoint`/`scriptName` 非空。
- **CSP、iframe 嵌入与 CORS 策略**：启用严格 CSP 的主题/反代需在 `script-src` 与 `connect-src` 放行 `endpoint`；若使用后台共享统计页 iframe，嵌入许可需在 Umami 侧配置 `Content-Security-Policy: frame-ancestors`（或 Umami `>=2.3.0` 的 `ALLOWED_FRAME_URLS`），而涉及跨域请求接口（XHR/fetch/字体等）时另需配置对应的 CORS 响应头（`Access-Control-Allow-Origin` 等）。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.5.0`）](https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/resources/plugin.yaml)
- [UmamiTrackerProcessor.java（`v1.5.0`）](https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/java/run/halo/umami/UmamiTrackerProcessor.java)
- [settings.yaml（`v1.5.0`）](https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/resources/extensions/settings.yaml)
- [ext-definitions.yaml（`v1.5.0`）](https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/resources/ext-definitions.yaml)
- [RssTelemetryUmamiRecorder.java（`v1.5.0`）](https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/java/run/halo/umami/RssTelemetryUmamiRecorder.java)
- [README.md（`v1.5.0`）](https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/README.md)
- [v1.5.0 发行说明](https://github.com/halo-sigs/plugin-umami/releases/tag/v1.5.0)
- 可变网页：[Halo 应用市场页（`app-KfOps`）](https://www.halo.run/store/apps/app-KfOps)
