# Halo 核心版本适配契约

本契约约束 Halo 核心版本扫描、升级建议和插件／主题影响报告。它服务于静态审计与文档同步，不能作为线上升级的批准或运行态验收记录；上一版 `2.28.0` 基线快照见 [history/2.28.0/contract.md](history/2.28.0/contract.md)。

## 当前基线（`2.28.1`）与 `2.28.0` → `2.28.1` 关键增量

| 字段 | 值 |
| --- | --- |
| 产品 / 版本 | `Halo` `2.28.1`（社区版 `v2.28.1` / `800cb339e1eb33e954b2a083003460c35db25cc1`；官方发布页同步列出 `2.28.1` 付费版，付费版闭源制品需人工复核且不借用社区版 `sourceCommit`） |
| 运行时与宿主基线 | `JRE 21`（Halo `2.21+`）、Spring Boot `4.2.0`；Console 与用户中心采用 TailwindCSS 4.x 与宿主 `@layer properties, theme, base, halo-plugins, components, utilities`，要求 `Safari 16.4+`、`Chrome 111+` 或 `Firefox 128+` |
| 官方 MCP / CLI 要求 | 官方 [Halo MCP Server](https://github.com/halo-dev/plugin-mcp-server) 要求 Halo `>=2.28.0`；官方 [`@halo-dev/cli`](https://github.com/halo-dev/cli) 负责授权运行态检查、备份与内容操作，**不提供核心服务升级命令** |
| 已纳管插件 `requiresHalo` 兼容度 | `32 / 32` 全部静态兼容（`compatibleCount: 32`，`conflictCount: 0`，`reviewCount: 0`） |

### 1. 主题侧接口新增：`site.darkLogo`（#10971）与网关繁体文案（#10972）

- **深色主题独立 Logo（`site.darkLogo`）**：
  - `SystemSetting.Basic`（`system-setting.yaml` 基本设置组）新增 `darkLogo` 附件字段（原 `logo` 标签调整为“浅色主题 Logo”）。
  - 主题模型 `SiteSettingVo`（`run.halo.app.theme.finders.vo.SiteSettingVo`）新增 `String darkLogo`，由 `StringUtils.defaultIfBlank(basicSetting.getDarkLogo(), basicSetting.getLogo())` 填充：**当后台未配置深色 Logo 时自动回退为浅色 `site.logo`**。
  - **跨核心版本主题兼容注意**：目标运行在 Halo `>=2.28.1` 的主题可在暗色模式下直接读取 `${site.darkLogo}`；仍声明兼容 Halo `<2.28.1`（含 `2.28.0`、`2.27.x`）的主题不得无保护直读 `site.darkLogo`（旧版 `SiteSettingVo` record 不含该字段），应通过安全属性判断或待主题最低 Halo 要求提升至 `>=2.28.1` 后启用。
- **网关与初始化模板本地化（#10972）**：`gateway_fragments/common.html`、`setup.html` 及认证相关 `*_zh_TW.properties` 统一台湾正体用语（如选项显示名 `繁體中文`、“登出”、“電子信箱”），自定义登录／网关覆盖模板若有本地化文案可按需对齐。

### 2. 核心运行态与插件编辑器关键修复（建议 `2.28.0` 站点优先升级）

- **本地存储附件上传截断／空文件修复（#10970）**：修复 `2.28.0` 升级 Apache Tika `4.1.0` 后，`FileTypeDetectUtils.detectMimeType` 消费输入流未重置（现已补齐 `stream.mark(...)` 与 `finally { stream.reset(); }`）导致本地存储上传附件被截断或变为空文件的问题。使用本地附件存储的 `2.28.0` 站点升级至 `2.28.1` 后，建议通过已授权的官方 Halo MCP 或 `@halo-dev/cli` 做一次附件上传与大小完整性冒烟检查。
- **富文本编辑器 Vue NodeView 内容清空修复（#10974）**：修复 `2.28.0` 中打开弹窗（如文章预览）且自定义节点未渲染 `NodeViewContent` 时，部分编辑器扩展节点内容可能被清空的问题（涉及文章音乐卡片、超链接卡片、投票／抽奖块、文本绘图等自定义 Tiptap Vue 节点插件的后台编辑体验）。

## 基线与来源

- `SOURCE.md` 的 `version` 是当前记录的 Halo 社区稳定版本基线，`latestVersion` 是上游检测到的稳定版本。
- 社区发行以 [Halo 官方发布页](https://releases.halo.run/)、[Halo GitHub 仓库](https://github.com/halo-dev/halo) 与 [`v2.28.1` 发行说明](https://github.com/halo-dev/halo/releases/tag/v2.28.1)（[v2.28.0...v2.28.1 源码对比](https://github.com/halo-dev/halo/compare/v2.28.0...v2.28.1)）为证据。稳定版本必须排除 `alpha`、`beta`、`rc` 和其他预发布标识。
- 官方安装入口是 [Halo 安装文档](https://docs.halo.run/guide/install)，部署细节按 Docker Compose、Docker、Podman、Helm、JAR／systemd 或面板文档分别核对。
- API 变化应查看 [插件 API Changelog](https://docs.halo.run/developer-guide/plugin/api-changelog)，发行页没有细节时标记为需人工复核。
- 商业或闭源发行只能引用官方发行详情、发行说明和文档页。没有公开源码提交时不得填充 `sourceCommit`，也不得把社区版本的 commit 当作商业发行证据。

## 官方 CLI 与 MCP 的职责

- 官方 [`@halo-dev/cli`](https://github.com/halo-dev/cli) 用于认证、内容、插件、主题、附件、备份、评论和通知等站点操作。
- 官方 [Halo MCP Server](https://github.com/halo-dev/plugin-mcp-server) 负责受控的文章、页面、分类、标签、评论、附件和插件工具调用，要求 Halo `2.28.0` 或更高版本。
- CLI 的 `plugin upgrade` 与 `theme upgrade` 只处理站点上的插件或主题，不能替代 Halo 核心服务升级。
- 需要站点状态、备份或升级后冒烟检查时直接复用官方 MCP、CLI 及其官方文档（参见 [official-tools.md](official-tools.md)）。仓库不得复制 CLI/MCP 实现、Halo REST 客户端或令牌配置，也不得凭空添加 `halo core upgrade` 或类似命令。
- CLI 检查仍需使用用户明确授权的 profile，输出敏感信息时只保留脱敏摘要。

## 升级评估边界

- 核心升级前应确认备份可恢复（注意 `2.28.0+` 支持加密备份，加密备份恢复需对应密码）、回滚路径可行、运行时版本满足 `JRE 21` 要求，并根据实际部署方式阅读官方升级说明。
- 静态报告扫描所有 `halo-plugin-*` 技能的 `requiresHalo`。低于目标核心版本的声明标为 `compatible`，高于目标版本的声明标为 `conflict`，缺失或无法解析标为 `review`。
- `requiresHalo` 只是插件声明的最低／区间版本。它通过不表示 Finder、模板、路由、CSS 变量、JS／REST API 或主题构建已验证。
- 主题侧应复核模板（含 `2.28.1` 新增的 `site.darkLogo` 跨版本兼容）、Finder、路由、管理端资源、CSS 变量、前端 SDK 和 REST／SSE 接口。仅有核心版本变化而无源码证据时，保留 `unconfirmed`。
- 只读探测器不得执行 Docker、Podman、Helm、JAR、systemd、1Panel 或宝塔升级，不得读写站点数据，也不得保存凭据。

## 交付字段

核心巡检报告至少包含检查时间、基线版本、上游版本、来源 URL、`coreUpdatesCount`、探测错误、插件影响清单和未验证项。若核心版本未变化且没有错误，任务可以静默结束。若有更新，必须把核心升级与插件／主题适配分成独立目标，不把版本变化直接报告为已升级。
