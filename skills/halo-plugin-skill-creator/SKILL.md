---
name: halo-plugin-skill-creator
description: Create and register a new Halo plugin adaptation contract skill from a pasted GitHub repository URL, Halo Store app link, or official plugin documentation URL. Use when onboarding a new Halo plugin into the shared plugin skills repository.
---

# Halo Plugin Skill Creator

Turn a single pasted **GitHub URL**, **Halo Store app URL** (`https://www.halo.run/store/apps/app-*`), or **official plugin docs URL** into a verified, schema-compliant `halo-plugin-<slug>` skill registered in the active index.

## End-to-end onboarding workflow

Execute autonomously without asking boilerplate questions unless the plugin has zero theme/frontend surface or conflicts with an explicit exclusion (`plugin-forum`).

### 1. Probe primary upstream facts from the URL

Run the bundled read-only inspector:

```bash
python3 scripts/inspect-plugin-url.py --url "<pasted-url>"
```

- If a Halo Store page links to a public GitHub plugin repository, the inspector automatically upgrades `sourceKind` to `github` and resolves the latest stable `X.Y.Z` tag + peeled 40-char `sourceCommit` via `git ls-remote --tags`.
- Never guess `haloPluginId` from the repository slug (`plugin-equipment` → manifest `metadata.name: equipment`). Always take `haloPluginId` and `requiresHalo` from commit-pinned `plugin.yaml` (or official Store release metadata when closed-source).

### 2. Review theme/frontend surfaces in commit-pinned source

Read [surface-vocabulary.md](references/surface-vocabulary.md) and inspect the commit-pinned files listed by `inspect-plugin-url.py`:

- **Routes & templates**: `*Router.java`, `templates/*.html`, fragment namespaces (`plugin:<PluginId>:modules/*`), route context variables.
- **Finders**: `@Finder("...")` classes and public method signatures, return types, pagination (`1`-based vs `0`-based), `null` / empty / enum caveats.
- **Widgets, DOM & CSS**: custom tags (`<halo:...>` or Web Components), `TemplateHeadProcessor` / `TemplateFooterProcessor` injections, `window.*` JS triggers, `--*` CSS variables, and `color-scheme` / dark-mode attributes.
- **Public APIs & permissions**: anonymous `/apis/...` REST or WebSocket endpoints vs Console-only endpoints; authentication/visibility boundaries.

If the plugin is purely Console/admin-only with **no** theme, frontend, DOM, or public API surface, stop and tell the user why an active theme-adaptation skill is unnecessary (or offer a brief note in `additional-plugin-release-deltas` instead).

### 3. Scaffold files & register into the index

Run `scripts/scaffold-plugin-skill.py` with the verified metadata:

```bash
python3 scripts/scaffold-plugin-skill.py \
  --slug "<slug>" \
  --plugin-id "<CanonicalPluginId>" \
  --aliases "<CanonicalPluginId,repo-slug>" \
  --version "<X.Y.Z>" \
  --requires-halo "<>=2.26.0>" \
  --surfaces "<s1,s2>" \
  --source-kind "<github|official-distribution>" \
  --upstream "<upstream-url>" \
  --documentation "<commit-pinned-or-official-doc-url>" \
  --requirements-evidence "<commit-pinned-plugin-yaml-or-release-url>" \
  --plugin-id-evidence "<commit-pinned-plugin-yaml-or-doc-url>" \
  --release-notes "<release-tag-or-store-release-url>" \
  --source-ref "<tag>" \
  --source-commit "<40-char-sha>" \
  --description "<concise English discovery summary under 160 chars>"
```

This deterministically creates:
- `skills/halo-plugin-<slug>/SKILL.md` (with `@halo-contract` auto-stamp rule)
- `skills/halo-plugin-<slug>/SOURCE.md` (`sourceSchemaVersion: 2`)
- `skills/halo-plugin-<slug>/references/contract.md` (structured contract template)
- `skills/halo-plugin-<slug>/agents/openai.yaml` (`allow_implicit_invocation: false` to protect implicit prompt budget)

And atomically updates:
- `skills/halo-plugin-adaptation-contract/references/plugin-skill-index.md`
- `skills/halo-plugin-adaptation-contract/SOURCE.md` (`activeSkillCount`)
- Repository root `README.md` plugin table (when present)

### 4. Complete contract prose, verify & tag

1. Edit `skills/halo-plugin-<slug>/references/contract.md` to replace all `TODO:` sections with verified facts, migration caveats, validation checks, and commit-pinned evidence links. Distinguish mutable web guides from commit-pinned source.
2. Run offline consistency and unit tests (must return **0 errors**):
   ```bash
   python3 ../halo-plugin-adaptation-contract/scripts/check-halo-contracts.py
   python3 ../halo-plugin-adaptation-contract/scripts/test_check_halo_contracts.py
   ```
3. When authorized in a Git-managed skill repository, commit (`feat(plugin): 新增 <PluginId> <version> 插件适配技能`) and create the baseline tag `<haloPluginId>@<version>`.
