# PluginSitemap Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginSitemap` |
| Aliases / Store App | `plugin-sitemap`、`sitemap`；应用市场 `app-QDFMI` |
| Documentation baseline | `1.4.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | Git tag `v1.4.0` / `0d2a67e6f61a5c98a8dbae19af544481c3ab40c0`；2026-12-25 核对 `plugin.yaml`、`settings.yml`、`ext-definition.yaml`、`SitemapPluginConfig.java`、`SitemapConsoleEndpoint.java`、`docs/developer.md` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. 公开 XML 与 `robots.txt` 路由（`route`）

- 实现类：`run.halo.sitemap.SitemapPluginConfig`。
- **站点地图索引**：`GET /sitemap.xml`（匹配 `Accept: text/xml`，响应 `Content-Type: text/xml;charset=UTF-8`），输出 `<sitemapindex>`，列出所有非空数据源的分页子 sitemap。若快照为空返回 `204 No Content`；若首次生成失败或处于重试退避期，返回 `503 Service Unavailable` 并附 `Retry-After: 60`。
- **分页子站点地图**：`GET /sitemaps/{filename}`（如 `/sitemaps/posts-1.xml`，匹配 `Accept: text/xml`），单个子 sitemap 最多 50,000 个 URL 且不超过 50MB，直接流式读取磁盘快照（工作目录 `plugins/sitemap-cache`），文件不存在返回 `404`。
- **`robots.txt` 路由**：`GET /robots.txt`（`Content-Type: text/plain`，`Cache-Control: no-cache`）：
  - 当设置项 `robots.enable` 为 `true`（默认）时，输出 `robots.rules` 并追加 `Sitemap: <siteUrl>/sitemap.xml`（仅声明索引，不逐条列出子 sitemap）。
  - 当 `robots.enable` 关闭时，回退为内置默认规则 `User-agent: *\nDisallow: /console`（不附带 `Sitemap:` 行）。
- **设置项**（`sitemap-settings` / ConfigMap `sitemap-configMap`）：
  - `sitemap.refreshIntervalHours`：自动刷新间隔（小时），默认 `6`，范围 `1..168`。过期后访问 `/sitemap.xml` 先返回旧快照并在后台原子重建，保留上一代快照。
  - `robots.enable`（默认 `true`）与 `robots.rules`。
- **控制台运维端点**（`console.api.sitemap.halo.run/v1alpha1`，非匿名主题接口）：`SitemapConsoleEndpoint` 提供状态查询、手动重建、查看单个快照文件条目（`offset`/`limit`）及清理缓存（`DELETE /cache`，并发重建时返回 `409 Conflict`）。
- **与 `1.3.0` 的关键差异**：`1.4.0` 将最低 Halo 版本提升至 `>=2.28.0`，将 `/sitemap.xml` 由单文件改为 `sitemapindex` + `/sitemaps/{name}-{page}.xml` 磁盘快照架构，并新增 `SitemapSource` 扩展点。

### 2. 跨插件 Java 扩展点（`plugin-sdk`）

- Maven/Gradle 依赖：`compileOnly 'run.halo.sitemap:api:1.4.0'`（严禁将 API 打包进消费方插件，避免类加载器隔离导致接口不匹配）；`plugin.yaml` 须声明可选依赖 `"PluginSitemap?": ">=1.4.0 & <2.0.0"`，配置类使用 `@ConditionalOnClass(name = "run.halo.sitemap.SitemapSource")`。
- 扩展点定义（`ext-definition.yaml`）：`sitemap-source`（`run.halo.sitemap.SitemapSource`，`type: MULTI_INSTANCE`）。
  - 内置 5 个来源：`sitemap-posts-source`（`posts`）、`sitemap-pages-source`（`pages`）、`sitemap-categories-source`（`categories`）、`sitemap-tags-source`（`tags`）、`sitemap-list-pages-source`（`list-pages`）。第三方实现须返回全局唯一且仅含 `[a-z0-9-]` 的 `name()`，避免与内置名称冲突。
  - `list(int page, int size)` 页码从 `1` 开始，当前 `size = 1000`；单页超时 10 秒，任意页超时或异常会跳过该来源并清理其部分文件，不影响其他来源；连续 100 页无新增 URL 会提前终止该来源。
  - 可通过 Halo `extensionPointEnabled` 按 `ExtensionDefinition` 的 `metadata.name` 单独启用或禁用指定来源。

## 验证边界

- **路由与缓存验收**：核查主题页脚或 `<head>` 若放置站点地图链接，应指向 `/sitemap.xml` 并以 `pluginFinder.available('PluginSitemap')` 守卫；勿硬编码 `/sitemaps/posts-1.xml` 等子路径。
- **`Accept` 头与反向代理**：`/sitemap.xml` 与 `/sitemaps/{filename}` 绑定了 `accept(MediaType.TEXT_XML)` 断言，核查自定义客户端或监控探针请求头兼容；同时核查反向代理或静态文件未与 `/robots.txt`、`/sitemap.xml` 发生路径抢占。
- **空站与退避状态**：核查无公开内容时 `/sitemap.xml` 返回 `204`，首次构建失败时返回 `503` + `Retry-After: 60`。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/resources/plugin.yaml)
- [settings.yml（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/resources/extensions/settings.yml)
- [ext-definition.yaml（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/resources/extensions/ext-definition.yaml)
- [SitemapPluginConfig.java（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/java/run/halo/sitemap/SitemapPluginConfig.java)
- [SitemapConsoleEndpoint.java（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/src/main/java/run/halo/sitemap/SitemapConsoleEndpoint.java)
- [docs/developer.md（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/docs/developer.md)
- [README.md（`v1.4.0`）](https://github.com/halo-dev/plugin-sitemap/blob/0d2a67e6f61a5c98a8dbae19af544481c3ab40c0/README.md)
- [v1.4.0 发行说明](https://github.com/halo-dev/plugin-sitemap/releases/tag/v1.4.0)
- 可变网页：[Halo 应用市场页（`app-QDFMI`）](https://www.halo.run/store/apps/app-QDFMI)
