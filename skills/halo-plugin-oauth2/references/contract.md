# plugin-oauth2 Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表真实 OAuth2/OIDC 凭据登录或站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-oauth2` |
| Documentation baseline | `1.7.2` |
| Baseline Halo requirement | `>=2.20.0` |
| Evidence | `v1.7.2` / `4e3443f2bf0711ea55a79f3327c9a0b173231a96`；2026-12-25 核对 manifest、`AuthProvider`、`Oauth2ClientRegistration` 与安全过滤器源码 |
| Skill policy | `report-only` |

## 主题接口与认证切面

本插件不注册自定义前台页面路由、Thymeleaf `@Finder` 或 `TemplateHeadProcessor` 注入，而是通过 Halo 核心的 `AuthProvider`（`auth.halo.run/v1alpha1`）与安全过滤器融入登录页与用户中心账号绑定流程。

### 登录页模板集成（`login-template`）

- 仅当主题真正覆盖 Halo `templates/login.html` 时需要适配；普通主题仅放置指向 `/login` 的导航链接不构成登录页适配。
- 插件在 `src/main/resources/extensions/auth-provider.yaml` 注册 4 个内置 `AuthProvider`（均带标签 `auth.halo.run/auth-binding: "true"`、`authType: oauth2`）：

| Provider (`metadata.name`) | 显示名 | 静态 Logo | 认证 / 绑定入口 (`authenticationUrl` / `bindingUrl`) | 解绑接口 (`unbindUrl`) |
| --- | --- | --- | --- | --- |
| `github` | `GitHub` | `/plugins/plugin-oauth2/assets/static/github.svg` | `/oauth2/authorization/github` | `/apis/uc.api.auth.halo.run/v1alpha1/user-connections/github/disconnect` |
| `gitee` | `Gitee` | `/plugins/plugin-oauth2/assets/static/gitee.svg` | `/oauth2/authorization/gitee` | `/apis/uc.api.auth.halo.run/v1alpha1/user-connections/gitee/disconnect` |
| `gitlab` | `GitLab` | `/plugins/plugin-oauth2/assets/static/gitlab.svg` | `/oauth2/authorization/gitlab` | `/apis/uc.api.auth.halo.run/v1alpha1/user-connections/gitlab/disconnect` |
| `sso` | `SSO` | `/plugins/plugin-oauth2/assets/static/sso.svg` | `/oauth2/authorization/sso` | `/apis/uc.api.auth.halo.run/v1alpha1/user-connections/sso/disconnect` |

- 自定义 `templates/login.html` 应遍历 Halo 传入的社交/第三方 `AuthProvider` 列表，渲染 `spec.displayName`、`spec.logo` 与 `spec.authenticationUrl`，不要硬编码提供商名单或拦截 `/oauth2/authorization/*` 的整页跳转（不要把登录链接交给 PJAX/Swup 异步接管）。

### 认证流与回调约束（`auth-flow`）

- **发起授权**：`HaloOAuth2RedirectWebFilter`（实现 `HttpBasicSecurityWebFilter`）委托 `OAuth2AuthorizationRequestRedirectWebFilter` 处理 `/oauth2/authorization/{registrationId}`，并通过 `SocialServerOauth2AuthorizationRequestResolver` 透传查询参数（含 `social_connection` 等）及 `WebSessionServerRequestCache` 回跳缓存。
- **回调认证**：`HaloOAuth2AuthenticationWebFilter`（实现 `AuthenticationSecurityWebFilter`）匹配 `/login/oauth2/code/{registrationId}`，同时支持标准 OAuth2 与 OIDC（`OidcAuthorizationCodeReactiveAuthenticationManager`，默认 JWS 算法 `RS256` 或取 discovery 首项）。
- **外部配置与代理（1.7.2）**：支持在 `${Halo 工作目录}/plugins/configs/plugin-oauth2.yaml` 配置 `oauth2.proxy.*`（`enabled`、`host`、`port`、`username`、`password`、`connect-timeout-millis`）与 `oauth2.max-response-header-size`（默认 `32KB`，1.7.2 修复了 GitHub OAuth 响应头过大导致登录失败的问题）；自定义 `sso` 提供商通过 `sso-oauth2-setting` 支持配置 `authorizationUrl`、`tokenUrl`、`userInfoUrl`、`scopes`、`userNameAttribute`、`issuerUri`、`jwkSetUri`。

## 验证边界

- 若主题覆盖 `templates/login.html`：验证未启用任何 OAuth2 认证方式时无空容器残留；启用部分或全部提供商时图标、文案、焦点可达性与明暗配色对比度正常；点击第三方登录执行完整浏览器重定向而非 PJAX 拦截。
- 真实 OAuth2/OIDC 授权登录、用户中心绑定/解绑（`/apis/uc.api.auth.halo.run/v1alpha1/user-connections/{name}/disconnect`）、代理连通性与失败回跳需要真实第三方应用凭据和运行站点，未在本静态源码审查中执行。

## 固定来源

- [README 与配置指南](https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/README.md)
- [plugin.yaml 清单与 Halo 要求](https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/resources/plugin.yaml)
- [1.7.2 发行说明](https://github.com/halo-sigs/plugin-oauth2/releases/tag/v1.7.2)
- [AuthProvider 定义](https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/resources/extensions/auth-provider.yaml)、[Oauth2ClientRegistration 定义](https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/resources/extensions/client-registrations.yaml)
- [HaloOAuth2AuthenticationWebFilter](https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/java/run/halo/oauth/HaloOAuth2AuthenticationWebFilter.java)、[HaloOAuth2RedirectWebFilter](https://github.com/halo-sigs/plugin-oauth2/blob/4e3443f2bf0711ea55a79f3327c9a0b173231a96/src/main/java/run/halo/oauth/HaloOAuth2RedirectWebFilter.java)
