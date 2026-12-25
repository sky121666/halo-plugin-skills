# ai-assistant Source

upstream: https://www.halo.run/store/apps/app-riNgb
version: 3.1.0
versionSource: official distribution release 3.1.0; official theme guide reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: ai-assistant
haloPluginAliases: ai-assistant, plugin-ai-assistant
surfaces: script-injection
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/ai-assistant
releaseHistory: https://www.halo.run/store/apps/app-riNgb/releases
releaseNotes: https://www.halo.run/store/apps/app-riNgb/releases/app-release-6orwsoce
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://www.halo.run/store/apps/app-riNgb/releases/app-release-6orwsoce
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-riNgb
sourceSchemaVersion: 2
latestVersion: 3.1.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: official 3.1.0 release metadata, distribution/runtime observations (rag-ui, ai-summary-widget, --halo-asw-* vars, Halo 2.28.1 + ai-foundation 1.5.0 startup blocker) and current documentation without fixed public source
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
