# 贡献指南 (Contributing)

本仓库维护**项目无关**的 Halo 2.x 插件适配契约基线与主题 `@halo-contract` 版本印章规范。

## 方式一：只贴链接提 Issue（最快）

打开 **[新增 Halo 插件技能纳管](../../issues/new?template=plugin-request.yml)**，只需粘贴插件的 **Halo 应用市场链接**（`https://www.halo.run/store/apps/app-*`）或 **GitHub 仓库地址**：

1. **自动探测（15 秒）**：`issue-triage-bot` 自动穿透解析 `plugin.yaml` 的真实 `haloPluginId`、最新稳定 Tag/Commit、`requiresHalo` 及待核查源码文件清单。
2. **维护者确认（防垃圾与防注入门禁）**：维护者确认插件具备主题／前端适配面后，点击添加 `approved` 标签，机器人自动创建脚手架分支与 Draft PR。
3. **补全契约并合入**：由 AI Agent 或贡献者核查固定 Commit 源码，补全 `references/contract.md` 并消除 `TODO:` 占位符，通过 CI 后合入 `main` 并打 `<haloPluginId>@<version>` 标签。

## 方式二：本地使用 `halo-plugin-skill-creator` 提 PR

1. 自动探测插件元数据：
   ```bash
   python3 skills/halo-plugin-skill-creator/scripts/inspect-plugin-url.py --url "https://www.halo.run/store/apps/app-xxxxx"
   ```
2. 生成技能目录并注册索引：
   ```bash
   python3 skills/halo-plugin-skill-creator/scripts/scaffold-plugin-skill.py --help
   ```
3. 核对固定 Commit 的源码（`plugin.yaml`、`*Finder.java`、`*Router.java`、模板、CSS 变量与 JS SDK），写完 `references/contract.md`（不得留有 `TODO:`）。
4. 提交前跑通本地全套校验：
   ```bash
   python3 scripts/repo-purity-check.py
   python3 scripts/security-and-quality-audit.py
   python3 skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py
   python3 scripts/test_repo_and_bot.py
   python3 scripts/test_check_upstream_releases.py
   python3 scripts/test_notify_upstream_changes.py
   python3 scripts/test_security_and_quality_audit.py
   python3 skills/halo-plugin-adaptation-contract/scripts/test_check_halo_contracts.py
   python3 skills/halo-theme-plugin-contract/scripts/test_scan_theme_stamps.py
   python3 skills/halo-plugin-skill-creator/scripts/test_scaffold_plugin_skill.py
   ```

## 纯净边界约束

- 严禁提交任何个人机器绝对路径、私有站点域名、凭据 Token 或非 UTF-8 二进制产物（`scripts/repo-purity-check.py` 在 CI 中强制拦截）。
- 提交信息遵循 `英文类型(可选scope): 中文说明`，例如 `feat(plugin): 新增 PluginPhotos 2.1.2 插件适配技能`。
