# Technical plan: how the site is built

Scope: the tech stack for "Casas para viver" and how it fits together, so that it serves everything in `site-proposal.md`. It builds on `viz-plan.md` (toolchain, contract, design system) and departs from it only where this document says so, with the reason given. Nothing here is installed or set up yet.

Guiding test for every choice: **could one non-specialist maintainer understand it, edit content without touching code, and still build it in five years?** The built site is plain static files, so even if the toolchain is never updated again, the published site keeps working. Upgrades are only needed to keep *building* it.

---

## 1. Stack

| Layer | Choice | Why (against ease of use and maintainability) | Main alternative rejected |
|---|---|---|---|
| Framework | **SvelteKit + `@sveltejs/adapter-static`**, Svelte 5, every page pre-rendered | One tool covers narrative pages, the explorer app page and 5,872 generated parish pages. Output is plain HTML that reads without JS. Components keep figures in one place. Scoped CSS in the same file as the markup is easy to follow | **Eleventy + client islands:** simpler for prose, but the explorer, the shared map component and 2,936 parish cards would need a second, hand-wired component system. **Astro:** close second; adds a second component model (Astro + Svelte islands) for no gain here |
| Prose | **mdsvex** (Markdown files that can contain Svelte component tags) | Chapters are Markdown with `<Figure id="…" />` and `<Fact k="…" />` tags between paragraphs. Editable in the GitHub web editor | **Prose in `.svelte` files:** no extra dependency, but editing prose inside markup is error-prone. If mdsvex ever stalls, the content is plain Markdown plus two tags and migrates mechanically |
| i18n | **Plain JSON message files + a ~30-line `t()` helper**, locale taken from the URL; a check script fails the build on missing or extra keys | Two languages, a few hundred strings: nothing to compile, no config, nothing to break on upgrade. Same guarantee as a library (missing translation = failed build) | **Paraglide JS** (recorded in `viz-plan.md`): compiler step, inlang project config and its own URL-strategy layer on top of SvelteKit routing, and a breaking major release already in its history. See open decisions |
| Charts | **Svelte-rendered SVG primitives using `d3-scale`, `d3-shape`, `d3-array`** | Renders on the server like any other markup, so every chart is in the HTML with no JS, has no layout shift, and is captured identically by Playwright. Styled only by theme tokens. About ten primitives, each a readable file | **Observable Plot** (recorded in `viz-plan.md`): concise grammar, but renders in the browser; server rendering needs a DOM shim, and the custom tooltips, dot-strips with ticks and flow diagram would be hand-built anyway. See open decisions |
| Maps | **`d3-geo` + `d3-zoom` (+ `d3-selection`, `d3-transition`) + `topojson-client`**, SVG rendered by Svelte | As decided in `site-proposal.md` §3. Pre-projected EPSG:3763 TopoJSON with `geoIdentity().reflectY(true)`; no basemap | MapLibre GL (Web Mercator, WebGL, styling outside tokens), as already argued in the proposal |
| Styling | **Plain CSS + custom properties** (`src/lib/theme/tokens.css`), Svelte scoped styles, container queries | Tokens are already defined as CSS values in `viz-plan.md`; maps and charts colour themselves through classes that read tokens, so theme switching needs no JS in components | **Tailwind:** a second styling language and config to learn; the design is token-driven already |
| Fonts | **Self-hosted woff2** (Inter 400/500/600, Source Serif 4 600), latin + latin-ext subsets, committed with their OFL licences | Fonts never change; vendored files have no update cycle. Subsets made once from `notebooks/fonts/` with `pyftsubset` (fonttools, Python side) | `@fontsource` packages (viz-plan): fine, but an npm dependency for files that never change |
| Search | **No library**: a prebuilt JSON index and an accent-folding linear scan | 2,936 entries scan in well under a millisecond | Fuse.js / FlexSearch: unnecessary at this size |
| CSV parsing | **`d3-dsv`**, build time only | Same family as the other d3 modules | papaparse |
| Tests | **Playwright** (`@playwright/test`, `@axe-core/playwright`), Node's built-in `node:test` for helpers | Playwright is already the capture tool; no separate unit-test framework | Vitest/Jest: a second runner for a handful of pure functions |
| Colour checks | **culori** + the palette validator, in `npm run check` | As in `viz-plan.md` | |

**Full dependency list** (exact versions pinned, see §8). Runtime/bundled: `svelte`, `@sveltejs/kit`, `@sveltejs/adapter-static`, `@sveltejs/vite-plugin-svelte`, `vite`, `mdsvex`, `d3-geo`, `d3-zoom`, `d3-selection`, `d3-transition`, `d3-scale`, `d3-shape`, `d3-array`, `d3-dsv`, `topojson-client`. Dev only: `svelte-check`, `@playwright/test`, `@axe-core/playwright`, `culori`. Plain JavaScript with JSDoc comments, no TypeScript build step; `svelte-check` catches template errors.

---

## 2. Repository layout

`site/` becomes a standard, self-contained SvelteKit project (own `package.json`, lockfile, `node_modules`). The root `package.json` stays as it is, for pipeline tooling only (`mapshaper`, called by the notebook).

```
contract/
  schema.json               hand-written agreement between Python and the site (§3)
pipeline/  notebooks/       Python (unchanged role: writes the contract)
site/
  package.json  package-lock.json  .npmrc (save-exact=true)
  svelte.config.js  vite.config.js
  static/
    data/                   THE CONTRACT (generated by Python, committed)
    fonts/                  woff2 + licences
    og/pt.png  og/en.png    one share image per language
  content/
    pt/  porque-agora.md  as-casas.md  o-clima.md  as-pessoas.md  …  sobre.md
    en/  (same file names as pt: files are named by page id, the URL slug comes from routes.js)
    pt/indicadores/vidro-simples.md …   en/indicadores/vidro-simples.md …
  src/
    app.html                %lang% placeholder, inline theme script
    hooks.server.js         sets <html lang> per page during prerender
    lib/
      routes.js             THE ROUTE TABLE: page id → pt slug, en slug (§4)
      theme/                tokens.css, palettes.js, fonts.css (the only place identity lives)
      i18n/pt.json en.json  UI strings, figure titles/subtitles/notes/alt text
      i18n/index.js         t(), locale helpers, Intl formatters (pct, int, date)
      server/data.js        build-time loader + validator of static/data/ (cached once)
      data/contract.js      shared validation rules (used by build and check script)
      viz/                  primitives: Figure, Choropleth, HexMap, BivariateMap, Legend,
                            ZoomControls, PlaceButtons, Tooltip, Readout, RankedBars,
                            DotStrip, StackedBars, Flow, Scatter, ProfileBars, StatTile, DataTable
      figures/              one thin file per published figure + index.js registry
      ui/                   Header, AtlasMenu, Footer, LangSwitch, ThemeToggle, Search,
                            DefinitionBox, PrevNext, Kicker, Fact
    routes/
      [...path]/            one catch-all route that resolves every public URL through routes.js (§4)
      export/[id]/          bare figure at 1200×628 for captures (dev only, never built)
      search.json/          prerendered endpoint → search index
      maps/[id].svg/        prerendered endpoint → static map fallback images
      sitemap.xml/  404/
  tools/
    check-data.mjs  check-i18n.mjs  check-palette.mjs  check-build.mjs  export.mjs
  tests/
    smoke.spec.js  a11y.spec.js  visual/
```

**Rule kept from `viz-plan.md`:** a figure file is thin. It picks a data slice, a primitive and message keys. Anything visual lives in the primitive or the theme.

---

## 3. The data contract and how the handoff is validated

### How the site consumes it

- **At build time**, `src/lib/server/data.js` reads `site/static/data/` once (module-level cache), parses CSV with `d3-dsv`, validates it (below) and hands typed rows to page `load` functions. Pages get only the slice they need, so a parish page's serialised data stays at a few KB.
- **In the browser**, maps fetch `parishes.topo.json` once and keep it in a module-level promise that survives client-side navigation. Indicator values for maps come from a compact prerendered JSON per indicator (code → value, n, show, resid), generated from `parish_q1q2.csv` at build, rather than downloading the 768 KB CSV. Data URLs carry `?v=<manifest hash>` because GitHub Pages caches every file for 10 minutes and cannot be told otherwise; the hash makes a new data release visible at once.
- The contract folder is published as-is, so the CSVs double as the downloads on Dados e método.

### One schema, checked on both sides

`contract/schema.json` is hand-written and is the single agreement. It lists every file, its columns, types, allowed ranges and nullability; the units of every key in `facts.json` (`share`, `count`, `r2`…), so the site knows how to format each one; and a `contract_version` integer.

```json
{
  "contract_version": 1,
  "files": {
    "parish_q1q2.csv": {
      "key": "code", "rows": 2936,
      "columns": {
        "code": {"type": "string", "pattern": "^\\d{6}$"},
        "glass_single": {"type": "share", "nullable": true},
        "n_glass": {"type": "int", "min": 0},
        "show_glass": {"type": "bool"}
      }
    }
  },
  "facts": {"glass_single": "share", "certificates": "count", "min_n": "count"}
}
```

Checks at three points, all reading the same schema:

1. **Python, before writing** (`pipeline/contract.py`, stdlib + pandas): extends the asserts already in the notebook. A failed check writes nothing, as `viz-plan.md` requires. The pipeline also writes file MD5s and `contract_version` into `manifest.json`.
2. **`npm run check:data`** (`tools/check-data.mjs`): schema conformance plus cross-file rules that only the site cares about: TopoJSON parish codes equal the CSV codes; every indicator in the registry has its value, `n_` and `show_` columns; `show_* = true` never has `n_* < min_n`; every category code has a `pt` and `en` label; every `<Fact k>` and `{placeholder}` used in content or messages exists in `facts.json`; manifest hashes match the files (catches hand edits and half-written outputs); `contract_version` matches what the site expects.
3. **`npm run build`** calls the same validator from `data.js`, so a broken contract cannot produce a site, locally or in CI.

The schema also generates the **Dicionário de dados** table on Dados e método (definitions in pt/en sit next to each column), so the documentation cannot drift from the files.

### What the contract still needs for the proposal

Required by pages in `site-proposal.md` but not yet in `site/static/data/`:

| Addition | Needed for |
|---|---|
| `indicators.json`: registry of ready indicators (code, value/n/show/resid columns, ramp, fixed bin breaks, chapter, page slug, national value) | "Pages exist only for indicators in the contract"; fixed breaks per indicator; explorer list; home grid |
| `labels.json`: category code → `{pt, en}` | Figure slices currently carry display text (`"1 masonry (≤1960)"`, `"1919–1945"`), not codes |
| `municipios.csv`, `distritos.csv`: names and the same indicator columns aggregated | Município and Portugal ticks on every readout, tooltip and parish-card row; breadcrumbs (`dist` is a code only today) |
| `downloads/`: GPKG of parishes, name crosswalk CSV, ZIP of figure slices | Descarregar table |
| `hexgrid.csv` | Index and types pages (only once those exist) |
| `coverage` columns (certificates / dwellings) | Cobertura map (Q8) |

---

## 4. Languages, URLs and editing copy

### URL scheme

- English pages have English slugs (`/as-casas/` ↔ `/en/the-homes/`, `/freguesia/110621/` ↔ `/en/parish/110621/`), as set in `site-proposal.md` §1. The pairing lives in one file, `src/lib/routes.js`:

  ```js
  export const pages = [
    { id: 'home',          pt: '',                          en: '' },
    { id: 'as-casas',      pt: 'as-casas',                  en: 'the-homes' },
    { id: 'vidro-simples', pt: 'indicadores/vidro-simples', en: 'indicators/single-glazing', kind: 'indicator' },
    { id: 'parish',        pt: 'freguesia/:code',           en: 'parish/:code', kind: 'parish' },
    // …
  ];
  ```

- One catch-all route, `src/routes/[...path]/`, resolves every public URL against this table to `{ id, lang, params }`, loads that page's data and renders the matching layout (chapter, indicator, explorer, parish card…). Its `entries()` lists every row × both languages (parish rows × 2,936 codes; indicator rows only for indicators in the contract), so the prerenderer writes exactly the pages in the table. An unknown path is a 404.
- `href(id, lang, params)` builds every internal link from the table, with `base` applied, so a slug is never typed in a component. Renaming a slug is a one-line change.
- Content files are named by page id in both languages (`content/pt/as-casas.md`, `content/en/as-casas.md`), so twins are obvious in the file tree; the URL comes from the table, not the file name.
- `trailingSlash: 'always'`, so every page is written as `…/index.html` and works on GitHub Pages.
- In-page anchors are translated too (`#tipo-3` / `#type-3`); the anchor pairs live next to the page row.
- `<html lang="pt-PT">` or `lang="en"` set by `hooks.server.js` (`transformPageChunk` replaces `%lang%` in `app.html`). Every page carries `hreflang` alternates and a canonical URL. No browser-language redirect.
- **Language switch** is a plain link built at render time: `href(current id, other lang, current params)`. On the explorer, a small script appends the current query string (`?i=…&p=…&v=…` are language-neutral codes) so selection survives the switch.

### Where each kind of text lives

| Text | File | Who edits it |
|---|---|---|
| Chapter and indicator prose, standfirsts, kickers (frontmatter) | `site/content/{pt,en}/<slug>.md` | Anyone, in a text editor or the GitHub web editor |
| UI strings, figure titles, subtitles, notes, alt text, summary-sentence templates | `site/src/lib/i18n/{pt,en}.json`, flat keys (`fig.q2-period.title`) | Same |
| Category labels | `site/static/data/labels.json` | Pipeline (generated) |
| Numbers quoted in text | `facts.json` via `<Fact k="glass_single" />` or `{glass_single}` in messages | Pipeline; never typed by hand |
| Parish, município, distrito, source names | Data | Not translated |

A chapter file looks like this:

```markdown
---
kicker: Capítulo 2 · As casas
title: É só a idade das casas?
standfirst: Não. Dentro do mesmo período de construção …
sources: [adene_sce, ine_censos]
---
Em Portugal, <Fact k="glass_single" /> dos certificados com janelas registadas têm vidro simples …

<Figure id="q2-period" />

<details><summary>O que conta como parede sem isolamento?</summary> … </details>
```

Reading time is computed from the word count at build. Numbers and dates always go through `Intl` with the page locale (`12,3 %` / `12.3%`), including chart axes and legend edges.

**`npm run check:i18n`** fails when: a page row lacks a slug in either language, or two rows share a slug in one language; a key exists in one language only or is empty; a key used in code is missing; a `pt` content file has no `en` twin (or vice versa); twin files reference different `<Figure>` ids.

---

## 5. Component mapping

Every element of `site-proposal.md`, and how it is implemented. "SSR" = present in the pre-rendered HTML, works with JS off.

### Pages

| Page | Layout (resolved by `[...path]` from `routes.js`) | Implementation |
|---|---|---|
| Início | `HomeLayout` | Title/standfirst from content; `<Choropleth>` of the headline indicator (`any_weak` until the index exists, chosen by the registry); `<StatTile>`s from facts; TOC generated from content frontmatter + indicator registry with ramp swatches |
| Chapters 1–4, 6–9 | `ChapterLayout` loading `content/<lang>/<id>.md` | Shared `ChapterLayout`: kicker, title, standfirst, data line, prose with figures, "E na sua freguesia?" search, prev/next from the order of rows in `routes.js`. Pages 6–9 are only listed in `entries()` once their data exists |
| Indicadores overview | `IndicatorsOverview` | Seven small `<Choropleth>`s sharing one zoom state object |
| Indicator page 5.x | `IndicatorLayout` | `IndicatorLayout`: map with variant control, `<DefinitionBox>` filled from registry + messages (denominator, coverage, `min_n`), prose sections from the Markdown file, the indicator's chart, "Indicador 2 de 7" from the registry order |
| Explorar | `ExplorerLayout` | App layout at `100dvh`, own compact header. Shell is prerendered; state read from `?i&p&v` on mount and written back with SvelteKit's `replaceState`. Desktop grouped radio list / mobile `<select>` with `<optgroup>`; `Mapa | Tabela` toggle; right panel or fixed bottom panel; 96 px overview map at k ≥ 4 |
| A minha freguesia | `ParishSearchLayout` | Large search + SSR nested lists distrito → município → parish (the no-JS route to every card) |
| Ficha de freguesia | `ParishLayout`, 2,936 × 2 prerendered | All rows, residual block, by-period chart, coverage, neighbours rendered SSR. Locator map SSR as a small SVG of the parish and its neighbours, upgraded to the zoomable map after hydration. Summary sentence built from message templates by a rule function (higher/lower than município and Portugal). Neighbours computed at build with `topojson.neighbors`. "Descarregar esta freguesia" is an SSR `data:text/csv` link, so it works without JS |
| Dados e método | `DataLayout` | Content Markdown + generated downloads table (sizes read at build) + dictionary from `contract/schema.json` + coverage map. Left index is a sticky `<nav>`; on mobile a `<details>` |
| Sobre | `TextLayout` | Content Markdown |
| 404 | `src/routes/404/+page.svelte`, copied to `build/404.html` after build | Search + links; bilingual (PT with an EN line), since GitHub Pages serves one 404 file |
| `sitemap.xml`, `robots.txt` | prerendered endpoints / static | All URLs with `hreflang` pairs |

### Shared components

| Proposal element | Component | Notes |
|---|---|---|
| Header, `Atlas ▾` panel, mobile menu | `ui/Header`, `ui/AtlasMenu` | `Atlas ▾` and `Menu` are `<details>`/`<summary>` disclosures, so they open without JS; JS adds Esc-to-close and outside click. Not fixed on narrative pages |
| Footer with data version | `ui/Footer` | "Dados SCE de fev. 2026 · atualizado a 28 nov. 2026" from `manifest.json` (`sce_release`, `built`) via `Intl.DateTimeFormat` |
| Language switch | `ui/LangSwitch` | Current language bold, not a link; each label in its own `lang` |
| Theme toggle (system / light / dark) | `ui/ThemeToggle` + inline script in `app.html` | Script in `<head>` sets `data-theme` from `localStorage` (wrapped in try/catch) before first paint, so no flash. Tokens defined for `:root`, `@media (prefers-color-scheme: dark)` and `[data-theme]`. Without JS the site follows the OS; the toggle is hidden |
| Search combobox | `ui/Search` | ARIA 1.2 combobox; index fetched from `/search.json` on first focus (~150 KB, ~40 KB gzipped). Folding: `normalize('NFD')`, strip diacritics, lower-case; "União das freguesias de …" indexed by its parts; município names expand to their parishes. Without JS the box is a link to `/freguesia/` |
| Figure frame | `viz/Figure` | Title, subtitle, controls slot, legend, plot, source, sample note, links. "Ver dados": SSR `<details>` with the `<DataTable>`, which JS upgrades to an in-place swap. "Descarregar": link to the slice CSV |
| Definition box, kicker, prev/next, stat tile | `ui/DefinitionBox`, `ui/Kicker`, `ui/PrevNext`, `viz/StatTile` | Plain SSR components |
| `<details>` definitions in prose | Native HTML in Markdown | |

### Maps (`viz/Choropleth` and relatives)

| Proposal behaviour | Implementation |
|---|---|
| Zoom on one `<g>`, non-scaling strokes | `d3-zoom` on the container; transform applied to one group; `vector-effect: non-scaling-stroke` |
| Wheel/drag rules differ between narrative pages and explorer | A `mode` prop (`narrative` / `app`) sets d3-zoom's `filter` (Ctrl/⌘ + wheel on narrative pages, plain wheel in the explorer) and `touch-action` (`pan-y` + two-finger pan vs one-finger pan); one-time hints |
| Double-click zoom off, limits 1–32, extent + 10 % | `.on('dblclick.zoom', null)`, `scaleExtent`, `translateExtent` |
| Place buttons, 400 ms fly-to, reduced motion | `viz/PlaceButtons`; bounds of Lisboa/Porto/Madeira precomputed at build; duration 0 under `prefers-reduced-motion` |
| Keyboard: one tab stop, `+`/`−`/arrows/`0`/`Esc` | Key handler on the focusable container; `aria-label` and `aria-describedby` pointing at the legend |
| Madeira moved off the Algarve coast, Selvagens dropped, Azores note | Group for district codes 31/32 gets a fixed `translate` in the browser; Selvagens filtered by parish code; a frame rectangle; note line in `Figure` linking to Cobertura |
| Borders and labels by zoom level | Município and district meshes from `topojson.mesh` filtered on code prefix, toggled by `k`; labels in an unscaled layer, positions updated per frame, visibility recalculated at zoom end (greedy by dwellings, bounding-box overlap test) |
| Scale bar at k ≥ 2 | `viz/ScaleBar` (EPSG:3763 is in metres, so km is a direct division) |
| Hatched thin-data parishes | One `<pattern patternUnits="userSpaceOnUse">` whose `patternTransform` is counter-scaled at zoom end |
| Fills from fixed bins | Pipeline breaks from `indicators.json` → each path gets class `bin-0…4` / `nodata`; CSS maps classes to `--ramp-<name>-<n>` tokens. Theme change and dark mode need no map code. Indicator switch = class change + 300 ms CSS `fill` transition |
| Legend; hover a bin dims the rest | `viz/Legend`; hover sets a `data-bin` attribute on the map, CSS lowers opacity of non-matching paths |
| Tooltip (desktop) / readout (tap) | `viz/Tooltip` positioned from pointer, flips at edges; `viz/Readout` for selection; no hover-only content |
| Selection kept across "Explorar este mapa →" | Link built with `?i=…&p=…` |
| Small multiples share one zoom | A shared `$state` zoom object passed to each map; each applies the same transform |
| Bivariate with "Ver lado a lado" | `viz/BivariateMap`: 3×3 class from two columns; side-by-side = two `Choropleth`s sharing zoom |
| Hex map, circles sized by dwellings | `viz/HexMap` (hex positions from `hexgrid.csv`) and a `circles` layer whose radii are counter-scaled, both inside the same zoom component |
| Canvas safeguard | Fill drawing sits behind one internal function in `Choropleth`; switching that layer to `<canvas>` leaves outlines, selection, labels and events in SVG |
| No-JS / loading fallback | See below |

**Static map image (fallback and loading state).** The proposal asks for "the Playwright capture with the insets". This plan produces the same picture without a browser in the build: a prerendered endpoint `maps/[id].svg` renders the `Choropleth` component in its static layout (Lisbon/Porto insets, Madeira box, scale bar) with `svelte/server`'s `render()`, one file per indicator. The SVG carries its own `<style>` with light and dark values under `prefers-color-scheme`, so one file serves both themes. The figure shows it via `<img>` at the reserved aspect ratio until the interactive map is ready, and permanently when JS is off. Expected size about 150 KB gzipped per indicator, cached across pages. Playwright stays for the 1200×628 social cards (`npm run export`, local only).

### Charts

| Primitive | Proposal / viz-plan use |
|---|---|
| `RankedBars` | 20 worst parishes; income deciles |
| `DotStrip` | Distribution by period; parish-card rows (distribution drawn as one precomputed density path per indicator, not 2,936 dots, so each parish page stays small; município and Portugal ticks; ink parish dot; walls low–high range bar) |
| `StackedBars` (100 %) | Envelope solutions by period; class mix by year (Ritmo) |
| `Flow` | What-if transitions |
| `Scatter` | Overcrowding × insulation; 65+ × overheating |
| `ProfileBars` | Type profiles |
| `DataTable` | Every figure's table view; explorer `Tabela` (sortable, threshold toggle, row click selects and returns to the map) |

**Mobile variants without JS:** each chart is server-rendered at two nominal widths (680 px and 343 px layouts from the same primitive) and a container query shows the one that fits. After hydration the primitive measures its container with a `ResizeObserver` and redraws at the exact width, dropping the hidden variant. No sideways scroll except the data dictionary.

---

## 6. Build, local development and deployment

### Commands (in `site/`)

| Command | What it does |
|---|---|
| `npm ci` | Install exactly the locked versions |
| `npm run dev` | Vite dev server with hot reload. Re-running the notebook rewrites `static/data/` and the page reloads |
| `npm run check` | `check:data` + `check:i18n` + `check:palette` + `svelte-check` |
| `npm run build` | Validates the contract, prerenders everything to `site/build/`, copies `404/index.html` to `404.html`, then `check-build.mjs` (every internal link and asset resolves under the base path; page and bundle sizes within budget; no page without both language versions) |
| `npm run preview` | Serves `site/build/` locally |
| `BASE_PATH=/casasparaviver npm run build && npm run preview` | Rehearses the GitHub Pages sub-path locally |
| `npm test` | Playwright: smoke test (pages in both languages load, map hydrates, search opens a card, language switch keeps the page and query) + axe scan of one page of each type |
| `npm run test:visual` | Screenshot diffs of `/export/*` against baselines |
| `npm run export` | Social cards to `exports/png/{pt,en}/<id>.png` (gitignored) |

Expected build time: a few minutes, dominated by the 5,872 parish pages. Expected output: about 150–250 MB uncompressed, inside GitHub Pages' 1 GB site limit; `check-build.mjs` fails above a set ceiling.

### Base path

```js
// svelte.config.js (sketch)
import adapter from '@sveltejs/adapter-static';
import { mdsvex } from 'mdsvex';
export default {
  extensions: ['.svelte', '.md'],
  preprocess: [mdsvex({ extensions: ['.md'] })],
  kit: {
    adapter: adapter({ pages: 'build', assets: 'build', strict: false }),
    paths: { base: process.env.BASE_PATH ?? '', relative: false },
    prerender: { handleHttpError: 'fail', handleMissingId: 'fail' },
    trailingSlash: 'always'
  }
};
```

- Project site URL: `https://jgamboias.github.io/casasparaviver/`, so `BASE_PATH=/casasparaviver` in CI. A custom domain would set it to empty (open decision).
- Every internal link and data fetch goes through `base` from `$app/paths`; `check-build.mjs` catches any that don't.
- `paths.relative: false` makes asset URLs absolute, so the copied `404.html` works at any depth.
- `strict: false` lets the dev-only `/export/[id]` route (`prerender = false`) exist without being built or deployed.
- `prerender.handleHttpError: 'fail'` turns any broken internal link into a build failure.

### GitHub Pages via Actions (described, not set up)

Repository setting: Pages → Source: GitHub Actions. Workflow outline, `.github/workflows/pages.yml`:

```yaml
on:
  push: { branches: [main] }
  pull_request:
  workflow_dispatch:
permissions: { contents: read, pages: write, id-token: write }
concurrency: { group: pages, cancel-in-progress: true }
jobs:
  build:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: site } }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version-file: .node-version, cache: npm, cache-dependency-path: site/package-lock.json }
      - run: npm ci
      - run: npm run check
      - run: npm run build
        env: { BASE_PATH: /casasparaviver }
      - uses: actions/upload-pages-artifact@v3
        if: github.ref == 'refs/heads/main'
        with: { path: site/build }
  deploy:
    if: github.ref == 'refs/heads/main'
    needs: build
    runs-on: ubuntu-latest
    environment: { name: github-pages, url: '${{ steps.d.outputs.page_url }}' }
    steps:
      - id: d
        uses: actions/deploy-pages@v4
```

- CI never runs Python: the contract is committed, CI only validates it. Raw data never leaves the maintainer's machine.
- Pull requests and the figure dev branches get check + build (which catches broken data, missing translations, broken links), no deploy. Only `main` deploys.
- Playwright tests run locally, not in CI, to keep CI free of browser downloads and flaky screenshots.
- No `.nojekyll` needed: the Actions deploy does not run Jekyll, so `_app/` is served as is.

---

## 7. Quality

### Accessibility

- Every figure has a table view (SSR `<details>`), alt text from messages in both languages, a legend whenever colour carries meaning, and the hatch as a texture that survives `forced-colors`.
- Maps: one tab stop with the keyboard map from the proposal; the search is the keyboard route to a parish; the explorer `Tabela` is the full non-visual alternative.
- Skip link; one `h1` per page; landmarks; visible 2 px ink focus ring with offset everywhere; 44 px touch targets; motion off under `prefers-reduced-motion`; `lang` on the language-switch labels.
- Checked by axe in `npm test` (one page of each type, both languages, both themes) and by a manual keyboard pass and one screen-reader pass (VoiceOver or TalkBack) on the home page, an indicator page, the explorer and a parish card before a release.

### Performance budget (mid-range Android, fast 4G)

| Item | Budget |
|---|---|
| HTML per narrative page / parish page | ≤ 60 KB / ≤ 40 KB gzipped |
| JS on a narrative page (framework + map + charts) | ≤ 120 KB gzipped |
| CSS | ≤ 25 KB gzipped |
| Fonts | 4 woff2 files, ≤ 120 KB total; Inter 400 and Serif 600 preloaded, `font-display: swap` |
| Map data | TopoJSON 194 KB gzipped (measured), fetched once per visit; per-indicator values ≤ 30 KB gzipped |
| Largest Contentful Paint | ≤ 2.5 s; text and the static map image are in the HTML, so LCP does not wait for JS |
| Layout shift | 0: every map and chart reserves its aspect ratio |
| Map pan/zoom | Smooth on the test phone; if not, the canvas fill safeguard applies |

`check-build.mjs` enforces the file-size lines; LCP and pan smoothness are checked by hand on a real phone.

### Responsive

Breakpoints 640 / 960 / 1280 as tokens; layout by CSS grid and container queries, so figures adapt to their column, not the viewport. Every title, button and switcher label is reviewed in both languages at 343 px (`npm test` takes a screenshot of each page type at 375 px in both languages for that review).

### Without JavaScript

Works: all narrative pages, all text and charts, static map images, figure tables, parish cards (including locator map, rows and the CSV download), the browse list on `/freguesia/`, menus (`<details>`), downloads, Dados e método. Does not work, and says so in a `<noscript>` line with links to the browse list and downloads: the explorer, map zoom and selection, and type-ahead search.

### No PDF

The site generates no PDF anywhere. Downloads are CSV, GeoPackage and ZIP; exports are PNG for social posts only.

---

## 8. Maintenance

### Pinning and updates

- `save-exact=true` in `site/.npmrc`; `package-lock.json` committed; CI uses `npm ci`. Node version from `.node-version` (26 LTS) both locally and in CI.
- Few dependencies by design (15 runtime, 4 dev). Updates are manual and deliberate: `npm outdated`, update, `npm run check && npm run build && npm test && npm run test:visual`, commit. Visual diffs show exactly which figures changed.
- GitHub Dependabot **security alerts** on; no automatic version-update pull requests.
- GitHub Actions pinned to major versions (`@v4`).

### What a maintainer needs to know

1. Python writes `site/static/data/`; the site only reads it. If the build fails with a contract error, the message names the file, column and rule; fix it in the pipeline, never by hand-editing the CSV.
2. Words live in Markdown (`site/content/`) and two JSON files (`site/src/lib/i18n/`). Numbers come from `facts.json`.
3. Look and feel live in `site/src/lib/theme/` only.
4. `npm run check` before committing; `main` deploys automatically once Pages is switched on.

### Adding a figure

Following the notebook → dev branch workflow (no lab page):

1. Preview it in the notebook; the notebook writes `site/static/data/figures/<id>.csv` with category codes, and any new codes go to `labels.json`.
2. Add the file and its columns to `contract/schema.json`.
3. Add `fig.<id>.title / subtitle / note / alt` to `pt.json` and `en.json`.
4. Create `site/src/lib/figures/<id>.svelte` (data slice + primitive + message keys) and register it in `figures/index.js`.
5. Place `<Figure id="<id>" />` in both language versions of the chapter.
6. `npm run check`, look at it in `npm run dev` at desktop and 375 px in both languages and themes, `npm run test:visual -- --update` to record its baseline.

### Adding a page

- **Chapter or text page:** add `content/pt/<id>.md` and `content/en/<id>.md`, and a row `{ id, pt: '<pt slug>', en: '<en slug>' }` to `routes.js` at its place in the reading order (for prev/next and the Atlas menu).
- **Indicator page:** the pipeline adds the indicator to `indicators.json` (with its columns and breaks); add `content/{pt,en}/indicadores/<id>.md`, its row with both slugs in `routes.js`, and the indicator's messages. The route, explorer entry, home grid tile and parish-card row appear from the registry.

---

## 9. Open decisions for the owner

1. **Domain:** `jgamboias.github.io/casasparaviver/` or a custom domain. It sets the base path, canonical and `hreflang` URLs, and should be fixed before links get shared.
2. **Charts: Svelte SVG primitives (this plan) or Observable Plot (`viz-plan.md`).** This plan prefers Svelte for server-rendered, no-JS charts that match the maps.
3. **i18n: plain JSON + helper (this plan) or Paraglide (`viz-plan.md`).**
4. **Static map image: built by server-rendering the component (this plan) or a Playwright capture (`site-proposal.md` §3).** Same picture; this plan keeps browsers out of the build.
5. **Missing English text:** fail the build (this plan's default, keeps every page paired) or publish the Portuguese text under `/en/` with a notice.
6. **Analytics:** none (this plan's default) or a cookieless counter.
7. **Licence and contact** (already open in `site-proposal.md` §5): needed for the footer, Dados e método and downloads.
