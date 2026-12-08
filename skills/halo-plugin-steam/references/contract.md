# halo-plugin-steam Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `steam` |
| Documentation baseline | `1.0.0` |
| Baseline Halo requirement | `>=2.22.1` |
| Source | `https://github.com/Tim0x0/halo-plugin-steam` |
| Evidence | Git tag `v1.0.0` at commit `7bba040`; pinned usage guide, Finder/REST reference, and release notes inspected on 2026-07-11 |
| Skill policy | `report-only` |

Canonical runtime plugin ID: `steam`. `halo-plugin-steam` is a repository/skill lookup alias.

## Theme Contract

- Route: `/steam`.
- Finder API: `steamFinder`.
- Finder methods to preserve: `getProfile()`, `getRecentGames(limit)`, `getOwnedGames(page, size)`, `getStats()`, `getBadges()`.
- REST base path: `/apis/api.steam.timxs.com/v1alpha1`.
- Public REST endpoints include `/profile`, `/games`, `/recent`, `/stats`, `/achievements/{appId}`, `/badges`, `/game-detail/{appId}`, and `/heatmap/records`.
- Fallback caveat: Finder calls can return `null` on request failure; templates must guard every block.
- External dependency caveat: Steam API key, Steam ID, public Steam profile/game privacy, proxy/CDN settings, and cache freshness can affect visible data.

## Latest Upstream Delta

- `1.0.0` adds background cache warmers for activity data and library data, with separate refresh intervals for profile/recent games and games/badges.
- Game cover handling changed: `headerImageUrl` can be `null` and should be guarded with a placeholder; `realHeaderImage` preserves the Steam-provided source when present.
- Game objects can expose `delisted` / unavailable state for region-locked, removed, or invalid games. The bundled `/steam` template renders an `不可用` badge and editor cards render an unavailable state.
- REST-facing objects now use VO classes such as `OwnedGameVO`, `RecentGameVO`, `ProfileVO`, and badge VOs to avoid exposing internal rendering fields.
- Usage docs now prefer `playtimeFormatted` in game-library examples and explicitly warn to null-check `headerImageUrl`.

## Adaptation Decision

- This shared plugin skill records the source baseline only; update target-theme contract versions in the target theme evidence after validation.
- If a theme uses custom Steam templates instead of the plugin bundled `/steam` template, audit all image, game-card, recent-game, pagination, heatmap, and failure blocks.

## Validation

- Check `/steam` with valid configuration, missing configuration, and Steam API failure fallback.
- Check null profile, empty recent games, empty library page, missing cover images, and pagination.
- Check that theme templates do not reveal Steam API keys or backend trace data.
- If raising the theme baseline, compare Finder/REST changes and run the target theme through configured, unconfigured, cache-empty, and Steam API failure states before updating the target theme contract evidence.

## Sources

- Theme usage guide (`v1.0.0`): https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/docs/usage-guide.md
- Finder and REST API reference (`v1.0.0`): https://github.com/Tim0x0/halo-plugin-steam/blob/7bba0400405c50036acd64e807b586d93188c22e/docs/steam-api-reference.md
- Release `v1.0.0`: https://github.com/Tim0x0/halo-plugin-steam/releases/tag/v1.0.0
