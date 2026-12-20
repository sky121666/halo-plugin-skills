# Halo 官方能力引导

本文件是定时任务和人工操作的官方入口清单。它只保存官方地址、能力边界和调用优先级，不复制官方源码，不保存访问密钥，也不实现 CLI、MCP 或 Halo REST 客户端。

## 官方来源

| 能力 | 官方入口 | 适合职责 | 不承担的职责 |
| --- | --- | --- | --- |
| Halo CLI | [`halo-dev/cli`](https://github.com/halo-dev/cli) · [`@halo-dev/cli`](https://www.npmjs.com/package/@halo-dev/cli) · [Releases](https://github.com/halo-dev/cli/releases) | 认证、备份、文件上传、JSON 列表、插件和主题操作、升级后冒烟检查 | Halo 核心服务升级 |
| Halo MCP Server | [`halo-dev/plugin-mcp-server`](https://github.com/halo-dev/plugin-mcp-server) · [Halo 应用市场](https://www.halo.run/store/apps/app-ybv96zol) · [Releases](https://github.com/halo-dev/plugin-mcp-server/releases) | 受控的站点读取、文章、页面、评论、附件、插件等运行态工具调用 | Halo 核心服务升级、替代本仓库的静态契约检测 |
| Halo 核心 | [`halo-dev/halo`](https://github.com/halo-dev/halo) · [版本发布页](https://releases.halo.run/) · [GitHub Releases](https://github.com/halo-dev/halo/releases) | 核对核心稳定版、运行时要求、升级文档和 API 变化 | 由本任务直接升级线上服务 |

## 调用优先级

1. 需要站点运行态读取或内容、评论、附件、插件检查时，优先使用已配置的官方 Halo MCP Server。
2. 需要备份、文件上传、批量 JSON 列表或升级后冒烟检查时，优先使用已登录的官方 `@halo-dev/cli`。
3. 需要版本、发布说明、提交和兼容证据时，使用本文件列出的官方 GitHub、Halo 发布页和官方文档地址。
4. 本仓库的脚本只做静态发行检测、契约记录和兼容影响分析，不替代上述运行态能力。

## 定时任务接入规则

定时任务开始时先读取本文件，然后检查当前任务环境是否已经提供官方 MCP 连接和已登录官方 CLI。

- MCP 已配置时，按授权范围执行运行态读取和插件、主题检查，并在报告中记录使用的官方工具。
- CLI 已登录时，按授权范围执行备份、文件上传、JSON 列表或升级后冒烟检查，并只报告脱敏摘要。
- MCP 或 CLI 未配置、未登录或权限不足时，标记为“运行态未验证”，继续执行静态版本检测，不自行安装替代工具，不克隆官方仓库到本仓库，不调用未记录的 REST 地址。
- 发现 Halo 核心新版本时，只更新核心适配契约并提供官方升级引导。不得把 `halo plugin upgrade` 当成 Halo 核心服务升级。

## 凭据与仓库边界

- 访问密钥、CLI profile、私有站点地址和本机绝对路径只存在于运行环境，不写入仓库、PR、日志或提交。
- GitHub 地址用于来源引导和证据核对。发现版本变化后，仓库只更新 `SOURCE.md`、契约文档、索引和历史快照。
- 任何需要修改线上站点的操作都必须由显式授权的官方 MCP 或 CLI 执行，不由本仓库脚本隐式执行。
