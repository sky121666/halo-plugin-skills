# text-diagram Source

upstream: https://github.com/halo-sigs/plugin-text-diagram
version: 1.6.0
versionSource: upstream stable tag v1.6.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: text-diagram
haloPluginAliases: text-diagram, plugin-text-diagram
surfaces: dom-selector, script-injection, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v1.6.0
sourceCommit: e6c4f06890a3d01fbf2930ea1b07a45058a22f7a
documentation: https://github.com/halo-sigs/plugin-text-diagram/blob/e6c4f06890a3d01fbf2930ea1b07a45058a22f7a/README.md
releaseHistory: https://github.com/halo-sigs/plugin-text-diagram/releases
releaseNotes: https://github.com/halo-sigs/plugin-text-diagram/releases/tag/v1.6.0
lastChecked: 2026-12-26
contractReference: references/contract.md
historyReference: references/history/1.5.2/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-sigs/plugin-text-diagram/blob/e6c4f06890a3d01fbf2930ea1b07a45058a22f7a/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-text-diagram/blob/e6c4f06890a3d01fbf2930ea1b07a45058a22f7a/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.6.0
knowledgeRevision: 2026-12-26.1
contentReviewedAt: 2026-12-26
reviewScope: fixed manifest, v1.5.2..v1.6.0 diff, release notes, post/single-page content handlers, JSInjector and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
