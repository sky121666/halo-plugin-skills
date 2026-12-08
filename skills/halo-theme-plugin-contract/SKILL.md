---
name: halo-theme-plugin-contract
description: Match Halo core, installed plugin versions and theme integration contracts, then record evidence for the exact tested combination. Use for theme compatibility audits or implementation; not for source-version freshness alone.
---

# Halo Theme Plugin Compatibility

Keep implementation contracts and test evidence in the target theme repository. Read the target repository's instructions and existing canonical plugin matrix before making changes; do not create a parallel matrix merely to change format.

For a local development site, apply the [development instance rules](references/compatibility-acceptance.md#本地开发实例). Use the existing project and data. Theme and plugin Upgrade is prohibited; use in-place reload.

## Match the target

1. Identify the theme repository/revision and requested surfaces. For a live-site decision, obtain that site's observed Halo version, canonical plugin ID, installed version/build and enabled state. If unavailable, continue source/code analysis with the runtime fields marked unknown.
2. Use `halo-plugin-adaptation-contract` to find the corresponding shared skill; read its SOURCE.md and relevant contract. For a mismatched version, select historical/exact-target documentation using the shared [version model](../halo-plugin-adaptation-contract/references/version-model.md).
3. Check baseline-specific Halo requirements and the theme's own `spec.requires`. A satisfied version constraint is an eligibility check, not proof that templates or APIs work. Do not install or upgrade anything merely to make the versions match.
4. Inspect the used routes, Finder calls, fragments, widgets, data fields and lifecycle behavior. Keep independently adapted surfaces separate. Run `python3 scripts/scan-theme-stamps.py --theme-dir <theme-root>` (from this skill directory or via absolute path) to discover existing `@halo-contract` source stamps and compare their adopted `contract` versions against current skill baselines.

## Decide and verify

| Evidence | Action |
| --- | --- |
| Only newer upstream documentation exists | Record source freshness; leave theme contract/tested versions unchanged. |
| Relevant diff shows no theme-facing change | Record a static no-change assessment if useful; do not label it runtime-tested. |
| Existing implementation passes with another plugin version | Keep contractVersion; record the tested version and exact environment evidence. |
| Theme code adopts a changed plugin contract | Update contractVersion for affected surfaces; record code revision and validation. |
| Unknown runtime, unreviewed version gap or stale test combination | Mark the affected conclusion unconfirmed; continue independent work. |
| Disabled, admin-only or intentionally unsupported plugin | Mark the applicable scope not-adapted/not-applicable; never report a theme test pass. |

Before creating or materially revising the matrix, read [matrix-schema.md](references/matrix-schema.md). Preserve established formatting and existing evidence; append test records instead of overwriting the only history. When writing or updating theme source files for a plugin, stamp each adapted template (`<!--/* @halo-contract plugin=<PluginId> surface=<s1,s2> contract=<X.Y.Z> */-->`) and style/script source (`/* @halo-contract ... */`) with the exact adopted baseline `X.Y.Z`, keeping stamp `contract` values aligned with the matrix's `Contract version`.

Run the repository's relevant checks and authorized runtime tests. Build success is not a browser/API test, and a source review cannot advance testedVersion. Reuse existing explicit authorization; only missing target choices or actions outside scope need clarification.

For core upgrades, minimum-version decisions or final acceptance, read [compatibility and acceptance decisions](references/compatibility-acceptance.md). It covers capability-gated fallbacks, optional-plugin requirements, final-build identity and precise completion claims. A request to cover all installed plugins uses the site's observed inventory, not just the shared skill index.

For Halo 2.26 → 2.27 source comparisons, read [the dated 2.27 source delta](references/halo-2.27-source-delta.md) when relevant. It records selected core/theme/plugin changes without changing a target theme's minimum requirement or test status.

## Output

Show separately: site/Halo version and observation date; installed plugin/build and enablement; selected explanation baseline and applicability; theme contract/revision; exact test combination, covered surfaces and remaining unknowns. Do not persist a global site snapshot or copy a theme matrix into shared plugin skills.
