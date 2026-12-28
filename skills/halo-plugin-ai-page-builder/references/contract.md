# ai-page-builder 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码审查，不代表站点安装或主题实测；上一版 `1.3.0`（Halo `>=2.28.0`）快照见 [history/1.3.0/contract.md](history/1.3.0/contract.md)，Halo 2.26 / 2.27 站点参见 [history/1.2.1/contract.md](history/1.2.1/contract.md)。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `ai-page-builder` |
| Aliases / Store App | `plugin-ai-page-builder`；应用市场 `app-gscuxwkq` |
| Documentation baseline | `1.4.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Optional plugin dependencies | `ai-foundation?: ">=1.1.1 & <2.0.0"`、`mcp-server?: ">=1.3.0 & <2.0.0"`、`PluginSitemap?: ">=1.4.0 & <2.0.0"` |
| Evidence | Git tag `v1.4.0` / `adb6d1fdce0eec349828196d7e846af02b6bd563`；2026-12-25 核对 `plugin.yaml`、`v1.3.0...v1.4.0` 差异、`AiPageBuilderSitemapSource.java`、`AiPageBuilderSitemapConfiguration.java`、`sitemap-source.yaml` 与 `README.md` |
| Skill policy | `report-only` |

## 1.3.0 → 1.4.0 变更摘要

- **新增可选站点地图数据源扩展（#72）**：新增 `extensions/sitemap-source.yaml`（`ai-page-builder-sitemap-source` → `extensionPointName: sitemap-source`）与 `AiPageBuilderSitemapSource`（由 `AiPageBuilderSitemapConfiguration` 通过 `@ConditionalOnClass(name = "run.halo.sitemap.SitemapSource")` 条件装配，新增可选依赖 `PluginSitemap?: ">=1.4.0 & <2.0.0"`）。仅输出未删除（`notDeleting()` 且 `!ExtensionUtil.isDeleted(page)`）、已发布（`spec.publishedRevision != null`）、公开可访问（`!spec.authorizeRequired`）且 slug 合法（`PagePaths.allowed(slug)`）的页面 `SitemapEntry("/" + slug, updatedAt ?? creationTimestamp)`，自动排除受限页、草稿、删除中与保留前缀路径。
- **前台主题契约保持稳定**：`PageRouter`、`PageRenderer`、`ai-page-builder.html` / `ai-page-builder-standalone.html` 模板签名、`PagePaths` 保留前缀、`PageAccess` 权限与超管脚本隔离、`PageCacheResponse` 缓存头均无变更。

## 1.2.1 → 1.3.0 变更摘要

- **最低 Halo 要求升至 `>=2.28.0`（#65）**：后端平台升级至 Halo 2.28 与 Jackson 3（`PublicApiSchemaResolver` 切换至 `tools.jackson.*`）；Halo 2.26 / 2.27 站点请保留 [1.2.1](history/1.2.1/contract.md)。
- **控制台 UI 设计令牌与 CSS 层隔离（#66–#70）**：Console 编辑器切换为 Halo 2.28 组件、UnoCSS Wind4 与宿主设计令牌（支持浅色、深色及 Catppuccin 外观），样式收敛至 `@layer halo-plugins.ai-page-builder.*`，不改变前台已发布页面的 HTML/CSS 输出。
- **前台主题契约保持稳定**：`PageRouter`、`PageRenderer`、`ai-page-builder.html` / `ai-page-builder-standalone.html` 模板签名、`PagePaths` 保留前缀、`PageAccess` 权限与超管脚本隔离、`PageCacheResponse` 缓存头均无破坏性变更。

## 主题接口

### 1. 动态公开页面路由（`route`）

- 实现类：`run.halo.aipagebuilder.page.PageRouter`（`aiPageBuilderPublicRoutes`）。
- 仅拦截 `GET` 且 `Accept` 接受 `text/html` 的已发布页面请求；路径去掉前导 `/` 后作为 `slug` 查找 `service.findPublished(slug)`。
- 路径规范（`PagePaths.java`）：
  - 正则：`^[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)*$`，长度 `<= 200`（支持 `/` 多级分层）。
  - 系统保留首段（禁止占用）：`api`、`apis`、`actuator`、`console`、`uc`、`login`、`logout`、`signup`、`password-reset`、`challenges`、`captcha`、`complete-profile`、`oauth2`、`social`、`sudo`、`system`、`preview`、`plugins`、`themes`、`upload`、`ui-assets`、`webjars`、`js`、`styles`、`images`、`error`。
- 静态资源代理（`assets-proxy.yaml`）：`/plugins/ai-page-builder/assets/modern-normalize-3.0.1.css` 与 `/plugins/ai-page-builder/assets/placeholders/**`。

### 2. 模板覆盖与 `layout` 片段强契约（`template`）

- `PageRenderer.java` 通过 `TemplateNameResolver.resolveTemplateNameOrDefault(exchange, templateName)` 解析两种模板，**主题可在 `templates/` 提供同名覆盖**：
  1. **`ai-page-builder.html`**（`themeLayout == true`，`_templateId = "plugin:ai-page-builder:ai-page-builder"`）：
     - 插件内置默认模板直接写死了 **`th:replace="~{layout :: html(head=~{::pageHead}, content=~{::pageBody})}"`**！
     - **关键主题兼容点**：若主题的 `templates/layout.html` 未提供 `html(head, content)` 片段签名（例如参数名或文件名不同），启用“复用主题布局”的页面会渲染异常，主题须提供 `templates/ai-page-builder.html` 覆盖适配。
  2. **`ai-page-builder-standalone.html`**（`themeLayout == false`，`_templateId = "plugin:ai-page-builder:ai-page-builder-standalone"`）：
     - 独立完整 HTML 文档，不引入主题 `layout`，仅加载 `modern-normalize-3.0.1.css` 与页面编译后的 `aiPageBuilder.css`。
- 模板上下文模型变量：
  - `aiPageBuilder`（`PageRenderer.PageView` record）：`slug`、`title`、`description`、`rootId`（格式 `ai-page-builder-<name>`）、`html`（正文 HTML，若允许执行脚本则在末尾追加 Base64 引导 `<script>`）、`css`（已按 `rootId` 作用域编译的样式）、`scriptBlocked`（布尔值）。
  - `_templateId`：`"plugin:ai-page-builder:ai-page-builder"` 或 `"plugin:ai-page-builder:ai-page-builder-standalone"`。
  - 开启访问统计（`trackVisit == true`）时额外注入 Halo tracker 所需变量：`name`、`groupVersionKind`、`plural`。
  - `description != null` 时注入 `Constant.META_DESCRIPTION_VARIABLE_NAME`。
- 覆盖模板时必须保留 `th:id="${aiPageBuilder.rootId}"` 外层容器（否则 `aiPageBuilder.css` 作用域选择器失效），并建议使用 `th:utext` 输出 `aiPageBuilder.css` 与 `aiPageBuilder.html` 及展示 `aiPageBuilder.scriptBlocked` 提示条。

### 3. 访问权限、缓存与超管脚本隔离（`permission`）

- **后台管理权限**：`PageAccess.superAdministrator()` 要求已认证且拥有 `ROLE_super-role`（仅超级管理员可用）；当前仅支持单实例部署。
- **页面可见性**：当 `page.authorizeRequired()` 为 `true` 时，仅超级管理员或命中 `page.members()`（按 `MemberType.USER` 匹配用户名，或按 `MemberType.ROLE` 匹配角色）的已登录用户可访问；**未授权访问返回 `NoResourceFoundException`（404）**，与不存在页面不可区分。
- **超管脚本禁用**：超级管理员访问已发布页面时，`PageRouter` 传入 `disableScripts = viewer.superAdmin()`（`true`），剥离页面自定义 JS 并将 `aiPageBuilder.scriptBlocked` 设为 `true`，模板顶部渲染黄色提示条（需使用预览或无痕窗口验证访客脚本效果）。
- **响应头与缓存（匿名 vs 已登录分列）**：
  - **已登录用户响应**：直接返回 `PageRenderer` 产出的 `Cache-Control: no-store`（不被 `PageCacheResponse` 包装，防止缓存含用户态或超管脚本禁用横幅的页面）。
  - **匿名公开页响应**：经 `PageCacheResponse` 包装，覆写为 `Cache-Control: no-cache`，移除 `Last-Modified`，按最终渲染响应体计算 SHA-256 强 `ETag`（覆盖主题与站点属性变更），命中 `If-None-Match` 条件请求时返回 `304 Not Modified`。

## 验证边界

- **Halo 版本与主题 `layout` 签名核查**：确认站点满足 Halo `>=2.28.0`；核查目标主题是否存在 `templates/layout.html` 且导出 `html(head, content)` 片段；若不一致，提供 `templates/ai-page-builder.html` 并保留 `th:id="${aiPageBuilder.rootId}"`、`aiPageBuilder.css` 与 `scriptBlocked` 提示。
- **两种布局模式与样式隔离**：分别检查 `themeLayout=true`（与主题页头/页尾/CSS reset 共存）和 `themeLayout=false`（独立 `modern-normalize`）在桌面/移动端及亮暗模式下的表现。
- **脚本与 CSP**：`renderHtml` 通过内联 `<script>` + `atob()` 动态创建 `<script>` 执行页面 JS；严格 CSP 站点需注意内联脚本限制。
- **权限与超管视角**：测试未登录访问受限页面返回 404；测试超级管理员访问含 JS 页面时出现 `scriptBlocked` 提示条，访客/无痕窗口正常执行脚本。
- 本记录未执行站点运行时实测。

## 固定来源

- [v1.4.0 发行说明](https://github.com/halo-dev/plugin-ai-page-builder/releases/tag/v1.4.0)、[v1.3.0...v1.4.0 源码对比](https://github.com/halo-dev/plugin-ai-page-builder/compare/v1.3.0...v1.4.0)
- [plugin.yaml（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/plugin.yaml)、[sitemap-source.yaml（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/extensions/sitemap-source.yaml)
- [AiPageBuilderSitemapSource.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/sitemap/AiPageBuilderSitemapSource.java)、[AiPageBuilderSitemapConfiguration.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/sitemap/AiPageBuilderSitemapConfiguration.java)
- [ai-page-builder.html（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/templates/ai-page-builder.html)、[ai-page-builder-standalone.html（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/templates/ai-page-builder-standalone.html)
- [PageRouter.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/page/PageRouter.java)、[PageRenderer.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/page/PageRenderer.java)、[PageCacheResponse.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/page/PageCacheResponse.java)
- [PagePaths.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/page/PagePaths.java)、[PageAccess.java（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/java/run/halo/aipagebuilder/security/PageAccess.java)
- [assets-proxy.yaml（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/src/main/resources/extensions/assets-proxy.yaml)、[README.md（`v1.4.0`）](https://github.com/halo-dev/plugin-ai-page-builder/blob/adb6d1fdce0eec349828196d7e846af02b6bd563/README.md)
- 可变网页：[Halo 应用市场页（`app-gscuxwkq`）](https://www.halo.run/store/apps/app-gscuxwkq)
