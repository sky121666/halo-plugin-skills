# PluginLightGallery 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `PluginLightGallery` |
| Documentation baseline | `1.2.1` |
| Baseline Halo requirement | `>=2.10.0` |
| Source | `https://github.com/halo-sigs/plugin-lightgallery` |
| Evidence | Git tag `v1.2.1` / `d0fb02e`；固定 README 核实自动脚本注入与 DOM 选择器配置 |
| Skill policy | `report-only` |

## 主题接口

- 核心行为：集成 `lightgallery.js`，向内容页自动注入依赖与初始化脚本以提供图片灯箱放大。
- 主题职责：通常无需主动编写集成代码，但正文容器须匹配插件设置项 `DOM 节点选择`。
- **Swup／PJAX 重建与运行时避坑（`script-injection`、`dom-selector`）**：
  - 实例标识与表项：`lightgallery.js` 初始化时会在容器元素上写入 `lg-uid` 属性，并将实例登记在全局 `window.lgData[uid]` 中。
  - `destroy(true)` 滚动跳变坑点：在 Swup 离页或重新初始化灯箱时，直接调用 `window.lgData[uid].destroy(true)` 可能触发页面滚动位置意外跳变；主题清理旧实例时应规避盲目调用 `destroy(true)`（例如记录并恢复滚动位置，或关闭浮层后安全清理 `window.lgData[uid]` 与移除容器 `lg-uid` 再按新 DOM 重建）。
  - 重复 CSS 清理：Swup 软路由多次进出内容页时，须检测并去重插件注入的重复 lightGallery CSS 标签，避免样式表不断堆积。

## 验证边界

核查配置选择器下的文章／独立页正文图片、图集、懒加载图片、带超链接的图片、图注与移动端手势缩放；确认主题 CSS 与 `z-index` 未遮挡灯箱控件或破坏固定浮层；若启用 Swup／PJAX，验证切页重建后图片点击正常、不发生 `destroy(true)` 导致的滚动跳变且 `<head>` 中无重复 lightGallery CSS。本记录未执行站点实测。

## 2026-12-18 源码复核

内容选择器作用于 `post` 和 `page`，自定义路由规则另行匹配，规则的空选择器回退到 `body`。初始化时会把当前 `img.src` 写入 `data-src`，懒加载主题应检查灯箱拿到的是原图还是占位图。

[LightGalleryHeadProcessor.java 42–54](https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/java/run/halo/lightgallery/LightGalleryHeadProcessor.java#L42-L54)、[LightGalleryHeadProcessor.java 81–94](https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/java/run/halo/lightgallery/LightGalleryHeadProcessor.java#L81-L94)、[LightGalleryHeadProcessor.java 101–118](https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/src/main/java/run/halo/lightgallery/LightGalleryHeadProcessor.java#L101-L118)。

## 固定来源

- [主题行为指南（`v1.2.1`）](https://github.com/halo-sigs/plugin-lightgallery/blob/d0fb02e0b78124bf3ddacf2f5958f34b3966c879/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D)
- [GitHub Releases](https://github.com/halo-sigs/plugin-lightgallery/releases)、[lightGallery 上游项目](https://github.com/sachinchoolur/lightgallery.js)
