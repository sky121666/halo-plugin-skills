# Halo version ownership and selection

This is a local Halo knowledge convention, not a Codex-required metadata schema. Codex requires skill name/description; these domain records live outside SKILL.md frontmatter.

For local runtime checks, use the existing project's development instance and data. A version mismatch calls for checking the installed contract. Theme and plugin Upgrade is prohibited on this instance. Follow the [local development rules](../../halo-theme-plugin-contract/references/compatibility-acceptance.md#本地开发实例).

## Owners and fields

| Owner | Record | Meaning |
| --- | --- | --- |
| Shared plugin SOURCE.md | `version` | Canonical source/documentation baseline; kept for existing audit consumers. Never label it installed version. |
| Shared plugin SOURCE.md | `latestVersion`, `lastChecked` | Stable upstream version observed on that date; not guaranteed current forever. A newer release can be recorded without changing `version`. |
| Shared plugin SOURCE.md | `knowledgeRevision`, `contentReviewedAt`, `reviewScope` | Revision of local explanations, date and scope of substantive review. Revision is independent of plugin version. |
| Shared plugin SOURCE.md | `applicability` | `exact-baseline-only`: material is grounded at the baseline; this is not runtime certification or a claim all other versions are incompatible. Broader applicability needs surface-specific evidence in the contract. |
| Shared plugin SOURCE.md | `requiresHalo`, `requirementsEvidence` | Halo constraint for the baseline, taken from its manifest/distribution. Historical baselines have their own requirement. |
| Shared plugin SOURCE.md | `haloPluginId`, `haloPluginAliases` | Manifest ID is the join key; repository names are lookup aliases, not replacement runtime IDs. |
| Shared plugin SOURCE.md | `surfaces` | Comma-separated theme integration surfaces covered by the baseline contract (for example `template-tag`, `css-vars`, `finder`, `route`). |
| Site inventory | `siteId`, `observedAt`, Halo version, installed plugin ID/version/enabled state, artifact identity if customized | Current runtime observation, stored with the site, not in global skills. Do not store credentials. |
| Theme repository | theme revision, surface, `contractVersion`, `@halo-contract` file stamps | The plugin-facing contract implemented by that theme revision. Source file stamps record adopted `plugin`, `surface` and `contract` baseline (`X.Y.Z`) directly on adapted theme files and cross-validate against the theme matrix. |
| Theme test evidence | environment, Halo version, plugin version/build, theme revision, surface, time, test/result | Exact tested combination. A scalar `testedVersion` is only a summary linked to these records. |

`version`, `lastChecked`, `policy`, `auditScope`, `haloPluginId`, `sourceKind` remain compatible with the existing health audit. If `latestRequiresHalo` is retained, it refers only to recorded `latestVersion`; it is not a promise about a future release. Do not copy mutable installed/latest values into a theme's contract version.

## Choose documentation before implementation

1. Establish whether the task is source maintenance or a concrete site/theme change. An all-source audit does not require a login.
2. For a concrete site, identify that site and observe its Halo version, canonical plugin ID, installed version and enablement. Same version with a custom build requires its commit/hash. If unavailable, state the target assumption and limit work to a proposal/static analysis; do not claim live compatibility.
3. Resolve the plugin ID/known alias to one skill. Ambiguous aliases or conflicting inventory block only dependent operations.
4. Read that skill's baseline and applicable contract. If installed/target version differs, use a preserved historical reference or primary docs/source for the exact target. No match means unverified applicability, not automatic upgrade or incompatibility.
5. Check the selected version's Halo constraint and the exact theme surface. Version-number ordering alone never proves compatibility; compare relevant changes and test the intended combination.
6. After a permitted change, record source edits, repository changes and runtime tests independently. Never advance `testedVersion` from documentation or a source audit alone.

## Updating explanations without losing old support

- Keep a concise current contract and link version-specific historical source/contract snapshots only when a baseline is replaced. History is evidence, not newly validated runtime support.
- Preserve migration/breaking-change notes; do not flatten version differences into one unconditional API example.
- Check the manifest and release build when README requirements or literal source versions conflict. Build-time placeholders are not installed JAR versions.
- A content check records the surfaces actually reviewed; neither a recent date nor readable links proves exhaustive API coverage.
- `SOURCE.md` is authoritative for baseline/latest/revision/identity. The index links to it without duplicating version numbers. Contract headings can repeat a baseline for readability; validate their equality.

## Hypothetical example

A site runs comment widget 3.2.2 while the current explanation covers 3.3.2. Select the preserved 3.2.2 contract and its Halo requirement for implementation; use 3.3.2 release notes only for an upgrade comparison. A theme tested with 3.3.2 on one Halo build does not automatically certify another site, older plugin, or untested comment surface.

## Authoring reference

Reviewed 2026-09-22: [official Codex/ChatGPT skills guide](https://learn.chatgpt.com/docs/build-skills). Use concise discovery metadata, progressive disclosure and focused instructions. Do not migrate existing discovered skill paths or change invocation policy merely to match a documentation example.
