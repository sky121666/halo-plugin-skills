# maintenance Source

upstream: https://github.com/chengzhongxue/plugin-maintenance
version: 1.1.0
versionSource: upstream stable tag 1.1.0; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: maintenance
haloPluginAliases: maintenance, plugin-maintenance
surfaces: route, template
sourceKind: github
lifecycle: active
sourceRef: 1.1.0
sourceCommit: 38ceb3af4ff07348c075f555490074ded2f43cd8
documentation: https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/README.md
releaseHistory: https://github.com/chengzhongxue/plugin-maintenance/releases
releaseNotes: https://github.com/chengzhongxue/plugin-maintenance/releases/tag/1.1.0
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.22.10
requiresHalo: >=2.22.10
requirementsEvidence: https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/chengzhongxue/plugin-maintenance/blob/38ceb3af4ff07348c075f555490074ded2f43cd8/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.1.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
