## 变更类型

- [ ] 新增插件适配技能（`skills/halo-plugin-<slug>/`）
- [ ] 更新既有插件基线（已将旧基线归档至 `references/history/<oldVer>/`）
- [ ] 更新路由/主题印章工具或仓库基础设施（涉及 `.github/` 或 `scripts/` 须由维护者重点安全审计）

## 契约与安全核查清单

- [ ] 同版契约正文变更已递增知识修订号。升版已核查本仓同版本开放 PR，正文逐项添加追更标记（格式见 README）。

- [ ] `haloPluginId` 与 `requiresHalo` 均取自固定版本源码 `plugin.yaml`（或闭源官方发行页），未用仓库名猜测
- [ ] `references/contract.md` 已完成实质源码／文档核查，无 `TODO:` / `FIXME:` / `TBD` / 占位域名，子插件 `allow_implicit_invocation: false`
- [ ] 子插件目录内未夹带任何可执行脚本、二进制文件或软链接
- [ ] 本地已通过以下全部门禁与离线单测：
  - `python3 scripts/repo-purity-check.py`
  - `python3 scripts/security-and-quality-audit.py`
  - `python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py --diff-base main`
  - `python3 scripts/test_repo_and_bot.py`
  - `python3 scripts/test_check_upstream_releases.py`
  - `python3 scripts/test_notify_upstream_changes.py`
  - `python3 scripts/test_security_and_quality_audit.py`
  - `python3 scripts/test_automation_tools.py`
  - `python3 skills/halo-plugin-adaptation-contract/scripts/test_check_halo_contracts.py`
  - `python3 skills/halo-theme-plugin-contract/scripts/test_scan_theme_stamps.py`
  - `python3 skills/halo-plugin-skill-creator/scripts/test_scaffold_plugin_skill.py`
