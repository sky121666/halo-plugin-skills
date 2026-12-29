# PluginContactForm Source

upstream: https://www.halo.run/store/apps/app-gSebd
version: 2.2.0
versionSource: official distribution release 2.2.0 and matching store artifact metadata
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: PluginContactForm
haloPluginAliases: PluginContactForm, plugin-contact-form, contact-form
surfaces: script-injection, rest-api, application-form, css-vars
sourceKind: official-distribution
lifecycle: active
sourceAvailability: official-docs-and-distribution
documentation: https://www.halo.run/docs/plugin-contact-form
releaseHistory: https://www.halo.run/store/apps/app-gSebd/releases
releaseNotes: https://www.halo.run/store/apps/app-gSebd/releases/app-release-7nalqi0f
lastChecked: 2026-12-29
contractReference: references/contract.md
historyReference: references/history/2.1.3/contract.md
latestRequiresHalo: >=2.28.0
requiresHalo: >=2.28.0
requirementsEvidence: https://www.halo.run/store/apps/app-gSebd/releases/app-release-7nalqi0f
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-gSebd
sourceSchemaVersion: 2
latestVersion: 2.2.0
knowledgeRevision: 2026-12-29.1
contentReviewedAt: 2026-12-29
reviewScope: 2.2.0 release notes, store artifact metadata, Halo 2.28 semantic theme colors and CSS layer adaptation, distribution/runtime observations (10 custom elements, dual CSS vars, scripts/globals) and current form design, embedding and API guides without fixed public source
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
