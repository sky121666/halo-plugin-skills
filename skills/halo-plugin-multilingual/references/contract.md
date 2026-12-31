# multilingual Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录基于官方发行说明、商店附件元数据及官方可变文档整理；未取得公开的版本固定源码，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `multilingual` |
| Aliases / Store App | `plugin-multilingual`；应用市场 `app-dyauyz31` |
| Documentation baseline | `1.2.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | 2026-12-29 核对官方发行 `1.2.0`（`app-release-gyp1noz6`、`multilingual` `1.2.0`）、商店元数据及官方主题／字段声明／架构／SEO／设置／权限／授权文档；无公开固定源码与 `compareUrl` |
| Skill policy | `report-only` |

## 1.1.0 → 1.2.0 变更摘要（含闭源人工复核项）

- **插件资源类型目录分组**：控制台将插件资源类型归组到单个目录选项卡中，改善多插件译文管理导航。
- **Halo MCP Server 集成**：新增 Halo MCP Server 集成（需经显式授权与 RBAC 控制；匿名主题脚本不得调用控制台或 MCP 接口）。
- **闭源人工复核项（无 `compareUrl`）**：官方发行说明未声明前台路由、`multilingualFinder`、`th:hreflang` / `data-multilingual-ignore`、RTL / SEO / Sitemap 或 YAML 资源清单变更；升级至 `1.2.0` 时仍须人工复核上述前台切面及 `theme.config` 运行期投影与 [1.1.0 快照](history/1.1.0/contract.md) 一致，并在启用 MCP 集成时核对权限隔离。

## 1.0.0 → 1.1.0 变更摘要（含闭源人工复核项）

- **语言排序联动**：支持在「网站语言」中拖拽或键盘调整顺序，同步应用于内置语言切换器与 `multilingualFinder.languages()` 返回顺序。
- **设置扫描与工作台优化**：支持主题／插件设置数组在不同条件分支下包含同名字段的扫描与翻译；优化 AI 翻译超长输出截断自动恢复；统一设置页卡片保存状态位置；修复译文与源文相同时误判未翻译（支持对人工／已校对字段重新生成）及非图片附件设置被误识别为图片裂图。
- **开发者显式注解**：新增 `multilingual.halo.run/excluded-groups`（整组排除翻译）、`multilingual.halo.run/translation-mode: "explicit"` 与 `translatable` 属性，显式控制可翻译字段和容器。
- **闭源人工复核项（无 `compareUrl`）**：升级后须人工复核语言顺序变更对自定义切换器及内置切换器渲染顺序的影响，并验证设置表单新增注解后的扫描／投影结果与主题前台一致。

## 主题接口

### 1. 独立语言路由、缓存与多语言 Sitemap（`route`）

- **语言前缀路由**：主语言位于站点根路径 `/`（`slug` 为 `""`）；目标语言位于 `/<slug>/...`（如 `/en/archives`），由 `LocaleFilter` 剥离前缀后交由 Halo 与插件既有路由处理。平台保留路径（Console、UC、认证、预览、API、静态资源等）拒绝作为语言 `slug`，与主题路由或已发布独立页首段冲突时后台给出警告。
- **缓存头与临时切换**：主语言 `/` 与规范语言前缀路径 `/<slug>/...` 不强加 `Cache-Control: no-cache`；通过 `?language=` 查询参数临时切换语言时，响应自动附带 `Cache-Control: private, no-cache` 与 `X-Robots-Tag: noindex`。
- **多语言站点地图**：提供独立入口 `/multilingual-sitemap.xml`（子路径部署须带子路径），作为每 1000 条分页的 Sitemap 索引，输出公开源语言页、有效已发布译文页、`lastmod` 与 `<xhtml:link rel="alternate" hreflang="...">`。不覆盖站点现有 `/sitemap.xml` 与 `robots.txt`；站点开启“屏蔽搜索引擎”时返回空列表。
- **搜索语言变体**：官方搜索组件会自动附加当前页面语言参数（复用 Halo 原生 `?language=`），源语言页仅返回源文，目标语言页返回已发布且未过期的本地化结果并保持当前语言路径；译文发布／撤回／策略变更仅增量刷新对应资源变体。

### 2. `multilingualFinder` 与自定义语言切换器（`finder`、`availability-guard`）

`@Finder("multilingualFinder")` 仅提供响应式只读数据，不向页面注入额外 HTML 或 CSS；在未配置语言或非公开本地化页面安全返回空列表、`null` 或 `false`。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `multilingualFinder.languages()` | `List<Language>` | 全部已启用网站语言（主语言排首位，其余按后台顺序）；未配置或非本地化页返回空列表 |
| `multilingualFinder.alternates()` | `List<Language>` | 除当前语言外的其他已启用语言 |
| `multilingualFinder.current()` | `Language`（可为 `null`） | 当前正在浏览的语言对象 |
| `multilingualFinder.defaultLanguage()` | `Language`（可为 `null`） | 站点主语言（源语言）对象 |
| `multilingualFinder.enabled()` | `boolean` | 当前公开页存在至少 2 种已启用语言时返回 `true` |
| `multilingualFinder.builtInSwitcherEnabled()` | `boolean` | 插件内置语言切换器是否已在当前激活主题启用 |
| `multilingualFinder.localizeUrl(url)` | `String` | 将站内相对路径或同源 URL 重写为当前语言路径；外链、系统路径与静态资源保持原样 |

`Language` 对象字段：`locale`（BCP 47）、`name`（后台自定义名称，缺失回退 `nativeLabel`）、`label`（按当前页语言本地化的名称）、`nativeLabel`（原生名称）、`slug`（主语言为 `""`）、`url`（目标语言当前页完整地址，保留普通查询参数并清理 `language`/`locale`/`translation-preview`/片段）、`current`（boolean）、`defaultLanguage`（boolean）、`dir`（`ltr` 或 `rtl`）。

- **可用性守卫与防重复渲染**：主题模板调用前必须判断 `multilingualFinder != null and multilingualFinder.enabled()`（或配合 `pluginFinder.available('multilingual')`）；若希望启用插件内置切换器时隐藏主题自带切换器，同时判断 `!multilingualFinder.builtInSwitcherEnabled()`。
- **防链接改写硬约束**：插件渲染期会自动重写页面中的同源 `<a href="...">` 至当前语言路径（跳过带 `hreflang`、`download` 或 `data-multilingual-ignore` 的链接）。**主题自定义语言切换链接必须声明 `th:hreflang="${lang.locale}"`（或 `data-multilingual-ignore`）**，否则在 `/en/...` 等目标语言页上切回其他语言的链接会被改写回当前语言。强制指向源语言路径的普通链接可添加 `data-multilingual-ignore`。
- **非超链接路径**：`<form action>`、`data-*` 属性与内联脚本中的路径不会被自动改写，需显式调用 `multilingualFinder.localizeUrl(...)`。

### 3. 内置切换器、HTML/RTL/SEO 注入与按需脚本（`script-injection`）

- **内置语言切换器**：构建产物位于 `static/language-switcher.js`，支持悬浮或嵌入主题容器；配置与当前主题绑定，更换主题后保留配置但需重新启用。
- **`<html lang>` 与 RTL 方向**：插件自动设置 `<html lang="...">`、`Content-Language` 与 `<html dir="ltr|rtl">`；详情页无有效已发布译文而完全回退源文时，同步回退为源语言与对应 `dir`。主题样式建议使用 CSS 逻辑属性（`margin-inline`、`padding-inline`、`text-align: start`）并配合 `[dir="rtl"]` 适配从右到左语言。
- **SEO 元标签**：自动注入多语言 `canonical`、`hreflang`（含 `x-default`）、`og:url`、`og:locale` 与 `og:locale:alternate`；完全回退源文的详情页 `canonical` 指向源语言地址。错误模板或开启“屏蔽搜索引擎”时不注入上述标签。主题应直接使用本地化后的站点与内容变量，勿重复输出同名 SEO 标签。
- **按需脚本注入**：Markdown 译文中的公式与 Mermaid 图表输出带 `data-multilingual-render` 的语义标记，仅在目标语言页面按需注入本地渲染脚本，源语言默认页不注入多余脚本。
- **动态设置投影**：`theme.config` 与站点信息（标题、副标题、SEO 描述与关键词）在公开请求期动态投影已发布译文；**禁止**主题或插件在启动期静态缓存配置，或绕过请求上下文直接查库。

### 4. 权限、正文访问边界与软授权（`permission`）

- **RBAC 权限隔离**：后台拆分为三套权限范围——`plugin:multilingual:manage`（翻译总览、译文管理、任务、自动化规则）、`plugin:multilingual:configure`（语言切换器配置与预览）、`system:plugins:manage`（网站语言、翻译服务、调用顺序、术语表与首次设置）。译文编辑者仅通过译文工作台（`/apis/console.api.multilingual.halo.run/v1alpha1`）读写译文，无底层文章、页面或设置的直接写权限。
- **正文访问与 SEO 可见性**：`ContentBodyAccessPolicy` 控制付费／加密等受限正文访问，拒绝时仅剥离正文字段并保留元数据；未发布、草稿、待采纳、过期、私有、回收站、非作者用户或 `noindex` 资源不输出 `hreflang`，也不进入多语言 Sitemap 与搜索变体。
- **软授权（Freemium）**：免费使用支持 1 种目标语言、同时启用 1 个翻译服务、最多 2 并发、1 条自动化规则与 5 条术语；激活 Halo 应用市场许可证（需应用市场插件 `>=1.19.0`）解锁最多 100 种目标语言、8 个翻译服务、AI 备用模型回退、不设商业上限的并发与规则、500 条术语以及切换器自定义 CSS / 定位 CSS。许可证过期或不可读时不中断前台已发布译文展示、SEO、Sitemap、搜索变体与现有译文维护，仅限制新增超额配置。

### 5. 主题／插件设置与第三方资源可翻译声明（`plugin-sdk`）

- **FormKit 设置自动发现与 1.1.0 注解**：自动识别文本、富文本、明确 HTML/Markdown 字段、图片与数组（排除密码、凭据、脚本与未识别自定义输入）。支持通过 `multilingual.halo.run/excluded-groups` 整组排除翻译、通过 `multilingual.halo.run/translation-mode: "explicit"` 与 `translatable` 显式控制可翻译字段和容器，以及在设置数组条目上使用 `translationIdentity: true` 标记稳定身份。停用插件后其设置不再列出或投影，已有译文保留。
- **零依赖 YAML 清单（推荐）**：第三方插件可在 `src/main/resources/extensions/` 内置带标签 `multilingual.halo.run/resource-manifest: "true"`（及可选 `plugin.halo.run/plugin-name` 用于停用隔离）的 `v1alpha1/ConfigMap`，按 JSON Pointer 声明 `fields`（仅文本允许 `TRANSLATE`，`IMAGE`/`LINK` 使用 `REPLACE`，`PRESERVE` 保持源值；对象/数组嵌套上限 12 层）、`documents`、`fieldCollections` 与 `linkPointers`（投影时经 `ResourceLocalizationProvider.localizeUrl` 改写）。
- **Halo Core `2.28.0+` 最小本地化 SPI**：`run.halo.app.localization` 提供 6 个核心类型——`LocalizationScope`（`PUBLIC_PAGE`/`PUBLIC_API`/`SEARCH_INDEX`）、`LocalizationContext`、`ResourceLocalizationProvider`（`resource-localization-provider` 扩展点）、`ResourcePresentationService`（无提供者时零开销透传）、`LocalizableDataSource<T>`（面向 Halo Pro 等非 Extension 独立表）与 `LocalizableResourceChangedEvent`；资源身份统一复用 `run.halo.app.extension.Ref` 与 `ModelConst.RESOURCE_REFERENCE`。
- **高级 Java 扩展点**：如需动态读取快照或自定义响应式可见性，可实现本插件提供的 `resource-localization-descriptor`（`run.halo.multilingual.descriptor.ResourceLocalizationDescriptor`）。

## 验证边界

本记录基于官方发行元数据与可变文档编写，无公开固定源码，未执行站点运行时实测。接入或升级至 `1.2.0` 时须人工回归：

1. 站点 Halo 满足 `>=2.28.0`；确认未重复渲染内置切换器与主题自定义切换器，后台拖拽排序语言后两者顺序一致。
2. 在 `/<slug>/...` 目标语言页检查自定义切换器链接是否均带 `th:hreflang`（或 `data-multilingual-ignore`）且能正确切回主语言与其他语言；验证 `<form action>`、脚本与 `data-*` URL 经 `localizeUrl(...)` 正确保留前缀。
3. 验证 RTL 语言（如 `ar`）下的 `<html dir="rtl">` 与样式表现，以及未翻译详情页是否一致回退为源语言、`canonical` 指向源页、`?language=` 临时切换返回 `private, no-cache` 与 `X-Robots-Tag: noindex`。
4. 核对 `/multilingual-sitemap.xml` 不泄漏受限／草稿／`noindex` 内容，主题未重复输出 `canonical`/`hreflang`，且 `theme.config` 与设置译文在公开请求期即时生效（无启动期静态缓存）。
5. 核对目标语言页 Markdown 公式与 Mermaid 图表（`data-multilingual-render`）按需渲染正常，以及设置表单使用 `excluded-groups` / `translation-mode: "explicit"` / `translatable` 注解后的扫描与投影结果。

## 来源与时效

- [1.2.0 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-dyauyz31/releases/app-release-gyp1noz6)、[1.1.0 发行说明](https://www.halo.run/store/apps/app-dyauyz31/releases/app-release-1c1nxytp)（历史快照见 [1.1.0](history/1.1.0/contract.md)）、[1.0.0 发行说明](https://www.halo.run/store/apps/app-dyauyz31/releases/app-release-ufim4vze)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-dyauyz31)（随上游更新，仅当 `latestRelease.release.spec.version` 为 `1.2.0` 时作为本版附件元数据证据）
- [发行历史](https://www.halo.run/store/apps/app-dyauyz31/releases)
- 官方可变文档：[主题接入与自定义语言切换器](https://www.halo.run/docs/plugin-multilingual/development/theme-integration)、[声明可翻译字段](https://www.halo.run/docs/plugin-multilingual/development/field-declarations)、[架构与 Core 边界](https://www.halo.run/docs/plugin-multilingual/development/architecture)、[开发概览](https://www.halo.run/docs/plugin-multilingual/development/overview)、[多语言 SEO](https://www.halo.run/docs/plugin-multilingual/usage/seo)、[翻译设置字段](https://www.halo.run/docs/plugin-multilingual/usage/translating-settings)、[多语言设置](https://www.halo.run/docs/plugin-multilingual/usage/settings)、[权限](https://www.halo.run/docs/plugin-multilingual/usage/permissions)、[免费与专业版授权](https://www.halo.run/docs/plugin-multilingual/usage/licensing)
