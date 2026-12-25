# plugin-social-login Source

upstream: https://www.halo.run/store/apps/app-IXZkJ
version: 1.7.0
versionSource: Halo Store stable release 1.7.0 (app-release-dbseugob) and matching store artifact metadata; official mutable docs reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: plugin-social-login
haloPluginAliases: plugin-social-login, social-login
surfaces: login-template, auth-flow
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/plugin-social-login
releaseHistory: https://www.halo.run/store/apps/app-IXZkJ/releases
releaseNotes: https://www.halo.run/store/apps/app-IXZkJ/releases/app-release-dbseugob
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.23.0
requiresHalo: >=2.23.0
requirementsEvidence: https://www.halo.run/store/apps/app-IXZkJ/releases/app-release-dbseugob
pluginIdEvidence: https://www.halo.run/store/apps/app-IXZkJ/releases/app-release-dbseugob
sourceSchemaVersion: 2
latestVersion: 1.7.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: official store release 1.7.0 metadata and current mutable documentation; no public fixed source or runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
