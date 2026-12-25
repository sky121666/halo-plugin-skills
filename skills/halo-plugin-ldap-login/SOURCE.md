# plugin-ldap-login Source

upstream: https://www.halo.run/store/apps/app-vrSqF
version: 1.3.0
versionSource: official distribution release 1.3.0; official store metadata and release notes reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-ldap-login
haloPluginAliases: plugin-ldap-login, ldap-login
surfaces: auth-flow
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/store/apps/app-vrSqF
releaseHistory: https://www.halo.run/store/apps/app-vrSqF/releases
releaseNotes: https://www.halo.run/store/apps/app-vrSqF/releases/app-release-wf3uzfck
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.21.0
requiresHalo: >=2.21.0
requirementsEvidence: https://www.halo.run/store/apps/app-vrSqF/releases/app-release-wf3uzfck
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-vrSqF
sourceSchemaVersion: 2
latestVersion: 1.3.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: official release metadata and current documentation; no public fixed source or runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
