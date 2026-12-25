# plugin-ldap-login Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录依据官方应用市场元数据、说明文档与发行说明，无公开固定源码，未在目标站点实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-ldap-login` |
| Aliases / Store App | `ldap-login`；应用市场 `app-vrSqF`（官方闭源付费插件，发行方 `lxware`） |
| Documentation baseline | `1.3.0` |
| Baseline Halo requirement | `>=2.21.0` |
| Evidence | 2026-12-25 核对官方发行 `1.3.0`（`app-release-wf3uzfck` / `plugin-ldap-login-1.3.0.jar`）与商店应用元数据及说明；无公开固定源码 |
| Skill policy | `report-only` |

## 主题接口

### 1. 用户名密码认证流接管（`auth-flow`）

- 本插件为后台认证源与用户同步插件，**不提供独立主题页面模板、Finder 或前端 Head 注入**。
- 已同步的 LDAP 用户复用 Halo 标准用户名密码登录入口进行认证：
  - 登录时直接使用同步后的 Halo 用户名与 LDAP 密码，**不需要**附加 AD 域后缀（例如 AD 域为 `test@a.com` 时，使用同步后的用户名字段即可）。
  - 关闭某条 LDAP 配置后，已同步用户仍可登录，但认证逻辑自动回退为 Halo 原生本地密码校验。
  - 删除 LDAP 配置或 LDAP 端删除用户时，默认不会删除 Halo 中已同步的用户。
- 后台配置与管理边界（供站点与权限审计参考）：
  - 支持多 LDAP 认证配置（`ldap://` 连接地址、`baseDN`、`ObjectClass` 搜索类型、搜索范围 `一级/树目录`、匿名或管理员 `bindDN` 认证、默认绑定角色及定时同步，同步频率最小值 `3600` 秒；LDAP 连接默认超时 `3000` 毫秒）。
  - `1.3.0` 移除角色模板以简化权限配置，**LDAP 配置页面仅对超级管理员开放**；移除配置下用户时会排除超级管理员角色用户，并修复同步用户密码为空时登录报错与未正常启动导致无法停止的问题。

## 验证边界

- **自定义登录页兼容**：若主题未提供自定义登录页，通常无需额外主题改动；若主题定制了登录模板或登录跳转入口，需核查标准用户名密码表单提交、错误提示及登录后回跳未被破坏，且未在前端强制将用户名格式化为邮箱/域账号。
- **回退与异常场景**：在授权环境中验证启用/停用 LDAP 配置前后的登录切换、LDAP 服务端超时（3000ms）时的错误反馈、同步用户密码为空时的登录行为，以及非超级管理员无法访问 Console LDAP 配置页。
- 真实 LDAP/AD 凭据认证、用户同步与权限边界须在目标授权环境单独验证；本记录未执行站点运行时实测。

## 来源与时效

- [1.3.0 发行说明与 Halo 版本要求](https://www.halo.run/store/apps/app-vrSqF/releases/app-release-wf3uzfck)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-vrSqF)。核对 `application.status.artifactIdentity.metadataName`（`plugin-ldap-login`）与发行附件 `latestRelease.assets[].spec.artifact`（`version: 1.3.0`、`requires: >=2.21.0`）是否一致；该接口随上游更新，仅当附件版本与本基线一致时才可作为本版证据。
- [应用市场说明页（可变网页）](https://www.halo.run/store/apps/app-vrSqF)与[发行历史](https://www.halo.run/store/apps/app-vrSqF/releases)。因无公开固定源码，升级前须复核实际 JAR 发行说明与认证行为。
