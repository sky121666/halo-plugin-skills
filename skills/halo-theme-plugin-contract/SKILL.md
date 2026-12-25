---
name: halo-theme-plugin-contract
description: "Halo 主题与插件兼容契约管理：匹配 Halo 核心、已装插件版本与主题集成切面，自动写入 @halo-contract 源码印章并记录精确测试组合证据。"
---

# Halo 主题插件兼容契约与印章规范

将主题实现契约与实测证据保留在**目标主题仓库**中。修改前先阅读目标仓库既有说明与插件兼容矩阵，不要为了换格式另建第二套矩阵。

本地开发站点测试须遵循 [本地开发实例规则](references/compatibility-acceptance.md#本地开发实例)：复用既有项目与数据，禁止升级主题或插件，使用原地重载。

## 1. 匹配目标环境与切面

1. 明确目标主题仓库／提交版本及待适配切面；涉及线上决策时，获取站点 Halo 版本、规范插件 ID、已装版本／构建号及启用状态（不可得时标注 `unknown` 并继续静态源码分析）。
2. 通过 `halo-plugin-adaptation-contract` 定位对应共享插件技能，读取 `SOURCE.md` 与 `references/contract.md`；版本不一致时按 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md) 选用历史快照或精确版本证据。
3. 核对基线 `requiresHalo` 与主题自身的 `spec.requires`（版本约束通过不代表模板或 API 已实测通过）。
4. 核查实际用到的路由、Finder、片段、小组件、数据字段与生命周期，独立切面分开记录。运行离线印章扫描器识别既有 `@halo-contract` 标记并计算可升级版本差：
   ```bash
   python3 scripts/scan-theme-stamps.py --theme-dir <主题根目录>
   ```

批量排查时重复传入 `--theme-dir`，从 `impactByPlugin` 找到受影响主题，再核查实际调用。先检查 `coverage`，零印章或部分覆盖不能当成验证通过。单主题传入 `--theme-revision` 可按完整构建指纹关联实测证据。详见[扫描结果与证据边界](references/matrix-schema.md#扫描结果与证据边界)。

业务场景和技术接口名称不一致时，按[场景映射规则](references/matrix-schema.md#场景映射与补充验证)维护主题本地 `docs/plugin-surfaces.json`。按 `regressionPlan` 选出需要重测的场景，使用 `--regression-markdown` 生成清单。逐项核对 `versionReview`，对 `review` 项先补版本差异证据。新增补充记录时仅关联实际验证过的场景，禁止批量刷新过期指纹。

## 2. 决策矩阵

| 证据情况 | 动作 |
| --- | --- |
| 仅上游文档基线有新版本 | 记录来源新鲜度；保持主题 `contractVersion` 与 `testedVersion` 不变。 |
| 源码 Diff 无主题侧变化 | 可记录静态无影响评估；不得标记为已通过运行时测试。 |
| 现有主题代码在另一插件版本下实测通过 | 保持 `contractVersion`；新增精确环境组合的测试记录。 |
| 主题代码改写了新版插件契约 | 更新受影响切面的 `contractVersion` 与源码印章，记录代码修订号与验证结果。 |
| 运行态未知、版本跨度未审查或测试记录过期 | 将对应结论标记为 `unconfirmed`，继续处理独立工作。 |
| 插件已禁用、纯后台或明确不支持 | 标记 `not-adapted` / `not-applicable`，禁止报测试通过。 |

修改矩阵或写入印章前阅读 [matrix-schema.md](references/matrix-schema.md)。**新建或更新主题中与插件相关的开发源码时**，自动在模板（`<!--/* @halo-contract plugin=<PluginId> surface=<s1,s2> contract=<X.Y.Z> */-->`）和样式／脚本源码（`/* @halo-contract ... */`）写入精确采用基线 `X.Y.Z`，并与主题矩阵的 `Contract version` 保持一致。

构建成功不等于浏览器／API 实测，源码审查不能推进 `testedVersion`。核心升级、最低版本决策或最终验收请参阅 [compatibility-acceptance.md](references/compatibility-acceptance.md)；Halo 2.26 → 2.27 核心与插件变化参阅 [halo-2.27-source-delta.md](references/halo-2.27-source-delta.md)，Halo 2.27 → 2.28.1 增量变化（设置数组 DOM 变更、注册页 `agreementPages` 与 ALTCHA 3.2.3、`@halo-dev/ui-plugin-bundler-kit 2.28.0` 及 `site.darkLogo`）参阅 [halo-2.28-source-delta.md](../halo-core-adaptation-contract/references/halo-2.28-source-delta.md)。

**Halo Commerce Edition（2.28.1）店面契约入口**：商城版前台（商品目录／详情、Finder、预设购物组件、购物车／结算／支付与订单路由）属于商业发行能力而非普通博客插件；涉及商城主题适配时，按官方 [Halo 商城主题开发文档](https://docs.halo.run/developer-guide/shop/theme/) 与专用商城主题适配契约技能（`halo-theme-commerce-contract`）独立核对，并在目标主题矩阵中作为独立组件章节记录，不添加虚构插件 ID。

## 3. 输出要求

分开列示：站点／Halo 版本与观测日期、已装插件版本与启用状态、选用的说明基线、主题契约版本与代码修订号、精确测试组合与覆盖切面、剩余未知项。禁止将站点快照或主题矩阵反向拷贝进共享插件技能仓。
