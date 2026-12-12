# PluginUmami Source

upstream: https://github.com/halo-sigs/plugin-umami
version: 1.5.0
versionSource: upstream stable tag v1.5.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginUmami
haloPluginAliases: PluginUmami, plugin-umami
surfaces: script-injection, availability-guard
sourceKind: github
lifecycle: active
sourceRef: v1.5.0
sourceCommit: 196a36de74da490436fec7e09edef65f47d6f4d2
documentation: https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/README.md
releaseHistory: https://github.com/halo-sigs/plugin-umami/releases
releaseNotes: https://github.com/halo-sigs/plugin-umami/releases/tag/v1.5.0
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.20.11
requiresHalo: >=2.20.11
requirementsEvidence: https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-umami/blob/196a36de74da490436fec7e09edef65f47d6f4d2/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.0
knowledgeRevision: 2026-12-12.1
contentReviewedAt: 2026-12-08
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
