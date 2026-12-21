# Halo 核心版本适配契约

本契约约束 Halo 核心版本扫描、升级建议和插件／主题影响报告。它服务于静态审计与文档同步，不能作为线上升级的批准或运行态验收记录。

## 基线与来源

- `SOURCE.md` 的 `version` 是当前记录的 Halo 社区稳定版本基线，`latestVersion` 是上游检测到的稳定版本。
- 社区发行以 [Halo 官方发布页](https://releases.halo.run/) 和 [Halo GitHub 仓库](https://github.com/halo-dev/halo) 为证据。稳定版本必须排除 `alpha`、`beta`、`rc` 和其他预发布标识。
- 官方安装入口是 [Halo 安装文档](https://docs.halo.run/guide/install)，部署细节按 Docker Compose、Docker、Podman、Helm、JAR／systemd 或面板文档分别核对。
- API 变化应查看 [插件 API Changelog](https://docs.halo.run/developer-guide/plugin/api-changelog)，发行页没有细节时标记为需人工复核。
- 商业或闭源发行只能引用官方发行详情、发行说明和文档页。没有公开源码提交时不得填充 `sourceCommit`，也不得把社区版本的 commit 当作商业发行证据。

## 官方 CLI 的职责

- 官方 [`@halo-dev/cli`](https://github.com/halo-dev/cli) 用于认证、内容、插件、主题、附件、备份、评论和通知等站点操作。
- 官方 [Halo MCP Server](https://github.com/halo-dev/plugin-mcp-server) 负责受控的文章、页面、分类、标签、评论、附件和插件工具调用，要求 Halo 2.28.0 或更高版本。
- CLI 的 `plugin upgrade` 与 `theme upgrade` 只处理站点上的插件或主题，不能替代 Halo 核心服务升级。
- 需要站点状态、备份或升级后冒烟检查时直接复用官方 MCP、CLI 及其官方文档。仓库不得复制 CLI/MCP 实现、Halo REST 客户端或令牌配置，也不得凭空添加 `halo core upgrade` 或类似命令。
- CLI 检查仍需使用用户明确授权的 profile，输出敏感信息时只保留脱敏摘要。

## 升级评估边界

- 核心升级前应确认备份可恢复、回滚路径可行、运行时版本满足要求，并根据部署方式阅读官方升级说明。
- 静态报告扫描所有 `halo-plugin-*` 技能的 `requiresHalo`。低于目标核心版本的声明标为 `compatible`，高于目标版本的声明标为 `conflict`，缺失或无法解析标为 `review`。
- `requiresHalo` 只是插件声明的最低版本。它通过不表示 Finder、模板、路由、CSS 变量、JS／REST API 或主题构建已验证。
- 主题侧应复核模板、Finder、路由、管理端资源、CSS 变量、前端 SDK 和 REST／SSE 接口。仅有核心版本变化而无源码证据时，保留 `unconfirmed`。
- 只读探测器不得执行 Docker、Podman、Helm、JAR、systemd、1Panel 或宝塔升级，不得读写站点数据，也不得保存凭据。

## 交付字段

核心巡检报告至少包含检查时间、基线版本、上游版本、来源 URL、`coreUpdatesCount`、探测错误、插件影响清单和未验证项。若核心版本未变化且没有错误，任务可以静默结束。若有更新，必须把核心升级与插件／主题适配分成独立目标，不把版本变化直接报告为已升级。
