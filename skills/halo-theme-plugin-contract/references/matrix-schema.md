# Theme plugin contract and test evidence

This is a local evidence model, not an official Codex schema. Adapt the repository's existing format; do not create a second source of truth.

## Durable implementation matrix

| Field | Meaning |
| --- | --- |
| Plugin | Canonical manifest ID; document aliases separately. |
| Surface | Route, list/detail page, widget, Finder/API, fragment or DOM integration. |
| Theme revision | Commit/build identifier for implemented code; if dirty, record a content/diff identity rather than claiming the clean commit was tested. |
| Contract version | Plugin version whose interface this implementation adopts, not the latest known release. |
| Tested version | Summary of a linked passing test record; it may equal, precede or follow another tested version. A numerically higher version is not automatically compatible. |
| Status | `confirmed` for source/code-supported implementation, `compatible-tested` for the referenced tested combination, `inferred`, `unconfirmed`, `not-adapted` or `not-applicable`. State this meaning when importing legacy statuses. |
| Evidence | Repository-relative code/docs/test-record reference and known limits. |

Use the existing table if it expresses these concepts. A compact representation:

```md
| Plugin | Surface | Theme revision | Contract version | Tested version | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
```

`confirmed` alone is not a live-site certification. Split rows when list/detail/widget/API surfaces have independent contracts. A documentation revision does not change contractVersion without an implementation reason.

## Runtime inventory (owned by the site)

Reuse an existing site inventory and link its observation rather than maintaining another copy in every theme. Record site/environment identifier, observation time, Halo version, plugin ID/version, enablement and evidence source. For custom builds capture a commit/artifact hash. Active theme identity/revision must also be observed for claims about that site. Keep secrets and credentials out of records.

Unknown is a valid value; do not substitute SOURCE.md baseline or a package download version for installed state. A remote source audit needs no site inventory.

## Test record (owned by the theme or its verification system)

Each runtime result identifies:

- Test ID and time; site/environment and inventory observation reference.
- Halo core version; plugin ID/version and artifact identity when customized.
- Theme name/version plus code/build identity, including dirty changes if present.
- Relevant configuration/capabilities, enabled/disabled state and browser when material.
- Surfaces and scenarios executed, result, command/log/screenshot evidence and exclusions.

Do not store only `testedVersion = X`. Keep the existing project's record format if it preserves this combination; link from the matrix. Only a passing record for the matching combination/surface supports `compatible-tested`; changed code/runtime/configuration requires re-evaluation. Missing historical context stays unknown rather than being retroactively invented.

## Derived comparison view

A report can join site inventory, shared SOURCE.md and the theme matrix by canonical plugin ID:

```md
| Site / observed at | Halo core | Plugin / enabled | Installed build | Explanation baseline / applicability | Theme contract / revision | Test record | Action |
| --- | --- | --- | --- | --- | --- | --- | --- |
```

This is a view, not a new manually maintained version database. Read observed latest version/date from SOURCE.md for upgrade questions only. Do not set a theme contract to `latest`.

## Source file contract stamps (@halo-contract)

When creating or updating theme templates, stylesheets or scripts that integrate a Halo plugin, automatically add or update a `@halo-contract` source stamp at the top of the file (or immediately above the adapted block), unless the target repository explicitly prohibits comments. The theme matrix remains authoritative for tested combinations and runtime evidence; stamps attach exact baseline provenance directly to source files so agents can locate affected files and compute `oldContract → newBaseline` upgrades deterministically.

Use zero-leakage comment formats:

- **Thymeleaf HTML templates** (parser-level comment — stripped 100% by Halo's Thymeleaf engine at render time, emitting zero bytes to public HTML):

```html
<!--/* @halo-contract plugin=PluginCommentWidget surface=template-tag,css-vars contract=3.5.0 */-->
```

- **CSS / SCSS / JS / TS source files** (stripped by standard minifiers/bundlers):

```css
/* @halo-contract plugin=PluginCommentWidget surface=css-vars,color-scheme contract=3.5.0 */
```

Field rules:

- `plugin`: Canonical `haloPluginId` from `SOURCE.md` (for example `PluginCommentWidget`, `plugin-docsme`, `equipment`), never a repository slug alias.
- `surface`: Comma-separated tokens matching the surfaces adapted in that file (matching `SOURCE.md` `surfaces`, or `custom:<token>` for a theme-specific extension).
- `contract`: Exact adopted plugin contract baseline `X.Y.Z`. Never write `latest`, version ranges, or mutable `testedVersion` / installed site values.
- A file integrating multiple plugins uses one `@halo-contract` line per plugin.

Run `python3 scripts/scan-theme-stamps.py --theme-dir <theme-root>` from `halo-theme-plugin-contract` to validate stamp syntax, check canonical IDs and surface tokens against `SOURCE.md`, and list `contract < baseline` upgrade candidates.
