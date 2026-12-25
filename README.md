# Halo Plugin Skills

[![契约与纯净度 CI](https://github.com/sky121666/halo-plugin-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/sky121666/halo-plugin-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Halo](https://img.shields.io/badge/Halo-2.20%2B%20%2F%202.28-4f46e5)](https://www.halo.run)

面向 AI 编码代理（**Codex / Claude Code / Cursor / Magpie**）的 **Halo 2.x 核心与插件适配契约基线、主题双向版本印章技能库**。

共享契约记录 Halo 核心发行版本、规范插件 ID、Halo 版本要求、Finder 签名与空值边界、CSS 变量、JS/SSE SDK 和局部导航注意事项。运行态内容与站点管理直接复用官方 Halo MCP/CLI，官方入口集中记录在 [`skills/halo-core-adaptation-contract/references/official-tools.md`](skills/halo-core-adaptation-contract/references/official-tools.md)，本仓库不提供同类本地技能。开源插件核对固定提交。没有公开固定源码时，核对版本专属发行说明、发行包元数据和官方文档，并标明需要人工复核的接口。站点运行时观测与实测矩阵保留在各自主题仓库中。

---

## 快速安装

```bash
# 方式 1：使用 Skills CLI 按需或全量安装（支持 Codex / Claude Code / Cursor）
npx skills add sky121666/halo-plugin-skills

# 只安装核心总路由与主题兼容矩阵技能
npx skills add sky121666/halo-plugin-skills --skill halo-core-adaptation-contract
npx skills add sky121666/halo-plugin-skills --skill halo-plugin-adaptation-contract
npx skills add sky121666/halo-plugin-skills --skill halo-theme-plugin-contract

# 方式 2：Magpie 整包插件导入与更新（支持一键启停、自动增删改同步）
magpie library plugin import sky121666/halo-plugin-skills
magpie library plugin update halo-plugin-skills

# 方式 3：Claude Code 插件市场一步安装（Claude Code 2.1.275+）
/plugin install halo-plugin-skills --marketplace sky121666/halo-plugin-skills
```

- **Magpie Skills 整目录导入（推荐，支持 12 小时自动更新 + 自动补充新增技能）**：在 **Skills → 从 GitHub 导入** 填入 `sky121666/halo-plugin-skills`，**一次性全选全部技能导入**并开启自动更新（`autoUpdateSkills`）。Magpie 会记录 `WholeDirs` 与内容 `hash`，每 12 小时自动拉取已有技能更新，并自动补充 `skills/` 下新增的插件技能（若仅部分勾选或删除过其中某项，则新增技能会改为页面提示手动添加）。所有子插件技能已预设 `allow_implicit_invocation: false`，仅暴露 4 个顶层入口技能，**不挤占隐式上下文预算**。
- **Magpie 两种模式请二选一（旧版迁移提示）**：**Skills 整目录模式** 与 **Plugin 整包模式** 不要同时安装。若此前已通过 Skills 方式导入过独立的 `halo-plugin-*` / `halo-theme-plugin-contract` 技能并准备切换为 `magpie library plugin import`，请先移除旧的独立技能（`magpie library skill rm <name>`），否则 Magpie 会保留旧项并将冲突的插件内技能重命名为 `halo-plugin-skills-halo-plugin-*` 造成重复。
- **Claude Code / Codex 插件市场**：仓库已提供符合开放标准的 `.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` 与 `.codex-plugin/plugin.json`（纯技能包，CI 门禁禁止 `hooks` / `mcpServers` / `apps` 注入）。旧版 Claude Code 可分两步执行 `/plugin marketplace add sky121666/halo-plugin-skills` 后再 `/plugin install halo-plugin-skills@halo-plugin-skills`。

---

## 架构与自动化闭环

```mermaid
flowchart LR
  U["提交 Issue 贴链接<br/>新纳管 / 版本追更"] --> B["Issue Triage Bot<br/>plugin.yaml + Compare Diff"]
  R["Halo 核心发行巡检<br/>release page + requiresHalo"] --> C
  B -->|"维护者点 approved"| P["自动建分支 & Draft PR<br/>新插件脚手架 / 旧基线归档预处理"]
  P -->|"本地 Agent 核查源码 & 消 TODO"| C["CI 门禁<br/>纯净度 + 安全防投毒 + Schema + 全套离线单测"]
  C -->|"人工审阅 Merge"| M["合入 main 自动打标与发版<br/>auto-tag-on-merge: Halo/PluginId@X.Y.Z + vX.Y.Z Release"]
  M --> T["主题源码自动印章<br/>@halo-contract + 秒扫升级差"]
```

## 目录结构

```text
halo-plugin-skills/
├── .claude-plugin/              # Claude Code / Magpie 整包插件与市场清单（plugin.json + marketplace.json）
├── .codex-plugin/               # Codex 整包插件清单（plugin.json）
├── .github/
│   ├── CODEOWNERS               # 高敏感脚本、插件清单与 workflow 默认审阅人（配合 main Branch Ruleset 生效）
│   ├── ISSUE_TEMPLATE/          # 结构化插件纳管与版本追更表单
│   ├── PULL_REQUEST_TEMPLATE.md # 源码契约与安全核查清单
│   └── workflows/               # CI 门禁 + Issue 探测/追更 Draft PR 机器人 + 合入自动打标
├── scripts/
│   ├── repo-purity-check.py          # 开源纯净度门禁（拦截本地路径、Token 与二进制）
│   ├── security-and-quality-audit.py # AI 安全防投毒、Python AST 与提交质量审计门禁
│   ├── github-issue-bot.py           # Issue 链接穿透、Compare Diff 与脚手架/追更预处理
│   ├── _contract_updater.py          # GitHub Compare 切面 Diff 过滤与旧基线归档预处理模块
│   ├── detect-release-tags.py        # 合入 main 后增量识别并创建 Halo／PluginId@X.Y.Z 与整包 vX.Y.Z 标签
│   ├── check-community-queue.py      # 只读扫描社区待处理 Issue 与机器人 Draft PR
│   ├── bump-package-version.py       # 同步检查/递增整包版本（--check --diff-base 强校验 skills/ 变更必升版）
│   ├── check-upstream-releases.py    # 只读插件上游发版检测脚本（Python 标准库，供自助追更与定时任务调用）
│   ├── check-halo-core-releases.py   # 只读 Halo 核心稳定版与插件兼容影响检测
│   └── notify-upstream-changes.py    # 核心／插件变更与商店改版异常通知脚本（桌面弹窗 + HTTPS Webhook）
├── skills/
│   ├── halo-core-adaptation-contract/   # Halo 核心发行、部署边界与兼容影响契约
│   │   └── references/official-tools.md # 官方 CLI、MCP 与 GitHub 来源引导
│   ├── halo-plugin-adaptation-contract/ # 插件总路由、版本模型与契约一致性校验
│   ├── halo-theme-plugin-contract/      # 主题兼容矩阵与 @halo-contract 印章扫描器
│   ├── halo-plugin-skill-creator/       # 粘贴链接自动生成新插件技能的元技能
│   └── halo-plugin-*/                   # 41 个已验证插件契约技能（静态核查，含 history/* 历史快照）
├── CONTRIBUTING.md
└── LICENSE
```

---

## 技能目录（45 个）

### 核心、路由、生成与主题契约（4 个）

| 技能 | 职责 | 内置脚本 |
| --- | --- | --- |
| `skills/halo-core-adaptation-contract` | Halo 核心稳定发行、部署升级边界与插件／主题兼容影响 | `scripts/check-halo-core-releases.py` |
| `skills/halo-plugin-adaptation-contract` | 插件契约总路由、版本归属模型与活跃索引 | `scripts/check-halo-contracts.py` |
| `skills/halo-theme-plugin-contract` | 主题兼容矩阵规范、`@halo-contract` 自动打标与扫描 | `scripts/scan-theme-stamps.py` |
| `skills/halo-plugin-skill-creator` | 粘贴 GitHub 或 Halo 应用市场链接，自动探测源码清单、生成新插件技能并注册索引 | `scripts/inspect-plugin-url.py`、`scripts/scaffold-plugin-skill.py` |

### Halo 核心契约基线（1 个）

| 产品 | 技能目录 | 当前文档基线 | 发行来源 | 升级边界 |
| :--- | :--- | :--- | :--- | :--- |
| `Halo`（community） | `skills/halo-core-adaptation-contract` | `2.28.1` | [Halo 版本发布页](https://releases.halo.run/) | 官方 Halo MCP/`@halo-dev/cli` 负责运行态站点操作，不提供核心服务升级命令；核心升级按部署方式执行并人工复核 |


### 插件契约基线（41 个）

| Canonical Plugin ID | 技能目录 | 当前文档基线 | Halo 约束 | 适配切面 (`surfaces`) |
| --- | --- | --- | --- | --- |
| `ai-assistant` | `skills/halo-plugin-ai-assistant` | `3.1.0` | `>=2.26.0` | `script-injection` |
| `ai-foundation` | `skills/halo-plugin-ai-foundation` | `1.5.0` | `>=2.28.0` | `availability-guard, js-api, rest-api, permission, plugin-sdk` |
| `ai-page-builder` | `skills/halo-plugin-ai-page-builder` | `1.4.0` | `>=2.28.0` | `route, template, permission` |
| `auth-passkey` | `skills/halo-plugin-auth-passkey` | `2.0.0` | `>=2.26.0` | `login-template, auth-flow, rest-api` |
| `plugin-bilibili-bangumi` | `skills/halo-plugin-bilibili-bangumi` | `1.4.1` | `>=2.21.0` | `route, template, finder` |
| `PluginCommentWidget` | `skills/halo-plugin-comment-widget` | `3.6.0` | `>=2.28.0` | `template-tag, css-vars, permalink, color-scheme, script-injection` |
| `PluginContactForm` | `skills/halo-plugin-contact-form` | `2.1.3` | `>=2.26.0` | `script-injection, rest-api, application-form, css-vars` |
| `dishes` | `skills/halo-plugin-dishes` | `1.0.5` | `>=2.23.0` | `route, template, rest-api, permission` |
| `plugin-docsme` | `skills/halo-plugin-docsme` | `1.12.0` | `>=2.28.0` | `route, template, fragment, finder, permission` |
| `plugin-douban` | `skills/halo-plugin-douban` | `1.2.7` | `>=2.26.0` | `route, template, finder, rest-api` |
| `editor-hyperlink-card` | `skills/halo-plugin-editor-hyperlink-card` | `1.10.0` | `>=2.28.0` | `script-injection, css-vars, color-scheme, rest-api` |
| `equipment` | `skills/halo-plugin-equipment` | `1.1.1` | `>=2.22.0` | `route, template, fragment, finder, rest-api` |
| `PluginFeed` | `skills/halo-plugin-feed` | `1.5.0` | `>=2.21.0` | `route, rss-feed, rest-api, plugin-sdk` |
| `plugin-friends` | `skills/halo-plugin-friends` | `1.4.6` | `>=2.22.0` | `route, template, finder, rest-api, rss-feed` |
| `PluginHighlightJS` | `skills/halo-plugin-highlightjs` | `1.4.0` | `>=2.27.0` | `code-dom, script-injection, color-scheme` |
| `plugin-katex` | `skills/halo-plugin-katex` | `3.1.0` | `>=2.28.0` | `dom-selector, script-injection` |
| `plugin-ldap-login` | `skills/halo-plugin-ldap-login` | `1.3.0` | `>=2.21.0` | `auth-flow` |
| `PluginLightGallery` | `skills/halo-plugin-lightgallery` | `1.2.1` | `>=2.10.0` | `dom-selector, script-injection` |
| `link-submit` | `skills/halo-plugin-link-submit` | `1.0.7` | `>=2.22.1` | `availability-guard, js-api, css-vars, rest-api` |
| `PluginLinks` | `skills/halo-plugin-links` | `2.6.0` | `>=2.28.0` | `route, template, finder, rss-finder, rest-api, application-form` |
| `PluginLive2d` | `skills/halo-plugin-live2d` | `2.2.0` | `>=2.25.0` | `script-injection, js-api, rest-api` |
| `lottery` | `skills/halo-plugin-lottery` | `1.1.0` | `>=2.28.0` | `script-injection, css-vars, color-scheme, rest-api` |
| `maintenance` | `skills/halo-plugin-maintenance` | `1.1.0` | `>=2.22.10` | `route, template` |
| `PluginMoments` | `skills/halo-plugin-moments` | `1.19.0` | `>=2.26.0` | `route, template, finder, rest-api, rss-feed` |
| `multilingual` | `skills/halo-plugin-multilingual` | `1.1.0` | `>=2.28.0` | `route, finder, availability-guard, script-injection, permission, plugin-sdk` |
| `plugin-ncm` | `skills/halo-plugin-ncm` | `1.0.10` | `>=2.28.1` | `route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api` |
| `plugin-oauth2` | `skills/halo-plugin-oauth2` | `1.7.2` | `>=2.20.0` | `login-template, auth-flow` |
| `online` | `skills/halo-plugin-online` | `1.0.5` | `>=2.23.0` | `script-injection, websocket, rest-api, reading-progress` |
| `PluginPhotos` | `skills/halo-plugin-photos` | `2.1.2` | `>=2.22.0` | `route, template, finder, rest-api` |
| `restricted-reading` | `skills/halo-plugin-restricted-reading` | `1.10.0` | `>=2.28.0` | `script-injection, permission` |
| `schedule-calendar` | `skills/halo-plugin-schedule-calendar` | `3.6.0` | `>=2.28.1` | `route, template, finder, availability-guard, rest-api` |
| `PluginSearchWidget` | `skills/halo-plugin-search-widget` | `1.8.0` | `>=2.26.0` | `availability-guard, js-api, css-vars, color-scheme` |
| `seo-tools` | `skills/halo-plugin-seo-tools` | `1.12.0` | `>=2.28.0` | `availability-guard, script-injection` |
| `shiki` | `skills/halo-plugin-shiki` | `1.5.2` | `>=2.26.0` | `code-dom, script-injection, color-scheme` |
| `PluginSitemap` | `skills/halo-plugin-sitemap` | `1.4.0` | `>=2.28.0` | `route, plugin-sdk` |
| `plugin-social-login` | `skills/halo-plugin-social-login` | `1.7.0` | `>=2.23.0` | `login-template, auth-flow` |
| `steam` | `skills/halo-plugin-steam` | `1.0.0` | `>=2.22.1` | `route, template, finder, rest-api` |
| `steamview` | `skills/halo-plugin-steamview` | `1.2.0` | `>=2.27.0` | `route, template, availability-guard, css-vars, color-scheme, rest-api` |
| `text-diagram` | `skills/halo-plugin-text-diagram` | `1.5.2` | `>=2.11.0` | `dom-selector, script-injection, color-scheme` |
| `PluginUmami` | `skills/halo-plugin-umami` | `1.5.0` | `>=2.20.11` | `script-injection, availability-guard` |
| `vote` | `skills/halo-plugin-vote` | `1.1.3` | `>=2.22.0` | `script-injection, css-vars, color-scheme, rest-api` |

---

## 双向版本标签与主题源码印章（`@halo-contract`）

1. **技能侧标签**：每个插件基线对应 `SOURCE.md`（含 `version`、`requiresHalo`、`surfaces` 及 `references/history/<oldVer>/` 历史快照），Git 标签遵循 `<haloPluginId>@<version>`（如 `PluginCommentWidget@3.6.0`、`plugin-ncm@1.0.6`）。
2. **主题侧自动印章**：使用本仓技能开发或更新 Halo 主题时，代理在受影响源码顶部自动写入**零泄漏**版本印章：
   - **Thymeleaf 模板**（服务端渲染时 100% 剥离，前端 HTML 零字节残留）：
     ```html
     <!--/* @halo-contract plugin=PluginCommentWidget surface=template-tag,css-vars contract=3.6.0 */-->
     ```
   - **CSS / JS / TS 源码**（构建压缩自动剥离）：
     ```css
     /* @halo-contract plugin=plugin-ncm surface=css-vars,color-scheme contract=1.0.6 */
     ```

---

## 校验与开发命令

```bash
# 1. 开源纯净度扫描（拦截本地路径、Token 与超限文件）
python3 scripts/repo-purity-check.py

# 2. 安全、防投毒与 AI 提交质量审计（隐藏 Unicode/BiDi、提示词注入、RCE 管道、Python AST、子插件文件白名单、占位契约）
python3 scripts/security-and-quality-audit.py

# 3. 校验全部插件索引、SOURCE.md、README 基线表、切面、无 TODO 残留与多代历史快照一致性
python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py

# 4. 扫描任意 Halo 主题目录中的 @halo-contract 印章并计算可升级版本差
python3 skills/halo-theme-plugin-contract/scripts/scan-theme-stamps.py --theme-dir /path/to/halo-theme

# 5. 探测新插件链接（自动支持 Halo 应用市场穿透 GitHub 或闭源发行页）
python3 skills/halo-plugin-skill-creator/scripts/inspect-plugin-url.py --url https://www.halo.run/store/apps/app-xxxxx

# 6. 只读检测 Halo 核心最新稳定版与插件 requiresHalo 影响（不执行升级）
python3 scripts/check-halo-core-releases.py

# 7. 只读检测全部已纳管插件的上游最新稳定版（Python 3 标准库 + 系统 git/curl，默认扫描本仓 skills/）
python3 scripts/check-upstream-releases.py

# 8. 巡检核心与插件并在发现新版本或 Halo 商店页面解析异常时发送桌面通知（无变化静默）
python3 scripts/notify-upstream-changes.py --run --desktop

# 9. 扫描社区待处理 Issue（contract-update / approved / plugin-request）与开放 Draft PR
python3 scripts/check-community-queue.py --markdown
python3 scripts/check-community-queue.py --target plugin-ncm@1.0.6

# 10. 校验（或 --bump patch/minor）整包清单版本号一致性；传 --diff-base 强校验 skills/ 变更必升版
python3 scripts/bump-package-version.py --check --diff-base main

# 11. 预览指定提交区间待创建的 <Halo 或 PluginId>@<version> 标签（合入 main 时由 workflow 自动执行）
python3 scripts/detect-release-tags.py --before HEAD~1 --after HEAD
```

---

共享扫描支持重复传入 `--theme-dir`，按规范插件 ID 输出 `impactByPlugin`。主题可在 `docs/plugin-surfaces.json` 把业务场景绑定到技术接口及源码位置。CI 可分别要求映射完整（`--require-mapping`）、补充记录与源码一致（`--require-checks`）、共享印章覆盖完整（`--require-coverage`）。详见[矩阵与证据规则](skills/halo-theme-plugin-contract/references/matrix-schema.md)。

扫描会按采用版本和共享基线生成 `regressionPlan`，并在 `versionReview` 单列未知版本、缺失基线及页面资源版本差异。生成可勾选的升级回归清单可用以下命令。

```bash
python3 skills/halo-theme-plugin-contract/scripts/scan-theme-stamps.py \
  --theme-dir <主题根目录> --regression-markdown
```

同一插件版本下改动契约正文时，递增 `knowledgeRevision`。本地运行 `python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py --diff-base main`，包括尚未提交的修改。CI 对比 PR 基线或推送前的提交，保留旧标签。

## 自助上游追更与定时任务（BYO Agent）

本仓库提供纯 Python 3 标准库（复用 `inspect-plugin-url.py`、依赖系统 `git` 与 `curl`）、只读的上游发版检测脚本 `scripts/check-upstream-releases.py`，**不内置云端 AI 自动合入 workflow**（避免绑定特定模型供应商或 API 费用）。

无论你是直接使用还是 Fork 维护自己的技能库，都可以将此脚本接入**自己的 AI 编码代理**（Codex / Claude Code / Cursor / T3 Code 等）或本地 `cron` / 定时任务，自行完成发版检测、契约适配与人工审核：

```bash
# 默认扫描仓库根目录下的 skills/，默认并发 6（可按需调整 1–32）
python3 scripts/check-upstream-releases.py --skills-root ./skills --concurrency 6

# 可选：提供 GitHub Token 提高 Releases API 速率限制（通过 curl stdin 传递且仅发往 api.github.com；未设置时自动尝试 gh auth token）
GITHUB_TOKEN=your_token python3 scripts/check-upstream-releases.py

# 只读巡检 Halo 核心稳定版与插件 requiresHalo 影响
python3 scripts/check-halo-core-releases.py

# 核心与插件一并巡检，并在有变化或异常时发送通知
python3 scripts/notify-upstream-changes.py --run --desktop

# 可选：附加 Webhook 推送（支持 json / bark / feishu / dingtalk / wecom / slack / discord；URL 经 curl stdin 传递且仅允许 HTTPS）
HALO_NOTIFY_WEBHOOK="https://your-webhook-endpoint" \
  python3 scripts/notify-upstream-changes.py --run --desktop --webhook-format bark

# 测试通知通道（强制发送一次）或预演载荷（--dry-run）
python3 scripts/notify-upstream-changes.py --run --desktop --always
```

- **输出结构**：核心检测器标准输出 JSON，字段包括 `totalCoreEditions`、`baselineVersion`、`coreUpdatesCount`、`errorCount`、`updates[]` 与每个更新项内的 `pluginCompatibility`。通知脚本保留插件字段并附加 `coreUpdates[]`、`coreUpdatesCount`、`coreErrors[]` 与 `coreErrorCount`。插件检测器标准输出 JSON，核心字段包括 `totalPlugins`、`updatesCount`、`errorCount`、`updates[]`（含 `baselineVersion`、`upstreamVersion`、`upstreamCommit`、`releaseUrl`、`compareUrl`）及 `errors[]`（加 `--markdown` 可直接输出 Markdown 摘要）。
- **退出码**：核心检测器或插件检测器 `0` 表示无错误，`1` 表示存在探测错误，`2` 表示目录或参数无效。通知脚本沿用 `0/1/2` 并以 `3` 表示通知发送失败，同时保留 stdout 巡检报告。
- **Halo 核心升级边界**：核心检测器只读取官方发行来源并分析插件声明的 `requiresHalo`。官方 Halo MCP/`@halo-dev/cli` 可用于认证、备份、插件／主题和内容操作，但没有通用核心升级命令；不要把 `halo plugin upgrade` 当成 Halo 服务升级，也不要在本仓库重复封装这些客户端。

- **闭源／非 GitHub 源说明**：`sourceKind: official-distribution` 的插件会穿透 Halo 应用市场 `app-release-*` 详情页解析稳定版（自动跳过 `-alpha` / `-beta` / `-rc` 预发布并排除 `Halo 版本 >= ...` 干扰），但无代码 `compareUrl`，建议结合发行说明人工复核接口变化。

### 参考定时任务 / Agent 追更提示词

可直接复制到支持定时任务的 AI 工具（如 T3 Code、本地脚本 + CLI Agent 等）中按日或按周执行，最后由你自己审核合并：

```text
在当前 halo-plugin-skills 仓库执行 Halo 核心与插件技能上游发版追更：

1. 先检查 `git status --short`；若工作区不干净，立即停止并汇报未提交文件，避免混入无关改动。若工作区干净，先确保位于 `main`（如在其他分支则切回 `main`）并执行 `git pull --ff-only` 同步远端基线（拉取失败时停止并汇报）。
2. 运行只读检测与通知脚本：`python3 scripts/notify-upstream-changes.py --run --desktop`（默认同时检测 Halo 核心与插件；无变化静默；发现新版本或 Halo 商店改版／解析异常时自动弹窗，若配置了 `HALO_NOTIFY_WEBHOOK` 也会同步推送；若退出码为 `3` 说明通知投递失败，仍须照常处理 stdout JSON 报告并在结尾提示通知失败）；同时运行 `python3 scripts/check-community-queue.py` 检查仓库内待处理的 `contract-update` / `approved` Issue 与 Draft PR。核心检测器不会执行服务升级，官方 Halo MCP/`@halo-dev/cli` 只用于授权的站点检查、内容操作、备份和升级后冒烟操作，本仓库不重复封装它们的客户端。
3. 根据输出结果分流处理：
   - 若 `updatesCount === 0`、`coreUpdatesCount === 0`、`errorCount === 0` 且社区队列 `actionableCount === 0`：输出一行简洁结论（检查时间、`totalPlugins` 个插件与 Halo 核心均无新版本），不修改任何文件，立即结束。
   - 若 `updatesCount === 0` 且 `coreUpdatesCount === 0` 且（`errorCount > 0` 或 `actionableCount > 0`）：不修改任何文件，明确列出核心或插件失败项（`edition` / `pluginId`、`upstream`、`message`）及社区待办 Issue/Draft PR 后结束。
   - 若 `coreUpdatesCount > 0`：以 `Halo@upstreamVersion` 为核心追更目标，核对 `releaseUrl`、官方升级文档、运行时要求、插件 `requiresHalo` 影响和主题接口风险。官方 CLI 没有核心升级命令，不能用 `halo plugin upgrade` 代替服务升级。核心契约更新应与插件追更分开记录。
   - 若 `updatesCount > 0` 或 `coreUpdatesCount > 0`：
     - 核心目标使用 `Halo@upstreamVersion`，插件目标使用 `pluginId@upstreamVersion`。核心更新只同步核心 `SOURCE.md`、`references/contract.md` 与基线说明，不执行线上服务升级；插件目标按下列插件流程处理。
     - 以 `pluginId@upstreamVersion` 为唯一插件追更目标，建分支前和推送建 PR 前各查一次开放 PR。使用 `python3 scripts/check-community-queue.py --target <PluginId>@<X.Y.Z>`（多项重复传 `--target`）。仅处理 `syncPlan.pending`，对 `alreadyOpen` 报原链接，不重复开 PR 或覆盖分支。全部已覆盖时直接结束并保留异常及社区报告。每个目标在 PR 正文单独写 `<!-- halo-contract-update: PluginId@X.Y.Z -->`，替换为实际 ID 和版本。
     - 基于最新 `main` 切换到分支 `chore/upstream-sync-<YYYY-MM-DD>`（严禁向仓库写入本机绝对路径、私有域名、Token 或个人定时配置）。
     - 按 `sourceKind` 分别核查上游证据：
       - `github` 插件：核查 `releaseUrl`、`compareUrl`、`plugin.yaml`（`haloPluginId` 与 `requires`）及主题侧接口变更（路由、模板、Finder、CSS 变量、JS/REST API）。
       - `official-distribution` 插件（如 Halo 应用市场闭源发行，无 `compareUrl` 与 `sourceCommit`）：核查 `releaseUrl` 发版详情页、官方发行说明与文档页变化，并明确标注需人工复核的接口细节。
     - 将旧基线快照归档至 `skills/<skill>/references/history/<oldVer>/`（含 `SOURCE.md` 与 `contract.md`，历史 `SOURCE.md` 必须设置 `contractReference: contract.md` 且保留 `requiresHalo` / `requirementsEvidence`）。
     - 更新顶层 `SOURCE.md`（通用字段：`version`、`latestVersion`、`requiresHalo`、`requirementsEvidence`、`releaseNotes`、`lastChecked`、`contentReviewedAt`、`knowledgeRevision`、`historyReference`；仅 `github` 插件同步 `sourceRef` 与 `sourceCommit`）、`references/contract.md`、`plugin-skill-index.md` 与 `README.md` 基线表；每次产生核心或插件更新并准备提 PR 时，**必须**执行 `python3 scripts/bump-package-version.py --bump patch`（或 `minor`）递增整包版本（CI 门禁强制校验）。
     - 跑通全套 CI 门禁：`python3 scripts/repo-purity-check.py`、`python3 scripts/security-and-quality-audit.py --diff-base main`、`python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py --diff-base main`、`python3 scripts/bump-package-version.py --check --diff-base main`，以及全部 9 套离线单测（`scripts/test_repo_and_bot.py`、`scripts/test_check_upstream_releases.py`、`scripts/test_notify_upstream_changes.py`、`scripts/test_security_and_quality_audit.py`、`scripts/test_automation_tools.py`、`skills/halo-plugin-adaptation-contract/scripts/test_check_halo_contracts.py`、`skills/halo-theme-plugin-contract/scripts/test_scan_theme_stamps.py`、`skills/halo-plugin-skill-creator/scripts/test_scaffold_plugin_skill.py`、`scripts/test_check_halo_core_releases.py`），确保 `errors` 为空且单测全绿。
     - 在同步分支提交（格式：`docs(plugin): 同步 <PluginId> <newVer> 适配契约`）并推送分支创建 Draft PR（`gh pr create --draft`，如匹配对应 `contract-update` Issue 则附 `Closes #<id>`），**严禁自动合并 `main` 或自动打 Tag**（合入 `main` 后由 `auto-tag-on-merge.yml` 自动完成 `<Halo|PluginId>@<newVer>`、`v<X.Y.Z>` 标签与对应 GitHub Release 发布，无版本变化则静默跳过）；最后用简洁表格汇报各插件的主题侧变更摘要、任何探测失败项及 Draft PR 链接，等待人工审核确认。
```

## 贡献与反馈

欢迎直接通过 **[Issue 表单提交新插件链接](../../issues/new/choose)** 或参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 提交 PR。采用 [MIT License](LICENSE) 开源。
