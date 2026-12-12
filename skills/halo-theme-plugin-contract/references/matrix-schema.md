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

## 场景映射与补充验证

主题的业务场景（例如文章评论和独立页评论）可共用技术接口。场景继续使用原矩阵的 `Plugin` 和 `Surface`，版本和测试引用只在原矩阵维护。可选的 `docs/plugin-surfaces.json` 存放关联关系。以下示例假设原矩阵已声明两个场景。

```json
{
  "bindings": [
    {
      "plugin": "PluginCommentWidget",
      "surface": "post-comments",
      "interfaces": ["template-tag", "css-vars"],
      "sources": {"templates/post.html": "<halo:comment", "src/comments.css": "--halo-cw-"}
    },
    {
      "plugin": "PluginCommentWidget",
      "surface": "page-comments",
      "interfaces": ["template-tag"],
      "sources": {"templates/page.html": "<halo:comment"}
    }
  ]
}
```

- 同一规范插件和当前场景只绑定一次。场景名忽略开头的 `custom:`，同一文件中的重复声明会阻断，跨文件的同一场景共用绑定。技术接口仍保留前缀，使用该插件的 `surfaces` 或具名的 `custom:名称`，未纳管插件只能声明本地扩展。未声明映射的场景沿用直接匹配。
- `sources` 的每个相对路径须来自扫描器正常读取的开发源码或主题根目录的 `theme.yaml`。每个非空字面锚点必须出现在对应文件中。有矩阵 `Hosts` 时可省略 `sources`，每个宿主仍须有对应的原生标记。仅使用当前场景的文件核对共享印章，所有接口都须覆盖。共享文件可承担公共接口，剩余接口须在每个宿主上覆盖。
- 首次扫描读取每行 `mapping.digest`。该 SHA-256 绑定插件、场景、采用版本、接口、宿主、锚点、源码文本及矩阵范围。只在核对指定文件并完成对应验证后，在绑定内填写 `checkedDigest` 和 `checks`（补充记录 ID 数组）。验证期间若源码已变化须重测。指纹不覆盖未列出的依赖或整个构建。
- 顶层可选的 `checks` 按 ID 保存记录。必填字段为 `date`（年月日）、`kind`（`static`、`fixture`、`render` 或 `browser`）、`result`（`passed` 或 `failed`）、`scope`、`evidence`、`exclusions`。页面观察应注明环境、构建或资源指纹、实际断言和局限。可选 `assetVersion` 仅记录资源版本参数。同一条记录只关联同一验证范围内的场景。
- `mapping.checkStatus` 的 `matched` 表示所列记录通过且源文件指纹仍一致。未登记、指纹变化和失败分别显示 `none`、`stale` 和 `failed`。这些记录不会写入或提升 `Tested version`、`Test record` 或 `compatible-tested`。
- `--require-mapping` 要求至少一个当前场景且全部有有效映射。`--require-checks` 在此基础上要求每行补充记录为 `matched`，静态检查也符合该条件。两者均可与 `--require-coverage` 叠加。缺口退出 1，冲突、无效绑定、无效记录或源码锚点消失退出 2。

## 升级回归清单

`regressionPlan` 按插件 ID、原契约版本、目标基线分组，包含当前矩阵和没有对应场景的旧印章。未配置映射时，若场景名与该插件已登记的技术接口一致，直接按该接口选择检查。这不会增加源码映射数。未升级的接入点不进入升级清单。

只采用[精确版本差异规则](version-impact.json)中与版本对及技术接口均匹配的检查。每个场景的 `uncoveredInterfaces` 列出所有匹配规则合计仍未覆盖的接口。保留已匹配的检查，针对缺口补充复核项。未知跨度、无法识别接口的场景和需手工核实的发行说明仍按 `review` 处理。维护规则须先复核对应插件契约与固定版本证据。

用 `--regression-markdown` 输出按主题分组的勾选清单。先处理 `versionReview` 中的缺失基线、采用版本未知和页面资源偏差。资源参数只能作为版本核实线索，不能替代运行态清单。即使清单为空，也要查看覆盖与测试缺口。

## 扫描结果与证据边界

- 单主题保留 `stamps`、`upgrades`，附带 `coverage` 和 `matrix`。多个 `--theme-dir` 按目录名区分，输出 `themes` 与 `impactByPlugin`。后者列出声明、源码线索及版本差异涉及的插件和主题，供进一步核查实际影响。
- 以只读方式识别 `docs/插件适配契约.md`、`docs/plugin-adaptation.md`、`scripts/plugin-contracts.mjs` 的静态声明、清单别名和模板内的 `plugin-contract`。历史快照保留在 `scope=historical`，独立的静态守卫按当前接入点处理，未声明的版本保持未知。仅分析字面量，动态拼接和未列入清单的接入仍需复查。
- `coverage.missingStamps` 列出完全没有共享印章的插件，`coverage.missingSurfaces` 按规范插件 ID 和切面逐项列出缺口。印章中的 `custom:` 前缀不参与匹配。模板标记只用于核对宿主和版本，不能代替共享印章。
- 同一插件切面的当前声明可来自多个文件。各文件声明的宿主都需核对，已知契约版本冲突时即使没有印章也会阻断。历史快照不参与判断。
- 关联实测记录时，矩阵和测试表都要填 `Exclusions`。没有排除项时两处都写 `—`。缺列、留空或范围不一致的记录不能关联。
- `no-coverage` 表示没有能与共享基线比对的源码印章。`partial` 列出缺少共享印章、未纳管、矩阵不完整等情况。检查 `summary.upgradeAvailableCount` 和 `matrixUpgradeCount`，覆盖缺口不会抹掉升级提示。完整覆盖后才汇总 `upgrade-available`、`warning` 或 `passed`。冲突、非法版本或失效测试引用返回 `blocked` 并退出 2。加 `--require-coverage` 时，覆盖不足退出 1。
- `same-version` 仅表示关联记录的插件版本与契约相同。还需核对 `kind`、`buildStatus`、Halo、站点和范围。静态守卫可通过插件 ID 与切面 ID 精确匹配已有验证台账中的唯一通过夹具，标为 `fixture-only`，不推进真页实测版本。单独声明的实测版本标为 `declared-only`。未显式关联时，仅对相同插件、切面、版本、宿主、范围和排除项的唯一通过真页记录给出 `candidateRecord`。使用 `--theme-revision` 指定与测试记录完全相同的构建标识后，可在报告中自动关联（`autoLinked`）。不写回主题、不提升验收状态。
