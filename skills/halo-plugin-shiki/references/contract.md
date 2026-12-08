# plugin-shiki Contract

Explanation metadata and version applicability are recorded in [SOURCE.md](../SOURCE.md). Review scope is static source/documentation, not installed or theme-tested status.

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `shiki` |
| Documentation baseline | `1.5.2` |
| Baseline Halo requirement | `>=2.26.0` |
| Source | `https://github.com/halo-sigs/plugin-shiki` |
| Evidence | Git tag `v1.5.2` at commit `e55db72bf60c97338c97704dcf704cb4200f116f`; manifest, release notes and `v1.5.1...v1.5.2` diff checked on 2026-12-08; target-theme runtime not tested |
| Skill policy | `report-only` |

Canonical runtime plugin ID: `shiki`. `plugin-shiki` is a repository/skill lookup alias.

## Theme Contract

- Primary behavior: code blocks in articles/pages can be highlighted without active theme integration.
- Settings that affect theme compatibility: theme-side rendering toggle, extra render path rules, excluded languages, simple/Mac UI style, light/dark themes.
- Content scope can include articles, pages, moments, Docsme pages, or other paths when configured.
- Language caveat: excluded languages keep the original `pre > code` structure for other JavaScript libraries/plugins.
- Line-mark comment annotations (`[!code highlight]`, `[!code highlight:n]`, `[!code warning]`, `[!code error]`, `[!code focus]`, `[!code focus:n]`, `[!code --]`, `[!code ++]`, `[!code fold:start]` / `[!code fold:end]`) must use each language's native comment syntax and are stripped from rendered code lines.

## Latest Upstream Delta (1.5.1 → 1.5.2)

- **Engine & Custom Element**: Upgrades `shiki` to `4.6.0`, `@halo-dev/shiki-code-element` to `1.4.4`, and frontend build dependencies (Vue `3.5.44`, Vite `8.3.5`, UnoCSS `66.11.0`). Minimum Halo requirement remains `>=2.26.0`.
- **Source & Docs Relocation**: Frontend packages moved under `packages/` (`packages/shiki-code-element/README.md`), and the README line-mark syntax table was rewritten for multi-language comment styles (`#38`, `#39`). No breaking change to theme-side DOM hooks or excluded-language `pre > code` fallback.
- Previous `1.5.1` (removal of Oniguruma WASM runtime on theme side) is preserved at [1.5.1 snapshot](history/1.5.1/contract.md).

## Validation

- Check normal code blocks, unknown languages, excluded languages, long lines, line highlighting/warning/error/focus/diff/folding markers, and copy/overflow behavior.
- Check light and dark mode themes across simple and Mac variants.
- Check non-article render paths only when Shiki extra render rules include those paths.

## Sources

- Plugin usage and line-mark guide (`v1.5.2`): https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/README.md
- `@halo-dev/shiki-code-element` (`1.4.4`) API: https://github.com/halo-sigs/plugin-shiki/blob/e55db72bf60c97338c97704dcf704cb4200f116f/packages/shiki-code-element/README.md#api
- Release `v1.5.2`: https://github.com/halo-sigs/plugin-shiki/releases/tag/v1.5.2
- Diff `v1.5.1...v1.5.2`: https://github.com/halo-sigs/plugin-shiki/compare/v1.5.1...v1.5.2
