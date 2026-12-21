# PluginSearchWidget Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是固定源码审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginSearchWidget` |
| Documentation baseline | `1.8.0` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | `v1.8.0` / `064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2`；2026-11-06 核对 manifest、README、入口和模态框实现 |
| Skill policy | `report-only` |

## 主题接口与 1.7.1 迁移

- 主题提供搜索入口，以 `pluginFinder.available('PluginSearchWidget')` 控制可用性；插件不会自动新增主题按钮。调用 `SearchWidget.open()` 即可。
- `open(options)` 源码也接受 Halo API client 的 `SearchOption` 并交给组件；无参数入口是 README 的公开示例。高级过滤参数应按目标 Halo API 的实际类型核对，不把旧示例参数当成永久契约。
- 1.8.0 将最低 Halo 从 2.17 提高到 2.26；修复弹层隐藏滚动条时的页面位移，并在 Escape／遮罩关闭后恢复触发前焦点。自定义主题不应再无条件叠加一套滚动条补偿或抢焦点逻辑。
- 固定实现会设置并移除 `body.style.overflow` 和 `padding-right`，不是恢复任意原有内联值；若主题已有抽屉或其他弹层锁滚动，需要验证嵌套打开、关闭和原样式恢复。
- 通过 `--halo-search-widget-*` 变量配置字体、背景、主色、圆角、模态层、结果和快捷键样式。使用 `base-rounded`、`modal-layer-color`、`modal-bg-color` 等当前名称；README 列出的旧 `color-*` 名称已经弃用。
- 内建明暗方案识别 `color-scheme-auto/dark/light`、`dark/light` class 或 `data-color-scheme="auto|dark|light"`；主题自己的模式属性需要映射或设置 CSS 变量。

## 验证边界

覆盖桌面／手机、键盘和指针触发、Escape／遮罩关闭后焦点、页面宽度、重复打开、长查询、空结果与结果跳转。嵌套弹层单独验证。源码阅读不等于这些用例已执行。

旧版本参见 [1.7.1 快照](history/1.7.1/contract.md)。

## 2026-12-18 源码复核

入口复用同一弹层。打开时沿 Shadow DOM 查找实际焦点，关闭时仅在原元素仍连接文档时调用 `focus({preventScroll: true})`。若主题在弹层打开期间重建按钮，应另测键盘焦点去向。

[index.ts 7–16](https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/packages/widget/src/index.ts#L7-L16)、[search-modal.ts 47–80](https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/packages/search-widget/src/search-modal.ts#L47-L80)。

## 固定来源

- [发布说明](https://github.com/halo-dev/plugin-search-widget/releases/tag/v1.8.0)
- [主题适配与 CSS](https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/README.md#主题适配)
- [JS 入口](https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/packages/widget/src/index.ts)
- [模态框焦点及滚动锁](https://github.com/halo-dev/plugin-search-widget/blob/064ffbd7f0bdb6142c7e8cb66b6fd5e2e9749fe2/packages/search-widget/src/search-modal.ts)
