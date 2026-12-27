---
name: halo-plugin-bilibili-bangumi
description: "Halo B 站追番（plugin-bilibili-bangumi）插件契约：本地 SQLite 缓存、/bangumis 路由、bangumiV2Finder 与旧版 bangumiFinder 兼容边界。"
---

# Halo `plugin-bilibili-bangumi` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

## 共用规则

- **版本与证据**：文档基线不代表站点已装或已实测；版本不一致时按[版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)核对 `references/history/` 或固定源码证据。无人值守巡检保持 `policy: report-only`，仅在用户明确授权并核对固定 `plugin.yaml`、发行说明和受影响接口后更新基线。
- **主题印章**：主题适配与实测矩阵遵循[主题插件兼容契约](../halo-theme-plugin-contract/SKILL.md)，记录保留在目标主题仓库；修改本插件相关模板或 CSS/JS 时，按[源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)写入 `@halo-contract`（`plugin` 使用本技能规范 Plugin ID）。

本技能正文只保留插件专属边界与固定证据；以上共用规则以链接文档为准。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”；测试版兼容结论须与稳定版适配基线分开记录。
- `1.5.0+` 底层切换为本地 SQLite 缓存并新增扁平 `bangumiV2Finder`（自动参数收敛、不抛异常，勿手写 `.block()`）；新主题应通过 `pluginFinder.available('plugin-bilibili-bangumi', '>=1.5.0') and bangumiV2Finder != null` 门控并给 B 站封面 `<img>` 加 `referrerpolicy="no-referrer"`；旧版 `bangumiFinder` 保持签名兼容但非法参数仍返回 `404`。
- 已装 `1.5.0` 的站点须直升 `1.5.1`（修复 IIFE 产物目录误放 `ui/` 导致生产环境 Console「追番」菜单缺失与 `/console/bangumi` 404）。
