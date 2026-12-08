# PluginSearchWidget Source

upstream: https://github.com/halo-dev/plugin-search-widget
version: 1.7.1
versionSource: upstream git tag v1.7.1; theme adaptation versions tracked separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginSearchWidget
haloPluginAliases: PluginSearchWidget
sourceKind: github
lifecycle: active
sourceRef: v1.7.1
sourceCommit: d78a04addcdaf4e4e37634015bd09932b5389c32
documentation: https://github.com/halo-dev/plugin-search-widget/blob/d78a04addcdaf4e4e37634015bd09932b5389c32/README.md#%E4%B8%BB%E9%A2%98%E9%80%82%E9%85%8D
releaseHistory: https://github.com/halo-dev/plugin-search-widget/releases
lastChecked: 2026-09-22
contractReference: contract.md
requiresHalo: >=2.17.0
requirementsEvidence: https://github.com/halo-dev/plugin-search-widget/blob/d78a04addcdaf4e4e37634015bd09932b5389c32/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-dev/plugin-search-widget/blob/d78a04addcdaf4e4e37634015bd09932b5389c32/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.7.1
knowledgeRevision: 2026-09-22.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).
