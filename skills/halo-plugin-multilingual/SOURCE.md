# multilingual Source

upstream: https://www.halo.run/store/apps/app-dyauyz31
version: 1.2.0
versionSource: official distribution release 1.2.0; official theme guide reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: multilingual
haloPluginAliases: multilingual, plugin-multilingual
surfaces: route, finder, availability-guard, script-injection, permission, plugin-sdk
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/plugin-multilingual/development/theme-integration
releaseHistory: https://www.halo.run/store/apps/app-dyauyz31/releases
releaseNotes: https://www.halo.run/store/apps/app-dyauyz31/releases/app-release-gyp1noz6
lastChecked: 2026-12-29
contractReference: references/contract.md
historyReference: references/history/1.1.0/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://www.halo.run/store/apps/app-dyauyz31/releases/app-release-gyp1noz6
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-dyauyz31
sourceSchemaVersion: 2
latestVersion: 1.2.0
knowledgeRevision: 2026-12-29.1
contentReviewedAt: 2026-12-29
reviewScope: official 1.2.0 release notes (plugin resource type catalog grouping and Halo MCP Server integration), store artifact metadata and official development/theme/SEO/settings/permissions/licensing docs; no public fixed source or runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
