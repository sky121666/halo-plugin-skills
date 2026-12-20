# ai-page-builder Source

upstream: https://github.com/halo-dev/plugin-ai-page-builder
version: 1.3.0
versionSource: upstream stable tag v1.3.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-page-builder
haloPluginAliases: ai-page-builder, plugin-ai-page-builder
surfaces: route, template, permission
sourceKind: github
lifecycle: active
sourceRef: v1.3.0
sourceCommit: 19e6eddcf3c1373d916dbb4905e3504a9ab0a800
documentation: https://github.com/halo-dev/plugin-ai-page-builder/blob/19e6eddcf3c1373d916dbb4905e3504a9ab0a800/README.md
releaseHistory: https://github.com/halo-dev/plugin-ai-page-builder/releases
releaseNotes: https://github.com/halo-dev/plugin-ai-page-builder/releases/tag/v1.3.0
lastChecked: 2026-12-20
contractReference: references/contract.md
historyReference: references/history/1.2.1/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://github.com/halo-dev/plugin-ai-page-builder/blob/19e6eddcf3c1373d916dbb4905e3504a9ab0a800/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-ai-page-builder/blob/19e6eddcf3c1373d916dbb4905e3504a9ab0a800/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.3.0
knowledgeRevision: 2026-12-20.1
contentReviewedAt: 2026-12-20
reviewScope: fixed manifest, v1.2.1..v1.3.0 diff, Halo 2.28 / Jackson 3 migration and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
