# Site proposal: structure and initial look

Scope: what pages the site "Casas para viver" has, how they are laid out, how the maps behave, and how the provisional identity is applied. It builds on `viz-plan.md` (toolchain, tokens, figure frame) and `can-we-fix-our-homes.md` (atlas structure), and only changes them where this document says so.

Principles behind every decision below:

- **The answer comes first.** Every page opens with its finding and its figure, then explains. Readers who stop after the first screen still leave with the result.
- **Two ways in, one set of figures.** People either read the atlas or look up their parish. Both use the same map component and the same data, and each links straight to the other.
- **No scrollytelling.** The figures are reference maps that readers return to and zoom into, and scroll-driven steps would take that control away from them.
- **Everything works without the map.** Each map has a table view, the search reaches any parish without the map, and when JavaScript is off a static image stands in for the map.

---

## 1. Site structure

### Sitemap

Portuguese at the root, English under `/en/` with **English slugs** (`/as-casas/` ↔ `/en/the-homes/`, `/freguesia/110621/` ↔ `/en/parish/110621/`). Every page still has exactly one twin in the other language; the pairing is kept in one route table, not in the URL. Parish URLs use the INE code only, with no name slug, because names change and repeat (Santa Maria, São Pedro…).

| # | Page | PT URL | EN URL | Job |
|---|---|---|---|---|
| | Início | `/` | `/en/` | The question, the headline answer, a zoomable national map, the search, the table of contents |
| 1 | Porque agora | `/porque-agora/` | `/en/why-now/` | Introduction and starting hypothesis, merged: why now (EPBD, Eurostat cold-homes figure, heatwaves), and the hypothesis as the page's closing statement |
| 2 | As casas | `/as-casas/` | `/en/the-homes/` | Framing chapter: stock by period, the archetypes, and "is it just age?" (Q2-A, Q2-E, Q2-B, Q2-C, Q2-D, Q2-F) |
| 3 | O clima | `/o-clima/` | `/en/the-climate/` | Framing chapter: winter and summer zones, the one-class-hotter what-if |
| 4 | As pessoas | `/as-pessoas/` | `/en/the-people/` | Framing chapter: income, age and overcrowding; the bivariate insulation × income map |
| 5 | Indicadores | `/indicadores/` | `/en/indicators/` | Overview: all seven indicators as linked small-multiple maps, each linking to its page |
| 5.1 | Paredes sem isolamento | `/indicadores/paredes/` | `/en/indicators/walls/` | One question per page (layout in §2.3) |
| 5.2 | Vidro simples | `/indicadores/vidro-simples/` | `/en/indicators/single-glazing/` | 〃 |
| 5.3 | Coberturas sem isolamento | `/indicadores/coberturas/` | `/en/indicators/roofs/` | 〃 |
| 5.4 | Risco de sobreaquecimento | `/indicadores/sobreaquecimento/` | `/en/indicators/overheating/` | 〃 |
| 5.5 | Sobrelotação | `/indicadores/sobrelotacao/` | `/en/indicators/overcrowding/` | 〃 |
| 5.6 | Pessoas com mais de 65 | `/indicadores/mais-de-65/` | `/en/indicators/over-65/` | 〃 |
| 5.7 | Capacidade de pagar | `/indicadores/rendimento/` | `/en/indicators/income/` | 〃 |
| 6 | Casas desprotegidas | `/casas-desprotegidas/` | `/en/unprotected-homes/` | Composite index: national headline, index × income, hex map |
| 7 | Tipos de freguesia | `/tipos/` | `/en/types/` | The 6–8 types on one page, one section each (`#tipo-3` / `#type-3`), each with its own highlight map |
| 8 | A que ritmo | `/ritmo/` | `/en/pace/` | Class mix of newly issued certificates 2014–2026 by município; states plainly what it cannot say about 2030 |
| 9 | Conclusões | `/conclusoes/` | `/en/conclusions/` | Recommendations by type: what, from whom, through which instrument |
| | Explorar | `/explorar/` | `/en/explore/` | Full-screen map explorer: every indicator, search, parish selection, table view |
| | A minha freguesia | `/freguesia/` | `/en/parish/` | Search page (large search box, list of distritos → municípios → parishes for browsing) |
| | Ficha de freguesia | `/freguesia/110621/` | `/en/parish/110621/` | Parish card, pre-rendered for all 2,936 parishes in both languages |
| | Dados e método | `/dados/` | `/en/data/` | Downloads, data dictionary, method per indicator, limits, coverage map, version, citation, licence |
| | Sobre | `/sobre/` | `/en/about/` | Credits, contact, how to report an error |
| | 404 | | | Search box plus links to the home page and the explorer |

Pages exist only for indicators that are in the data contract, so the site can go out with what is ready and lists nothing that isn't. Until the composite index exists, pages 6–9 don't exist, and the home map shows the combined indicator (`any_weak`) instead of the index.

### Navigation model

- **Header (every page):** wordmark (links home) · `Atlas ▾` · `Explorar` · `A minha freguesia` · `Dados e método` · `Sobre` · language switch `PT · EN` · theme toggle. The header does not stay fixed on narrative pages. The explorer has its own fixed app header (§2.4).
- **`Atlas ▾`** opens a panel listing the reading order with numbers 1–9, indicators indented under 5. On mobile the panel is the menu itself.
- **Mobile header:** wordmark, `PT · EN` and a `Menu` button. The language switch stays outside the menu so it is always one tap away.
- **Reading order** = the numbered sitemap. Every narrative page ends with a `← anterior / seguinte →` pair that shows the titles. Indicator pages carry the kicker "As casas · Indicador" (no "n of 7" count until all indicator pages exist).
- **Footer (every page):** repeats the navigation, plus data version ("Dados SCE de fev. 2026 · atualizado a 28 nov. 2026", from `manifest.json`), licence, contact, language switch and theme toggle.
- **The language switch keeps the page and the state:** same page, same indicator, same selected parish. The switch looks up the page's twin in the route table (`/indicadores/vidro-simples/` ↔ `/en/indicators/single-glazing/`) and carries the query string over unchanged, since explorer parameters are language-neutral codes.

### Moving between the narrative and the explorer

| From | Link | To |
|---|---|---|
| Any map in a chapter or indicator page | `Explorar este mapa →` under the figure | `/explorar/?i=<indicator code>&p=<selected parish, if any>` (`/en/explore/?…` in English) |
| Explorer, indicator panel | `Ler sobre este indicador →` | That indicator's page |
| Explorer, selected parish | `Ver ficha completa →` | `/freguesia/<code>/` (`/en/parish/<code>/`) |
| Parish card, each indicator row | indicator name → indicator page; `ver no mapa` → explorer with that indicator and this parish selected | |
| Any page | search (header on desktop, menu on mobile) | parish card |
| End of every narrative page | "E na sua freguesia?" search box | parish card |

Explorer URL: `?i=glass_single&p=110621&v=resid`. `i` is the indicator code from the contract, `p` the parish and `v` the view (`value` or `resid`). Free pan and zoom are not stored in the URL. A selected parish sets the view.

### Page contents, in order

**Início.** (1) Question as title, standfirst with the headline number. (2) Search box. (3) Zoomable national map of the headline indicator with its legend. (4) Three stat tiles, each with its denominator (e.g. "44 % of certificates that record windows have single glazing (windows are recorded in 77 %)" · "62 % of certificates that record a roof have an uninsulated roof (only 31 % record one)" · "1 711 592 residential energy certificates analysed (Feb 2026)"). (5) Table of contents: numbered list of chapters with one-line summaries; indicators as a 7-item grid with a small swatch of their ramp. (6) Two entry blocks: "Explorar o mapa" and "Descarregar os dados". (7) Credits line, then the footer.

**Chapter (1–4, 6–9).** (1) Kicker "Capítulo 2 · As casas". (2) Title as a question or statement. (3) Standfirst: the answer in two sentences. (4) Data line: "Dados: ADENE SCE (fev. 2026), INE Censos 2021 · 8 min de leitura". (5) Body text with figures between paragraphs. Each figure sits right after the paragraph that names its finding. Definitions sit in inline `<details>` blocks ("O que conta como parede sem isolamento?"). (6) "E na sua freguesia?" search. (7) Previous/next.

**Indicator page (5.x).** Same order as an Embarriados spread, with the map moved first: (1) Kicker "As casas · Indicador". (2) Title as the question ("Onde ainda há vidro simples?"). (3) Standfirst with the national figure. (4) The national map, zoomable, with a `Valor / Face à idade` view switch where a residual exists. (5) Definition box: what is counted, denominator, coverage, minimum certificates, source. (6) "O desafio": why it matters (text). (7) The indicator's chart (from the atlas table). (8) "Políticas" (text). (9) Search, then previous/next indicator.

**Explorer.** Indicator list, legend, map, selection panel, `Mapa / Tabela` toggle, source line and downloads.

**Parish card.** (1) Name, município · distrito, breadcrumb. (2) One generated summary sentence. (3) Locator map (zoomable, opens on the parish). (4) Type badge, once types exist. (5) Indicator rows by section, each showing parish, município and Portugal. (6) "Face à idade das casas" (residual) block. (7) Single glazing by construction period, compared with the country. (8) What the data sees here: certificates, dwellings, coverage. (9) Neighbouring parishes. (10) Download this parish (CSV row) · copy link.

**Dados e método.** In-page index (fixed on the left on desktop). Sections: Descarregar · Dicionário de dados · Método (one subsection per indicator) · Limites · Cobertura (the coverage map, Q8; states that the Azores are not covered because ADENE publishes no certificates for them) · Versão · Como citar · Licença.

---

## 2. Page layouts

Desktop wireframes are drawn at about 1280 px wide, mobile at 375 px. `▓` marks a map, `▒` a chart and `⌕` a search box. The two columns of the header are one row in reality.

### 2.1 Home

Desktop:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ Casas para viver          Atlas ▾  Explorar  A minha freguesia  Dados e método │
│ Atlas da habitação e do clima                              Sobre   PT · EN  ◐ │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  Que casas precisam de ser melhoradas│  [legend ░░▒▒▓▓██  ▨ < 30 cert.]      │
│  casas a tempo?                      │ ┌───────────────────────────┐  [+]    │
│                                      │ │▓▓▓▓▓▓▓▓▓▓                 │  [−]    │
│  Standfirst: 55 % dos certificados   │ │▓▓▓▓▓▓▓▓▓▓▓▓               │  [⌂]    │
│  têm pelo menos um elemento fraco…   │ │▓▓▓▓▓▓▓▓▓▓▓▓▓              │         │
│                                      │ │ ▓▓▓▓▓▓▓▓▓▓▓▓              │ Portugal│
│  ┌────────────────────────────────┐  │ │ ▓▓▓▓▓▓▓▓▓▓▓               │ Lisboa  │
│  │ ⌕ Procure a sua freguesia…     │  │ │  ▓▓▓▓▓▓▓▓▓▓               │ Porto   │
│  └────────────────────────────────┘  │ │  ▓▓▓▓▓▓▓▓▓    ┌───┐       │ Madeira │
│  [ Começar a ler → ]  Explorar mapa  │ │   ▓▓▓▓▓▓▓     │Mad│       │         │
│                                      │ │   ▓▓▓▓▓▓▓     └───┘       │         │
│                                      │ └───────────────────────────┘         │
│                                      │  Fonte: ADENE SCE…  Explorar este mapa→│
├──────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐                       │
│  │ 44 %          │ │ 62 %          │ │ 1,71 milhões  │   stat tiles           │
│  │ vidro simples │ │ coberturas…   │ │ certificados  │                        │
│  └───────────────┘ └───────────────┘ └───────────────┘                       │
├──────────────────────────────────────────────────────────────────────────────┤
│  O atlas                                                                     │
│  1 Porque agora ………… one-line summary                                         │
│  2 As casas ……………… one-line summary                                           │
│  3 O clima ……………… 4 As pessoas ………                                            │
│  5 Indicadores  ┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐┌──────┐     │
│                 │■ 5.1 ││■ 5.2 ││■ 5.3 ││■ 5.4 ││■ 5.5 ││■ 5.6 ││■ 5.7 │     │
│                 │Pared.││Vidro ││Cober.││Sobre.││Sobrel││ 65+  ││Rend. │     │
│                 └──────┘└──────┘└──────┘└──────┘└──────┘└──────┘└──────┘     │
│  6 Casas desprotegidas · 7 Tipos · 8 A que ritmo · 9 Conclusões              │
├──────────────────────────────────────────────────────────────────────────────┤
│  Explorar o mapa →                    │  Descarregar os dados →              │
├──────────────────────────────────────────────────────────────────────────────┤
│ footer                                                                       │
└──────────────────────────────────────────────────────────────────────────────┘
```

Mobile:

```
┌─────────────────────────────────┐
│ Casas para viver  PT·EN  Menu   │
├─────────────────────────────────┤
│ Que casas precisam de ser       │
│ nossas casas a tempo?           │
│                                 │
│ Standfirst (2 sentences)        │
│ ┌─────────────────────────────┐ │
│ │ ⌕ Procure a sua freguesia…  │ │
│ └─────────────────────────────┘ │
│ [legend ░▒▓█ ▨]                 │
│ (Portugal)(Lisboa)(Porto)(Mad.) │
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[+]│  map full-bleed,
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[−]│  ~70svh tall
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[⌂]│
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
│  Use dois dedos para mover      │  (hint, first touch only)
│ Fonte…        Explorar este mapa│
│ ┌─────────────────────────────┐ │
│ │ 44 %  vidro simples         │ │  stat tiles stacked
│ └─────────────────────────────┘ │
│ … 2 more tiles                  │
│ O atlas                         │
│ 1 Porque agora               →  │
│ 2 As casas                   →  │
│ …                               │
│ 5 Indicadores: 2-column grid    │
│ [Começar a ler →]               │
└─────────────────────────────────┘
```

### 2.2 Framing chapter (example: "As casas")

Desktop: a 680 px text column, centred. Figures break out to 1040 px ("wide") when they are maps or have a lot of detail, and stay at 680 px when they are simple.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ header                                                                       │
├──────────────────────────────────────────────────────────────────────────────┤
│                 CAPÍTULO 2 · AS CASAS          (kicker, sans caps, accent)   │
│                 É só a idade das casas?        (h1 serif)                    │
│                 Standfirst: two sentences with the answer.                   │
│                 Dados: ADENE SCE (fev. 2026), INE · 8 min                    │
│                 ───────────────────────────                                  │
│                 Body paragraph …………………………………………………………                         │
│                 ………………………………………………………………………………                            │
│           ┌──────────────────────────────────────────────┐   wide figure     │
│           │ Figure title (serif)                          │                   │
│           │ Subtitle (measure, denominator)              │                   │
│           │ legend                                        │                   │
│           │ ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │                   │
│           │ ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │                   │
│           │ Fonte … · Nota amostra … · Ver tabela · Descarregar dados (CSV) │              │
│           └──────────────────────────────────────────────┘                   │
│                 Body paragraph ……………………………                                 │
│                 ▸ O que conta como parede sem isolamento?   (<details>)      │
│                 Body paragraph ……………………………                                 │
│           ┌──────────────────────────────────────────────┐                   │
│           │ map figure (layout as §2.3)                   │                   │
│           └──────────────────────────────────────────────┘                   │
│                 …                                                            │
│                 ┌────────────────────────────────────┐                       │
│                 │ E na sua freguesia?  ⌕ ……………       │                       │
│                 └────────────────────────────────────┘                       │
│                 ← 1 Porque agora            3 O clima →                      │
├──────────────────────────────────────────────────────────────────────────────┤
│ footer                                                                       │
└──────────────────────────────────────────────────────────────────────────────┘
```

Mobile: one column with 16 px gutters. Charts use the full content width. Maps go edge to edge, with the title, legend and source kept inside the gutters. Charts that are too dense for 343 px get a mobile variant from the same primitive (fewer periods labelled, a horizontal layout), never a sideways scroll.

```
┌─────────────────────────────────┐
│ CAPÍTULO 2 · AS CASAS           │
│ É só a idade das casas?         │
│ Standfirst …                    │
│ Dados … · 8 min                 │
│ Body …                          │
│ Figure title                    │
│ Subtitle                        │
│ legend                          │
│ ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ │
│ ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ │
│ Fonte … Ver tabela · Descarr.   │
│ Body …                          │
│ ▸ O que conta como …?           │
│ E na sua freguesia? ⌕           │
│ ← anterior        seguinte →    │
└─────────────────────────────────┘
```

### 2.3 Indicator page (example: "Vidro simples")

The map uses the wide frame. In the static previews the Lisbon/Porto/Madeira insets sat in the column to the right of the map. That column now holds the place buttons, the parish readout and the link to the explorer.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ header                                                                       │
├──────────────────────────────────────────────────────────────────────────────┤
│                 INDICADOR 2 DE 7 · AS CASAS                                  │
│                 Onde ainda há vidro simples?                                 │
│                 Standfirst: 44 % dos certificados com janelas registadas…   │
│                                                                              │
│           ┌──────────────────────────────────────────────────────────────┐   │
│           │ Quase metade das casas certificadas ainda tem vidro simples  │   │
│           │ Parte dos certificados de cada freguesia cuja janela…        │   │
│           │ [Valor | Face à idade]   ░░▒▒▓▓██ 0 20 40 60 80 100 % ▨ <30 │   │
│           │ ┌──────────────────────────────┐ ┌──────────────────────┐    │   │
│           │ │▓▓▓▓▓▓▓▓▓▓▓            [+]    │ │ Ver                  │    │   │
│           │ │▓▓▓▓▓▓▓▓▓▓▓▓▓          [−]    │ │ (Portugal) (Lisboa)  │    │   │
│           │ │▓▓▓▓▓▓▓▓▓▓▓▓▓          [⌂]    │ │ (Porto)  (Madeira)   │    │   │
│           │ │ ▓▓▓▓▓▓▓▓▓▓▓▓                 │ │                      │    │   │
│           │ │ ▓▓▓▓▓▓▓▓▓▓▓                  │ │ Freguesia fixada:    │    │   │
│           │ │  ▓▓▓▓▓▓▓▓▓▓                  │ │ Campo de Ourique     │    │   │
│           │ │  ▓▓▓▓▓▓▓▓▓                   │ │ Lisboa · Lisboa      │    │   │
│           │ │┌────┐▓▓▓▓▓▓                  │ │ 38 % ███████░░░░░░░  │    │   │
│           │ ││Mad.│ ▓▓▓▓▓▓                 │ │ município 45 % · PT 44 %│ │   │
│           │ │└────┘                 0─50 km│ │ Ver ficha completa → │    │   │
│           │ └──────────────────────────────┘ └──────────────────────┘    │   │
│           │ Fonte: ADENE, SCE… · Nota: 729 freguesias com menos de 30… │   │
│           │ Ver tabela · Descarregar · Explorar este mapa →             │   │
│           └──────────────────────────────────────────────────────────────┘   │
│                 ┌──────────────────────────────────────┐                     │
│                 │ DEFINIÇÃO                              │  (tinted box)      │
│                 │ Conta: … Denominador: … Cobertura: 77 %│                     │
│                 │ Mínimo: 30 certificados. Fonte: …      │                     │
│                 └──────────────────────────────────────┘                     │
│                 O DESAFIO                                                    │
│                 Body ………………………………                                         │
│           ┌──────────────────────────────────────────────┐                   │
│           │ chart: the indicator's chart ▒▒▒▒▒▒▒▒▒▒▒      │                   │
│           └──────────────────────────────────────────────┘                   │
│                 POLÍTICAS                                                    │
│                 Body ………………………………                                         │
│                 E na sua freguesia? ⌕                                        │
│                 ← 5.1 Paredes                       5.3 Coberturas →         │
└──────────────────────────────────────────────────────────────────────────────┘
```

Mobile: the map is full-bleed. Controls sit above the map, so a thumb doesn't cover the parish it is reading. The readout appears under the map after a tap.

```
┌─────────────────────────────────┐
│ INDICADOR 2 DE 7 · AS CASAS     │
│ Onde ainda há vidro simples?    │
│ Standfirst …                    │
│ Figure title (serif)            │
│ Subtitle                        │
│ [Valor | Face à idade]          │
│ ░▒▓█ 0 … 100 %  ▨ <30           │
│ (Portugal)(Lisboa)(Porto)(Mad.) │
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[+]│
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[−]│
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[⌂]│
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
│ ┌─────────────────────────────┐ │
│ │ Campo de Ourique        ✕   │ │  appears on tap
│ │ Lisboa · Lisboa             │ │
│ │ 38 %  (município 45, PT 44) │ │
│ │ Ver ficha completa →        │ │
│ └─────────────────────────────┘ │
│ Fonte … · Ver tabela · Descarr. │
│ Explorar este mapa →            │
│ DEFINIÇÃO box                   │
│ O DESAFIO …                     │
│ chart                           │
│ POLÍTICAS …                     │
│ ← 5.1          5.3 →            │
└─────────────────────────────────┘
```

### 2.4 Map explorer

An app layout that fills the viewport (`100dvh`), with a compact header. The page itself does not scroll on desktop.

Desktop:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ Casas para viver   Atlas ▾ Explorar  A minha freguesia  Dados  Sobre  PT·EN ◐│
├────────────────────┬────────────────────────────────────────┬────────────────┤
│ ⌕ Procurar freg.…  │ [Mapa | Tabela]          (Portugal)(Lisboa)(Porto)(Mad.)│
│                    │                                        │ CAMPO DE       │
│ AS CASAS           │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓      [+]    │ OURIQUE    ✕   │
│ ○ Paredes          │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓      [−]    │ Lisboa·Lisboa  │
│ ● Vidro simples    │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓      [⌂]    │                │
│ ○ Coberturas       │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓             │ Vidro simples  │
│ ○ Elemento fraco   │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓             │ 38 % ██████░░  │
│ O CLIMA            │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓             │ ┆mun 45 ┆PT 44 │
│ ○ Zona de inverno  │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓             │ 2 140 cert.    │
│ ○ Sobreaquecimento │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓             │                │
│ AS PESSOAS         │ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓             │ Outros indic.  │
│ ○ Sobrelotação …   │ ┌────┐                                 │ Paredes  …     │
│ SÍNTESE            │ │Mad.│                       ┌──────┐  │ Coberturas …   │
│ ○ Casas desprot.   │ └────┘                       │mini- │  │ …              │
│ CONFIANÇA          │ 0────50 km                   │map ▭ │  │ Ver ficha →    │
│ ○ Cobertura cert.  │                              └──────┘  │                │
│ ────────────────   ├────────────────────────────────────────┤                │
│ Ver: [Valor|Idade] │ Fonte: ADENE SCE … · Descarregar CSV · Sobre este indicador →│
│ ░░▒▒▓▓██ ▨ <30     │                                        │                │
│ Ler sobre este →   │                                        │                │
└────────────────────┴────────────────────────────────────────┴────────────────┘
   320 px                     flexible                           320 px, only
                                                                 when a parish
                                                                 is selected
```

`Tabela` replaces the map with a sortable table of all parishes for the current indicator: parish, município, value, n, plus a "Mostrar freguesias com poucos certificados" toggle. Clicking a row selects the parish and switches back to the map. This is the ranking view and the accessible alternative.

Mobile:

```
┌─────────────────────────────────┐
│ Casas para viver   PT·EN  Menu  │
├─────────────────────────────────┤
│ [Vidro simples          ▾] [⌕] │  native <select>, grouped
│ [Valor | Face à idade]          │  (only if the indicator has it)
│ ░▒▓█ 0 … 100 %  ▨ <30          │
│ (Portugal)(Lisboa)(Porto)(Mad.) │
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[+]│
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[−]│  map fills the
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓[⌂]│  rest of the viewport;
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│  one-finger pan here
│▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓│
├─────────────────────────────────┤
│ Campo de Ourique            ✕   │  fixed bottom panel
│ 38 %  · mun 45 % · PT 44 %      │  (no drag gesture)
│ [Ver ficha completa →]          │
├─────────────────────────────────┤
│ [Mapa | Tabela]   Descarregar   │
└─────────────────────────────────┘
```

`⌕` opens a full-screen search overlay. Choosing a result selects the parish and zooms to it.

### 2.5 Parish card ("A minha freguesia")

Desktop: two columns. The left column (fixed while scrolling) holds the locator map and key facts. The right column holds the indicator rows.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ header                                                                       │
├──────────────────────────────────────────────────────────────────────────────┤
│ A minha freguesia › Lisboa › Lisboa › Campo de Ourique       ⌕ Outra freguesia│
│                                                                              │
│ Campo de Ourique                                      (h1 serif)             │
│ Freguesia de Lisboa, distrito de Lisboa                                      │
│ Summary: "Em Campo de Ourique, 38 % dos certificados com janelas registadas  │
│ têm vidro simples, menos do que no município (45 %) e no país (44 %)."       │
│                                                                              │
│ ┌──────────────────────────┐  AS CASAS                       mun.  PT       │
│ │▓▓░░▓▓ locator map,       │  Vidro simples      38 %  ·──●──┆────┆──·      │
│ │░▓▓[■]▓░ zoomable, opens  │                     de 2 140 cert. · no mapa → │
│ │▓░▓▓░▓ on the parish +    │  Paredes s/ isol.  12–61 % ·─[●━━━]┆──┆─·      │
│ │░▓░▓▓░ neighbours         │  Coberturas s/ is. 55 %   ·────┆──●─┆─·        │
│ └──────────────────────────┘  Elemento fraco     …                           │
│ Tipo 3 · Centros históricos   O CLIMA                                        │
│ renovados  (badge → /tipos/)  Zona de inverno I1 · Zona de verão V3          │
│                               Risco de sobreaquecimento   …                  │
│ O que os dados veem aqui      AS PESSOAS                                     │
│ 2 140 certificados            Sobrelotação · 65+ · Rendimento  …             │
│ 9 870 alojamentos             ─────────────────────────────────              │
│ Cobertura 22 %                FACE À IDADE DAS CASAS                         │
│                               Vidro simples: 14 p.p. melhor do que a idade   │
│ Descarregar esta freguesia    das casas prevê. [diverging chip]              │
│ Copiar ligação                ─────────────────────────────────              │
│                               VIDRO SIMPLES POR PERÍODO                      │
│                               ▒ small dot chart: parish ● vs Portugal ┆     │
│                               per construction period (n ≥ 20 only)          │
│                               ─────────────────────────────────              │
│                               FREGUESIAS VIZINHAS                            │
│                               Estrela 41 % · Santo António 47 % · …          │
└──────────────────────────────────────────────────────────────────────────────┘
```

Each indicator row is a dot-strip on a fixed 0–100 % axis (or the indicator's own range). All parishes appear as a faint distribution, with the município as a tick, Portugal as a tick and the parish as an ink dot. Walls show the low–high range as a bar, as in Q1-D. When a parish is below threshold, its row reads "Só 12 certificados com janelas: poucos para mostrar um valor" and shows no dot.

Mobile: one column in this order: name, summary, locator map (full-bleed, 50svh), type badge, indicator rows (the strip goes full width under the label and value), residual, by-period chart, data coverage, neighbours, download/copy link.

### 2.6 Dados e método

Desktop:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ header                                                                       │
├──────────────────┬───────────────────────────────────────────────────────────┤
│ NESTA PÁGINA     │ Dados e método                                            │
│ Descarregar      │ Versão dos dados: SCE fev. 2026 · construído 28 nov. 2026 │
│ Dicionário       │                                                           │
│ Método           │ DESCARREGAR                                               │
│  · Paredes       │ ┌──────────────────────────┬────────┬───────┬──────────┐  │
│  · Vidro simples │ │ Ficheiro                 │ Formato│ Tam.  │          │  │
│  · …             │ ├──────────────────────────┼────────┼───────┼──────────┤  │
│ Limites          │ │ Indicadores por freguesia│ CSV    │ 0,8 MB│ Descarr. │  │
│ Cobertura        │ │ Geometria das freguesias │ GPKG   │ …     │ Descarr. │  │
│ Versão           │ │ Correspondência de nomes │ CSV    │ …     │ Descarr. │  │
│ Como citar       │ │ Dados de cada figura     │ ZIP    │ …     │ Descarr. │  │
│ Licença          │ └──────────────────────────┴────────┴───────┴──────────┘  │
│ (fixed while     │ DICIONÁRIO DE DADOS                                       │
│  scrolling)      │ column · type · definition · denominator  (table)         │
│                  │ MÉTODO                                                    │
│                  │ one subsection per indicator: definition, rule, n, link   │
│                  │ LIMITES (the study's known limits, in plain language)     │
│                  │ COBERTURA                                                 │
│                  │ ┌───────────────────────────────────────────┐             │
│                  │ │ zoomable map: certificates per dwelling   │             │
│                  │ └───────────────────────────────────────────┘             │
│                  │ COMO CITAR  [citation text]  [Copiar]                     │
│                  │ LICENÇA                                                   │
└──────────────────┴───────────────────────────────────────────────────────────┘
```

Mobile: the in-page index becomes a `<details>` "Nesta página" at the top. The downloads table becomes a stacked list, one card per file with its format, size and button. The dictionary table scrolls sideways inside its own box: the one place where a sideways scroll is acceptable, because it is reference material.

---

## 3. Zoomable maps

### Rendering approach: SVG with d3-zoom

**Decision:** keep the plan's d3-geo + Svelte SVG maps and add `d3-zoom`. The zoom transform is applied to one `<g>`, and every stroke uses `vector-effect: non-scaling-stroke`.

Why SVG:
- 2,936 parishes is small. A single transform on one group pans and zooms smoothly on current phones, and paths are built once at load, not on every frame.
- Hit-testing, focus, hover outline and `title`/ARIA come with the DOM. Colours come straight from CSS tokens, so a palette change needs no map code.
- The same component renders the 1200×628 captures, and Playwright visual diffs work on it unchanged.
- The geometry is already projected (EPSG:3763 with `geoIdentity().reflectY(true)`), so no reprojection is needed.

Why not the alternatives:
- **MapLibre GL / vector tiles:** it expects Web Mercator, so the data would have to be reprojected, and Madeira would need a workaround. It also adds a heavy WebGL library and a tile build, and its styling lives outside the theme tokens. Its strengths (basemaps, millions of features) aren't needed here.
- **Canvas only:** hit-testing would have to be written by hand, the maps would lose accessibility, and the static captures would no longer match the site.

**Safeguard:** the `Choropleth` primitive keeps its fill drawing behind one internal interface. If panning stutters on a mid-range Android test phone, only the fill layer moves to `<canvas>`. Outlines, selection, labels and events stay in SVG.

**Loading:** the TopoJSON is fetched once, and the module keeps it in memory across page navigations. Until it arrives, and whenever JavaScript is off, the figure shows its **static export image** at the same aspect ratio. That image is the Playwright capture with the insets, so the page never shifts. The interactive map then replaces it.

### Static insets: dropped on interactive maps, kept in static images

- **Interactive maps have no Lisbon or Porto insets.** Zooming does that job. Place buttons (`Portugal · Lisboa · Porto · Madeira`) make the city views one click away and animate the zoom there (400 ms; instant under `prefers-reduced-motion`).
- **Static images keep the insets:** the LinkedIn cards and the no-JS/loading fallback above. The insets keep their fixed, shared scale and a scale bar.
- **Madeira** is drawn in the same zoomable space, moved into a framed box off the Alentejo/Algarve coast (lower left, where there is only sea). The box has a hairline frame and the label "Madeira". It is a displaced part of the map, not an inset, so it pans and zooms with everything else, and a parish search or the `Madeira` button flies to it. Madeira keeps the mainland scale, which is honest and readable once zoomed in. The move is a fixed `translate` applied in the browser to the Madeira group, so the open-data geometry keeps its true coordinates. The Selvagens are left out of the display (uninhabited, far south); Porto Santo and the Desertas stay.
- **Azores:** not in the ADENE open data (checked 29 Nov 2026: no Azores districts in the residential, non-residential, monthly-statistics or consumption files), so they are not drawn. Every map carries a one-line note saying so, linking to Cobertura. Census and income data exist for the Azores; adding them needs certificate data from another source.

### Gestures and controls

| | Desktop | Mobile |
|---|---|---|
| Zoom buttons | `+` `−` `⌂` (reset to Portugal), stacked top-right inside the map, 32 px | same, 44 px targets |
| Place buttons | above or beside the map (`Portugal · Lisboa · Porto · Madeira`) | one row above the map |
| Scroll wheel / trackpad on **narrative pages** | does **not** zoom; the page scrolls. `Ctrl`/`⌘` + wheel zooms. The first plain wheel over the map shows "Para ampliar, use Ctrl (ou ⌘) e a roda do rato" for 1.5 s | n/a |
| Scroll wheel on **explorer** | zooms directly (the page doesn't scroll there) | n/a |
| Drag | pans (cursor `grab`) | **narrative pages:** one finger scrolls the page (`touch-action: pan-y`), two fingers pan and pinch, with the hint "Use dois dedos para mover o mapa" on the first one-finger drag. **Explorer and parish card locator:** one finger pans |
| Pinch | trackpad pinch zooms | zooms |
| Double-click / double-tap | **off** (it would fight with click-to-select); the buttons zoom | off |
| Keyboard | map container is one tab stop: `+`/`−` zoom, arrows pan, `0` resets, `Esc` clears the selection. No tab stop per parish: the search is the keyboard route to a parish | n/a |
| Limits | scale 1 (all of Portugal + Madeira box) to 32 (Lisbon parish level); panning is limited to the map's extent plus a 10 % margin | same |

### What appears at each zoom level

The zoom factor `k` is relative to the fitted national view. Border widths are in screen pixels.

| Zoom | Borders | Labels |
|---|---|---|
| k < 2 | district 0.8 px; parish 0.4 px white (0.25 px under 640 px width, so the north doesn't turn white) | Lisboa, Porto, Coimbra, Faro, Funchal: small sans with a paper halo |
| 2 ≤ k < 4 | + município borders 0.5 px secondary grey | all district capitals |
| 4 ≤ k < 8 | parish 0.6 px | município names where the município is at least 80 px wide on screen |
| k ≥ 8 | parish 0.75 px | parish names where they fit, placed greedily by number of dwellings (biggest first), with no overlaps |

- Labels sit in a separate unscaled layer, so the text stays at the same size. Positions update every frame. Which labels show is recalculated at the end of the zoom.
- Município and district borders are drawn in the browser from the same topology (`topojson.mesh` filtered on code changes), so no extra file is needed.
- A **scale bar** (0–1, 0–5 or 0–50 km) appears bottom-left once k ≥ 2.
- **Explorer, desktop only:** a 96 px overview map bottom-right shows the visible area as a rectangle, once k ≥ 4. Clicking it moves the view.

### Thin-data parishes (hatched)

- These are parishes below the minimum (`show_<ind> = false`). They get the no-data fill plus a 45° hatch on every map, including residual and people maps.
- The hatch is a `userSpaceOnUse` pattern counter-scaled when the zoom ends, so the lines stay 4 px apart on screen at any zoom.
- Hover or tap shows the name and the reason ("Só 12 certificados com janelas: poucos para mostrar um valor"), never a number.
- They can still be selected, and their parish card opens. The legend always has the `▨ Menos de 30 certificados` item.

### Hover, tap, selection

- **Desktop hover:** a 1 px ink outline on the parish and a tooltip 12 px from the cursor that flips at the map edges. Tooltip content: parish name; município · distrito; the value in the label size, bold; "de 2 140 certificados com janelas"; "Município 45 % · Portugal 44 %". If the parish is under the minimum, it shows the reason instead of the value.
- **Desktop click:** selects the parish. It gets a 2 px ink outline that stays on top. The readout column (indicator page) or the right panel (explorer) fills in. A second click on the same parish, `Esc` or `✕` clears it.
- **Mobile tap:** selects the parish and shows the readout panel under the map (indicator pages) or the fixed bottom panel (explorer). There is no floating tooltip. At national zoom a finger covers several small parishes. The selected name is always shown, so a wrong pick is visible, and the search is the precise route.
- **To the parish card:** always through an explicit `Ver ficha completa →` link in the readout. A click on the map never navigates away by itself.
- **Selection follows the reader:** a parish selected on an indicator map stays selected when `Explorar este mapa →` is followed.

### Indicator switcher and legend

- **Explorer desktop:** a grouped radio list in the left panel. Groups use the chapter names (As casas · O clima · As pessoas · Síntese · Confiança). Each item has a small swatch of its ramp.
- **Explorer mobile:** a native `<select>` with `<optgroup>`s. It is reliable and accessible, and works with the system picker.
- **Variant controls** appear under the switcher only when the indicator has them:
  - `Ver: Valor | Face à idade` for walls, glazing and roofs, using the `_resid` columns with the diverging teal/purple palette.
  - `Paredes: leitura mínima | máxima` for walls.
- **Narrative pages:** a map shows its own indicator, and only the variant control appears. Small multiples (the `/indicadores/` overview and Q1-B) share **one zoom transform**: zooming one zooms all, so the "no insets" weakness of Q1-B goes away.
- **Switching an indicator** crossfades the fills over 300 ms (instant with reduced motion). The selection and the view are kept.

**Legend:**
- **Position:** above the map, inside the figure frame, as `viz-plan.md` already says.
- **Content:** stepped bins with locale-formatted edges, the unit, and the hatch item.
- **Desktop interaction:** hovering a bin dims parishes outside it to 25 % opacity.
- **Bin breaks are fixed per indicator and come from the contract** (shares: 0/20/40/60/80/100; residuals: ±5/15/25 p.p.; people indicators: breaks set by the pipeline). They are never computed in the browser, so the same parish keeps its colour on every page and in the cards.

### Other map forms

- **Q1-C (circles sized by dwellings):** zooms the same way. Circle positions follow the zoom, but radii stay in screen pixels, so overlaps come apart as you zoom in.
- **Hex map (index, types):** uses the same zoom component and place buttons. Madeira is its own hex cluster.
- **Types:**
  - Every hex shows its type number once k ≥ 3.
  - Each type section has its own highlight map, as `viz-plan.md` requires.
- **Bivariate map:**
  - It always has its 3×3 legend and a `Ver lado a lado` toggle, which shows two maps sharing one zoom.
  - The tooltip names both classes.

---

## 4. Initial look

Everything here is set as tokens in `src/lib/theme/`. Page components only use token names (`--space-4`, `--ink-2`, `--ramp-winter-3`, `--section-accent`), never raw values, so a new identity only touches the theme folder.

### Typography

| Use | Face | Size (desktop → mobile) | Notes |
|---|---|---|---|
| Home title | Source Serif 4, 600 | 2.5 → 1.875 rem | line-height 1.1, letter-spacing −0.01em |
| Page title (h1) | Source Serif 4, 600 | 2 → 1.625 rem | 1.15 |
| Section heading (h2) | Source Serif 4, 600 | 1.5 → 1.3125 rem | |
| Figure title | Source Serif 4, 600 | 1.25 → 1.125 rem | a statement, max two lines at mobile width in both languages |
| Kicker ("CAPÍTULO 2 · AS CASAS"), panel group labels | Inter 600, caps | 0.75 rem, +0.06em tracking | uses the section accent |
| Body | Inter 400 | 1.0625 rem | line-height 1.6, measure 66 ch (680 px column) |
| Standfirst | Inter 400 | 1.25 → 1.125 rem | ink-2 |
| Subtitle, legend, tooltip, UI | Inter 400/500 | 0.9375 / 0.8125 rem | numbers in `tabular-nums` |
| Stat-tile number | Source Serif 4, 600 | 2.5 rem | the only large numbers on the site |
| Source line | Inter 400 | 0.75 rem | ink-2 |

Portuguese runs longer than English, so every title, button and switcher label is checked in both languages at 343 px. UI labels never truncate. They wrap.

### Colour

- **Chrome is neutral.** Paper, ink, ink-2, hairlines. Links are ink with a 1 px underline that thickens on hover. Data colour appears only in figures and in the small markers listed below, never as button or header colour.
- **Section accent** (`--section-accent`, set per page by the chapter it belongs to) colours only:
  - the kicker;
  - a 3 px rule above the page title;
  - the active item in the `Atlas` menu;
  - the swatch beside an indicator in the switcher and on the home grid.

| Section | Accent | Map ramp |
|---|---|---|
| As casas · walls, glazing (winter-type deficits) | winter step 4 | winter |
| roofs, overheating, O clima (summer), what-if | summer step 4 | summer |
| O clima (winter zones, I3) | winter step 4 | winter |
| As pessoas · overcrowding, 65+, income | new **people** ramp step 4 (single hue, plum, derived from the bivariate's dark corner `#4a3a5c`, validated like the others) | people |
| Casas desprotegidas, Tipos, Ritmo, Conclusões | ink (neutral) | index: a neutral-to-ink ramp; types: types palette |
| Porque agora, Explorar, Dados, Sobre, Início | ink | n/a |

**Color rules:**
- **Element colours** (walls blue, glazing teal, roofs orange, as in Q1-D, Q2-A and Q2-F) are their own tokens (`--el-wall`, `--el-glass`, `--el-roof`). They are used only in charts that compare the three elements. They currently share hexes with types slots 1–3, so **element colours and type colours never appear in the same figure**. Keeping them as separate tokens lets either set change.
- **Diverging teal/purple** is used only for the "face à idade" residual. On the parish card the residual is a sentence with one small chip, so it doesn't sit next to people-ramp colours.
- **The parish card is not colour-coded.** Its rows are ink dot-strips, so it stays readable whatever the palette becomes.
- **Selection and focus are always ink** (2 px), never a data colour.

### Spacing and grid

- **Spacing:** 4 px base, scale `4 8 12 16 24 32 48 64 96`.
- **Breakpoints:** 640 / 960 / 1280. Gutters: 16 px (mobile), 24 px (tablet), 32 px (desktop).
- **Widths:** text column 680 px, wide 1040 px, full = viewport minus gutters. Maps on mobile are full-bleed.
- **Vertical rhythm:**
  - 1.5 × line-height between paragraphs;
  - 48 px around figures;
  - 96 px between page sections on desktop, 64 px on mobile.
- **No layout shift:** every map and chart reserves its aspect ratio before it loads.

### Figure frame

```
┌ Figure title, a statement (serif)                         ┐
│ Subtitle: measure and denominator (Inter, ink-2)           │
│ [variant control]   legend ░▒▓█  ▨ < 30 cert.               │
│ [place buttons]                                            │
│ ┌──────────────── plot / map ───────────────┐ [+][−][⌂]    │
│ └───────────────────────────────────────────┘              │
│ Fonte: ADENE, SCE, certificados válidos (fev. 2026); INE…  │
│ Nota: 729 freguesias com menos de 30 certificados…        │
└ Ver tabela · Descarregar · Explorar este mapa →            ┘
```

- No border or background around figures. Each figure is set off by spacing and a hairline under its source line.
- `Ver tabela` swaps the plot for its table in place.
- The frame is the same in the 1200×628 cards:
  - **Size and type:** 48 px margins; title at 40 px.
  - **Layout:** for maps, the national map on the left two-thirds, with Lisbon and Porto insets stacked on the right. Madeira sits in its box on the main map, as on the site.
  - **Footer and wordmark:** the source line along the bottom, the wordmark bottom-right.

### UI components

| Component | Spec |
|---|---|
| **Language switch** | Text `PT · EN`. The current language is bold and not a link, and each label is written in its own language (`lang` attribute, `aria-label="English"`). It keeps the page, query and selection. There is no automatic redirect |
| **Theme toggle** | Icon button with three states: system / light / dark. It follows the OS by default, a choice is remembered for this viewer only, and it sits in the header and the footer |
| **Search** | Combobox (ARIA 1.2 pattern). Matching ignores accents and case and accepts partial names, and "União das freguesias de …" is indexed by its parts. Each result shows `Name — Município (Distrito)` because names repeat; typing a município name lists its parishes. Arrow keys move, `Enter` opens the card, or, in the explorer, selects and zooms. The search index (code, name, município, distrito, ~150 KB) is built from the contract at build time |
| **Indicator switcher** | Grouped radio list (desktop explorer) / native select (mobile). Each item: ramp swatch + name |
| **Variant control** | Segmented control of 2 options, 32 px tall (44 px on touch), ink outline, selected = ink fill with paper text |
| **Place buttons** | Small outlined pill buttons; the active one is filled ink |
| **Zoom buttons** | Square, paper background at 90 % opacity, hairline border, ink icons; tooltips "Ampliar / Reduzir / Ver Portugal inteiro" |
| **Legend** | Stepped bins 24 × 10 px, edge labels under the bin boundaries, unit after the last label, hatch swatch at the end |
| **Tooltip** | Paper background, ink-2 hairline, 8 px radius, 12 px padding, soft shadow; max 240 px wide; the value is the only bold line |
| **Readout / selection panel** | Same content as the tooltip plus a value bar with município and Portugal ticks, then `Ver ficha completa →` |
| **Parish card rows** | Label + value on one line, dot-strip under it, n in ink-2; the hatched/thin-data state replaces the strip with the reason |
| **Buttons** | Primary: ink fill, paper text, 6 px radius. Secondary: ink outline. Text links: underlined. One primary button per screen at most |
| **Definition box** | Tinted surface (paper mixed 4 % toward ink), no border, 24 px padding, kicker "DEFINIÇÃO" |
| **Focus** | 2 px ink outline with 2 px paper offset on every interactive element, including the map container |

### Light and dark

- Dark mode uses the separate values in `viz-plan.md` (paper `#171816`), with dark ramps, a dark hatch and dark borders.
- Everything above is defined once per theme in tokens. Components never test the theme themselves.
- Parish borders follow the paper colour in each theme, so the polygons stay apart.
- The static fallback images are exported in both themes, and `<picture>` picks the right one with `prefers-color-scheme`.

### Mobile behaviour, summarised

- Header: wordmark, language switch, menu. Nothing stays fixed on narrative pages.
- Maps are full-bleed, with controls above them. On narrative pages two fingers move the map and one finger scrolls the page. On the explorer and parish card, one finger moves the map.
- There are no hover-only features: anything shown on hover is also shown on tap, in the readout panel.
- Touch targets are at least 44 px.
- Charts switch to their mobile variant below 640 px. The only sideways scroll is the data dictionary table.

---

## 5. Open questions for the owner

1. **Open-data licence and contact:** which licence goes on the downloads, and which address receives corrections?
