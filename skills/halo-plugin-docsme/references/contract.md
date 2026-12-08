# plugin-docsme Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录使用官方发行说明和可变网页文档；未取得公开的版本固定源码，不代表主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-docsme` |
| Documentation baseline | `1.10.3` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-12-08 核对官方发行 1.10.3（`app-release-oifw0srd`）和当前主题指南；发行页面可定位版本，主题指南不是固定源码 |
| Skill policy | `report-only` |

## 主题接口

- 提供文档项目、多语言和多版本管理，包含可独立使用的默认模板。主题可提供 `docs.html`、`doc.html`、`doc-catalog.html`，优先组合插件 `modules/*` 片段以继续获得插件修复。
- `docsmeProjectsFinder.listAll()` 与 `list(page, pageSize)` 从 1.4.0 提供；使用前判断插件可用。项目结果按用户权限过滤，`authorizeRequired`、404／登录提示／登录跳转模式不能被主题公开外壳绕过。
- 文档片段评论对象为 `group="doc.halo.run"`、`kind="DocTree"` 和当前文档树名称。可选脚本片段包含受可用性控制的 SearchWidget、text-diagram、KaTeX 集成。
- 官方主题页面仍含早期版本的介绍文字；以当前目标版本发行制品及实际模板验证为最终依据，不能因网页重新抓取就宣称所有示例均与 1.10.3 固定一致。

## 1.10.2 → 1.10.3

- **全站搜索文档可见性修复**：修复全站搜索中的文档可见性问题。主题接入 `PluginSearchWidget` 或自建搜索结果列表时，应验证受控／未授权项目文档不会在匿名搜索结果中越权曝光，且公开文档可正常命中跳转。
- **控制台移动端编辑体验**：控制台文档编辑器适配移动端（文档树改为抽屉导航、保存与发布保持可见、节点菜单支持触屏调序），属于 Console 侧改动，无新增或破坏性主题 Finder 接口。
- 最低 Halo 要求仍为 `>=2.26.0`。1.10.1／1.10.2 的编辑器扩展白名单移除与宽表横向滚动说明见 [1.10.2 快照](history/1.10.2/contract.md)；配额与更早记录见 [1.10.0](history/1.10.0/contract.md) 与 [1.9.0](history/1.9.0/contract.md)。

## 验证边界

检查默认模板与主题覆盖、公开／受限文档在全站搜索中的可见性、文档表格（含窄屏宽表）、项目列表、语言／版本导航、目录与前后篇、评论来源和三种未授权模式。本次未执行许可证、MCP 写入或运行站点测试。

## 来源

- [1.10.3 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-oifw0srd)、[1.10.2 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-eyumqpmy)
- [官方主题与 Finder 指南（可变）](https://www.halo.run/docs/docsme/develop/theme)
- [发行历史](https://www.halo.run/store/apps/app-yffxw/releases)
