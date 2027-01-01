# seo-tools Source

upstream: https://www.halo.run/store/apps/app-FNGbT
version: 1.12.1
versionSource: official distribution release 1.12.1 and matching store artifact metadata; official theme guide reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: seo-tools
haloPluginAliases: seo-tools, plugin-seo-tools
surfaces: availability-guard, script-injection
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/plugin-seo-tools
releaseHistory: https://www.halo.run/store/apps/app-FNGbT/releases
releaseNotes: https://www.halo.run/store/apps/app-FNGbT/releases/app-release-zrh0oir9
lastChecked: 2027-01-01
contractReference: references/contract.md
historyReference: references/history/1.12.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://www.halo.run/store/apps/app-FNGbT/releases/app-release-zrh0oir9
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-FNGbT
sourceSchemaVersion: 2
latestVersion: 1.12.1
knowledgeRevision: 2027-01-01.1
contentReviewedAt: 2027-01-01
reviewScope: official release 1.12.1 notes, store artifact metadata and current documentation; no public fixed source or runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
