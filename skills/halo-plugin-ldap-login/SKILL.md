---
name: halo-plugin-ldap-login
description: "Halo LDAP 认证 (plugin-ldap-login) 插件适配契约：官方闭源付费发行、多 LDAP 源用户同步、用户名密码认证流接管与回退边界。"
---

# Halo `plugin-ldap-login` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 规范 ID 为 `plugin-ldap-login`，属于 Halo 官方闭源付费发行插件（`app-vrSqF`，无公开固定源码），所有行为边界均以官方应用市场元数据与发行说明为准，不臆测未公开内部类或私有 API。
- 本插件不提供独立主题模板或前端 Head 注入；已同步的 LDAP 用户直接通过 Halo 标准用户名密码登录表单认证（无需填写 AD 域后缀），仅在主题自定义登录页时需确认保持 Halo 标准用户名密码表单提交流程完整。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
