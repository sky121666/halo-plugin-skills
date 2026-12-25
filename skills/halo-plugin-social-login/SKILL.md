---
name: halo-plugin-social-login
description: "Halo 社交 IAM 认证插件（plugin-social-login）契约：官方闭源发行基线、登录页集成与多平台社交/IAM 认证流约束。"
---

# Halo `plugin-social-login` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或官方发行证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对官方发行页与受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
- 本插件为官方闭源商业插件（无公开固定源码仓库），不得编造未从官方文档或实际发行制品核实的内部路由、类名或模板变量。
- 社交与 IAM 登录属于认证敏感能力：自定义 `templates/login.html` 时必须动态渲染 Halo `AuthProvider` 列表并保留整页授权重定向，不得硬编码平台入口或削弱域名校验/回调安全约束。
