# plugin-bilibili-bangumi 契约

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-bilibili-bangumi` |
| Documentation baseline | `1.4.1` |
| Baseline Halo requirement | `>=2.21.0` |
| Source | `https://github.com/Roozenlz/plugin-bilibili-bangumi` |
| Evidence | Git tag `1.4.1` / `87bcd65`；固定版本主题文档覆盖 `/bangumis`、查询参数、模板变量与 Finder API |
| Skill policy | `report-only` |

## 主题接口

- 路由：`/bangumis`，对应主题模板 `bangumis.html`。
- 可选路由／查询参数：`page`、`typeNum`、`status`、`size`。
- 路由上下文变量：`bangumis`（类型 `BangumiListResult`）。
- Finder API：`bangumiFinder`，核心方法为 `list(typeNum, status, page, size)`、`list({...})`、`getBiliData(typeNum, status, ps, pn)`、`getBiliDataAll(typeNum, status)`。
- 外部依赖提示：B 站账号配置及上游接口可用性会直接影响渲染结果。

## 1.4.0 → 1.4.1 变化

- Finder 的 `list` 在参数转换后校验数值范围，越界返回 `404`。
- 合法路由变量与 Finder 方法签名未变；主题自定义页面不得假定任意畸形查询都能返回可渲染列表。

## 验证边界

核查 `/bangumis`、`page`、`typeNum`、`status` 与自定义 `size` 组合；验证非法参数返回 `404` 时的主题呈现；检查空列表、长标题、缺封面图与分页链接。本记录未执行站点实测。

## 2026-12-18 源码复核

查询串先转换为整数。例如 `page=abc` 回退到第 1 页，`page=0` 则会触发 404。`typeNum` 只取 1 或 2，`status` 仅取 0 至 3，`page` 和 `size` 均须为正整数。

[BangumiPluginConfig.java 60–75](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/src/main/java/top/roozen/bangumi/config/BangumiPluginConfig.java#L60-L75)、[BangumiFinder.java 306–343](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/src/main/java/top/roozen/bangumi/finder/BangumiFinder.java#L306-L343)、[BangumiFinder.java 388–395](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/src/main/java/top/roozen/bangumi/finder/BangumiFinder.java#L388-L395)。

## 固定来源

- [主题与 Finder API 指南（`1.4.1`）](https://github.com/Roozenlz/plugin-bilibili-bangumi/blob/87bcd652b6947b5bfd33035191ae5777e113ed01/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D)
- [`1.4.1` 发布说明](https://github.com/Roozenlz/plugin-bilibili-bangumi/releases/tag/1.4.1)、[`1.4.0 → 1.4.1` 源码对比](https://github.com/Roozenlz/plugin-bilibili-bangumi/compare/1.4.0...1.4.1)
