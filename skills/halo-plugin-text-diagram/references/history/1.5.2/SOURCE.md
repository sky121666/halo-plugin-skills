# text-diagram Source

upstream: https://github.com/halo-sigs/plugin-text-diagram
version: 1.5.2
versionSource: upstream stable tag v1.5.2; fixed manifest and theme-facing source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: text-diagram
haloPluginAliases: text-diagram, plugin-text-diagram
surfaces: dom-selector, script-injection, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v1.5.2
sourceCommit: cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9
documentation: https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/README.md
releaseHistory: https://github.com/halo-sigs/plugin-text-diagram/releases
releaseNotes: https://github.com/halo-sigs/plugin-text-diagram/releases/tag/v1.5.2
lastChecked: 2026-12-25
contractReference: contract.md
latestRequiresHalo: >=2.11.0
requiresHalo: >=2.11.0
requirementsEvidence: https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-text-diagram/blob/cf6f63354bf1a8b9e49b12ed1bf8772bcfcfd0e9/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.2
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../../../../halo-plugin-adaptation-contract/references/version-model.md).

Historical source snapshot archived on 2026-12-26 when preparing update to 1.6.0. `lastChecked` preserves the prior source-check date.
