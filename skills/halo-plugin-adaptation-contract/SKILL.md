---
name: halo-plugin-adaptation-contract
description: Match Halo plugin skill documentation to upstream releases and installed plugin versions. Use for source audits, documentation updates, and version correspondence; use the theme contract skill for theme compatibility evidence.
---

# Halo Plugin Source and Version Routing

Maintain project-neutral plugin knowledge. A documentation refresh does not upgrade a site or certify a theme.

When an audit leads to testing a local development site, use the existing project and data. Keep the installed version and use in-place reload for development builds. Theme and plugin Upgrade is prohibited on that instance. See the [local development rules](../halo-theme-plugin-contract/references/compatibility-acceptance.md#本地开发实例).

## Select the task

- For one plugin, use [the active index](references/plugin-skill-index.md) to load only its `SOURCE.md` and `references/contract.md`. For an explicit whole-inventory audit, cover every active row and report exclusions.
- For plugins outside the active index, check [the additional release deltas](references/additional-plugin-release-deltas-2026-11.md) when their exact ID/version is covered. These focused notes do not imply a complete maintained contract or runtime support.
- For version matching or a source update, read [version ownership and selection](references/version-model.md). `SOURCE.md` `version` means the documentation baseline, not a site's installed version or a timeless latest release.
- For a target theme, use `halo-theme-plugin-contract` and the target repository's existing matrix. Adapted theme source files carry `@halo-contract` stamps (`../halo-theme-plugin-contract/scripts/scan-theme-stamps.py` scans version deltas offline). Site/runtime state and theme test records stay with their owners.
- For site inventory, use an available authorized read-only connector/API/CLI. If using Halo CLI, load `halo-cli`; never invent commands. Missing runtime access does not block an independent source audit.

## Source maintenance

Verify stable releases/tags or official distribution, the manifest's plugin ID and Halo requirement, and relevant primary docs. Separate mutable web docs from commit-pinned evidence. Follow referenced API/theme pages rather than treating a README link as a content review.

Update only authorized skill files. Advance the baseline after reviewing affected surfaces; otherwise record the newer observed release separately. Preserve version-specific historical evidence when replacing a baseline used by older installations. Keep `policy: report-only` for future unattended runs; this does not invalidate a user's explicit authorization to edit source documentation now.

For structural consistency, run `python3 scripts/check-halo-contracts.py` from this skill directory (or use its absolute path). The helper is offline/read-only and prints JSON; it does not prove upstream freshness, skill selection, runtime compatibility, or hook execution. When advancing a plugin baseline in a Git-managed skill repository, tag the verified baseline commit as `<haloPluginId>@<version>`.

## Delivery

Report plugin ID, documentation baseline, observed upstream version and check date, documentation gaps, and evidence. Include site/Halo/plugin/theme versions only when observed; use `unknown` otherwise. Keep source freshness, content review and runtime testing separate.

The active index covers accepted maintained plugins, not every Halo Store entry. Add a plugin only for an accepted maintenance need, with a real version source and primary docs. Keep explicitly excluded plugins outside the active set.
