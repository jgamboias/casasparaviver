# Visualization plan: how to build the site's figures

Scope: how the figures are made. That covers the toolchain, the workflow for developing, checking and redoing them, how they reach the site and LinkedIn, and the design system that keeps them looking professional. It doesn't cover which numbers they show (`plan.md`) or the content of each spread (`can-we-fix-our-homes.md`).

## Decisions taken

| Topic | Decision |
|---|---|
| Name | **Casas para viver** |
| Hosting | **Not set up.** No GitHub Pages and no deploy workflow until you decide otherwise |
| Languages | **Portuguese by default** (site root), **English** under `/en/`; switch on every page |
| Data in repo | Processed data committed (`site/static/data/`); raw downloads not (`/data/` is gitignored, re-created by `scripts/download_data.sh`) |
| Identity | Provisional wordmark, fonts and palettes defined below, all in one theme folder so they can be swapped later without touching figures |
| Node | 26.13.1 LTS installed at `~/.local/lib/nodejs/current` (official tarball, SHA-256 verified); repo pins `.node-version` = 26 |

## The core decision

**Figures are web components from the start. Every other format is a capture of the same component.**

```
Python pipeline ──► data contract (files) ──► Svelte figure components ──┬─► website (interactive, pt + en)
 (analysis only)     CSV, TopoJSON,             one component per figure └─► PNG 1200×628 (LinkedIn, pt + en) ← Playwright
                     facts.json, labels.json
```

- **Python does the analysis only.** It never draws a published figure. Quick matplotlib plots stay in notebooks, for the analyst's own diagnosis.
- **One renderer for everything,** so the site and the social cards are the same SVG and there's nothing to keep in sync.
- **Embarriados does the same:** their site renders maps and charts in the browser (Vue + OpenLayers + chroma.js + ApexCharts) from open data files.

## Toolchain

| Layer | Choice | Why |
|---|---|---|
| Site framework | **SvelteKit + `adapter-static`**, every page pre-rendered | Real static HTML (fast, indexable, readable without JS); components for figures; app routing for parish search and parish cards. Very active (release 25 Nov 2026) |
| i18n | **Paraglide JS** (inlang; the official `sv add paraglide` add-on) | Compiled, type-safe messages; URL-based locale, so both languages pre-render to static pages; missing translations fail the build |
| Charts | **Observable Plot** wrapped in a Svelte `<PlotFigure>` | Concise grammar, SVG output, fully restylable through the theme. Active (v0.6.19, 5 Nov 2026). Gets the locale for number formatting |
| Maps | **d3-geo paths rendered by Svelte**, from pre-projected EPSG:3763 TopoJSON (`geoIdentity().reflectY(true)`) | Insets, hatched small-sample parishes, hover and click to a parish card, animated fill on indicator switch. 3,092 paths is light for SVG. No basemap tiles, so no MapLibre or OpenLayers |
| Geometry prep | **mapshaper** (npm CLI) | Dissolve BGRI subsections to 2013 parishes, simplify keeping shared borders, quantise; target under 1 MB |
| Colour | **culori** + the dataviz palette validator, run by `npm run check` | Ramps generated in OKLCH and checked, not eyeballed |
| Captures and tests | **Playwright** | Social PNGs in both languages, and visual regression tests |
| Analysis | Python venv: pandas, geopandas, pyogrio, pyarrow | Writes the data contract. *Still to install* |

Rejected options: Observable Framework (repo quiet since May 2026, weaker for app pages), Plotly or Altair exports (generic dashboard look), and matplotlib for publication.

## Repo layout

```
pipeline/                 Python: raw → analysis → data contract
site/
  static/data/            the contract (generated, COMMITTED)
    parishes.topo.json      2013 parishes, EPSG:3763, simplified
    hexgrid.csv             parish → hex (q, r) for the tile map
    parish_indicators.csv   one row per parish: every indicator, its n, its show flag
    figures/<id>.csv        small per-figure slices
    facts.json              every number quoted in text, with its definition
    labels.json             category codes → {pt, en} display labels
    manifest.json           data version, build date, source file hashes
  messages/pt.json, en.json UI strings + figure titles/subtitles/notes (Paraglide)
  src/lib/theme/          tokens.css, palettes.js, fonts — the only place identity lives
  src/lib/viz/            primitives (see below)
  src/lib/figures/        one thin file per published figure
  src/routes/             pages (pt at /, en at /en/): atlas chapters, explorer,
                          freguesia/[code], tipos, dados
  src/routes/export/[id]/ bare figure at a fixed size, for captures (not deployed)
tools/export.mjs          Playwright: figures → exports/png/{pt,en}/<id>.png
tests/visual/             Playwright screenshot diffs
```

**Rule: a figure file is thin.** It picks a data slice, a primitive and message keys for its text. Anything visual lives in the primitive or the theme.

## The data contract

- **Flat files with stable column names,** one row per parish. Each indicator has its value, its denominator `n_<ind>` and its display flag `show_<ind>`. The pipeline decides what is hidden; the front end obeys.
- **Data files carry codes, not prose.** Categories are codes (`wall_uninsulated`, `period_1946_1960`, `type_3`); `labels.json` maps each code to `{pt, en}`. SCE source labels (Portuguese) are kept as the `pt` value, with an English translation added once.
- **`facts.json`** holds every number quoted in prose. Message strings reference facts by key (`{share}` in "{share} das freguesias…"), so neither language carries a hand-typed number.
- **Pipeline checks before writing:** shares between 0 and 1, denominators at least 1, the expected parish code set, every code present in `labels.json` in both languages. A failed check writes nothing.
- **Size budget:** the committed contract stays under about 20 MB. Raw files never enter the repo.

## Languages

- **URLs:** Portuguese at `/` (`/freguesia/110621/`), English at `/en/` (`/en/freguesia/110621/`). The switch keeps the same page. `hreflang` alternates and `<html lang="pt-PT">` / `lang="en"` on every page. No auto-redirect by browser language (it can't be done cleanly on static hosting, and it annoys people sharing links); at most a dismissible hint.
- **What gets translated:** UI strings, figure titles, subtitles, notes and alt text (Paraglide messages); category labels (`labels.json`); chapter prose (one Markdown file per chapter per language, e.g. `content/pt/01-introducao.md` and `content/en/01-introduction.md`).
- **What doesn't:** parish, município and distrito names, and source names (ADENE, INE).
- **Numbers and dates** always go through `Intl` with the page locale. pt-PT writes `12,3 %`, `1 234 567` and `fev. 2026`; en writes `12.3%`, `1,234,567` and `Feb 2026`. Plot axes and legends receive the same formatter, never a default `d3.format`.
- **Text length:** Portuguese runs about 15–25% longer than English. Titles are checked in both languages at mobile width.
- **Social cards** are exported once per language.

## Build output

- `adapter-static`: the site builds to plain static files in `site/build/`, viewable locally with `npm run preview`. No hosting or deploy workflow is set up.

## Workflow: develop, check, redo

| Step | Command | What happens |
|---|---|---|
| Develop | `npm run dev` | Hot reload. Editing a figure, message or theme token updates the page in under a second; re-running a pipeline step rewrites `static/data/` and the page reloads |
| Check regressions | `npm run test:visual` | Screenshots of every `/export/*` compared with baselines; a theme edit shows exactly which figures changed |
| Check colour and i18n | `npm run check` | Palette validator for light and dark; no missing message keys or labels in either language |
| Redo everything | `make all` | Pipeline → contract → build → social exports |
| Export | `npm run export` | `exports/png/{pt,en}/<id>.png` at 1200×628 @2x (gitignored) |

## Design system (provisional identity)

Everything below lives in `src/lib/theme/`. Replacing the identity later means editing that folder and re-running `npm run check` and the visual tests; no figure file changes.

### Wordmark (no logo)

"Casas para viver" set in the title serif, semibold, in primary ink, with a small "Atlas" or "Atlas da habitação e do clima" line in the sans in secondary ink. Text only, so it's trivially replaceable.

### Type

Both faces are open-licence, self-hosted through `@fontsource` and have full Portuguese diacritics.

| Role | Face | Use |
|---|---|---|
| Titles and wordmark | **Source Serif 4** (600) | page titles, figure titles (statements, not variable names) |
| Text, labels, UI | **Inter** (400 / 500 / 600) | body, subtitles, axes, legends, tooltips; `tabular-nums` on axes and tables |

Scale (rem): display 2.5 · h1 2 · h2 1.5 · figure title 1.25 · body 1.0625 · subtitle 0.9375 · label 0.8125 · source 0.75.

### Surfaces and ink

| Role | Light | Dark |
|---|---|---|
| Paper (page and chart surface) | `#f5f5f0` | `#171816` |
| Primary ink | `#1c1c1a` | `#ecece6` |
| Secondary ink (subtitles, axes, legends) | `#5f5f58` | `#a3a39b` |
| Gridline (hairline, solid) | `#e3e3dc` | `#2c2d2a` |
| Baseline / axis | `#c4c4bc` | `#4a4b47` |
| Parish border | `#ffffff` 0.4 px | `#171816` 0.4 px |
| District border | `#8f8f88` 0.8 px | `#6c6d67` 0.8 px |
| No data / below threshold | `#e2e2dc` + 45° hatch `#b9b9b2` | `#2a2b28` + hatch `#4d4e4a` |

Dark mode is its own set of values, not an automatic inversion. It follows the OS by default and has a toggle that wins both ways.

### Palettes

Generated in OKLCH and validated with the dataviz validator against *these* surfaces (`#f5f5f0`, `#171816`), not the validator defaults.

| Palette | Light (low → high) | Dark (low → high) | Used for |
|---|---|---|---|
| **Winter** (one cold hue) | `#d8ebfb` `#a2bfda` `#7094ba` `#406b9b` `#10427b` | `#163045` `#2d5471` `#457b9f` `#5ea4cf` `#7bcfff` | walls, glazing, I3, winter chapters |
| **Summer** (one warm hue) | `#ffe7cc` `#eebc92` `#db9061` `#c66335` `#af2f09` | `#53230a` `#7f431b` `#ac672c` `#da8e3d` `#ffbb69` | roofs, overheating, what-if |
| **Bivariate 3×3** (insulation deficit × income) | row high income: `#e6e4dc` `#ddb596` `#d0854c` · mid: `#a0b9c9` `#988c91` `#8a605b` · low income: `#5a8fb5` `#566387` `#4a3a5c` | to derive on the spike | people chapters |
| **Types** (categorical, fixed order) | `#257de0` `#f47230` `#00b894` `#f2a600` `#ee7fac` `#008a17` `#6a4ce2` `#ec4647` | `#338ced` `#e76624` `#00a888` `#d28e05` `#e24d8b` `#0aac23` `#9887ef` `#eb6263` | the 6–8 parish types; a type keeps its colour on every page and in both languages |

Validation results:

- **Winter and summer ramps:** all five steps are used on maps, where the lightest step may fade toward the paper. For discrete marks (bars, dots) only steps 3–5 in light and 2–5 in dark are used; those subsets **pass** every ordinal check (monotone lightness, step gaps, single hue, at least 2:1 against the surface). The full light ramps fail only the light-end 2:1 check, which by design applies to marks, not map fills.
- **Types:** **pass** in light and dark on adjacent pairs (worst colour-blind ΔE 11.8 light / 10.1 dark; normal vision 20.5 / 21.1). Four light slots are below 3:1 contrast on the paper, which the validator reports as a warning; the fix is visible labels or the table view. **On a map every type is next to every other**, and only three of these colours stay distinguishable in all pairs. So the types map must not rely on colour alone. Each hex carries the type number, a hover label and the legend, and each type also gets its own small map with only that type highlighted. Embarriados shows one map per type too.
- **Bivariate:** the closest pair of the nine cells is ΔE 9.1 in normal vision. That's typical of 3×3 schemes but below the categorical floor, so the bivariate map always ships with its 3×3 legend, a hover tooltip naming both classes, and the option to view the two variables as side-by-side maps. Re-check on the spike, and derive the dark variant there.

Colours carry no status meaning (no red/green "good/bad"). Insulation deficit is "more = darker", never a traffic light.

### Figure frame (`<Figure>`)

Every figure gets the same frame:

1. A statement title.
2. A subtitle defining the measure and its denominator.
3. The plot.
4. The legend, placed above the plot for maps.
5. A source line ("ADENE, SCE, certificados válidos, fev. 2026 · INE, Censos 2021").
6. A small-sample note.
7. Links: "ver dados" / "see data" (table toggle), "descarregar" / "download" (the figure's CSV slice).

### Marks and maps

- Hairline solid grids, no chart borders, thin marks, 2 px gaps between bars, and direct labels on only the 1–3 items the text mentions.
- Lisbon and Porto insets at the same scale on every national map. Madeira appears as an inset if it's in scope.
- No basemap and no north arrow; a scale bar appears only on insets.
- Annotations (callouts to the places named in the text) come from `facts.json` coordinates, so they follow the data and the language.
- **Accessibility:** every figure has a table view, generated alt text in both languages, a legend whenever colour carries meaning, and a texture fallback (forced-colours mode).

## Primitives

| Primitive | Used for |
|---|---|
| `Choropleth` (+ `Inset`, hatching, hover, highlight) | indicator maps, zone maps, coverage map |
| `HexMap` (parish tile map) | composite index, types (with type numbers) |
| `BivariateMap` + 3×3 legend | insulation × income, exposure |
| `RankedBars` | the 20 worst parishes, income deciles |
| `DotStrip` / beeswarm | distributions by construction period or zone |
| `StackedBars` (100%) | envelope solutions by period, energy class mix by year |
| `Flow` (two-column) | dwellings moving between risk groups under the what-if |
| `Scatter` with highlighted outliers | overcrowding vs insulation, 65+ vs overheating |
| `ProfileBars` (small multiples) | type profiles |
| `StatTile` | headline numbers |
| `ParishCard` | explorer: one parish's indicators against its município |

Illustrations (cut-away houses per construction era) are hand-drawn SVGs set in the same frame, with bilingual labels.

