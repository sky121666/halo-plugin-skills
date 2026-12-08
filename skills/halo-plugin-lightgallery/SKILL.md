---
name: halo-plugin-lightgallery
description: "Halo LightGallery plugin contract: image zoom injection, DOM selectors and theme compatibility."
---

# Halo PluginLightGallery Adaptation

Read [SOURCE.md](SOURCE.md) for identity, explanation baseline, observed upstream version and review dates, then [the contract](references/contract.md) for the relevant surface.

For an installed or target version, follow [version selection](../halo-plugin-adaptation-contract/references/version-model.md). Use exact-version evidence/history when it differs from the explanation baseline; never label a baseline as installed, latest forever, or runtime-tested.

For source maintenance, verify the relevant primary docs, manifest and release changes before updating SOURCE.md and the contract. Keep future unattended maintenance report-only; follow the current user's authorization for edits. For theme compatibility, use `halo-theme-plugin-contract` and keep its matrix and test evidence in the target repository. When writing or updating theme files for `PluginLightGallery`, stamp each adapted template (`<!--/* @halo-contract ... */-->`) or CSS/JS source (`/* @halo-contract ... */`) with `plugin=PluginLightGallery surface=<used-surfaces> contract=<adopted-X.Y.Z>` per [source stamps](../halo-theme-plugin-contract/references/matrix-schema.md#source-file-contract-stamps-halo-contract).

Report source/document status separately from site and theme status. Read only evidence needed for the requested surface; the contract is a focused guide, not an exhaustive API manual.

## Plugin-specific boundaries

- Do not mark a plugin version adapted only because it is present in a target project inventory or exists upstream.
- This plugin is mostly automatic, but theme DOM structure and image wrappers can still block gallery binding.
