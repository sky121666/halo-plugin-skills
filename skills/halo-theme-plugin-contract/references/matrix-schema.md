# 主题插件兼容矩阵与实测证据规范

本规范是主题仓库使用的本地证据模型。若目标主题已有成熟表格格式，应优先复用既有格式，禁止为了换样式另建第二套冲突事实源。

## 1. 持久化实现矩阵（归属目标主题仓库）

| 字段 | 含义 |
| --- | --- |
| Plugin | `plugin.yaml` 中的规范插件 ID；别名单独说明。 |
| Surface | 路由、列表／详情页、组件、Finder／API、片段或 DOM 集成点。 |
| Theme revision | 实现该契约的主题 Commit／构建标识；工作区未提交时须记录 diff 标识。 |
| Contract version | 主题代码**实际采用**的插件接口基线版本（`X.Y.Z`），禁止填 `latest`。 |
| Tested version | 关联通过测试记录的摘要；版本号更大不代表自动兼容。 |
| Status | `confirmed`（源码／代码核实）、`compatible-tested`（含对应组合实测通过记录）、`inferred`、`unconfirmed`、`not-adapted` 或 `not-applicable`。 |
| Evidence | 仓库相对路径的代码／文档／测试记录引用及已知限制。 |

精简表格模板：

```md
| Plugin | Surface | Theme revision | Contract version | Tested version | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
```

仅 `confirmed` 不代表线上站点认证通过；列表／详情／小组件／API 切面契约独立时应拆行记录。

## 2. 站点运行态清单（归属站点）

复用站点既有盘点并引用观测记录，记录站点标识、观测时间、Halo 版本、插件 ID／版本／启用状态、自定义构建哈希与当前启用主题版本；严禁写入任何凭据或 Secret。未观测到时填写 `unknown`，禁止拿 `SOURCE.md` 基线冒充已装版本。

## 3. 测试记录（归属主题或验收系统）

每条运行时测试记录须包含：测试编号与时间、站点环境与盘点引用、Halo 核心版本、插件 ID／版本、主题名称与代码修订号、关键配置与浏览器、覆盖的切面与场景、结果／日志证据及排除项。**禁止只记一个孤立的 `testedVersion = X`**。

## 源码契约印章 (@halo-contract)

新建或修改与 Halo 插件集成的主题模板、样式或脚本源码时，除非目标仓库明确禁止注释，否则在文件顶部（或集成代码块上方）自动写入／更新 `@halo-contract` 源码印章。主题矩阵仍是多环境实测证据的权威事实源；源码印章将采用的精确基线版本直接附着在开发文件上，方便 AI 快速定位受影响文件并计算 `旧契约 → 新基线` 的升级差异。

使用**零泄漏**注释语法：

- **Thymeleaf HTML 模板**（解析器级注释——Halo 服务端渲染时 100% 剥离，浏览器 HTML 零字节残留）：

```html
<!--/* @halo-contract plugin=PluginCommentWidget surface=template-tag,css-vars contract=3.5.1 */-->
```

- **CSS / SCSS / JS / TS 源码**（构建压缩自动剥离）：

```css
/* @halo-contract plugin=PluginCommentWidget surface=css-vars,color-scheme contract=3.5.1 */
```

字段约束：

- `plugin`：`SOURCE.md` 中的规范 `haloPluginId`（如 `PluginCommentWidget`、`plugin-docsme`、`equipment`），禁止用仓库名别名。
- `surface`：该文件实际适配的切面标签，英文逗号分隔（须为 `SOURCE.md` `surfaces` 子集，主题私有扩展写作 `custom:<名称>`）。
- `contract`：精确采用的插件契约基线 `X.Y.Z`；**严禁写 `latest`、版本区间或可变的 `testedVersion` / 站点已装版本**。
- 同一文件集成多个插件时，每个插件独占一行 `@halo-contract`。

离线扫描与版本差计算命令（在 `halo-theme-plugin-contract` 目录下执行）：

```bash
python3 scripts/scan-theme-stamps.py --theme-dir <主题根目录>
```

## 扫描结果与证据边界

- 单主题保留 `stamps`、`upgrades`，附带 `coverage` 和 `matrix`。多个 `--theme-dir` 按目录名区分，输出 `themes` 与 `impactByPlugin`。后者列出声明、源码线索及版本差异涉及的插件和主题，供进一步核查实际影响。
- 以只读方式识别 `docs/插件适配契约.md`、`docs/plugin-adaptation.md`、`scripts/plugin-contracts.mjs` 的静态声明、清单别名和模板内的 `plugin-contract`。历史快照保留在 `scope=historical`，独立的静态守卫按当前接入点处理，未声明的版本保持未知。仅分析字面量，动态拼接和未列入清单的接入仍需复查。
- `coverage.missingStamps` 列出完全没有共享印章的插件，`coverage.missingSurfaces` 按规范插件 ID 和切面逐项列出缺口。印章中的 `custom:` 前缀不参与匹配。模板标记只用于核对宿主和版本，不能代替共享印章。
- 同一插件切面的当前声明可来自多个文件。各文件声明的宿主都需核对，已知契约版本冲突时即使没有印章也会阻断。历史快照不参与判断。
- 关联实测记录时，矩阵和测试表都要填 `Exclusions`。没有排除项时两处都写 `—`。缺列、留空或范围不一致的记录不能关联。
- `no-coverage` 表示没有能与共享基线比对的源码印章。`partial` 列出缺少共享印章、未纳管、矩阵不完整等情况。检查 `summary.upgradeAvailableCount` 和 `matrixUpgradeCount`，覆盖缺口不会抹掉升级提示。完整覆盖后才汇总 `upgrade-available`、`warning` 或 `passed`。冲突、非法版本或失效测试引用返回 `blocked` 并退出 2。加 `--require-coverage` 时，覆盖不足退出 1。
- `same-version` 仅表示关联记录的插件版本与契约相同。还需核对 `kind`、`buildStatus`、Halo、站点和范围。静态守卫可通过插件 ID 与切面 ID 精确匹配已有验证台账中的唯一通过夹具，标为 `fixture-only`，不推进真页实测版本。单独声明的实测版本标为 `declared-only`。未显式关联时，仅对相同插件、切面、版本、宿主、范围和排除项的唯一通过真页记录给出 `candidateRecord`。使用 `--theme-revision` 指定与测试记录完全相同的构建标识后，可在报告中自动关联（`autoLinked`）。不写回主题、不提升验收状态。
