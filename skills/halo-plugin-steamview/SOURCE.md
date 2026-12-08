# steamview Source

upstream: https://www.halo.run/store/apps/app-hq8t1vfs
version: 1.2.0
versionSource: Halo Store stable release 1.2.0 (app-release-dnhldbdi); linked GitHub repo lacks 1.2.0 tag (master@6b5a88c235f6 is 1.1.1)
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: steamview
haloPluginAliases: steamview, plugin-steamview, pluginsteamview, halo-plugin-steamview, SteamView
surfaces: route, template, availability-guard, css-vars, color-scheme, rest-api
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/store/apps/app-hq8t1vfs
releaseHistory: https://www.halo.run/store/apps/app-hq8t1vfs/releases
releaseNotes: https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-dnhldbdi
lastChecked: 2026-12-08
contractReference: references/contract.md
latestRequiresHalo: >=2.27.0
requiresHalo: >=2.27.0
requirementsEvidence: https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-dnhldbdi
pluginIdEvidence: https://github.com/sailtrack410/plugin-steamview/blob/6b5a88c235f6258d933a425ff6460c63304ca308/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.2.0
knowledgeRevision: 2026-12-08.1
contentReviewedAt: 2026-12-08
reviewScope: official Halo Store 1.2.0 release notes plus reference GitHub 1.1.1 source (6b5a88c235f6); no fixed 1.2.0 source or runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
