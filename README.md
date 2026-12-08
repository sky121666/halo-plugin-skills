# Halo Plugin Skills

[![Contracts & Purity CI](https://github.com/sky121666/halo-plugin-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/sky121666/halo-plugin-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Halo](https://img.shields.io/badge/Halo-2.20%2B%20%2F%202.27-4f46e5)](https://www.halo.run)

面向 AI 编码代理（**Codex / Claude Code / Cursor / Magpie**）的 **Halo 2.x 插件适配契约基线与主题双向版本印章技能库**。

只维护**固定版本源码核实过**的项目无关契约（真实 `haloPluginId`、Halo 版本要求、Finder 方法签名与空值边界、CSS 变量、JS/SSE SDK、Swup/PJAX 换页陷阱）；站点运行时观测与实测矩阵保留在各自主题仓库中。

---

## 快速安装

```bash
# 方式 1：使用 Skills CLI 按需或全量安装（支持 Codex / Claude Code / Cursor）
npx skills add sky121666/halo-plugin-skills

# 只安装核心总路由与主题兼容矩阵技能
npx skills add sky121666/halo-plugin-skills --skill halo-plugin-adaptation-contract
npx skills add sky121666/halo-plugin-skills --skill halo-theme-plugin-contract
```

- **Magpie 导入**：在 **Skills → 从 GitHub 导入** 填入 `sky121666/halo-plugin-skills`（所有子插件技能已预设 `allow_implicit_invocation: false`，仅暴露 3 个顶层入口技能，**不挤占隐式上下文预算**）。

---

## 架构与自动化闭环

```mermaid
flowchart LR
  U["提交 Issue 贴链接<br/>Halo 应用市场 / GitHub"] --> B["Issue Triage Bot<br/>15s 穿透 plugin.yaml 与源码树"]
  B -->|"维护者点 approved"| P["自动建分支 & Draft PR<br/>scaffold-plugin-skill.py"]
  P -->|"补全源码核查 & 消 TODO"| C["CI 门禁<br/>纯净度 + Schema + 19 单测"]
  C --> M["合入 main & 打标签<br/>PluginId@X.Y.Z"]
  M --> T["主题源码自动印章<br/>@halo-contract + 秒扫升级差"]
```

## 目录结构

```text
halo-plugin-skills/
├── .github/
│   ├── ISSUE_TEMPLATE/          # 结构化插件纳管与版本追更表单
│   ├── PULL_REQUEST_TEMPLATE.md # 源码契约核查清单
│   └── workflows/               # CI 门禁 + Issue 自动探测 & Draft PR 机器人
├── scripts/
│   ├── repo-purity-check.py     # 开源纯净度门禁（拦截本地路径、Token 与二进制）
│   └── github-issue-bot.py      # Issue 链接穿透探测与受控脚手架生成
├── skills/
│   ├── halo-plugin-adaptation-contract/ # 总路由、版本模型与契约一致性校验
│   ├── halo-theme-plugin-contract/      # 主题兼容矩阵与 @halo-contract 印章扫描器
│   ├── halo-plugin-skill-creator/       # 粘贴链接自动生成新插件技能的元技能
│   └── halo-plugin-*/                   # 18 个已验证插件契约技能（含 history/* 历史快照）
├── CONTRIBUTING.md
└── LICENSE
```

---

## 技能目录（22 个）

### 路由、生成与主题契约（3 个）

| 技能 | 职责 | 内置脚本 |
| --- | --- | --- |
| `skills/halo-plugin-adaptation-contract` | 插件契约总路由、版本归属模型与活跃索引 | `scripts/check-halo-contracts.py` |
| `skills/halo-theme-plugin-contract` | 主题兼容矩阵规范、`@halo-contract` 自动打标与扫描 | `scripts/scan-theme-stamps.py` |
| `skills/halo-plugin-skill-creator` | 粘贴 GitHub 或 Halo 应用市场链接，自动探测源码清单、生成新插件技能并注册索引 | `scripts/inspect-plugin-url.py`、`scripts/scaffold-plugin-skill.py` |

### 插件契约基线（19 个）

| Canonical Plugin ID | 技能目录 | 当前文档基线 | Halo 约束 | 适配切面 (`surfaces`) |
| --- | --- | --- | --- | --- |
| `ai-foundation` | `skills/halo-plugin-ai-foundation` | `1.4.0` | `>=2.26.0` | `availability-guard, js-api, rest-api, permission, plugin-sdk` |
| `auth-passkey` | `skills/halo-plugin-auth-passkey` | `2.0.0` | `>=2.26.0` | `login-template, auth-flow, rest-api` |
| `plugin-bilibili-bangumi` | `skills/halo-plugin-bilibili-bangumi` | `1.4.1` | `>=2.21.0` | `route, template, finder` |
| `PluginCommentWidget` | `skills/halo-plugin-comment-widget` | `3.5.1` | `>=2.27.0` | `template-tag, css-vars, permalink, color-scheme` |
| `plugin-docsme` | `skills/halo-plugin-docsme` | `1.10.3` | `>=2.26.0` | `route, template, fragment, finder, permission` |
| `plugin-douban` | `skills/halo-plugin-douban` | `1.2.7` | `>=2.26.0` | `route, template, finder, rest-api` |
| `equipment` | `skills/halo-plugin-equipment` | `1.1.1` | `>=2.22.0` | `route, template, fragment, finder` |
| `plugin-friends` | `skills/halo-plugin-friends` | `1.4.6` | `>=2.22.0` | `route, template, finder, rest-api, rss-feed` |
| `PluginLightGallery` | `skills/halo-plugin-lightgallery` | `1.2.1` | `>=2.10.0` | `dom-selector, script-injection` |
| `link-submit` | `skills/halo-plugin-link-submit` | `1.0.7` | `>=2.22.1` | `availability-guard, js-api, css-vars, rest-api` |
| `PluginLinks` | `skills/halo-plugin-links` | `2.5.0` | `>=2.26.0` | `route, template, finder, rss-finder, rest-api, application-form` |
| `mcp-server` | `skills/halo-plugin-mcp-server` | `1.4.1` | `>=2.26.0` | `route` |
| `PluginMoments` | `skills/halo-plugin-moments` | `1.19.0` | `>=2.26.0` | `route, template, finder, rest-api, rss-feed` |
| `plugin-ncm` | `skills/halo-plugin-ncm` | `0.1.1` | `>=2.27.0` | `route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api` |
| `online` | `skills/halo-plugin-online` | `1.0.5` | `>=2.23.0` | `script-injection, websocket, rest-api, reading-progress` |
| `PluginPhotos` | `skills/halo-plugin-photos` | `2.1.2` | `>=2.22.0` | `route, template, finder, rest-api` |
| `PluginSearchWidget` | `skills/halo-plugin-search-widget` | `1.8.0` | `>=2.26.0` | `availability-guard, js-api, css-vars, color-scheme` |
| `shiki` | `skills/halo-plugin-shiki` | `1.5.2` | `>=2.26.0` | `code-dom, script-injection, color-scheme` |
| `steam` | `skills/halo-plugin-steam` | `1.0.0` | `>=2.22.1` | `route, template, finder, rest-api` |

---

## 双向版本标签与主题源码印章（`@halo-contract`）

1. **技能侧标签**：每个插件基线对应 `SOURCE.md`（含 `version`、`requiresHalo`、`surfaces` 及 `references/history/<oldVer>/` 历史快照），Git 标签遵循 `<haloPluginId>@<version>`（如 `PluginCommentWidget@3.5.1`、`plugin-ncm@0.1.1`）。
2. **主题侧自动印章**：使用本仓技能开发或更新 Halo 主题时，代理在受影响源码顶部自动写入**零泄漏**版本印章：
   - **Thymeleaf 模板**（服务端渲染时 100% 剥离，前端 HTML 零字节残留）：
     ```html
     <!--/* @halo-contract plugin=PluginCommentWidget surface=template-tag,css-vars contract=3.5.1 */-->
     ```
   - **CSS / JS / TS 源码**（构建压缩自动剥离）：
     ```css
     /* @halo-contract plugin=plugin-ncm surface=css-vars,color-scheme contract=0.1.1 */
     ```

---

## 校验与开发命令

```bash
# 1. 开源纯净度扫描（拦截本地路径、Token 与超限文件）
python3 scripts/repo-purity-check.py

# 2. 校验全部插件索引、SOURCE.md、切面、无 TODO 残留与多代历史快照一致性
python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py

# 3. 扫描任意 Halo 主题目录中的 @halo-contract 印章并计算可升级版本差
python3 skills/halo-theme-plugin-contract/scripts/scan-theme-stamps.py --theme-dir /path/to/halo-theme

# 4. 探测新插件链接（自动支持 Halo 应用市场穿透 GitHub 或闭源发行页）
python3 skills/halo-plugin-skill-creator/scripts/inspect-plugin-url.py --url https://www.halo.run/store/apps/app-xxxxx
```

## 贡献与反馈

欢迎直接通过 **[Issue 表单提交新插件链接](../../issues/new/choose)** 或参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 提交 PR。采用 [MIT License](LICENSE) 开源。
