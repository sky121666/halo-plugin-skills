---
name: halo-core-adaptation-contract
description: "Halo 核心版本适配契约：核对官方稳定发行、部署升级边界、插件 requiresHalo 与主题接口影响；不把官方 CLI 当成核心升级器，也不直接改动线上实例。"
---

# Halo 核心版本适配契约

本技能维护 Halo 核心发行与适配知识。它记录官方稳定版本、运行时要求和部署方式，评估插件与主题的兼容影响。契约刷新和上游检测均为只读操作，不等于站点已经升级，也不代表某个主题或插件已通过运行时验收。

## 任务分流

- **核心发行巡检**：运行仓库根目录的 `scripts/check-halo-core-releases.py`，读取 `SOURCE.md` 基线并输出稳定版更新、来源异常与插件 `requiresHalo` 影响。
- **单个插件或主题适配**：继续使用 `halo-plugin-adaptation-contract` 和 `halo-theme-plugin-contract`。核心版本扫描只提供影响清单，不替代插件源码审查、主题矩阵或浏览器/API 实测；Halo `2.27 → 2.28.1` 主题与插件增量细节见 [references/halo-2.28-source-delta.md](references/halo-2.28-source-delta.md)。
- **Halo Commerce Edition（2.28.1）商城店面适配**：商城版前台（商品目录／详情、Finder、预设购物组件、购物车／结算／支付与订单路由）属于商业闭源发行能力，不属于普通博客插件 ID；以官方 [商城主题开发文档](https://docs.halo.run/developer-guide/shop/theme/) 与官方模板仓 [`lxware-dev/shop-templates`](https://github.com/lxware-dev/shop-templates) 为入口，并分流至专用商城主题适配契约技能（`halo-theme-commerce-contract`），不借用社区版 `sourceCommit`。
- **站点运维检查**：需要读取站点状态、备份、插件／主题列表或执行站点内容操作时，优先使用官方 [Halo MCP Server](https://github.com/halo-dev/plugin-mcp-server) 或 `@halo-dev/cli`。MCP 适合受控的网站内容与工具调用，CLI 适合备份、文件上传和批量脚本。MCP 需要在 Halo 控制台安装官方插件并使用访问密钥。不要在本仓库创建或复制 CLI/MCP 技能，也不要重复封装 Halo REST/MCP 客户端。
- **核心升级**：官方 CLI 当前提供认证、内容、插件、主题、附件、备份、评论和通知等命令，没有通用的 Halo 核心升级命令。核心升级必须按实际部署方式使用官方升级文档或平台流程，并在执行前确认备份、回滚和维护窗口。

## 能力归属

- 官方 MCP/CLI 负责运行态连接、认证、内容操作、备份、插件／主题操作和升级后检查。
- 本技能只负责核心发行事实、部署升级边界、`requiresHalo` 静态影响分析和接口复核清单。它不提供站点 API 客户端，不保存 MCP Token，也不执行线上变更。

## 核心适配边界

1. 以 `SOURCE.md` 与官方发布页为文档基线，明确 `community`、商业发行或无法交叉验证的来源。GitHub 社区版本保留 tag 与 commit 证据，闭源发行只记录官方发行页、说明页和需要人工复核的接口。
2. 升级评估至少核对 Java／容器运行时、数据备份和回滚路径、插件最低 Halo 版本、主题使用的路由／模板／Finder／CSS 变量／JS 或 REST API。
3. `requiresHalo` 只能判断声明的最低版本。它通过不等于接口兼容已验证，核心升级后的未知切面必须标为 `review` 或 `unconfirmed`。
4. 只读检测不访问站点凭据，不写本机路径、私有地址、Token 或部署配置，也不执行 Docker、Helm、systemd 或面板升级。
5. 没有运行态证据时，交付中分别写清文档基线、上游观测版本、静态兼容判断和未验证项。

详细字段、证据与升级边界见 [references/contract.md](references/contract.md)。
