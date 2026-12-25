# restricted-reading Source

upstream: https://www.halo.run/store/apps/app-TzRqd
version: 1.10.0
versionSource: official distribution release 1.10.0 and matching store artifact metadata; official theme guide reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: restricted-reading
haloPluginAliases: restricted-reading, plugin-restricted-reading-pro, plugin-restricted-reading
surfaces: script-injection, permission
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/plugin-restricted-reading
releaseHistory: https://www.halo.run/store/apps/app-TzRqd/releases
releaseNotes: https://www.halo.run/store/apps/app-TzRqd/releases/app-release-wwcpx9aj
lastChecked: 2026-12-25
contractReference: references/contract.md
historyReference: references/history/1.9.4/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://www.halo.run/store/apps/app-TzRqd/releases/app-release-wwcpx9aj
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-TzRqd
sourceSchemaVersion: 2
latestVersion: 1.10.0
knowledgeRevision: 2026-12-25.2
contentReviewedAt: 2026-12-25
reviewScope: official 1.10.0 release metadata, Halo >=2.28.0 requirement, prior 1.9.4 distribution/runtime observations (body modal/toast hosts and dark mode class sync, pending 1.10.0 runtime re-verification) and current documentation without fixed public source
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
