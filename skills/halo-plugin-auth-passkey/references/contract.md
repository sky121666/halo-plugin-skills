# auth-passkey Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表真凭据认证或站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `auth-passkey` |
| Documentation baseline | `2.0.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | `v2.0.0` annotated tag 解析到 commit `7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf`；2026-11-06 核对 manifest、登录脚本、认证提供者和 Endpoint |
| Skill policy | `report-only` |

## 功能与版本变化

- 提供 WebAuthn／Passkey 无密码认证，包含用户中心绑定、列表、重命名和删除；需要受支持浏览器、HTTPS（localhost 开发例外）以及可用认证器。
- 2.0.0 最低 Halo 从 1.0.4 的 `>=2.22.5` 提高至 `>=2.26.0`，改用 Halo 2.26 ESM UI 打包。
- 登录页的通行密钥链接直接唤起系统选择器；切换认证方式时保留 OIDC 回跳参数和 remember-me 状态。旧独立 `?method=passkey` 入口仍有实现路径，不能因发布说明说“不再跳转”就跳过直接访问验证。
- 登录上下文脚本由 `PasskeyLoginContextWebFilter` 处理 `GET /login` HTML 响应并注入；Halo 登录页排除主题 Head 注入，不能假定普通主题 head 的补丁会在那里执行。
- 仅当主题真正拥有登录／认证模板时才改这些界面；普通主题的登录链接不等于拥有身份认证流程。
- **自定义登录模板 DOM 钩子（`login-template`）**：主题覆写登录页模板时，必须保留 `.halo-form`（登录表单容器）、`.pill-items`（认证方式切换入口容器）与 `#passkey-warn`（不支持 WebAuthn 或认证异常时的警告提示容器）三个 DOM 钩子，否则 `login-context.js` 将无法定位挂载点或回显错误状态。

## API 与客户端约束

基础路径 `/apis/api.passkey.halo.run/v1alpha1`：

| 方法与路径 | 用途 |
| --- | --- |
| `POST /registration/options`、`POST /registration/verify` | 已登录用户绑定凭据 |
| `POST /authentication/options`、`POST /authentication/verify` | 获取 challenge、验证断言并建立会话 |
| `GET /credentials` | 当前用户的凭据列表 |
| `PUT /credentials/{name}`、`DELETE /credentials/{name}` | 重命名、删除当前用户凭据 |

2.0.0 登录脚本获取 options 时发送 `origin`，verify 发送 `origin`、`sessionId`、Base64URL 编码的 `credentialId/authenticatorData/clientDataJSON/signature` 和可空 `userHandle`；使用 Cookie 会话，`remember-me` 放在 verify 查询参数中。成功后使用当前查询串的 `redirect_uri`，缺省 `/uc`。自建客户端需核对目标服务端的会话、回跳及账户所有权规则，不把这里的字段摘要视为完整安全协议。

## 固定源码发现：直接表单按钮事件绑定

`login-context.js` 声明 `authenticate(trigger, event)`，内部先使用 `trigger.innerHTML` 和 `trigger.setAttribute(...)`。链接路径调用 `authenticate(link, event)`；但直接 `method=passkey` 页的 `bindPasskeyButton()` 使用 `button.addEventListener("click", authenticate)`，浏览器会把事件作为第一个参数，第二个参数为空。支持 WebAuthn 时，这会在 `setBusy` 处把事件当成元素，且发生在函数的 `try/finally` 之前，可能使 busy 状态无法恢复，默认提交也未被阻止。

这是上述固定 commit 的静态源码发现，不是真凭据登录测试，也不证明所有入口都失败。下游若遇到同一错误，先核对实际 JAR 的脚本身份与运行入口，再在获授权范围修复事件包装或跟踪上游；不要为了绕开错误关闭 WebAuthn 校验、改变账户规则或假定主题脚本可注入登录页。

## 验证边界

分别覆盖普通登录页通行密钥链接、直接 `?method=passkey`、自定义登录模板 DOM 钩子（`.halo-form`、`.pill-items`、`#passkey-warn`）、键盘与触摸、取消／拒绝／超时、不支持浏览器、重复点击与恢复、remember-me、OIDC 回跳及密码回退。绑定、真实签名登录、删除与跨设备恢复需要真实认证器和授权账户，未在此源码维护中执行。

旧基线见 [1.0.4 快照](history/1.0.4/contract.md)。当前固定标签解析是来源依据；缓存的发布页短提交号不能替代 tag object 解析或实际制品哈希。

## 2026-12-18 源码复核

登录链接将链接元素和事件一起传入认证函数，独立页按钮则直接注册该函数。两条路径需分开验收。应先确认登录过滤器注入了脚本，再检查点击与回跳。

[PasskeyLoginContextWebFilter.java 26–38](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/java/top/ilay/authpasskey/PasskeyLoginContextWebFilter.java#L26-L38)、[login-context.js 199–222](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/resources/static/login-context.js#L199-L222)、[PasskeyEndpoint.java 44–51](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/java/top/ilay/authpasskey/PasskeyEndpoint.java#L44-L51)。

## 固定来源

- [2.0.0 发布说明](https://github.com/iLay1678/halo-plugin-auth-passkey/releases/tag/v2.0.0)
- [annotated tag object](https://api.github.com/repos/iLay1678/halo-plugin-auth-passkey/git/tags/4db303997f7605073645192d6d39201d9e779a4e)
- [README/API](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/README.md)
- [登录脚本](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/resources/static/login-context.js)
- [Endpoint](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/java/top/ilay/authpasskey/PasskeyEndpoint.java)、[登录过滤器](https://github.com/iLay1678/halo-plugin-auth-passkey/blob/7f4acb5a9329bc3666dadad77c4f9ccfe8f24abf/src/main/java/top/ilay/authpasskey/PasskeyLoginContextWebFilter.java)
