# plugin-social-login Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本插件为 Halo 应用市场官方闭源发行（`openSource.closed: true`），无公开固定源码仓库；本记录仅基于官方应用市场 `1.7.0`（`app-release-dbseugob`）发行元数据与当前可变官方文档核对，不代表源码级完整审计或站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-social-login` |
| Documentation baseline | `1.7.0` |
| Baseline Halo requirement | `>=2.23.0` |
| Evidence | 2026-12-25 核对官方应用市场发行 `1.7.0`（`app-release-dbseugob`、`plugin-social-login-1.7.0.jar` 元数据）与当前可变官方文档；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口与认证切面

### 登录页模板集成（`login-template`）

- 本插件通过 Halo 认证方式（`AuthProvider`）机制接入站点登录页与用户中心账号绑定，不提供自定义前台内容页面模板或主题 `@Finder`。
- 仅当主题覆盖 `templates/login.html` 时需要关注本插件：登录模板必须动态遍历 Halo 提供的第三方认证方式列表，渲染平台名称、图标与认证入口链接，避免硬编码认证提供商；在启用多个社交平台（如微信、QQ、企业微信、钉钉、飞书、OIDC 等）时保证按钮列表可折行、响应式排布且明暗配色图标清晰可读。
- 平台审核注意：官方配置文档注明 QQ 互联等平台在审核网站应用时会检查站点登录入口是否呈现对应登录标识，主题自定义登录页不应隐藏或截断已启用的 `AuthProvider` 项。

### 认证流与平台边界（`auth-flow`）

- **支持平台（官方可变文档记录）**：企业微信（自建/第三方应用）、微信开放平台（网页应用）、微信公众平台（仅微信内浏览器访问、需关注公众号）、钉钉、QQ、飞书、百度、微博、阿里云、Google，以及标准 OIDC（V1/V2）与 OAuth 2.0；支持配置 HTTP 代理请求外部客户端。
- **整页重定向与会话流**：第三方授权登录涉及跨域跳转与回调建立会话，主题若启用 PJAX/Swup 等无刷新导航，必须将登录页及第三方授权/回调路径排除在拦截范围之外，避免破坏回调状态或导致空白页。
- **回调与域名校验（官方可变文档记录）**：
  - 企业微信第三方应用服务商回调路径为 `{baseUrl}/apis/api.plugin.halo.run/v1alpha1/plugins/plugin-social-anonymous/wechatwork_external_app/notify`。
  - 企业微信可信域名校验需将 `WW_verify_*.txt` 原文件名上传至 Halo 附件库并保证根路径可访问（`http(s)://<domain>/WW_verify_*.txt`）；国内社交登录普遍要求 Halo 出口 IP 加入对应开放平台 IP 白名单。
- **1.7.0 发行说明**：适配 Halo 2.23，最低 Halo 版本要求为 `>=2.23.0`。

## 验证边界

- 由于无公开固定源码，未对具体授权 URL 模板、自定义 CSS/JS 注入或内部 Controller 做源码级核验；涉及更细粒度登录页 DOM 交互时，需结合目标站点实际安装的发行制品与已授权实测环境核实。
- 验收自定义 `templates/login.html` 时，应分别检查：无启用社交方式时的空态、多平台同时启用时的排版与图标明暗适配、点击授权入口执行原生整页跳转、以及微信内浏览器等受限环境的降级表现。真实三方登录、自动注册与账号绑定需真实开放平台凭据，未在本维护记录中执行。

## 固定与官方来源

- [官方使用文档（可变网页）](https://www.halo.run/docs/plugin-social-login)
- [1.7.0 发行页与版本要求证据](https://www.halo.run/store/apps/app-IXZkJ/releases/app-release-dbseugob)
- [Halo 应用市场主页](https://www.halo.run/store/apps/app-IXZkJ)
- [发行历史](https://www.halo.run/store/apps/app-IXZkJ/releases)
