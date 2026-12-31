# PluginContactForm Source

upstream: https://www.halo.run/store/apps/app-gSebd
version: 2.1.3
versionSource: official distribution release 2.1.3 and matching store artifact metadata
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
releaseNotes: https://www.halo.run/store/apps/app-gSebd/releases/app-release-rhyvw8ec
lastChecked: 2026-12-25
contractReference: contract.md
historyReference: ../2.1.2/contract.md
latestRequiresHalo: >=2.26.0
requiresHalo: >=2.26.0
requirementsEvidence: https://www.halo.run/store/apps/app-gSebd/releases/app-release-rhyvw8ec
pluginIdEvidence: https://www.halo.run/apis/api.store.halo.run/v1alpha1/applications/app-gSebd
sourceSchemaVersion: 2
latestVersion: 2.1.3
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: 2.1.3 release notes, store artifact metadata, distribution/runtime observations (10 custom elements, dual CSS vars, scripts/globals) and current form design, embedding and API guides without fixed public source
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-29 when preparing update to 2.2.0. `lastChecked` preserves the prior source-check date.
