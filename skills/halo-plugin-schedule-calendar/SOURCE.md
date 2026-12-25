# schedule-calendar Source

upstream: https://github.com/hyrchen/halo-plugin-schedule-calendar
version: 3.6.0
versionSource: upstream stable tag v3.6.0; fixed manifest, SchedulePageRouter, ScheduleCalendarFinder, templates and editor card source reviewed separately
tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$
policy: report-only
auditScope: halo-plugin
haloPluginId: schedule-calendar
haloPluginAliases: schedule-calendar, halo-plugin-schedule-calendar
surfaces: route, template, finder, availability-guard, rest-api
sourceKind: github
lifecycle: active
sourceRef: v3.6.0
sourceCommit: b0c16eea53fd852cc1da20a11ae17b9775491f74
documentation: https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/README.md
releaseHistory: https://github.com/hyrchen/halo-plugin-schedule-calendar/releases
releaseNotes: https://github.com/hyrchen/halo-plugin-schedule-calendar/releases/tag/v3.6.0
lastChecked: 2026-12-25
contractReference: references/contract.md
latestRequiresHalo: >=2.28.1
requiresHalo: >=2.28.1
requirementsEvidence: https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/src/main/resources/plugin.yaml
pluginIdEvidence: https://github.com/hyrchen/halo-plugin-schedule-calendar/blob/b0c16eea53fd852cc1da20a11ae17b9775491f74/src/main/resources/plugin.yaml
sourceSchemaVersion: 2
latestVersion: 3.6.0
knowledgeRevision: 2026-12-25.1
contentReviewedAt: 2026-12-25
reviewScope: fixed manifest, README, v3.5.0/v3.6.0 release notes, router, finder, templates, REST controllers and editor card extension; no runtime tests
applicability: exact-baseline-only

`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).
