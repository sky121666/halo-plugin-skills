# Halo 2.27 核心与主题适配变化

核对日期：2026-11-06。官方 stable release API 当前为 **2.27.2**，标签 `v2.27.2` 指向 `4f9f661976bb2f989317035e05d217854108dcc5`。这是来源观察，不是任何站点的安装状态。

审查范围：2.27.0–2.27.2 官方发布说明，以及 2.27.2 的 `MenuFinder`、`UcUserEndpoint`、`AttachmentHandler` 签名。这里不替代完整核心 API 文档；未运行升级、账户、通知或主题测试。

## 对主题的影响

- 2.27 新增 `menuFinder.getByNames(Collection<String>)`，返回多个 `MenuVo`（源码类型 `Flux<MenuVo>`）。已有 `getByName(String)`、`getPrimary()` 保留。仍支持 Halo 2.26 的主题不能无条件调用新方法，应继续旧接口或按经过核实的能力提供回退。
- 当前用户的资料、头像、邮件验证和权限查询迁到 UC API；旧 Console 自助接口仍保留但废弃。自建用户界面应按目标版本能力选择，登录状态或一次 401/403/404 不证明 API 已迁移。
- 固定 `UcUserEndpoint` 的 API 基址为 `/apis/uc.api.halo.run/v1alpha1`，资料更新为 `PUT /users/-`，密码更新为 `PUT /users/-/password`，后者使用 `oldPassword/password`，并按账户安全确认条件处理；已有密码时必须验证原密码，未设密码时支持设置密码；不能继续通过普通资料更新写邮箱、密码或两步验证。完整请求体与权限须读取所选版本的生成客户端和端点，不根据此摘要拼接猜测。
- 2.27 的评论包含固定链接、编辑和私有回复相关能力与权限修复；2.27.2 改为回复审核通过后才发通知。主题应使用服务端返回的讨论链接和权限状态，不能在待审核时自行宣布邮件已发送。评论组件自身版本要求另见插件技能。
- 2.27.1 修复升级后登录／注册页可能继续引用旧静态资源的问题，验收时核对真实页面资源身份，不能只看后台版本号。
- 2.27.2 加强主题预览与自定义模板路径校验，拒绝越界路径、绝对路径、反斜杠及片段选择器等异常输入；还修复 favicon／首页 SEO 属性转义。主题模板选择值应是合法模板路径，不依赖以前接受的异常值；普通 Thymeleaf 片段复用与“自定义模板路径字段”须分开理解。

## 对插件维护的影响

- 2.27 移除 `ThumbnailProvider` / `thumbnail-provider` 扩展点；目标插件迁移到 `AttachmentHandler.getThumbnailLinks(Attachment, Policy, ConfigMap)`，返回 `Mono<Map<ThumbnailSize, URI>>`，并使用 `attachment-handler` 注册。
- UI 构建工具移除根导出和 `HaloUIPluginBundlerKit`，改从 `/vite` 或 `/rsbuild` 子入口导入，并按选定构建器安装其依赖。只在受影响插件的已授权升级中迁移，主题构建系统无需跟着切换。
- 2.27 调整自助安全确认、用户角色与敏感字段边界；2.27.1／2.27.2 含安全修复。插件应沿用服务端授权，不用界面隐藏代替权限检查，也不从功能说明推断有权修改账户或站点设置。

## 最低要求与验收

核心升级目标、主题 `spec.requires`、可选插件最低 Halo 要求是独立字段。可选 Comment 新版要求 Halo 2.27，不会单独使只用旧核心接口的主题必须放弃 2.26；反过来，主题仍声明 2.26 也不能让该插件在 2.26 运行。按[兼容与验收决策](compatibility-acceptance.md)核对必需路径、旧版回退及实际环境后，分别记录实现和测试。

## 来源

- [Halo 2.27.0](https://github.com/halo-dev/halo/releases/tag/v2.27.0)、[2.27.1](https://github.com/halo-dev/halo/releases/tag/v2.27.1)、[2.27.2](https://github.com/halo-dev/halo/releases/tag/v2.27.2)
- [固定 MenuFinder](https://github.com/halo-dev/halo/blob/4f9f661976bb2f989317035e05d217854108dcc5/application/src/main/java/run/halo/app/theme/finders/MenuFinder.java)
- [固定 UcUserEndpoint](https://github.com/halo-dev/halo/blob/4f9f661976bb2f989317035e05d217854108dcc5/application/src/main/java/run/halo/app/core/endpoint/uc/UcUserEndpoint.java)
- [固定 AttachmentHandler](https://github.com/halo-dev/halo/blob/4f9f661976bb2f989317035e05d217854108dcc5/api/src/main/java/run/halo/app/core/extension/attachment/endpoint/AttachmentHandler.java)
