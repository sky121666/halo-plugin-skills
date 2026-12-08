---
name: halo-plugin-adaptation-contract
description: "Halo 插件适配契约总路由：匹配上游发版、站点已装版本与共享技能基线，用于源码审计、文档同步与版本对应；主题实测矩阵请配合 halo-theme-plugin-contract。"
---

# Halo 插件来源与版本总路由

本技能维护**项目无关**的插件契约知识；文档基线刷新不等于升级站点，也不代表主题已通过运行时验收。

若审计涉及本地开发站点测试，继续使用既有项目与数据、保持已装版本并以热重载／原地重载验证，禁止擅自升级该实例的主题或插件（见 [本地开发实例规则](../halo-theme-plugin-contract/references/compatibility-acceptance.md#本地开发实例)）。

## 任务分流

- **单个插件核查**：通过 [活跃插件技能索引](references/plugin-skill-index.md) 仅按需加载该插件的 `SOURCE.md` 与 `references/contract.md`；全量盘点时覆盖全部活跃行并列出排除项。
- **索引外插件**：若命中精确 ID 与版本，可参考 [额外插件发行变化](references/additional-plugin-release-deltas-2026-11.md)；该笔记仅记录指定升级区间，不代表完整维护契约。
- **版本匹配与更新**：阅读 [版本归属与选择模型](references/version-model.md)。`SOURCE.md` 的 `version` 是**文档说明基线**，不是站点已安装版本，也不是永久最新。
- **主题适配与升级扫描**：配合 `halo-theme-plugin-contract` 与目标主题既有矩阵；已适配的主题源码带有 `@halo-contract` 印章，可用 `../halo-theme-plugin-contract/scripts/scan-theme-stamps.py` 离线扫描版本差。站点运行态与主题实测记录保留在各自仓库中。
- **站点清单采集**：通过已授权的只读连接器／API／CLI 读取；若使用 Halo CLI 请先加载 `halo-cli`，勿编造命令。缺少站点访问权限不阻塞独立源码审计。

## 源码维护与校验

核查稳定 Release/Tag 或官方发行页、`plugin.yaml` 的规范插件 ID 与 Halo 要求及核心源码文档；区分可变网页文档与 Commit 固定证据，不得把未阅读的 README 链接当成内容审查。

仅更新已授权的技能文件。替换旧基线时将历史版本归档至 `references/history/<oldVer>/`，并保持 `policy: report-only` 用于未来无人值守巡检。结构一致性离线校验：

```bash
python3 scripts/check-halo-contracts.py
```

在 Git 管理的技能仓中推进插件基线后，为已校验提交打上 `<haloPluginId>@<version>` 标签。

## 交付要求

汇报时分别列出：规范插件 ID、文档基线、上游观测版本与核查日期、文档差异与证据链接；仅在真实观测到时填写站点／Halo／插件／主题版本，否则写 `unknown`。将来源新鲜度、源码审查与运行时测试明确区分。
