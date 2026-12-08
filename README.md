# Halo Plugin Skills

面向 AI 编码代理（Codex / Claude Code / Magpie / Cursor）的 **Halo 2.x 插件适配契约与主题双向版本印章技能仓**。

只收敛**项目无关**的插件契约基线、版本选择规则与主题源码印章校验；站点实测记录与主题兼容矩阵保留在各自主题仓库中。

## 技能目录（21 个）

### 路由、生成与主题契约（3 个）

| 技能 | 职责 | 内置脚本 |
| --- | --- | --- |
| `skills/halo-plugin-adaptation-contract` | 插件契约总路由、版本归属模型与活跃索引 | `scripts/check-halo-contracts.py` |
| `skills/halo-theme-plugin-contract` | 主题兼容矩阵规范、`@halo-contract` 自动打标与扫描 | `scripts/scan-theme-stamps.py` |
| `skills/halo-plugin-skill-creator` | 粘贴 GitHub 或 Halo 应用市场链接，自动探测源码清单、生成新插件技能并注册索引 | `scripts/inspect-plugin-url.py`、`scripts/scaffold-plugin-skill.py` |

### 插件契约基线（18 个）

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
| `PluginMoments` | `skills/halo-plugin-moments` | `1.19.0` | `>=2.26.0` | `route, template, finder, rest-api, rss-feed` |
| `plugin-ncm` | `skills/halo-plugin-ncm` | `0.1.1` | `>=2.27.0` | `route, finder, availability-guard, js-api, css-vars, color-scheme, script-injection, rest-api` |
| `online` | `skills/halo-plugin-online` | `1.0.5` | `>=2.23.0` | `script-injection, websocket, rest-api, reading-progress` |
| `PluginPhotos` | `skills/halo-plugin-photos` | `2.1.2` | `>=2.22.0` | `route, template, finder, rest-api` |
| `PluginSearchWidget` | `skills/halo-plugin-search-widget` | `1.8.0` | `>=2.26.0` | `availability-guard, js-api, css-vars, color-scheme` |
| `shiki` | `skills/halo-plugin-shiki` | `1.5.2` | `>=2.26.0` | `code-dom, script-injection, color-scheme` |
| `steam` | `skills/halo-plugin-steam` | `1.0.0` | `>=2.22.1` | `route, template, finder, rest-api` |

## 双向版本标签与主题源码印章（`@halo-contract`）

1. **技能侧标签**：每个插件基线对应 `SOURCE.md`（含 `version`、`requiresHalo`、`surfaces` 及 `references/history/<oldVer>/` 历史快照），Git 标签遵循 `<haloPluginId>@<version>`（如 `PluginCommentWidget@3.5.1`）。
2. **主题侧自动印章**：使用本仓技能开发或更新 Halo 主题时，代理在受影响源码顶部写入零泄漏版本印章：
   - **Thymeleaf 模板**（服务端渲染时 100% 剥离，前端 HTML 零残留）：
     ```html
     <!--/* @halo-contract plugin=PluginCommentWidget surface=template-tag,css-vars contract=3.5.1 */-->
     ```
   - **CSS / JS / TS 源码**（构建压缩自动剥离）：
     ```css
     /* @halo-contract plugin=PluginCommentWidget surface=css-vars,color-scheme contract=3.5.1 */
     ```

## 离线校验命令

```bash
# 1. 校验技能仓 16 个插件索引、SOURCE.md、切面与历史快照一致性
python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py

# 2. 扫描任意 Halo 主题目录中的 @halo-contract 印章并输出可升级版本差 (oldContract -> newBaseline)
python3 skills/halo-theme-plugin-contract/scripts/scan-theme-stamps.py --theme-dir /path/to/halo-theme

# 3. 探测新插件链接（支持 GitHub 仓库、Halo 应用市场链接或官方文档页）
python3 skills/halo-plugin-skill-creator/scripts/inspect-plugin-url.py --url https://www.halo.run/store/apps/app-xxxxx
```
