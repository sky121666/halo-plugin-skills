# Halo 核心版本适配契约来源

product: Halo
edition: community
version: 2.28.2
latestVersion: 2.28.2
sourceKind: github
lifecycle: active
policy: report-only
auditScope: halo-core
requiresHalo: not-applicable
upstream: https://github.com/halo-dev/halo
sourceRef: v2.28.2
sourceCommit: ee52cd97d6c9ed4f012c2e9d6300acb32dcd84c3
releaseHistory: https://github.com/halo-dev/halo/releases
releaseNotes: https://github.com/halo-dev/halo/releases/tag/v2.28.2
releaseUrl: https://github.com/halo-dev/halo/releases/tag/v2.28.2
officialReleasePage: https://releases.halo.run/
documentation: https://docs.halo.run/guide/install
commerceDocumentation: https://docs.halo.run/developer-guide/shop/theme/
requirementsEvidence: https://docs.halo.run/guide/prepare
apiChangelog: https://docs.halo.run/developer-guide/plugin/api-changelog
cliUpstream: https://github.com/halo-dev/cli
cliSkills: https://github.com/halo-dev/cli/tree/main/skills
mcpUpstream: https://github.com/halo-dev/plugin-mcp-server
mcpDocumentation: https://github.com/halo-dev/plugin-mcp-server#halo-mcp-server
mcpMinimumHalo: 2.28.0
capabilityOwnership: official-mcp-and-cli-for-runtime-operations
officialToolsGuide: references/official-tools.md
runtimeRequirements: JRE 21 for Halo 2.21 and newer
supportedDeployments: docker-compose,docker,podman,helm,jar,systemd,1panel,bt-panel
contractReference: references/contract.md
sourceDeltaReference: references/halo-2.28-source-delta.md
lastChecked: 2026-12-30
contentReviewedAt: 2026-12-30
knowledgeRevision: 2026-12-30.1
reviewScope: v2.28.2 security release notes and v2.28.1..v2.28.2 source delta (tracker script attribute escaping, preview snapshot authorization, SSRF IPv4-embedded IPv6 & open redirect hardening, Reka UI 2.13.1, FormKit fixes, updated bundled plugin presets), official release page, installation/upgrade docs, plugin API changelog, and Halo Commerce Edition 2.28.2 storefront docs entrypoint
historyReference: references/history/2.28.1/contract.md
verificationBoundary: static-source-only; no live Halo core upgrade, deployment, backup or rollback was executed
