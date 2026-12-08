## 变更类型

- [ ] 新增插件适配技能（`skills/halo-plugin-<slug>/`）
- [ ] 更新既有插件基线（已将旧基线归档至 `references/history/<oldVer>/`）
- [ ] 更新路由/主题印章工具或仓库基础设施

## 契约核查清单

- [ ] `haloPluginId` 与 `requiresHalo` 均取自固定版本源码 `plugin.yaml`（或闭源官方发行页），未用仓库名猜测
- [ ] `references/contract.md` 已完成实质源码／文档核查，无任何残留 `TODO:` 占位符
- [ ] 本地已通过以下全部门禁：
  - `python3 scripts/repo-purity-check.py`
  - `python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py`
  - `python3 skills/halo-plugin-adaptation-contract/scripts/test_check_halo_contracts.py`
  - `python3 skills/halo-theme-plugin-contract/scripts/test_scan_theme_stamps.py`
  - `python3 skills/halo-plugin-skill-creator/scripts/test_scaffold_plugin_skill.py`
