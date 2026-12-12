# Halo 版本归属与选择模型

本约定用于区分共享插件文档基线、站点运行态清单与主题仓库的适配／实测证据；`SKILL.md` Frontmatter 仅保留精简的 `name` 与 `description`，领域元数据统一记录在 `SOURCE.md`。

本地开发站点验证须遵循 [本地开发实例规则](../../halo-theme-plugin-contract/references/compatibility-acceptance.md#本地开发实例)：复用既有项目与数据，禁止擅自升级主题或插件。

## 归属与字段说明

| 归属方 | 字段 / 记录 | 含义 |
| --- | --- | --- |
| 共享 `SOURCE.md` | `version` | 规范的源码／文档说明基线；**绝非站点已装版本**。 |
| 共享 `SOURCE.md` | `latestVersion`、`lastChecked` | 该日期观测到的最新稳定上游版本；可先于 `version` 记录新发版而不立即改动基线。 |
| 共享 `SOURCE.md` | `knowledgeRevision`、`contentReviewedAt`、`reviewScope` | 本地契约修订号、实质内容核查日期与审查范围，独立于插件版本号。 |
| 共享 `SOURCE.md` | `applicability` | `exact-baseline-only`：说明内容仅严格锚定在当前基线，不代表运行时认证或跨版本通用。 |
| 共享 `SOURCE.md` | `requiresHalo`、`requirementsEvidence` | 当前基线的 Halo 最低版本要求及清单／发行页证据；历史快照各自保留独立约束。 |
| 共享 `SOURCE.md` | `haloPluginId`、`haloPluginAliases` | `plugin.yaml` 的规范 ID 是唯一关联主键；仓库名仅作检索别名。 |
| 共享 `SOURCE.md` | `surfaces` | 英文逗号分隔的主题／前端适配切面标签（如 `template-tag, css-vars, finder, route`）。 |
| 站点盘点 | `siteId`、`observedAt`、Halo 与插件版本／启用状态 | 站点实时运行态观测，归属站点侧，禁止写入共享技能仓或夹带凭据。 |
| 主题仓库 | 主题修订号、切面、`contractVersion`、`@halo-contract` 源码印章 | 该主题修订实际采用的插件契约基线；源码印章与主题矩阵由 `scan-theme-stamps.py` 交叉核对。 |
| 主题测试证据 | 环境、Halo 版本、插件版本、主题修订、切面、时间、结果 | 精确测试组合记录；单个 `testedVersion` 只是关联到完整记录的摘要。 |

## 实现前的文档选择顺序

1. 明确当前任务是**源码维护**还是**具体站点／主题改造**（纯源码审计无需登录站点）。
2. 涉及具体站点时先观测 Halo 版本、规范插件 ID、已装版本与启用状态；不可得时标明假设并限于静态分析。
3. 按规范 ID 或别名解析到唯一技能；存在别名冲突时仅阻塞受影响项。
4. 核对目标版本与 `SOURCE.md` `version`：不一致时优先读取 `references/history/` 历史快照或对应版本的固定源码，禁止把版本号大小等同于兼容性。
5. 核对 `requiresHalo` 与目标切面；变更后分别记录源码改动、主题改动与运行时测试，严禁用文档审计直接推进 `testedVersion`。

## 替换基线时保留历史支持

- 当前 `references/contract.md` 保持精简，替换旧基线前将旧 `SOURCE.md`（`contractReference: contract.md`）与 `contract.md` 归档至 `references/history/<oldVer>/`。
- 保留迁移与破坏性变更提示，禁止把不同版本的接口混写成单一无条件示例。
- README 与固定源码／manifest 冲突时以固定源码与发行制品为准。

## 同版修订

- 同一个插件版本的契约正文发生变化时，递增 `knowledgeRevision`（日期加正整数序号，同日按数字比较）。仅换行编码差异忽略，其他编辑统一递增。修订号与实质复核日期相互独立，不能据此更新 `contentReviewedAt`。
- 从仓库根目录执行 `python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py --diff-base main`。已发布标签是当时的快照。复现实测时，应同时记录所用技能仓的提交和主题构建指纹。
