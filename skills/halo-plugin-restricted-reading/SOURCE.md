# restricted-reading Source

upstream: https://www.halo.run/store/apps/app-TzRqd
version: 1.9.4
versionSource: official distribution release 1.9.4; official theme guide reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: restricted-reading
haloPluginAliases: restricted-reading, plugin-restricted-reading-pro
surfaces: script-injection, permission
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/plugin-restricted-reading
releaseHistory: https://www.halo.run/store/apps/app-TzRqd/releases
releaseNotes: https://www.halo.run/store/apps/app-TzRqd/releases/app-release-cpmg1563
lastChecked: 2026-12-13
contractReference: references/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://www.halo.run/store/apps/app-TzRqd/releases/app-release-cpmg1563
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-TzRqd
sourceSchemaVersion: 2
latestVersion: 1.9.4
knowledgeRevision: 2026-12-13.1
contentReviewedAt: 2026-12-13
reviewScope: official release metadata and current documentation; no public fixed source or runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
