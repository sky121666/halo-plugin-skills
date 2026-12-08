# plugin-shiki 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `shiki` |
| Documentation baseline | `1.5.2` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-sigs/plugin-shiki` |
| Evidence | Git tag `v1.5.2` / `e55db72bf60c97338c97704dcf704cb4200f116f`；2026-12-08 核对 manifest、发布说明与 `v1.5.1...v1.5.2` 源码差异 |
| Skill policy | `report-only` |

规范运行时插件 ID 为 `shiki`；仓库与技能名 `plugin-shiki` 仅作检索别名。

## 主题接口

- 核心行为：无需主题主动集成即可为文章／页面代码块提供 Shiki 高亮；按配置可扩展至瞬间、Docsme 文档或其他路径。
- 影响主题兼容的设置项：主题侧渲染开关、额外渲染路径规则、排除语言列表、Simple／Mac 样式、亮／暗色主题。
- 排除语言约束：被排除的语言保留原始 `pre > code` DOM 结构，供其他 JS 库／插件（如 Mermaid、图表）接管。
- 行标记注释语法：`[!code highlight]`、`[!code highlight:n]`、`[!code warning]`、`[!code error]`、`[!code focus]`、`[!code focus:n]`、`[!code --]`、`[!code ++]`、`[!code fold:start]` / `[!code fold:end]` 须写在对应语言的原生注释中，渲染后自动剥离。

## 1.5.1 → 1.5.2 变化

- **引擎与组件升级**：升级 `shiki` 至 `4.6.0`、`@halo-dev/shiki-code-element` 至 `1.4.4` 及前端构建依赖（Vue `3.5.44`、Vite `8.3.5`、UnoCSS `66.11.0`）；最低 Halo 要求仍为 `>=2.26.0`。
- **源码目录迁移与文档重写（#38, #39）**：前端子包迁入 `packages/` 目录（组件文档路径变为 `packages/shiki-code-element/README.md`），并重写多语言行标记语法表；主题侧 DOM 钩子与排除语言回退无破坏性变更。
- `1.5.1`（移除主题侧 Oniguruma WebAssembly 运行时）历史快照见 [history/1.5.1/contract.md](history/1.5.1/contract.md)。

## 验证边界

核查常规代码块、未知语言、排除语言、超长行滚动、行高亮／警告／错误／聚焦／Diff／折叠标记、复制按钮及 Simple／Mac 在浅色与深色模式下的显示。本记录未执行站点实测。

## 固定来源

- [插件用法与行标记指南（`v1.5.2`）](https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/README.md)、[`@halo-dev/shiki-code-element` API（`1.4.4`）](https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/packages/shiki-code-element/README.md#api)
- [`v1.5.2` 发布说明](https://github.com/halo-sigs/plugin-shiki/releases/tag/v1.5.2)、[`v1.5.1 → v1.5.2` 源码对比](https://github.com/halo-sigs/plugin-shiki/compare/v1.5.1...v1.5.2)
