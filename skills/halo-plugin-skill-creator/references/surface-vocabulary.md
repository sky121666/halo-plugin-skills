# Surface Vocabulary & Schema Reference

## Canonical `surfaces` tokens

Select only tokens that match real theme or public-frontend integration points verified in source/docs:

| Token | Meaning | Typical theme files stamped (`@halo-contract`) |
| --- | --- | --- |
| `route` | Plugin registers public routes (e.g. `/moments`, `/photos/{name}`) | `templates/*.html` |
| `template` | Theme can override full page templates (e.g. `links.html`, `bangumis.html`) | `templates/*.html` |
| `fragment` | Plugin exposes reusable Thymeleaf fragments (`plugin:<id>:modules/*`) | `templates/*.html`, `templates/modules/*.html` |
| `finder` | `@Finder` bean exposed to Thymeleaf templates | `templates/*.html` |
| `rss-finder` | Dedicated RSS aggregation Finder (e.g. `linkFeedFinder`) | `templates/*.html` |
| `rss-feed` | Public XML/RSS route or feed block | `templates/*.html` |
| `template-tag` | Halo custom tag / dialect processor (e.g. `<halo:comment>`) | `templates/*.html` |
| `availability-guard` | Requires `pluginFinder.available('<PluginId>')` before rendering entry UI | `templates/*.html` |
| `js-api` | Global JS trigger or client SDK (e.g. `SearchWidget.open()`) | `assets/*.js`, `src/*.ts`, `templates/*.html` |
| `css-vars` | Documented/verified CSS custom properties (`--halo-*`) | `assets/*.css`, `src/*.scss` |
| `color-scheme` | Responds to `dark`/`light` classes, `color-scheme-*`, or `data-color-scheme` | `assets/*.css`, `src/*.ts`, `templates/*.html` |
| `permalink` | Deep-link URL hash or query pagination contract (e.g. `#halo-comment=...`, `comment-page`) | `src/*.ts`, `assets/*.js` |
| `dom-selector` | Binds to configurable content DOM selectors (e.g. image zoom containers) | `templates/*.html`, `assets/*.js` |
| `code-dom` | Transforms or preserves `pre > code` blocks | `assets/*.css`, `assets/*.js` |
| `script-injection` | Injects scripts/styles via `TemplateHeadProcessor` or `TemplateFooterProcessor` | `templates/*.html` |
| `websocket` | Opens public frontend WebSocket channels | `assets/*.js`, `src/*.ts` |
| `reading-progress` | Tracks or displays page scroll/reading progress | `assets/*.js`, `templates/*.html` |
| `rest-api` | Anonymous/public `/apis/...` endpoints usable by client-rendered theme UI | `src/*.ts`, `assets/*.js` |
| `application-form` | Visitor self-service submission form or flow | `templates/*.html`, `src/*.ts` |
| `login-template` | Custom `login.html` / authentication page integration | `templates/login.html` |
| `auth-flow` | WebAuthn / OIDC / session redirect parameters | `templates/login.html`, `src/*.ts` |
| `permission` | Per-project or per-content visibility/authorization modes (`404`, prompt, redirect) | `templates/*.html` |
| `plugin-sdk` | Cross-plugin Java `ExtensionGetter` API, npm UI stream SDK, or FormKit setting inputs | `build.gradle`, `settings.yaml`, `src/*.ts` |

All tokens must match `^[a-z0-9]+(?:-[a-z0-9]+)*$` (comma-separated, no duplicates).

## `SOURCE.md` schema v2 checklist

- **`sourceKind: github`**:
  - Requires `sourceRef` whose `v`-stripped value equals `version` (`X.Y.Z`), plus 40-char lowercase hex `sourceCommit`.
  - `requirementsEvidence` and `pluginIdEvidence` should point to `https://github.com/<owner>/<repo>/blob/<sourceCommit>/src/main/resources/plugin.yaml` (or the actual manifest path).
  - `documentation` should point to the commit-pinned `blob/<sourceCommit>/...` doc or Finder interface (mutable external docs go in `contract.md` with a mutable caveat).
- **`sourceKind: official-distribution`** (only when no public source repository exists):
  - `upstream` points to `https://www.halo.run/store/apps/app-xxxxx`.
  - `releaseHistory` points to `https://www.halo.run/store/apps/app-xxxxx/releases`.
  - `requirementsEvidence` and `releaseNotes` point to the specific `releases/app-release-xxxxx` page.
  - Explicitly note in `reviewScope` and `contract.md` that no commit-pinned public source exists.
