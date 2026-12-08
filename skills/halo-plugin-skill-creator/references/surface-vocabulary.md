# 适配切面词表与 Schema 规范

## 规范 `surfaces` 切面标签

仅勾选在固定源码或官方文档中真实核实过的主题／公开前端集成点：

| 切面标签 | 含义 | 常见打标主题文件（`@halo-contract`） |
| --- | --- | --- |
| `route` | 插件注册公开页面路由（如 `/moments`、`/photos/{name}`） | `templates/*.html` |
| `template` | 主题可提供整页覆盖模板（如 `links.html`、`bangumis.html`） | `templates/*.html` |
| `fragment` | 插件提供可复用 Thymeleaf 片段（`plugin:<id>:modules/*`） | `templates/*.html`、`templates/modules/*.html` |
| `finder` | 暴露给 Thymeleaf 模板的 `@Finder` 查询对象 | `templates/*.html` |
| `rss-finder` | 独立 RSS 订阅聚合 Finder（如 `linkFeedFinder`） | `templates/*.html` |
| `rss-feed` | 公开 XML/RSS 路由或订阅展示块 | `templates/*.html` |
| `template-tag` | Halo 自定义模板标签／方言处理器（如 `<halo:comment>`） | `templates/*.html` |
| `availability-guard` | 渲染入口前须用 `pluginFinder.available('<PluginId>')` 守卫 | `templates/*.html` |
| `js-api` | 全局 JS 触发方法或客户端 SDK（如 `SearchWidget.open()`） | `assets/*.js`、`src/*.ts`、`templates/*.html` |
| `css-vars` | 公开或经源码核实的 CSS 自定义变量（`--halo-*` / `--ncm-*`） | `assets/*.css`、`src/*.scss` |
| `color-scheme` | 响应 `dark`/`light` 类、`color-scheme-*` 或 `data-color-scheme` | `assets/*.css`、`src/*.ts`、`templates/*.html` |
| `permalink` | 固定链接 hash 或 URL 分页查询契约（如 `#halo-comment=...`、`comment-page`） | `src/*.ts`、`assets/*.js` |
| `dom-selector` | 绑定可配置正文 DOM 选择器（如图片灯箱容器） | `templates/*.html`、`assets/*.js` |
| `code-dom` | 转换或保留 `pre > code` 代码块结构 | `assets/*.css`、`assets/*.js` |
| `script-injection` | 通过 `TemplateHeadProcessor` / `TemplateFooterProcessor` 注入资源 | `templates/*.html` |
| `websocket` | 建立公开前端 WebSocket 长连接 | `assets/*.js`、`src/*.ts` |
| `reading-progress` | 上报或展示页面滚动／阅读进度 | `assets/*.js`、`templates/*.html` |
| `rest-api` | 供客户端渲染使用的匿名／公开 `/apis/...` 接口 | `src/*.ts`、`assets/*.js` |
| `application-form` | 访客自助提交或申请表单流程 | `templates/*.html`、`src/*.ts` |
| `login-template` | 自定义 `login.html`／认证页模板集成 | `templates/login.html` |
| `auth-flow` | WebAuthn／OIDC／会话回跳参数约束 | `templates/login.html`、`src/*.ts` |
| `permission` | 按项目或内容控制的可见性／未授权模式（404、登录提示、跳转） | `templates/*.html` |
| `plugin-sdk` | 跨插件 Java `ExtensionGetter` API、npm 流式 SDK 或 FormKit 设置组件 | `build.gradle`、`settings.yaml`、`src/*.ts` |

所有标签须符合 `^[a-z0-9]+(?:-[a-z0-9]+)*$`（英文逗号分隔，禁止重复）。

## `SOURCE.md` Schema v2 核查要点

- **`sourceKind: github`**：
  - `sourceRef` 去掉前缀 `v` 后必须与 `version`（`X.Y.Z`）完全一致，并填写 40 位小写十六进制 `sourceCommit`。
  - `requirementsEvidence` 与 `pluginIdEvidence` 指向 `https://github.com/<owner>/<repo>/blob/<sourceCommit>/.../plugin.yaml`。
  - `documentation` 优先指向 Commit 固定的 `blob/<sourceCommit>/...` 文档或 Finder 接口（可变外链说明写在 `contract.md` 并标注可变性）。
- **`sourceKind: official-distribution`**（仅限无公开源码仓库的官方闭源发行）：
  - `upstream` 指向 `https://www.halo.run/store/apps/app-xxxxx`，`releaseHistory` 指向其 `/releases` 页。
  - `requirementsEvidence` 与 `releaseNotes` 指向具体发行页 `releases/app-release-xxxxx`。
  - 在 `reviewScope` 与 `contract.md` 中明确注明“无公开固定源码”。
