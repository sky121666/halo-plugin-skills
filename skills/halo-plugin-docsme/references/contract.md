# plugin-docsme Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录使用官方发行说明和可变网页文档；未取得公开的版本固定源码，不代表主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-docsme` |
| Documentation baseline | `1.10.2` |
| Baseline Halo requirement | `>=2.26.0` |
| Evidence | 2026-11-06 核对官方发行 1.10.1/1.10.2 和当前主题指南；发行页面可定位版本，主题指南不是固定源码 |
| Skill policy | `report-only` |

## 主题接口

- 提供文档项目、多语言和多版本管理，包含可独立使用的默认模板。主题可提供 `docs.html`、`doc.html`、`doc-catalog.html`，优先组合插件 `modules/*` 片段以继续获得插件修复。
- `docsmeProjectsFinder.listAll()` 与 `list(page, pageSize)` 从 1.4.0 提供；使用前判断插件可用。项目结果按用户权限过滤，`authorizeRequired`、404／登录提示／登录跳转模式不能被主题公开外壳绕过。
- 文档片段评论对象为 `group="doc.halo.run"`、`kind="DocTree"` 和当前文档树名称。可选脚本片段包含受可用性控制的 SearchWidget、text-diagram、KaTeX 集成。
- 官方主题页面仍含早期版本的介绍文字；以当前目标版本发行制品及实际模板验证为最终依据，不能因网页重新抓取就宣称所有示例均与 1.10.2 固定一致。

## 1.10.0 → 1.10.2

- **1.10.1**：编辑器移除插件白名单，支持加载所有可用编辑器扩展。旧说明“只支持部分文章编辑器扩展”不能再当成该版本的固定白名单规则；具体扩展仍需验证它对文档内容与运行环境的适配。
- **1.10.2**：修复文档表格边框、表头样式和过大单元格间距，并支持宽表横向滚动。主题覆盖文档正文 CSS 或复制旧片段时，需要检查是否抵消此修复，移动端不应因宽表造成整页溢出。
- 没有发行证据表明这两版新增 Finder 方法；不要据此编造 API。最低 Halo 仍为 2.26。
- 1.10.0 的免费额度仍为每站点 1 项目、每项目 1 版本，读取不受配额限制；有效许可证解除配额并启用六个 MCP 变更工具。更早版本和完整配额迁移说明见 [1.10.0 快照](history/1.10.0/contract.md)与 [1.9.0](history/1.9.0/contract.md)。

## 验证边界

检查默认模板与主题覆盖、文档表格（含窄屏宽表）、代码／图表等已使用扩展、项目列表、语言／版本导航、目录与前后篇、评论来源和三种未授权模式。本次未执行许可证、MCP 写入或运行站点测试。

## 来源

- [1.10.2 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-eyumqpmy)、[1.10.1 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-wgtovqty)
- [官方主题与 Finder 指南（可变）](https://www.halo.run/docs/docsme/develop/theme)
- [发行历史](https://www.halo.run/store/apps/app-yffxw/releases)
