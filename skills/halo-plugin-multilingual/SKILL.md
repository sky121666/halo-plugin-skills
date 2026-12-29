---
name: halo-plugin-multilingual
description: "Halo 多语言（multilingual）插件适配契约：multilingualFinder 自定义切换器、语言路径路由、th:hreflang 防改写约定、RTL/SEO/Sitemap、设置与第三方资源可翻译声明。"
---

# Halo `multilingual` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 规范插件 ID 为 `multilingual`（非 JAR 文件名 `plugin-multilingual`），最低要求 Halo `>=2.28.0`，采用软授权（免费 1 种目标语言，专业版需应用市场插件 `>=1.19.0`）；无公开固定源码仓。`1.2.0` 新增 Halo MCP Server 集成与插件资源目录分组，MCP／控制台能力须经显式授权与 RBAC 控制，主题前台切面保持只读边界。
- 主题自定义语言切换链接**必须**声明 `th:hreflang="${lang.locale}"`（或 `data-multilingual-ignore`），否则插件渲染期会自动将同源 `<a href>` 改写回当前语言路径。调用前须判空 `multilingualFinder != null` 与 `multilingualFinder.enabled()`，需避免与内置切换器重复时同时判断 `!multilingualFinder.builtInSwitcherEnabled()`。
- 插件自动管理 `<html lang>` / `<html dir="ltr|rtl">`、多语言 `canonical` / `hreflang` / `og:url` / `og:locale` / `/multilingual-sitemap.xml` 及 `theme.config` 运行期投影；主题勿重复输出同名 SEO 标签，勿在启动期静态缓存设置；`<form action>` / `data-*` / 内联脚本 URL 须显式调用 `multilingualFinder.localizeUrl(...)`。
- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
