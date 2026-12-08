---
name: halo-plugin-skill-creator
description: "Halo 插件技能生成器：粘贴 GitHub 仓库、Halo 应用市场链接或官方文档页，自动穿透探测 plugin.yaml 与源码树、生成中文契约技能并注册索引。"
---

# Halo 插件适配技能自动生成器

只需粘贴一个 **GitHub 仓库链接**、**Halo 应用市场链接**（`https://www.halo.run/store/apps/app-*`）或 **官方插件文档链接**，即可自动完成元数据探测、源码核查、脚手架生成、索引注册与门禁校验。

## 端到端纳管流程

除非目标插件完全没有主题／前端适配面或命中显式排除项（如 `plugin-forum`），否则自主连续执行以下 4 步：

### 1. 自动探测上游主事实

运行内置只读探测脚本：

```bash
python3 scripts/inspect-plugin-url.py --url "<粘贴的链接>"
```

- 若 Halo 应用市场页面关联了公开 GitHub 仓库（`<repo-stats repo-url="...">`），脚本会自动升级为 `sourceKind: github`，通过 `git ls-remote --tags` 获取最新稳定 `X.Y.Z` 标签与 40 位 Commit SHA（免受 REST API 限流），并自动过滤测试目录与测试文件。
- **严禁用仓库名猜测 `haloPluginId`**（例如 `plugin-equipment` 的规范 ID 实际是 `equipment`），始终以固定 Commit 的 `plugin.yaml`（闭源插件以官方发行页）为准。

### 2. 核查固定版本源码中的适配切面

对照 [切面词表与 Schema 规范](references/surface-vocabulary.md)，阅读 `inspect-plugin-url.py` 列出的关键源码文件：

- **路由与模板**：`*Router.java`、`templates/*.html`、片段命名空间（`plugin:<PluginId>:modules/*`）及路由上下文变量。
- **Finder 接口**：`@Finder("...")` 类、方法签名、返回类型、分页起始值（0/1）、空值／枚举／废弃方法差异（文档与源码冲突时以固定源码为准）。
- **组件、DOM 与样式**：自定义标签（`<halo:...>` / Web Component）、`TemplateHeadProcessor` / `TemplateFooterProcessor` 注入条件、全局 JS 接口、`--*` CSS 变量与明暗配色优先级。
- **公共 API 与权限**：匿名 `/apis/...` 接口与 Console／个人接口的权限边界。

若插件纯属后台管理且无任何主题／前端／公开 SDK 切面，应先向用户说明原因并确认是否仍需纳管。

### 3. 运行脚手架生成并注册索引

```bash
python3 scripts/scaffold-plugin-skill.py \
  --slug "<slug>" \
  --plugin-id "<CanonicalPluginId>" \
  --aliases "<CanonicalPluginId,repo-slug>" \
  --version "<X.Y.Z>" \
  --requires-halo "<>=2.26.0>" \
  --surfaces "<s1,s2>" \
  --source-kind "<github|official-distribution>" \
  --upstream "<上游地址>" \
  --documentation "<固定 Commit 文档或官方指南 URL>" \
  --requirements-evidence "<固定 plugin.yaml 或发行页 URL>" \
  --plugin-id-evidence "<固定 plugin.yaml 或文档 URL>" \
  --release-notes "<Release Tag 或发行页 URL>" \
  --source-ref "<tag>" \
  --source-commit "<40位SHA>" \
  --description "<简洁中文发现说明>"
```

脚手架会确定性生成 `skills/halo-plugin-<slug>/`（含中文 `SKILL.md`、`@halo-contract` 自动印章指令、`SOURCE.md`、`references/contract.md` 及 `allow_implicit_invocation: false` 的 `agents/openai.yaml`），并自动同步 `plugin-skill-index.md`、`activeSkillCount` 与根目录 `README.md`。

### 4. 补全实质契约、校验并打标

1. 用核实后的源码事实替换 `references/contract.md` 中的全部 `TODO:` 占位符，区分固定源码与可变网页文档。
2. 运行全套离线校验（必须 **0 错误**）：
   ```bash
   python3 ../halo-plugin-adaptation-contract/scripts/check-halo-contracts.py
   python3 ../halo-plugin-adaptation-contract/scripts/test_check_halo_contracts.py
   ```
3. 在 Git 仓库获授权后提交（`feat(plugin): 新增 <PluginId> <version> 插件适配技能`）并打 `<haloPluginId>@<version>` 注解标签。
