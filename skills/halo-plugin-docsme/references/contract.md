# plugin-docsme Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录使用官方发行说明、应用市场附件元数据和可变网页文档；未取得公开的版本固定源码，不代表主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `plugin-docsme` |
| Documentation baseline | `1.13.0` |
| Baseline Halo requirement | `>=2.28.0` |
| Evidence | 2026-12-29 核对官方发行 `1.13.0`（`app-release-nhufklos`、`plugin-docsme` `1.13.0`）、商店附件元数据与当前主题指南；无公开固定源码与 `compareUrl` |
| Skill policy | `report-only` |

## 主题接口

- 提供文档项目、多语言和多版本管理，包含可独立使用的默认模板。主题可提供 `docs.html`、`doc.html`、`doc-catalog.html`，优先组合插件 `plugin:plugin-docsme:modules/*` 片段以继续获得插件修复。
- `docsmeProjectsFinder.listAll()` 与 `list(page, pageSize)` 从 1.4.0 提供；使用前判断 `pluginFinder.available('plugin-docsme')`。项目结果按用户权限过滤，`authorizeRequired`、404／登录提示／登录跳转模式不能被主题公开外壳绕过。
- 文档片段评论对象为 `group="doc.halo.run"`、`kind="DocTree"` 和当前文档树名称。可选脚本片段包含受可用性控制的 SearchWidget、text-diagram、KaTeX 集成。
- 官方主题页面仍含早期版本的介绍文字；以当前目标版本发行制品及实际模板验证为最终依据，不能因网页重新抓取就宣称所有示例均与 `1.13.0` 固定一致。

## 1.12.0 → 1.13.0（含闭源人工复核项）

- **可选 `plugin-multilingual` 多语言集成与双方案共存**：支持将文档项目、文档页与文档目录接入 `multilingual`（`plugin-multilingual`）翻译，并与 Docsme 内置多语言根项目版本按项目版本共存（内置语言根项目版本继续保持原有行为，不受外部多语言插件注入影响）。启用 `plugin-multilingual` 后，项目列表、文档详情、目录、搜索、Sitemap、语言切换器与 SEO 信息会按当前语言呈现（需 Halo `>=2.28.0`）。
- **主题开发者适配动作（`data-multilingual-ignore`）**：官方默认模板为项目卡片链接新增 `data-multilingual-ignore` 属性；**自定义主题覆盖 `docs.html` 或自行渲染 Docsme 项目列表时，建议同步为项目卡片 `<a>` 链接添加 `data-multilingual-ignore`**，避免被多语言插件渲染期链接改写逻辑意外重写项目入口路径。
- **需人工复核的前台接口细节（闭源发行无 `compareUrl`）**：
  1. 启用 `multilingual` 时，人工复核项目列表（含 `data-multilingual-ignore`）、文档详情、目录、站内搜索、Sitemap、语言切换器与 SEO 按当前语言呈现；
  2. 复核内置多语言根项目版本与 `plugin-multilingual` 共存时互不干扰；
  3. 复核 `docs.html` / `doc.html` / `doc-catalog.html`、`plugin:plugin-docsme:modules/*` 片段参数及 `docsmeProjectsFinder` 权限过滤与 [1.12.0 快照](history/1.12.0/contract.md) 一致。

## 1.11.0 → 1.12.0（含闭源人工复核项）

- **新增站点地图来源**：商店发行版 `1.12.0`（`plugin-docsme-1.12.0.jar`，`requires: >=2.28.0`）新增站点地图来源，可将发布后的 Docsme 文档页面接入站点地图（通常配合站点地图插件使用）。
- **需人工复核的前台接口细节（闭源发行无 `compareUrl`）**：官方发行说明与可变主题指南未声明前台路由、模板、`modules/*` 片段签名或 `docsmeProjectsFinder` 变更；但因无公开源码对比，升级至 `1.12.0` 时须人工复核：
  1. 核对已发布公开文档正确进入站点地图，且 `authorizeRequired` 受限文档与未发布草稿不泄漏到公开 sitemap XML；
  2. 核对多语言／多版本文档的站点地图规范 URL 与站点路由一致；
  3. 复核 `docs.html` / `doc.html` / `doc-catalog.html`、`plugin:plugin-docsme:modules/*` 片段参数、CSS 层优先级及 `docsmeProjectsFinder` 过滤行为与 [1.11.0 快照](history/1.11.0/contract.md) 一致（Halo 2.26 / 2.27 站点参见 [1.10.3 快照](history/1.10.3/contract.md)）。

## 1.10.3 → 1.11.0（含闭源人工复核项）

- **最低 Halo 要求提升至 `>=2.28.0`**：商店发行版 `1.11.0`（`plugin-docsme-1.11.0.jar`）将 `requires` 从 `>=2.26.0` 提高到 `>=2.28.0`；Halo 2.26 / 2.27 站点请继续使用 [1.10.3 快照](history/1.10.3/contract.md)。
- **控制台适配 Halo 2.28 与暗色／移动端修复**：控制台界面改用 Halo 2.28 设计令牌并将插件样式隔离到插件 CSS 层；修复代码编辑器与 Markdown 预览在 Halo 深色主题下的显示问题，以及移动端文档树菜单和快照操作在 Halo 2.28 下无法正常触发的问题。
- **需人工复核的前台接口细节（闭源发行无 `compareUrl`）**：官方发行说明与可变主题指南未声明前台路由、`docs.html` / `doc.html` / `doc-catalog.html`、`modules/*` 片段签名或 `docsmeProjectsFinder` 变更；但因无公开源码对比，站点升级至 Halo 2.28 + `1.11.0` 时须人工复核：
  1. 主题覆盖模板引用的 `plugin:plugin-docsme:modules/*` 片段参数及插件 CSS 层隔离后与主题正文样式的优先级关系；
  2. `docsmeProjectsFinder.listAll()` / `list(page, pageSize)` 在匿名与受限用户下的过滤行为及全站搜索可见性；
  3. 三种未授权访问模式（404／登录提示／登录跳转）与文档内评论、SearchWidget、KaTeX、text-diagram 联动。

1.10.3 的全站搜索文档可见性修复见 [1.10.3 快照](history/1.10.3/contract.md)；更早记录见 [1.10.2](history/1.10.2/contract.md)、[1.10.0](history/1.10.0/contract.md) 与 [1.9.0](history/1.9.0/contract.md)。

## 验证边界

确认站点满足 Halo `>=2.28.0`；检查默认模板与主题覆盖、插件 CSS 层与主题样式优先级、公开／受限文档在全站搜索中的可见性、文档表格（含窄屏宽表）、项目列表、语言／版本导航、目录与前后篇、评论来源和三种未授权模式。本次未执行许可证、MCP 写入或运行站点测试。

## 来源

- [1.13.0 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-nhufklos)、[1.12.0 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-9yea3vsk)、[1.11.0 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-yq4ynxs5)、[1.10.3 发行](https://www.halo.run/store/apps/app-yffxw/releases/app-release-oifw0srd)
- [商店应用元数据](https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-yffxw)（随上游更新，仅当 `latestRelease.release.spec.version` 为 `1.13.0` 时作为本版附件元数据证据）
- [官方主题与 Finder 指南（可变）](https://www.halo.run/docs/docsme/develop/theme)
- [发行历史](https://www.halo.run/store/apps/app-yffxw/releases)
