# auth-passkey Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表真凭据认证或站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `auth-passkey` |
| Documentation baseline | `3.0.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | Git tag `v3.0.0` 解析到 commit `d75964e6b843be76a2e576e41597825db64a6c37`；2026-12-26 核对 `plugin.yaml`、`v2.0.0...v3.0.0` 源码差异、登录片段模板、登录上下文脚本、认证提供者和 Endpoint |
| Skill policy | `report-only` |

## 从 [2.0.0](history/2.0.0/contract.md) 升级

- **最低 Halo 版本提升至 `>=2.28.0`**：Halo `2.26–2.27` 站点请继续使用 [2.0.0 快照](history/2.0.0/contract.md)，Halo `2.22.5–2.25` 站点请继续使用 [1.0.4 快照](history/1.0.4/contract.md)。`PasskeyCredentialService` 适配 `Sort.unsorted()`；控制台与个人中心 UI 迁移至 Halo 2.28 ESM 与 `@layer halo-plugins.auth-passkey` 分层变量（参见上游 [2.28.0 兼容性验收](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/docs/verification-2.28.md)）。
- **修复独立 `?method=passkey` 按钮事件绑定缺陷**：`login-context.js` 的 `bindPasskeyButton()` 已改为 `button.addEventListener("click", function (event) { authenticate(button, event); })`，修复 `2.0.0` 将 `Event` 误传为 `trigger` 的问题；未修改 RP、签名、挑战校验、会话或权限语义，继续保留 OIDC 回跳参数与 `remember-me` 状态。
- **登录片段样式层收窄（`login-template`）**：`templates/login_passkey.html` 内联 `<style>` 移入 `@layer halo-plugins.auth-passkey`，选择器收窄为 `form:has(#passkey-error) button[type="submit"]`（`gap: 0.5rem`）；主题自定义登录模板须保留 `.halo-form`、`.pill-items`、`#passkey-warn` 与 `#passkey-error`，并核对未分层样式与 `@layer` 的优先级。
- **启用前提补充**：上游 README 明确说明插件启动不等于认证提供者已启用，安装后须在 Halo 控制台身份认证设置中启用“通行密钥”提供者并保留密码登录回退。

## 功能与版本变化

- 提供 WebAuthn／Passkey 无密码认证，包含用户中心绑定、列表、重命名和删除；需要受支持浏览器、HTTPS（localhost 开发例外）以及可用认证器。
- 登录页的通行密钥链接直接唤起系统选择器；切换认证方式时保留 OIDC 回跳参数和 remember-me 状态。旧独立 `?method=passkey` 入口仍有实现路径，不能因发布说明说“不再跳转”就跳过直接访问验证。
- 登录上下文脚本由 `PasskeyLoginContextWebFilter` 处理 `GET /login` HTML 响应并注入；Halo 登录页排除主题 Head 注入，不能假定普通主题 head 的补丁会在那里执行。
- 仅当主题真正拥有登录／认证模板时才改这些界面；普通主题的登录链接不等于拥有身份认证流程。
- **自定义登录模板 DOM 钩子（`login-template`）**：主题覆写登录页模板时，必须保留 `.halo-form`（登录表单容器）、`.pill-items`（认证方式切换入口容器）、`#passkey-warn`（不支持 WebAuthn 或认证异常时的警告提示容器）与 `#passkey-error`（认证错误提示及 `3.0.0` 登录按钮样式匹配钩子）四个 DOM 钩子，否则 `login-context.js` 将无法定位挂载点或回显错误状态，登录片段按钮布局也会失效。

## API 与客户端约束

基础路径 `/apis/api.passkey.halo.run/v1alpha1`：

| 方法与路径 | 用途 |
| --- | --- |
| `POST /registration/options`、`POST /registration/verify` | 已登录用户绑定凭据 |
| `POST /authentication/options`、`POST /authentication/verify` | 获取 challenge、验证断言并建立会话 |
| `GET /credentials` | 当前用户的凭据列表 |
| `PUT /credentials/{name}`、`DELETE /credentials/{name}` | 重命名、删除当前用户凭据 |

登录脚本获取 options 时发送 `origin`，verify 发送 `origin`、`sessionId`、Base64URL 编码的 `credentialId/authenticatorData/clientDataJSON/signature` 和可空 `userHandle`；使用 Cookie 会话，`remember-me` 放在 verify 查询参数中。成功后使用当前查询串的 `redirect_uri`，缺省 `/uc`。自建客户端需核对目标服务端的会话、回跳及账户所有权规则，不把这里的字段摘要视为完整安全协议。

## 历史缺陷修复状态：直接表单按钮事件绑定

在旧基线 `2.0.0` 中，`bindPasskeyButton()` 直接调用 `button.addEventListener("click", authenticate)`，导致浏览器把 `Event` 当成 `trigger` 参数传入（详见 [2.0.0 快照](history/2.0.0/contract.md)）。`v3.0.0` 已在 `login-context.js` 中将其包裹为 `function (event) { authenticate(button, event); }` 修复该缺陷。下游站点仍须核对实际安装 JAR 版本与运行入口，不得为绕开旧版缺陷而关闭 WebAuthn 校验、改变账户规则或假定主题脚本可注入登录页。

## 验证边界

分别覆盖普通登录页通行密钥链接、直接 `?method=passkey`、控制台身份认证提供者独立启用状态、自定义登录模板 DOM 钩子（`.halo-form`、`.pill-items`、`#passkey-warn`、`#passkey-error`）与 `@layer halo-plugins.auth-passkey` 样式优先级、键盘与触摸、取消／拒绝／超时、不支持浏览器、重复点击与恢复、remember-me、OIDC 回跳及密码回退。绑定、真实签名登录、删除与跨设备恢复需要真实认证器和授权账户，未在此源码维护中执行。

旧基线见 [2.0.0 快照](history/2.0.0/contract.md) 与 [1.0.4 快照](history/1.0.4/contract.md)。当前固定标签解析是来源依据；缓存的发布页短提交号不能替代 tag object 解析或实际制品哈希。

## 固定来源

- [3.0.0 发布说明](https://github.com/iLay1678/halo-plugin-auth-passkey/releases/tag/v3.0.0)
- [v2.0.0...v3.0.0 源码对比](https://github.com/iLay1678/halo-plugin-auth-passkey/compare/v2.0.0...v3.0.0)
- [版本要求与插件清单证据（`v3.0.0`）](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/resources/plugin.yaml)
- [README/API（`v3.0.0`）](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/README.md)
- [2.28.0 兼容性验收](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/docs/verification-2.28.md)
- [登录片段模板（`login_passkey.html`）](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/resources/templates/login_passkey.html)
- [登录脚本（`login-context.js`）](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/resources/static/login-context.js)
- [Endpoint（`PasskeyEndpoint.java`）](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/java/top/ilay/authpasskey/PasskeyEndpoint.java)、[登录过滤器（`PasskeyLoginContextWebFilter.java`）](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/d75964e6b843be76a2e576e41597825db64a6c37/src/main/java/top/ilay/authpasskey/PasskeyLoginContextWebFilter.java)
