# shiki Source

upstream: https://github.com/halo-sigs/plugin-shiki
version: 1.5.1
versionSource: upstream git tag v1.5.1 + GitHub release notes
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: shiki
haloPluginAliases: plugin-shiki, shiki
surfaces: code-dom, script-injection, color-scheme
sourceKind: github
lifecycle: active
sourceRef: v1.5.1
sourceCommit: a13a43f100d04f8739fc0b230cd3f8ef597bb0e1
documentation: https://github.com/halo-sigs/plugin-shiki/blob/a13a43f100d04f8739fc0b230cd3f8ef597bb0e1/README.md
componentDocumentation: https://github.com/halo-sigs/plugin-shiki/blob/a13a43f100d04f8739fc0b230cd3f8ef597bb0e1/shiki-code-element/README.md
releaseNotes: https://github.com/halo-sigs/plugin-shiki/releases/tag/v1.5.1
lastChecked: 2026-11-06
latestRequiresHalo: >=2.26.0
contractReference: references/contract.md
requiresHalo: >=2.26.0
requirementsEvidence: https://github.com/halo-sigs/plugin-shiki/blob/a13a43f100d04f8739fc0b230cd3f8ef597bb0e1/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/halo-sigs/plugin-shiki/blob/a13a43f100d04f8739fc0b230cd3f8ef597bb0e1/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 1.5.1
knowledgeRevision: 2026-09-22.1
contentReviewedAt: 2026-09-22
reviewScope: theme-facing contract and cited docs; selected manifest/source checks; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
