# Halo 2.28 核心与主题适配变化（2.27 → 2.28.2）

核对日期：2026-12-30。官方稳定版基线为 **2.28.2**，社区版标签 `v2.28.2` 指向 `ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3`（`v2.28.1` 指向 `800cb339e1eb33e954b2a083003460c35db25cc1`，`v2.28.0` 指向 `e216b987583f78fc44eab0be174be8cdda9c3dd1`）。这是来源观察，不是任何站点的安装状态。

审查范围：Halo `2.27.3`–`2.27.4`、`2.28.0`、`2.28.1` 与 `2.28.2` 官方发布说明，以及固定源码中的 `SiteSettingVo`、`gateway_fragments/signup.html`、`HaloTrackerProcessor`、`HttpSecurityUtils`、`ui/src/formkit/inputs/array/` 与 `ui/packages/ui-plugin-bundler-kit/package.json`。这里不替代完整核心 API 文档；未执行线上升级、注册、表单或主题实测。

## 对主题与网关模板的影响

- **`2.28.2` 安全更新、追踪脚本转义与预览权限加固（#10978、#10980–#10984、#10986–#10988、#10990、#10992、#10995、#10997）**：
  - `HaloTrackerProcessor`（#10978）对注入主题页的 `halo-tracker.js` 脚本标签全部属性执行 `HtmlUtils.htmlEscape` 转义，防止属性注入；`PreviewRouterFunction`（#10987）校验内容预览快照归属权限，文章与独立页更新遵守路径名（#10983）。
  - `HttpSecurityUtils`（#10982）阻断 IPv4 嵌入 IPv6 地址防 SSRF 绕过，认证流程拦截不安全 `redirect_uri` 防开放重定向（#10986）；控制台升级 Reka UI `2.13.1`（#10990）并修复 FormKit Repeater／复选框／已删密钥清理／代码块对比度问题；同步更新安装包内置预设插件版本（#10985/#10998/#10999）。

- **深色主题独立 Logo（`site.darkLogo`，2.28.1 / #10971）**：`SystemSetting.Basic` 与 `SiteSettingVo` 新增 `darkLogo` 字段，后台未配置时自动回退为 `site.logo`。仍声明兼容 Halo `<2.28.1`（含 `2.28.0`、`2.27.x`）的主题不得无保护直读 `${site.darkLogo}`，应增加安全属性判空或将主题最低要求提升至 `>=2.28.1` 后再启用。
- **主题／系统设置数组（FormKit Array）DOM 与间距变更（2.28.0 / #10554、#10610、#10632、#10724）**：
  - 后台升级至 FormKit `2.10.0` 与 TailwindCSS `4.x` 设计令牌，FormKit 字段不再自带默认垂直内边距（#10554）。
  - FormKit `array` 输入新增 `item-form-mode="accordion"` 内联折叠编辑模式（默认仍为 `modal`，#10610），并同步调整无障碍语义、键盘交互与数组项 DOM 结构（#10721、#10735、#10758）。
  - 若主题设置面板样式覆盖、后台扩展或 E2E 自动化脚本依赖旧版设置数组 DOM 选择器或旧字段外边距类，须按 2.28 实际 DOM 与设计令牌重新核对。
- **注册页 `agreementPages` 与 ALTCHA 3.2.3 验证契约**：
  - 注册页片段（`gateway_fragments/signup.html`，由 `PreAuthSignUpEndpoint` 注入）及 OAuth2 注册页（`gateway_fragments/oauth2_select.html`，由 `PreAuthOAuth2RegistrationEndpoint` 注入）支持 `agreementPages` 模型变量与强制勾选字段 `agreedToTerms`（`<input type="checkbox" id="agreedToTerms" name="agreedToTerms" value="true" required />` 及 `#fields.hasErrors('agreedToTerms')` 错误提示）。覆盖注册／网关模板的主题必须保留该条件区块与字段名，否则站点配置协议页面后注册提交将失败。
  - 涉及人机验证的注册、评论或前台表单场景（包括 **ALTCHA 3.2.3** 工作量证明组件及条件表单配置）依赖安全上下文（HTTPS / Web Crypto）与对应自定义元素／隐藏字段提交；主题覆盖网关模板、启用 PJAX／Swup 或收紧 CSP 时，须保留验证组件生命周期与载荷字段，不得静默拦截或丢弃校验结果。
- **内容排序、多语言与网关本地化（2.28.0–2.28.1）**：
  - 2.28.0 新增文章置顶优先级（#10498）、主题上一篇／下一篇按分类／标签／作者／自定义排序（#10499）、主题评论与回复自定义排序（#10502），以及面向公开内容与主题／插件设置的多语言 `language` 参数与分语言搜索索引（#10497）。
  - 2.28.1 统一网关与初始化模板的繁体中文用语（#10972）；2.28.0 新增 `halo.proxy.trusted-proxies` 与 `halo.proxy.client-ip-header`（#10955），位于 CDN 或多层反代后的站点升级时需核对真实客户端 IP 透传配置。
- **2.27.3–2.27.4 前置修复基线**：`2.27.3` 修复主题端评论列表按创建时间排序请求失败（#10476）并升级 Thymeleaf 至 `3.1.6.RELEASE`；`2.27.4` 限制用户名／显示名长度（#10563）并修复已安装主题被误判为本地开发状态的问题（#10514）。

## 对插件维护与构建工具的影响

- **`@halo-dev/ui-plugin-bundler-kit 2.28.0`**：修复构建包发布文件缺失问题（#10387），版本同步至 `2.28.0`，继续仅暴露 `./vite` 与 `./rsbuild` 子入口（`peerDependencies` 覆盖 `vite ^6.0.0 || ^7.0.0 || ^8.0.0`、`@rsbuild/core ^1.0.0 || ^2.0.0`），适配 `vite-plus 1.10.0`（内置 Vite `8.4.2`）。主题前端构建无需跟随插件切换。
- **宿主 CSS 层隔离与 UI 组件变更（2.28.0）**：
  - Console 与用户中心采用 `@layer properties, theme, base, halo-plugins, components, utilities`，插件可将样式输出至 `halo-plugins` 层实现与宿主隔离（#10868）；浏览器基线要求 `Safari 16.4+`、`Chrome 111+` 或 `Firefox 128+`（#10632）。
  - 新增 `@halo-dev/content-css`（#10710）、`UITheme` / `UIThemeOverride` 控制台主题扩展（#10825）、列表批量操作扩展点（#10879）及 `ProfileCompletionRequirement` 扩展能力（#10939）。
  - `VTabs` / `VTabbar` 的 `type` 属性已弃用改用 `variant`（#10671），`StatusDot` 的 `state` 属性计划于 `2.31` 移除（#10938）。
- **后端运行时、依赖与 2.28.1 关键修复**：
  - 升级 Spring Boot 至 `4.2.0`（#10528）、Apache Tika `4.1.0`、Lucene `10.5.2`、jsoup `1.23.2`、Tiptap `3.35.0`，并移除已归档的 `openapi4j` 依赖（#10530，直接引用 `org.openapi4j.*` 的插件需自行声明依赖或迁移）。
  - `2.28.1` 修复本地存储附件上传因 Tika 流未重置导致的截断／空文件问题（#10970）与富文本编辑器 Vue NodeView 内容清空问题（#10974），建议 `2.28.0` 站点优先升级至 `2.28.1`。

## Halo Commerce Edition（2.28.2）店面契约入口

- Halo 官方发布页同步发布 `2.28.2` 付费版（含 Halo Commerce Edition 商城能力），商业闭源制品不借用社区版 `sourceCommit`，也不使用猜测或虚构的插件 ID。
- 商城版前台主题适配（商品列表／详情、分类与订阅 Finder、预设购物组件、购物车／结算／支付与订单路由）以官方 [Halo 商城主题开发文档](https://docs.halo.run/developer-guide/shop/theme/)（含[页面与模板变量](https://docs.halo.run/developer-guide/shop/theme/pages-and-variables)、[Finder API](https://docs.halo.run/developer-guide/shop/theme/finder-apis)、[商城组件](https://docs.halo.run/developer-guide/shop/theme/components)、[前台接口与交易流程](https://docs.halo.run/developer-guide/shop/theme/storefront-api)、[版本差异](https://docs.halo.run/developer-guide/shop/theme/api-changelog)）及官方模板仓库 [`lxware-dev/shop-templates`](https://github.com/lxware-dev/shop-templates) 为准，并分流至专用商城主题适配契约技能（`halo-theme-commerce-contract`）独立评估与验收。

## 来源

- [Halo 2.28.2](https://github.com/halo-dev/halo/releases/tag/v2.28.2)、[Halo 2.28.1](https://github.com/halo-dev/halo/releases/tag/v2.28.1)、[Halo 2.28.0](https://github.com/halo-dev/halo/releases/tag/v2.28.0)、[Halo 2.27.4](https://github.com/halo-dev/halo/releases/tag/v2.27.4)、[Halo 2.27.3](https://github.com/halo-dev/halo/releases/tag/v2.27.3)
- [固定 HaloTrackerProcessor](https://github.com/halo-dev/halo/blob/ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3/application/src/main/java/run/halo/app/theme/dialect/HaloTrackerProcessor.java)、[固定 HttpSecurityUtils](https://github.com/halo-dev/halo/blob/ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3/api/src/main/java/run/halo/app/infra/utils/HttpSecurityUtils.java)
- [固定 SiteSettingVo](https://github.com/halo-dev/halo/blob/ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3/application/src/main/java/run/halo/app/theme/finders/vo/SiteSettingVo.java)
- [固定 gateway_fragments/signup.html](https://github.com/halo-dev/halo/blob/ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3/application/src/main/resources/templates/gateway_fragments/signup.html)
- [固定 ui-plugin-bundler-kit/package.json](https://github.com/halo-dev/halo/blob/ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3/ui/packages/ui-plugin-bundler-kit/package.json)
- [Halo 官方发布页](https://releases.halo.run/) · [Halo 商城主题开发文档](https://docs.halo.run/developer-guide/shop/theme/) · [lxware-dev/shop-templates](https://github.com/lxware-dev/shop-templates)
