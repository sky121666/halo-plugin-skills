# PluginFeed 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginFeed` |
| Aliases / Store App | `plugin-feed`、`feed`；应用市场 `app-KhIVw` |
| Documentation baseline | `1.5.0` |
| Baseline Halo requirement | `>=2.21.0` |
| Evidence | Git tag `v1.5.0` / `24131f1bc7d1c6bffcdf2a192127af886d0ac0bb`；2026-12-08 核对 `app/src/main/resources/plugin.yaml`、`settings.yaml`、`ext-definition.yaml`、`roleTemplates.yaml`、`FeedPluginEndpoint.java`、`TelemetryEndpoint.java`、`*PostRssProvider.java`、`docs/developer.md` 与 `README.md` |
| Skill policy | `report-only` |

## 主题接口

### 1. 公开 RSS 2.0 XML 路由（`route`、`rss-feed`）

- 实现类：`run.halo.feed.FeedPluginEndpoint`（响应 `Content-Type: application/xml`）。
- 默认内置订阅路由：
  - **全站文章订阅**：`GET /feed.xml` 或 `GET /rss.xml`
  - **按分类订阅**：`GET /feed/categories/{slug}.xml`（`CategoryPostRssProvider`，受 `basic.enableCategories` 控制，默认 `true`）
  - **按标签订阅**：`GET /feed/tags/{slug}.xml`（`TagPostRssProvider`，**注意**：源码第 34 行 `.filter(BasicProp::isEnableCategories)` 同样复用 `basic.enableCategories`，关闭该开关会**同时禁用分类和标签**订阅路由！）
  - **按作者订阅**：`GET /feed/authors/{author}.xml`（`AuthorPostRssProvider`，受 `basic.enableAuthors` 控制，默认 `true`）
- **已核实的 README 与源码差异**：`README.md` 将标签订阅写作 `/feed/tags/{name}.xml`，但固定源码 `TagPostRssProvider.java` 的路径模板为 `/tags/{slug}.xml`（挂在 `/feed/` 前缀下），且调用 `postService.getTagBySlug(slug)` 与 `listPostByTagSlug(..., tagSlug)`，**实际参数为标签 `slug` 而非 `metadata.name`**！
- 主题 `<head>` 自动发现建议：在主题布局中通过 `pluginFinder.available('PluginFeed')` 守卫后输出 `<link rel="alternate" type="application/rss+xml" title="..." href="/feed.xml" />`（插件本身不通过 `TemplateHeadProcessor` 自动插入该 `<link>`）。
- 设置项（`plugin-feed-setting` / ConfigMap `plugin-feed-config`，`group: basic`）：
  - `enableCategories`（默认 `true`）、`enableAuthors`（默认 `true`）
  - `descriptionType`：`excerpt`（默认，摘要）或 `content`（全文）
  - `outputNum`：输出条数（默认 `20`，最小 `1`）
  - `rssExtraTags`：注入额外的 RSS XML 标签（原始 HTML/XML 代码块）

### 2. 匿名订阅源列表与遥测像素端点（`rest-api`）

- **订阅源列表接口**：`GET /apis/api.feed.halo.run/v1alpha1/rss-sources`（`FeedPluginEndpoint#listRssSources`）。
  - 权限：`roleTemplates.yaml`（`template-feed-public-apis`）带 `rbac.authorization.halo.run/aggregate-to-anonymous: "true"`，匿名访客拥有 `list` 权限，可用于主题动态渲染“订阅中心”链接列表（自动包含第三方插件扩展的 RSS 源）。
- **RSS 遥测像素端点**：`GET /plugins/feed/assets/telemetry.gif`（`TelemetryEndpoint.TELEMETRY_PATH`，返回内置 `1pixel.png` 并异步将 `TelemetryEventInfo` 投递给 `TelemetryRecorderDelegator`）。

### 3. 跨插件 Java 扩展点（`plugin-sdk`）

- Maven/Gradle 依赖：`compileOnly "run.halo.feed:api:{version}"`（可选插件依赖 `"PluginFeed?": ">=1.4.0"`，配置类须使用 `@ConditionalOnClass(name = "...")`）。
- 声明于 `ext-definition.yaml` 的两个 `MULTI_INSTANCE` 扩展点：
  1. **`feed-rss-route-item`**（`run.halo.feed.RssRouteItem`）：扩展 `/feed/**` 下的自定义 RSS 源；内容变更时发布 `RssCacheClearRequested.forRule(this, CacheClearRule.forExact(...))` 清理缓存。
  2. **`feed-telemetry-recorder`**（`run.halo.feed.TelemetryRecorder`）：消费 RSS 像素访问事件 `record(TelemetryEventInfo)`（例如 `PluginUmami` 的 `RssTelemetryUmamiRecorder`）。

## 验证边界

- **路由参数与开关核查**：主题生成标签 RSS 链接时务必使用 `tag.spec.slug`（`/feed/tags/{slug}.xml`），不要照搬 README 的 `{name}`；核查后台关闭 `enableCategories` 时分类与**标签**两类订阅均返回 404，关闭 `enableAuthors` 时作者订阅返回 404。
- **插件可用性守卫**：输出 `<link rel="alternate" type="application/rss+xml">` 或调用 `/apis/api.feed.halo.run/v1alpha1/rss-sources` 前建议以 `pluginFinder.available('PluginFeed')` 守卫。
- **全文输出与正文注入**：当 `descriptionType` 为 `content` 时，检查其他正文注入类插件（如 `text-diagram`、`plugin-katex` 客户端模式）是否向 RSS `<description>` 夹带 `<script>` 标签，以及 `rssExtraTags` 的 XML 合法性。
- 本记录未执行站点运行时实测。

## 固定来源

- [plugin.yaml（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/resources/plugin.yaml)
- [settings.yaml（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/resources/extensions/settings.yaml)
- [ext-definition.yaml（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/resources/extensions/ext-definition.yaml)
- [roleTemplates.yaml（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/resources/extensions/roleTemplates.yaml)
- [FeedPluginEndpoint.java（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/java/run/halo/feed/FeedPluginEndpoint.java)
- [TagPostRssProvider.java（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/java/run/halo/feed/provider/TagPostRssProvider.java)
- [TelemetryEndpoint.java（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/app/src/main/java/run/halo/feed/telemetry/TelemetryEndpoint.java)
- [docs/developer.md（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/docs/developer.md)
- [README.md（`v1.5.0`）](https://github.com/halo-dev/plugin-feed/blob/24131f1bc7d1c6bffcdf2a192127af886d0ac0bb/README.md)
- [v1.5.0 发行说明](https://github.com/halo-dev/plugin-feed/releases/tag/v1.5.0)
- 可变网页：[Halo 应用市场页（`app-KhIVw`）](https://www.halo.run/store/apps/app-KhIVw)
