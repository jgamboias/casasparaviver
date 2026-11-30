# Communication review 2: Casas para viver

Reviewed from scratch on 30 Nov 2026, against build `20261130T120011`: the built pages in both languages (`site/build`), `site/src` (layouts, components, `lib/i18n/pt.json` and `en.json`, `indicators.js`, `dictionary.js`, `about.js`), the facts files in `site/static/data/`, the parish CSVs (class counts per map were recomputed from them), `methods.md` / `methods.pt.md`, `site/static/data/README.md` and the two social cards. The uncommitted change to `Legend.svelte` (bin colours) is in the build that was reviewed.

Items are numbered D1, D2, … **Priority** is must, should or could. **Option** marks a choice the owner makes; the alternatives and their trade-offs are given, and no alternative is picked. Where a fix needs a new number in a text, the number is a new facts key from the notebook, not typed by hand, as the project's rule requires.

---

## Verdict

**What works.** The atlas is honest, and you can tell. Every number in the prose comes from the facts files and matched them when checked. Uncertainty is shown in words ("Muito provavelmente entre … e …"). Thin and "does not apply" parishes look different from each other. The wall range is never hidden. Every map has a source, a definition, a table, a CSV and a link to the method. The chapter standfirsts mostly open with the answer ("Não.", "Não é sobretudo uma questão de rendimento"). The Portuguese mostly reads as native pt-PT. The method document is unusually open about the choices made.

**The 5 changes that matter most:**

1. **Remove the visible placeholder and the wrong numbers.** The About page prints `{email}` in both languages (D1). On the home page, the map's note under "Pelo menos um elemento fraco" quotes the wall figures (21% → 75%) instead of the figures for that map (55% → 77%) (D12). The data page compares 47% with 57% for single glazing, but the headline everywhere else is 44% (D34). Anyone who screenshots these will quote them wrong.
2. **The climate chapter's headline number needs its base and an honest word for the rule** (D20–D22). "28% dos certificados" is 28% of the 22% of certificates where the risk can be assessed, mostly houses and top-floor flats. "Muito vidro" actually means at or above the median, which by construction is about half of homes.
3. **The overheating map uses only 3 of its 5 colours.** No parish is above 60%, so the two darkest classes are empty and the map looks milder than it is (D21). The income map's title is its legend breaks, not a finding, and it understates the real range (D28).
4. **Let residents find their own parish.** The atlas uses 2013 parishes, and 302 parishes were restored in 2025, which no page says (D2). Parish search lives inside a collapsed table, and a table row does not open that parish on the map or its uncertainty (D3).
5. **Data and dictionary don't match.** The dictionary names files (`parish_q1q2.csv`) that the data page offers under other names (`casas-para-viver_freguesias_isolamento_2026-02.csv`) (D39). Several units are wrong: income labelled "percentagem (0–1)", shares labelled "número" (D40). Separately, in pt, "cobertura" means both *roof* and *coverage*, sometimes on the same screen (D19).

---

## A. Whole site

### D1. The About page shows `{email}`; once an e-mail is set, the sentence breaks
- **Where:** `site/src/lib/about.js` (`EMAIL = null`); `site/src/lib/layouts/About.svelte` line 27; `pt.json`/`en.json` `about.contact`. Built page `/sobre/`, `/en/about/`.
- **Problem:** Readers see "Escreva para {email}." / "Write to {email}.": a template placeholder on the page meant to build trust. Also, once `EMAIL` is set, the layout calls `t(lang, 'about.contact', { email: '' })`, which renders "…Escreva para ." and then appends the link and another full stop: "Escreva para .nome@x.pt.".
- **Change:**
  1. Split the message so the link is never built from a template with punctuation:
     - `about.contact` pt: `Encontrou um erro ou uma freguesia mal identificada? Escreva para`
     - `about.contact` en: `Found an error or a misidentified parish? Write to`
     - In `About.svelte`: `{t(lang,'about.contact')} <a href="mailto:{EMAIL}">{EMAIL}</a>.`
  2. Until `EMAIL` is set, do not render the "Correções / Corrections" heading and paragraph at all (`{#if EMAIL}` around both).
- **Option (contact channel):** (a) a personal e-mail: simplest, but exposes the address; (b) a project alias (e.g. a dedicated mailbox): same simplicity, can be retired; (c) the repository's issue tracker: public and traceable, but only works if the repository is public and readers have accounts, which most residents and *autarcas* don't. The owner chooses.
- **Priority:** must

### D2. Readers are not told that parishes are the 2013 ones; 302 parishes were restored in 2025
- **Where:** every map's foot notes (`MapSwitch.svelte` `footNotes`), `table.filter.empty`, `fig.source`, the method's "De um certificado a uma freguesia".
- **Problem:** Lei 25-A/2025 restored 302 parishes from 135 unions. The change took effect when the bodies elected on 12 Oct 2025 took office. A resident of a restored parish now looks for a name that is no longer what they call home, or finds it inside a "União das freguesias de …" that no longer exists. Nothing on the site explains this. The source line says "INE, freguesias 2013", which a reader won't connect to it. The search already matches part of a union's name, which helps, but only if people know to try.
- **Change:**
  1. Add a foot note to every map (new key `fig.note.parishes`, appended in `MapSwitch.svelte` after `fig.note.azores`):
     - pt: `O atlas usa as freguesias de 2013. As freguesias repostas em 2025 aparecem dentro da antiga união de freguesias: procure pelo nome da sua freguesia, da união ou do município.`
     - en: `The atlas uses the 2013 parishes. Parishes restored in 2025 appear within their former union of parishes: search for your parish's name, the union's or the municipality's.`
  2. `table.filter.empty`:
     - pt: `Nenhuma freguesia com esse nome. O atlas usa as freguesias de 2013: experimente o nome do município.`
     - en: `No parish with that name. The atlas uses the 2013 parishes: try the municipality's name.`
  3. In `methods.pt.md` / `methods.md`, at the end of "De um certificado a uma freguesia", add one sentence:
     - pt: `Os limites são os de 2013, os da BGRI 2021. As 302 freguesias repostas pela Lei n.º 25-A/2025 aparecem dentro das uniões de que faziam parte; os certificados não permitem separá-las.`
     - en: `Boundaries are the 2013 ones, as in BGRI 2021. The 302 parishes restored by Law 25-A/2025 appear within the unions they belonged to; the certificates don't allow them to be separated.`
     (Only keep "os certificados não permitem separá-las" if that is true of the free-text parish field. If it isn't, say what would be needed to separate them.)
- **Priority:** must

### D3. Finding your parish: search on every map, table rows open the parish, and a shareable link
- **Where:** `MapSwitch.svelte` (`find` only on the home page), `ParishTable.svelte` (rows are not interactive), `link.svelte.js` (selection is not in the URL).
- **Problem:** The most common visit, "how is my parish?", takes four steps: open "Ver tabela", type, read a bare number, and never see the uncertainty, the municipality or Portugal. The "Procure a sua freguesia na tabela" button is only on the home page. A journalist or *junta* can't send a link that opens their parish, because the URL carries `?i=` but not the parish.
- **Change:**
  1. Put a search field above every map: label pt `Procurar a sua freguesia`, en `Find your parish`. It uses the same folding as the table and offers a short list of matches (parish · municipality). Choosing one sets `link.state.selected`, zooms to the parish and fills the readout.
  2. Make each table row a button that does the same (and scrolls the map into view).
  3. Write the selection to the URL with `history.replaceState` as `?f=<code>` (keep `?i=`), and read it on load. The pt and en switch must carry it across.
  4. Drop `home.find` once (1) exists.
- **Priority:** should

### D4. Option: a page per parish
- **Where:** new route; `viz-plan.md` already planned `/freguesia/<code>/` and `/en/freguesia/<code>/`.
- **Problem:** Residents and *juntas* want one page they can bookmark, print or quote, with every indicator for their parish side by side, each with its interval, municipality and Portugal.
- **Option:**
  - (a) **Static parish pages** (2 × 2936 prerendered): best for search engines ("vidro simples Alvalade"), sharing and quoting. Costs build time and output size (roughly 6 000 more pages), and every parish name needs care with 2013 unions (D2).
  - (b) **One "A minha freguesia" page** filled in the browser from `?f=`: cheap, shareable, but invisible to search engines.
  - (c) **None:** rely on D3. Simplest; residents still have to go chapter by chapter.
- **Priority:** Option

### D5. Chapter numbers (1–4) and question numbers (Q1–Q9) collide
- **Where:** header and home TOC (1 As casas … 4 O que os dados veem); `methods*.md` headings "Q1. … Q9."; `dictionary.js` section titles "(perguntas 1 e 2)", "(perguntas 3 a 5)", "(perguntas 6 e 7)", "(pergunta 8)"; the method links `#q1`–`#q8`.
- **Problem:** A reader on chapter "2 O clima" clicks "Como foi calculado" and lands on "Q4". The dictionary refers to "perguntas 3 a 5", which appear nowhere in the chapters. Two numbering systems for one structure look like two projects.
- **Change:**
  1. In `dictionary.js`, use chapter names, not question numbers:
     - `Isolamento por freguesia (As casas)` / `Insulation by parish (The homes)`
     - `Clima: frio e sobreaquecimento (O clima)` / `Climate: cold and overheating (The climate)`
     - `Pessoas: rendimento, idade e sobrelotação (As pessoas)` / `People: income, age and overcrowding (The people)`
     - `Cobertura dos certificados (O que os dados veem)` / `Certificate coverage (What the data see)`, renamed per D19.
  2. In the method intro (both languages), replace the plain list of nine questions with a two-column table "Pergunta | Onde está no atlas":
     - pt rows: P1 e P2 → 1 As casas; P3, P4 e P5 → 2 O clima; P6 e P7 → 3 As pessoas; P8 → 4 O que os dados veem; P9 → ainda não publicada.
     - en rows: Q1 and Q2 → 1 The homes; Q3, Q4 and Q5 → 2 The climate; Q6 and Q7 → 3 The people; Q8 → 4 What the data see; Q9 → not yet published.
  3. In `methods.pt.md`, write "P1 … P9" (*pergunta*) instead of "Q1 … Q9" in the headings. Keep the anchors `#q1`… so no link breaks.
- **Priority:** should

### D6. "Mais escuro = …" is wrong in dark mode
- **Where:** every `ind.*.legend` key in `pt.json`/`en.json`; `tokens.css` dark ramps (`--ramp-winter-5: #7bcfff`, `--ramp-people-5: #c4abcf`, `--ramp-neutral-5: #d0d1c9`).
- **Problem:** In dark mode the ramps run dark → light, so "more" is *lighter*. The caption says the opposite of what the reader sees, and screenshots taken in dark mode carry a wrong legend.
- **Change:** the fix is a must. How to fix it is an **Option**:
  - (a) **Captions that don't name lightness.** The tick labels already show the direction. Replace each caption with what is measured, e.g. pt `Paredes sem isolamento (% dos certificados)`, en `Uninsulated walls (% of certificates)`; for income, pt `Rendimento médio por contribuinte (€; cor mais forte = mais baixo)`, en `Mean income per taxpayer (€; stronger colour = lower)`. Cheapest; works in both themes. Loses the instant "dark = bad" cue.
  - (b) **Theme-aware captions:** two keys per legend (`.legend` "Mais escuro = …", `.legend_dark` "Mais claro = …") switched by the theme. Keeps the cue; doubles 17 keys in each language.
  - (c) **Generic wording** for all: pt `Cor mais forte = mais …`, en `Stronger colour = more …`. One edit per key; "forte" is slightly vaguer than "escuro".
- **Priority:** must (the fix); Option (which form)

### D7. The number of hatched parishes is only stated on the glass page
- **Where:** `Indicator.svelte` passes `fig.note.thin`; `Home.svelte` and `Chapter.svelte` don't.
- **Problem:** On the overheating map 898 of 2 936 parishes are hatched ("poucos certificados"), and on roofs 696, but the reader isn't told how many. A map that is one-third hatched needs saying so.
- **Change:** compute `thinCount` per indicator (it already exists for the indicator page) and add `fig.note.thin` to the foot notes in `MapSwitch.svelte` for every indicator with a `show` column, recalculated when the indicator changes. For `ind.coverage`, use a variant:
  - pt: `Nota: {count} freguesias não têm nenhum certificado associado e aparecem tracejadas.`
  - en: `Note: {count} parishes have no matched certificate and are hatched.`
- **Priority:** should

### D8. The social cards ask a question and give no answer
- **Where:** `site/static/social/pt.png`, `en.png`; every page uses the same card.
- **Problem:** When the link is shared, the card shows the title, the question and an unlabelled map, with no number, no legend and no Madeira. A journalist pasting the link gets no quotable line. The map in the card (dark = many weak elements) has no key, so it reads as "the south is bad at what?".
- **Change:**
  1. Under the question, add the answer in the card's serif, and a one-line legend under the map:
     - pt: `Pelo menos {any_weak_low} dos certificados energéticos de habitação registam paredes, cobertura ou janelas fracas.` Legend: `Mais escuro = mais certificados com um elemento fraco`
     - en: `At least {any_weak_low} of residential energy certificates record a weak wall, roof or window.` Legend: `Darker = more certificates with a weak element`
  2. Add the Madeira inset, as on the site.
  3. Generate the cards from the facts at build time, so the number never goes stale.
- **Option (per-chapter cards):** (a) one card per chapter, with that chapter's map and its standfirst's first sentence. Better shares for the climate and people chapters; 8 more images to keep up. (b) keep one card for the whole site.
- **Priority:** should (1–3); Option (per chapter)

### D9. Page titles are built in two orders
- **Where:** `<title>`: home "Casas para viver · Que casas…", other pages "As casas estão preparadas… · Casas para viver".
- **Problem:** Minor, but browser tabs and search results look inconsistent.
- **Change:** use "Question · Casas para viver" on the home page too.
- **Priority:** could

### D10. The data downloads are only reachable from chapter 4
- **Where:** `Footer.svelte`.
- **Problem:** The footer links to "Sobre · Como citar · Licença", but not to the data. A re-user has to know the downloads sit at the bottom of "O que os dados veem".
- **Change:** add a footer link, pt `Dados e dicionário`, en `Data and dictionary`, to `href('dados', lang, '#downloads')`, and give the `data.downloads` `<h2>` `id="downloads"`.
- **Priority:** could

---

## B. Home page

### D11. "Entre 55% e 77%" presents two floors as bounds
- **Where:** `home.standfirst` (pt, en); it is also the meta description and `og:description`.
- **Problem:** "Between 55% and 77%" reads as "the truth is in this range". But the 77% is not a ceiling. The map's own definition says "É um mínimo: os elementos não registados não contam", and 69% of certificates don't record the roof. The 21–75% range is a true range only for walls.
- **Change:**
  - pt: `Pelo menos {any_weak_low} dos certificados energéticos de habitação registam um elemento fraco: paredes ou cobertura sem isolamento, ou vidro simples. Contando como sem isolamento um tipo de parede muito comum que não diz se o tem, são {any_weak_high}. Este atlas mostra onde estão estas casas, freguesia a freguesia, a partir de {certificates} certificados.`
  - en: `At least {any_weak_low} of residential energy certificates record a weak element: uninsulated walls or roof, or single glazing. Counting as uninsulated one very common wall type that doesn't say whether it is, the figure is {any_weak_high}. This atlas shows where these homes are, parish by parish, from {certificates} certificates.`
- **Priority:** must

### D12. The home map's note quotes the wall figures, not this map's
- **Where:** `indicators.js` → `any_weak_low.notes: ['map.note.walls']`; rendered under the home map and under "Pelo menos um elemento fraco" on `/indicadores/`.
- **Problem:** Under a map titled "Pelo menos 55% dos certificados registam um elemento fraco", the note says "o valor nacional passa de 21% para 75%". A reader takes 21% → 75% as this map's range.
- **Change:** add key `map.note.any_weak` and use it in `any_weak_low.notes`:
  - pt: `Leitura mínima: um tipo de parede muito comum, «simples ou dupla rebocada, posterior a 1960», não diz se tem isolamento e aqui conta como isolado. Se contar como sem isolamento, a percentagem nacional passa de {any_weak_low} para {any_weak_high}. Mesmo assim é um mínimo: muitos certificados não registam a cobertura nem as janelas.`
  - en: `Lower reading: a very common wall type, 'single or double rendered wall, after 1960', doesn't say whether it is insulated and counts here as insulated. Counted as uninsulated, the national figure goes from {any_weak_low} to {any_weak_high}. Even then it is a floor: many certificates don't record the roof or the windows.`
- **Priority:** must

### D13. A hard-coded release date in the tiles
- **Where:** `home.tile.certs` "(fev. 2026)" / "(Feb 2026)"; also `glass.def.source.v`, `fig.source*`, `about.cite`.
- **Problem:** When the SCE release changes, these texts will go stale while the footer (`{release}`) updates.
- **Change:** use `{release}` from `manifest.sce_release` in all of them, e.g. pt `certificados energéticos de habitação analisados ({release})`, en `residential energy certificates analysed ({release})`.
- **Priority:** could

### D14. English: "where most people say" means "where a majority say"
- **Where:** `home.context` en.
- **Problem:** "Portugal is among the EU countries where most people say they cannot keep their home adequately warm" reads as "a majority of Portuguese say", which is false (16%).
- **Change:** en: `Portugal is among the EU countries with the highest share of people who say they cannot keep their home adequately warm ({q6q7_eurostat_cold_pt} in {q6q7_eurostat_cold_year}, against {q6q7_eurostat_cold_eu} across the EU). With hotter summers, poorly insulated homes also overheat.` The pt sentence is fine.
- **Option:** state the rank instead ("o 5.º valor mais alto da UE"), from a new facts key `eurostat_cold_rank`. More quotable; needs the notebook to compute it.
- **Priority:** should

---

## C. As casas (homes chapter and the single-glazing page)

### D15. Option: which map opens the homes chapter
- **Where:** `MapSwitch` on `/indicadores/` opens on `wall_uninsulated_low` (first in the list).
- **Problem:** The first map a reader meets on "Onde estão as casas mal isoladas?" is titled "Pelo menos 21% … e podem ser até 75%". It is the least decisive map in the atlas. The standfirst's answer (similar maps, worst in Portalegre, Évora, Beja) is best shown by a map with a firm value.
- **Option:** (a) open on `glass_single`: firm number, the atlas's best-known indicator, but it also has its own page; (b) open on `roof_uninsulated`: the starkest regional contrast (Alentejo 81%), though only 31% of certificates record roofs; (c) keep walls first: it is honest to lead with the biggest uncertainty, and the order follows the building envelope.
- **Priority:** Option

### D16. Option: only single glazing has its own page
- **Where:** `routes.js`; header menu "1 As casas / Vidro simples".
- **Problem:** The menu suggests glass is a sub-topic of the homes and walls and roofs are not. Readers may think the atlas only looked at glass in depth.
- **Option:** (a) add pages for walls and roofs on the same template (definition, why it matters). Symmetry, and one link per element for sharing; more text to maintain. (b) remove the glass page and move its definition and "Porque importa" into the homes chapter under the map. Fewer pages; loses a shareable URL. (c) keep as is, and rename the menu item `Exemplo: vidro simples` / `Example: single glazing` to say why it stands alone.
- **Priority:** Option

### D17. "Quase metade (44%)"
- **Where:** `glass.standfirst` pt and en.
- **Problem:** 44% is closer to "four in ten" than to "almost half". A journalist will repeat "quase metade" and be corrected. The phrase is also typed text tied to a number that can change.
- **Change:**
  - pt: `{glass_single} dos certificados com janelas registadas ainda têm vidro simples na janela principal. Nas casas anteriores a 1981 são {glass_single_pre1981_min} a {glass_single_pre1981_max}; nas posteriores a 2006, só {glass_single_post2006}. O mapa é, em boa parte, um mapa da idade das casas.`
  - en: `{glass_single} of certificates that record windows still have single glazing in the main window. In homes built before 1981 it is {glass_single_pre1981_min} to {glass_single_pre1981_max}; after 2006, only {glass_single_post2006}. The map is largely a map of building age.`
- **Priority:** should

### D18. Option: show the age gradient the glass page talks about
- **Where:** `Indicator.svelte`; data already published in `static/data/figures/q2_period.csv`.
- **Problem:** The standfirst's key claim, that the map is mostly a map of building age, is only in words. A small bar chart is the most quotable image the page could have.
- **Option:** (a) a horizontal bar chart, single glazing by construction period (≤1945 … 2011–2021), title pt `Quanto mais antiga a casa, mais vidro simples`, en `The older the home, the more single glazing`, with the share recording windows in each period as a note. (b) the same as a dot strip with all three elements (walls range, glass, roofs). Richer, but busier on a phone. (c) no chart.
- **Priority:** Option

### D19. In Portuguese, "cobertura" means both roof and coverage
- **Where:** `ind.coverage.name` "Cobertura"; `glass.def.coverage` "Cobertura: 77% dos certificados registam janelas"; `data.standfirst` "A cobertura segue o mercado da habitação"; dictionary "Cobertura dos certificados"; `data.file.q8`; method P8. Next to `ind.roof_uninsulated.name` "Coberturas" and "cobertura sem isolamento".
- **Problem:** On the glass page, the label "Cobertura" in the definition box sits in an atlas whose main subject includes *coberturas* (roofs). In the people/climate texts "cobertura" is always the roof. Readers will misread "a cobertura segue o mercado da habitação".
- **Change:** keep "cobertura" for roofs only. For coverage:
  - `ind.coverage.name` pt: `Certificados por casa`; `ind.coverage.long` stays `Certificados por alojamento familiar`.
  - `glass.def.coverage` pt: `Registo`; `glass.def.coverage.v` pt: `{coverage_glass} dos certificados registam as janelas.` (en "Coverage" can stay.)
  - `data.standfirst`: see D33.
  - `data.file.q8` pt: `certificados por casa, por freguesia`.
  - dictionary heading pt: `Certificados por casa (O que os dados veem)`; column row `coverage` pt: `certificados por alojamento familiar (pode passar de 1)`.
  - In `methods.pt.md` P8, replace "**Cobertura** =" by "**Certificados por casa** (cobertura) =" at first use, then "certificados por casa" thereafter.
- **Priority:** should

---

## D. O clima

### D20. The headline 28% needs its base, and "muito vidro" overstates the rule
- **Where:** `climate.standfirst` (pt, en), and so the meta description.
- **Problem:** The 28% is out of the 22% of certificates that record roof and window orientation, mostly houses and top-floor flats. Without that, the shared line is "28% das casas em risco de sobreaquecimento". "Muito vidro virado a sul e poente" stands for "at or above the median for the home type", which by construction is about half of homes. That is "more than typical", not "a lot".
- **Change:**
  - pt: `Não. Nas zonas de inverno mais frio do continente, as paredes não estão mais isoladas do que nas zonas amenas, mesmo comparando casas da mesma idade. No verão, entre as casas em que o risco se pode avaliar ({q3q5_heat_base_share} dos certificados, sobretudo moradias e últimos andares), {q3q5_heat_risk} juntam três fatores de sobreaquecimento: cobertura sem isolamento, mais vidro virado ao sol do que a casa típica e uma zona de verão quente.`
  - en: `No. In the mainland's coldest winter zones, walls are no better insulated than in the mild zones, even comparing homes of the same age. In summer, among the homes where the risk can be assessed ({q3q5_heat_base_share} of certificates, mostly houses and top-floor flats), {q3q5_heat_risk} combine three overheating factors: an uninsulated roof, more sun-facing glass than the typical home, and a hot summer zone.`
- **Priority:** must

### D21. The overheating map leaves its two darkest colours empty
- **Where:** `indicators.js` → `heat_risk` uses `...share` (breaks 20/40/60/80, legend 0–100%).
- **Problem:** Recomputed from `parish_q3q5.csv` (shown, applicable parishes): 626 parishes under 20%, 1 316 at 20–40%, 51 at 40–60%, and none above. The map uses 3 of 5 colours. The legend runs to 100% for a variable that tops out near 50%, and the contrast between parishes is mostly lost. With breaks 10/20/30/40 the same parishes spread 99 / 527 / 912 / 404 / 51.
- **Change:** for `heat_risk` set `breaks: [0.1, 0.2, 0.3, 0.4]`, `domain: [0, 1]`, `ends: [0, null]` (legend 0%, 10%, 20%, 30%, 40%, "≥ 40%"), and `bar: [0, 0.6]` for the readout.
- **Option (the wall maps, same issue in reverse):** with the shared 20-point breaks, the upper wall reading puts 2 333 of 2 733 parishes in the top two classes, and walls in cold zones 1 740 of 2 078. (a) Keep shared breaks for all element maps. A given colour means the same percentage on every homes map, which is what makes the low/high comparison visible. (b) Give the upper-reading and cold-zone maps their own breaks (60/70/80/90). More contrast within each map, but the same colour then means different values on the two wall readings. A reader flipping between them would be misled unless the legend makes it obvious.
- **Priority:** must (heat_risk); Option (walls)

### D22. Overheating map title, subtitle and definition
- **Where:** `ind.heat_risk.title`, `.sub`, `.def`, `.legend` (pt, en).
- **Problem:** Same as D20. Also, the title says "certificados avaliáveis" without saying what that means.
- **Change:**
  - `title` pt: `Das casas em que o risco se pode avaliar, {q3q5_heat_risk} juntam cobertura sem isolamento, vidro ao sol acima do típico e verão quente`
  - `title` en: `Of the homes where the risk can be assessed, {q3q5_heat_risk} combine an uninsulated roof, above-typical sun-facing glass and a hot summer`
  - `sub` pt: `Cobertura sem isolamento, vidro a sul e poente acima do típico e zona de verão quente (V2 ou V3); avaliável em {q3q5_heat_base_share} dos certificados`
  - `sub` en: `Uninsulated roof, more south- and west-facing glass than typical, and a hot summer zone (V2 or V3); assessable for {q3q5_heat_base_share} of certificates`
  - `def` pt: `Percentagem de certificados em risco, entre os que registam a cobertura e a orientação das janelas (sobretudo moradias e últimos andares). Um certificado está em risco quando junta três coisas: cobertura sem isolamento; pelo menos tanto vidro virado a sul, sudoeste ou poente como metade das casas do mesmo tipo ({q3q5_heat_large_sw_m2_edificio} m² nas moradias, {q3q5_heat_large_sw_m2_fracao} m² nos apartamentos); e uma zona de verão quente (V2 ou V3). As sombras e as proteções solares não entram, porque os dados não as distinguem.`
  - `def` en: `Share of certificates at risk, among those that record the roof and which way the windows face (mostly houses and top-floor flats). A certificate is at risk when three things hold: an uninsulated roof; at least as much south-, south-west- or west-facing glass as half the homes of its type ({q3q5_heat_large_sw_m2_edificio} m² for houses, {q3q5_heat_large_sw_m2_fracao} m² for flats); and a hot summer zone (V2 or V3). Shading and sun protection are not taken into account, because the data don't tell them apart.`
  - Replace "muito vidro" with "vidro ao sol acima do típico" / "above-typical sun-facing glass" in `climate.point.2`, `climate.point.3`, `ind.heat_v2_exposed.def`, `data.file.q3q5` (no change needed there) and the dictionary row `heat_risk`.
- **Priority:** should

### D23. Point 2: the sensitivity sentence is hard to follow
- **Where:** `climate.point.2`.
- **Problem:** "as casas com mais vidro costumam ter a cobertura isolada, e as que não a têm costumam ter pouco vidro" makes the reader decode "as que não a têm". "13% na zona mais quente" reads as "13% of homes in V3", but it is 13% of all assessable homes.
- **Change:**
  - pt: `O risco de sobreaquecimento só se pode avaliar em {q3q5_heat_base} certificados ({q3q5_heat_base_share} do total): os que registam a cobertura e a orientação das janelas, sobretudo moradias e últimos andares. Desses, {q3q5_heat_risk} estão em risco: {q3q5_heat_risk_strict} na zona de verão mais quente (V3) e os restantes na V2. O mapa depende muito da regra. Nas freguesias de casas antigas, a cobertura costuma não ter isolamento, mas as janelas são pequenas; nas de casas recentes, há mais vidro, mas a cobertura costuma estar isolada. Poucas casas juntam as duas coisas, por isso uma pequena mudança no que conta como «vidro acima do típico» muda as freguesias que sobressaem.`
  - en: `Overheating risk can only be assessed for {q3q5_heat_base} certificates ({q3q5_heat_base_share} of all): those that record the roof and which way the windows face, mostly houses and top-floor flats. Of those, {q3q5_heat_risk} are at risk: {q3q5_heat_risk_strict} in the hottest summer zone (V3) and the rest in V2. The map depends a lot on the rule. In parishes of older homes, roofs tend to be uninsulated but windows are small; in parishes of newer homes there is more glass, but the roof tends to be insulated. Few homes have both, so a small change in what counts as 'above-typical glass' changes which parishes stand out.`
- **Could:** append the national range across the five tested thresholds (method: 20% to 30%) as new facts keys `heat_risk_variant_min` / `heat_risk_variant_max`: pt `(conforme a regra, a percentagem nacional vai de {…} a {…})`, en `(depending on the rule, the national share ranges from {…} to {…})`.
- **Priority:** should

### D24. The "hotter summers" exercise: one idea, said once
- **Where:** `climate.point.3`; `ind.heat_v2_exposed.name`, `.long`, `.title`, `.sub`, `.def`, `.legend`.
- **Problem:** The texts bring in a second tier ("risco mais alto") without naming it, count the same 59 356 certificates twice ("já contam nos 28%"), and end on a sentence ("os sítios mais quentes não podem piorar") that sounds like a finding but is a limit of the exercise. Readers will come away thinking "59 356 more homes at risk", which is not what it says.
- **Change:**
  - `climate.point.3` pt: `Um exercício: se os verões da zona V2 ficassem como os da V3, quantas casas passariam a juntar os três fatores na zona mais quente? Hoje são {q3q5_heat_risk_strict_count} certificados, todos na V3. Juntar-se-lhes-iam os {q3q5_heat_v2_exposed_count} certificados da V2 que já têm cobertura sem isolamento e vidro ao sol acima do típico: ao todo, {q3q5_heat_risk_count}. Não é uma previsão do clima. Usa as zonas de hoje e não diz nada sobre a V3 ficar ainda mais quente, porque o regulamento não tem zona acima da V3.`
  - `climate.point.3` en: `An exercise: if summers in zone V2 became like those in V3, how many homes would combine all three factors in the hottest zone? Today there are {q3q5_heat_risk_strict_count} certificates, all in V3. They would be joined by the {q3q5_heat_v2_exposed_count} certificates in V2 that already have an uninsulated roof and above-typical sun-facing glass: {q3q5_heat_risk_count} in all. It isn't a climate forecast. It uses today's zones and says nothing about V3 getting hotter still, because the regulation has no zone above V3.`
  - `name` pt `Se a V2 aquecer` (keep); en `If V2 gets hotter`.
  - `long` pt: `Casas da zona V2 que ficariam na zona mais quente se os verões da V2 aquecessem`; en: `Homes in zone V2 that would be in the hottest zone if V2 summers got hotter`.
  - `title` pt: `Se os verões da V2 ficassem como os da V3, mais {q3q5_heat_v2_exposed_count} certificados juntariam os três fatores na zona mais quente`; en: `If V2 summers became like V3's, {q3q5_heat_v2_exposed_count} more certificates would combine all three factors in the hottest zone`.
  - `sub` pt: `Percentagem de certificados avaliáveis que estão na zona V2 com cobertura sem isolamento e vidro ao sol acima do típico`; en: `Share of assessable certificates that are in zone V2 with an uninsulated roof and above-typical sun-facing glass`.
  - `def` pt: `Percentagem de certificados de cada freguesia que estão na zona de verão V2 e têm cobertura sem isolamento e vidro virado a sul e poente acima do típico, entre os que registam a cobertura e a orientação das janelas. Estas casas já estão em risco hoje; no exercício, passariam a estar na zona mais quente. Exercício sobre as zonas de hoje, não uma previsão.`; en: `Share of each parish's certificates that are in summer zone V2 and have an uninsulated roof and above-typical south- and west-facing glass, among those that record the roof and which way the windows face. These homes are already at risk today; in the exercise, they would be in the hottest zone. An exercise on today's zones, not a forecast.`
  - `legend` pt `Mais escuro = mais certificados que mudariam de zona`; en `Darker = more certificates that would change zone` (subject to D6).
- **Priority:** should

### D25. The cold-zone map's title claims a comparison the map can't show
- **Where:** `ind.i23_wall_high.title`.
- **Problem:** "Nas zonas de inverno frio, as paredes não estão mais isoladas do que no resto do continente". The map shows only I2/I3 certificates, so the "resto do continente" is blank or absent. The comparison is in point 1.
- **Change:**
  - pt: `Nas zonas de inverno mais frio, até {q3q5_i23_wall_uninsulated_high} dos certificados registam paredes sem isolamento, quase tanto como no resto do continente`
  - en: `In the coldest winter zones, up to {q3q5_i23_wall_uninsulated_high} of certificates record uninsulated walls, almost as many as in the rest of the mainland`
- **Priority:** should

### D26. Chapter title repeats "estão"
- **Where:** `climate.title` pt "As casas estão preparadas para o clima onde estão?".
- **Change:** pt: `As casas estão preparadas para o clima do sítio onde ficam?`, or shorter, `As casas estão feitas para o seu clima?`. en can stay.
- **Priority:** could

---

## E. As pessoas

### D27. The standfirst states the renovation finding more firmly than point 2 allows
- **Where:** `people.standfirst` (pt, en).
- **Problem:** "nas freguesias mais ricas há mais casas antigas com vidro duplo e cobertura isolada" is stated flat. Point 2 then says these are upper bounds with likely selection (old homes that record windows may be the renovated ones), and that glass only rises in the top two tenths. The quotable line is the unhedged one.
- **Change:**
  - pt: `As casas com vidro simples estão quase tanto nas freguesias ricas como nas pobres: pesa mais a idade das casas do que o rendimento. O rendimento nota-se na renovação: onde vive o quinto mais rico da população, há mais casas antigas com vidro duplo e cobertura isolada, embora estes números sejam máximos. As pessoas com 65 ou mais anos vivem nas freguesias com mais vidro simples quase na mesma proporção que o resto da população.`
  - en: `Single glazing is almost as common in rich parishes as in poor ones: building age matters more than income. Income shows in renovation: where the richest fifth of the population lives, more old homes have double glazing and an insulated roof, though these figures are upper bounds. People aged 65 or over live in the parishes with the most single glazing in about the same proportion as everyone else.`
- **Priority:** should

### D28. The income map's title is its legend, and understates the range
- **Where:** `ind.income_2021.title` (pt, en).
- **Problem:** "vai de menos de 9000 € a mais de 14 000 €" restates the class breaks. The real parish range is 6 075 € to 33 554 €. The national figure (14 360 €) sits above the top break, because income is concentrated in populous urban parishes, and that is the interesting fact. Half of parishes are under about 10 580 €.
- **Change:** add facts key `income_median_parish_2021` in `q6_q7_people.ipynb`, then:
  - pt: `Em metade das freguesias, o rendimento médio por contribuinte fica abaixo de {q6q7_income_median_parish_2021} €; no conjunto do país é de {q6q7_income_pt_2021} €`
  - en: `In half of parishes, mean income per taxpayer is below €{q6q7_income_median_parish_2021}; across the country it is €{q6q7_income_pt_2021}`
  - Add to `ind.income_2021.def` (pt): ` A média do país é mais alta do que a da maioria das freguesias porque os rendimentos mais altos se concentram nas freguesias urbanas, onde vive muita gente.` (en): ` The national figure is higher than in most parishes because higher incomes are concentrated in populous urban parishes.`
  - Check that the `FACT_FORMATS` default prints these as integers ("10 580", "10,580").
- **Priority:** must

### D29. Points 3 and 4: ratios that readers can't parse
- **Where:** `people.point.3`, `people.point.4`.
- **Problem:** "(1,08 vezes), talvez um pouco mais" leaves the reader guessing what is 1.08 times what, and what "talvez um pouco mais" rests on (the interval 1.00–1.17 is published but not shown). "tem 1,14 vezes a sua parte de agregados sobrelotados" makes "a sua parte" ambiguous.
- **Change:**
  - `point.3` pt: `O quinto das freguesias com mais vidro simples tem {q6q7_residents_in_worst_glass} dos residentes do país e {q6q7_over65_in_worst_glass} das pessoas com 65 ou mais anos. A razão entre as duas é {q6q7_ratio_over65_worst_glass} (margem de incerteza de {q6q7_ratio_over65_worst_glass_lo} a {q6q7_ratio_over65_worst_glass_hi}): os mais velhos estão lá quase na mesma proporção que o resto da população, talvez um pouco mais.`
  - `point.3` en: `The fifth of parishes with the most single glazing has {q6q7_residents_in_worst_glass} of the country's residents and {q6q7_over65_in_worst_glass} of people aged 65 or over. The ratio between the two is {q6q7_ratio_over65_worst_glass} (uncertainty range {q6q7_ratio_over65_worst_glass_lo} to {q6q7_ratio_over65_worst_glass_hi}): older people live there in about the same proportion as everyone else, perhaps slightly more.`
  - `point.4` pt: `A sobrelotação afeta {q6q7_overcrowded_share} dos agregados. No quinto das freguesias com mais vidro simples, os agregados sobrelotados estão {q6q7_overcrowded_ratio_worst_glass} vezes mais representados do que o conjunto dos agregados: um pouco acima do que seria de esperar.`
  - `point.4` en: `Overcrowding affects {q6q7_overcrowded_share} of households. In the fifth of parishes with the most single glazing, overcrowded households are {q6q7_overcrowded_ratio_worst_glass} times as represented as households overall: slightly more than expected.`
  - Check in the notebook that `overcrowded_ratio_worst_glass` is (share of overcrowded households in those parishes) ÷ (share of all households in those parishes). If it is defined otherwise, adjust the wording.
- **Priority:** should

### D30. Option: the chapter's question promises individual-level answers
- **Where:** `people.title` "Quem vive nas casas mais frágeis?" / "Who lives in the most fragile homes?".
- **Problem:** The data are parish averages, and the page's own note says it is "not proof that the same people live in the most fragile homes". The title asks exactly what the data can't answer, and the standfirst then answers a different question.
- **Option:**
  - (a) pt `As casas mais frágeis estão onde vivem os mais pobres e os mais velhos?` / en `Are the most fragile homes where the poorest and oldest people live?`. Answerable at parish level, and the standfirst's answer ("quase não") fits it. Longer.
  - (b) pt `Onde vivem as pessoas mais expostas?` / en `Where do the most exposed people live?`. Short; keeps the human focus; "expostas" needs the standfirst to define it.
  - (c) keep the current title. Most engaging; slightly overpromises.
- **Priority:** Option

### D31. Option: show the chapter's answer, not only income
- **Where:** `Chapter.svelte` (people); data in `static/data/figures/q6_income_deciles.csv`; the dictionary already documents `bivar_income_glass`.
- **Problem:** The page's finding is a *relationship* (single glazing flat across income; renovation rising at the top). The only figure is a map of income alone, which can't show it.
- **Option:**
  - (a) a small line chart over the ten income tenths: single glazing (all certificates) and old homes with double glazing. Title pt `O vidro simples quase não muda com o rendimento; a renovação das casas antigas sobe nas freguesias mais ricas`, en `Single glazing barely changes with income; renovation of old homes rises in the richest parishes`. Clear, phone-friendly; the "upper bound" caveat goes in the note.
  - (b) the planned 3×3 bivariate map (income tercile × single-glazing tercile, `bivar_income_glass_sure`). Shows *where*; harder to read, and `viz-plan.md` itself warns about the closest cell pair.
  - (c) both, chart first.
  - (d) neither.
- **Priority:** Option

### D32. English note wording
- **Where:** `people.fig.note` en.
- **Change:** en: `This shows where things overlap on the map, not that the same people live in the most fragile homes.`
- **Priority:** could

---

## F. O que os dados veem

### D33. The standfirst opens with an exclusion, not the answer
- **Where:** `data.standfirst` (pt, en).
- **Problem:** "Sem as casas construídas depois dos Censos, …" makes the reader parse a technicality before the number. It also misses the point that matters most for trust: the certificates over-represent recent homes, so the atlas is optimistic.
- **Change:**
  - pt: `Os certificados válidos equivalem a {q8q9_coverage} das casas (alojamentos familiares dos Censos 2021), e a bastante menos no interior. Não são uma amostra ao acaso: há mais onde há mais casas arrendadas, mais construção recente e rendimentos mais altos, e mostram mais casas recentes do que as que existem. Por isso os números do atlas tendem a ser otimistas.`
  - en: `Valid certificates amount to {q8q9_coverage} of homes (family dwellings in the 2021 census), and to much less inland. They are not a random sample: there are more where there are more rented homes, more recent construction and higher incomes, and they show more recent homes than actually exist. So the atlas's figures tend to be optimistic.`
  - Move the exclusion into `data.point.1`, pt: `Sem contar as casas construídas depois dos Censos, os certificados válidos equivalem a {q8q9_coverage} dos alojamentos familiares (e a {q8q9_coverage_usual} se divididos só pelos de residência habitual). Na freguesia mediana, {q8q9_coverage_median_parish}.`; en: `Leaving out homes built after the census, valid certificates amount to {q8q9_coverage} of family dwellings (and to {q8q9_coverage_usual} if divided by main homes only). In the median parish, {q8q9_coverage_median_parish}.`
- **Priority:** should

### D34. Point 3 compares 47% with 57%, while the headline is 44%
- **Where:** `data.point.3` (pt, en); `methods*.md` P8/Q8 ("47% → 57%").
- **Problem:** The reader has seen "44%" on every page. Here "o vidro simples passa de 47% para 57%" looks like a different number for the same thing. 47% is the share among certificates that record both windows *and* a construction period. "Pesam 12 a 13 pontos mais" is also jargon and awkward pt.
- **Change:**
  - pt: `Os certificados mostram mais casas recentes do que as que existem: as casas construídas a partir de 2001 pesam mais {q8q9_coverage_newer_houses_pp_min} a {q8q9_coverage_newer_houses_pp_max} pontos percentuais nos certificados de edifícios inteiros do que nos edifícios dos Censos. Por isso os números do atlas são, em geral, otimistas. Um exemplo: entre os certificados que registam as janelas e o período de construção, {glass_single_with_band} têm vidro simples; se as casas pesassem como no parque real, por idade, seriam {glass_single_stock_weighted}.`
  - en: `Certificates show more recent homes than actually exist: homes built since 2001 weigh {q8q9_coverage_newer_houses_pp_min} to {q8q9_coverage_newer_houses_pp_max} percentage points more among whole-building certificates than among census buildings. So the atlas's figures are, in general, optimistic. For example, among certificates that record both the windows and the construction period, {glass_single_with_band} have single glazing; weighted to the real age of the housing stock, it would be {glass_single_stock_weighted}.`
  - Same clarification in `methods.pt.md` / `methods.md`, wherever "47% → 57%" appears: pt `(47% nos certificados com janelas e período registados → 57% com o peso real de cada período)`, en `(47% among certificates with windows and period recorded → 57% with each period's real weight)`, keeping the numbers as they are generated.
- **Priority:** must

### D35. "Ainda está por confirmar no texto da lei" is a to-do note shipped to readers
- **Where:** `data.point.4` (pt, en); `methods*.md` P8 "Limites".
- **Problem:** A journalist reads that the author hasn't checked the law. Secondary sources (e.g. legal guides citing DL 101-D/2020) give 10 years for residential certificates, but the consolidated text should be checked before publishing either version.
- **Change:** check the consolidated Decreto-Lei n.º 101-D/2020 (and Portaria n.º 138-I/2021) on diariodarepublica.pt, then use one of:
  - **If confirmed:** pt `Os certificados de habitação valem 10 anos (Decreto-Lei n.º 101-D/2020, art. {n}.º), e o ficheiro não traz a data de emissão de cada um. Segundo a ADENE, as moradias independentes com 50 m² de área útil ou menos estão isentas de certificação (art. 18.º); estas casas podem por isso estar sub-representadas.` en `Residential certificates are valid for 10 years (Decree-Law 101-D/2020, art. {n}), and the file has no issue date per certificate. According to ADENE, detached houses with 50 m² of floor area or less are exempt from certification (art. 18), so these homes may be under-represented.`
  - **If not settled:** pt `O ficheiro traz só os certificados válidos, sem a data de emissão de cada um. Segundo a ADENE, …` (rest as above); en `The file only has valid certificates, without each one's issue date. According to ADENE, …`.
  - Make the same edit in both method files.
- **Priority:** should

### D36. Excel instructions don't match what Excel in Portuguese shows
- **Where:** `data.excel` pt.
- **Problem:** In pt-PT Excel the import dialog has no "separador decimal" choice. Numbers like `0.444` get read as text or as 444 unless the locale is set. A user who follows the current text gets broken numbers and blames the data.
- **Change:** pt: `Para abrir no Excel em português: Dados › Obter Dados › De Texto/CSV; em «Origem do ficheiro» escolha «65001: Unicode (UTF-8)» e em «Delimitador» escolha «Vírgula»; depois clique em «Transformar Dados» e, em cada coluna numérica, Alterar Tipo › Utilizar Região › Inglês (Estados Unidos). As proporções vêm entre 0 e 1: formate-as como percentagem.` (Check the exact menu labels in a current pt-PT Excel before publishing.)
- **Option:** also publish each file with `;` separator and `,` decimals (`…_excel-pt.csv`). Opens with a double-click in pt Excel; two versions of every file to keep in sync.
- **Priority:** should

### D37. Option: question 9 data is published but no page uses it
- **Where:** `static/data/municipio_q9.csv`, `figures/q9_*.csv`, `facts_q8q9.json` (`q9_*`), method P9 "(em preparação: ainda não está no atlas)" with full results.
- **Problem:** A re-user finds a file and published numbers (64 municipalities improving, 6 worsening) that the site doesn't present, document in the dictionary or offer for download. A journalist may quote the method's P9 section as an atlas finding.
- **Option:** (a) publish P9 as a chapter or a section of chapter 4. Uses finished work, but needs its own review. (b) remove the P9 files and facts from `static/data` and shorten the P9 method section to one line, "Em preparação", until it is published. Cleanest. (c) keep everything as is, but add the P9 files to the dictionary and README, marked "não apresentado no atlas".
- **Priority:** Option

### D38. Option: municipality files
- **Where:** `static/data/municipio_*.csv`: published, used by the readout, not offered or documented.
- **Problem:** Municipal staff and journalists often want the municipality table, which already exists.
- **Option:** (a) list them under "Descarregar os dados" with dictionary entries; (b) leave them as internal files and say so in the README.
- **Priority:** Option

---

## G. Dictionary, method and data README

### D39. The dictionary names files that the download page calls something else
- **Where:** `dictionary.js` `file:` (`parish_q1q2.csv` …); downloads named by `mapdata.js` (`casas-para-viver_freguesias_isolamento_2026-02.csv`, en `…_parishes_insulation_2026-02.csv`).
- **Problem:** Someone who downloaded `casas-para-viver_freguesias_clima_2026-02.csv` won't find that name in the dictionary.
- **Change:** in `Dictionary.svelte`, show the download name for the page language with `downloadName(k, lang)`, followed by the server name in small type: pt `(no servidor: parish_q3q5.csv)`, en `(on the server: parish_q3q5.csv)`. In `site/static/data/README.md`, add a column "Download name (pt / en)" to the Files table.
- **Priority:** must

### D40. Wrong units in the dictionary
- **Where:** `dictionary.js`, parish_q6q7 and parish_q8 sections.
- **Problem:** Re-users will misuse the columns:
  - `households, overcrowded, overcrowded_share`: all labelled "número", but `overcrowded_share` is a proportion;
  - `residents, residents_65, over65_share`: "número", but `over65_share` is a proportion;
  - `income_2021, rented, new_buildings, flats, vacant_second, density_log`: all "percentagem (0–1)", but `income_2021` is euros and `density_log` is log₁₀ of residents per km².
- **Change:** split into one row per unit:
  - `households, overcrowded` | pt `alojamentos de residência habitual e os sobrelotados (Censos 2021)` en `main homes and overcrowded ones (2021 census)` | count
  - `overcrowded_share` | pt `parte dos alojamentos de residência habitual sobrelotados` en `share of main homes that are overcrowded` | share
  - `residents, residents_65` | pt `residentes e residentes com 65 ou mais anos (Censos 2021)` en `residents and residents aged 65 or over (2021 census)` | count
  - `over65_share` | pt `parte dos residentes com 65 ou mais anos` en `share of residents aged 65 or over` | share
  - in parish_q8: `income_2021` | pt `rendimento bruto declarado por contribuinte, média da freguesia` en `gross declared income per taxpayer, parish mean` | euros
  - `rented, new_buildings, flats, vacant_second` | pt `parte de alojamentos arrendados, de edifícios recentes, em prédios, e vagos ou de uso secundário` en `share of homes rented, in recent buildings, in blocks of flats, and vacant or second homes` | share (check each definition in the notebook, and write "recent" with its years)
  - `density_log` | pt `log₁₀ dos residentes por km²` en `log₁₀ of residents per km²` | pt `logaritmo` en `logarithm`
- **Priority:** must

### D41. "Percentagem (0–1)" is a contradiction in Portuguese
- **Where:** `dictionary.js` `share.pt`, `pp.pt`; `dict.standfirst` pt "As percentagens estão entre 0 e 1."
- **Problem:** A *percentagem* runs from 0 to 100. Values from 0 to 1 are *proporções*. Re-users will multiply or not, depending on which word they trust.
- **Change:**
  - `share.pt`: `proporção (0–1; 0,25 = 25%)`; `share.en`: `share (0–1; 0.25 = 25%)`
  - `pp.pt`: `diferença de proporções (0,05 = 5 pontos percentuais)`; `pp.en`: `difference of shares (0.05 = 5 percentage points)`
  - `dict.standfirst` pt: `O que quer dizer cada coluna dos ficheiros que pode descarregar. As proporções estão entre 0 e 1: 0,25 quer dizer 25%.`; en: `What each column in the downloadable files means. Shares are between 0 and 1: 0.25 means 25%.`
  - In the meaning texts, "percentagem de certificados …" can stay: it describes the concept, not the unit.
- **Priority:** should

### D42. The method page needs a reader's summary on top
- **Where:** `methods.pt.md`, `methods.md`; `method.standfirst`.
- **Problem:** The page says it is "em linguagem simples", but a reader meets "Bayes empírico", "√(G/(G−1))", "distância de Cook" and decision tables marked *Em aberto* before finding the five things they need to quote the atlas correctly. "Em aberto" on so many rows reads as "unfinished" to a journalist.
- **Change:** directly after the title, add a box "O essencial" / "The essentials":
  - pt:
    - `Conta-se por certificado energético, não por casa. Os certificados equivalem a {q8q9_coverage} das casas e mostram mais casas recentes do que as que existem, por isso os números tendem a ser otimistas.`
    - `Cada percentagem conta só os certificados que registam esse elemento: quase todos registam as paredes, {coverage_glass} as janelas e {coverage_roof} a cobertura.`
    - `As paredes são sempre um intervalo, porque um tipo de parede muito comum não diz se tem isolamento.`
    - `Nas freguesias com poucos certificados, o mapa mostra uma estimativa ajustada, puxada para o valor do município, com a sua margem de incerteza.`
    - `As zonas climáticas são as de cada certificado; o exercício de verões mais quentes usa as zonas de hoje e não é uma previsão.`
  - en:
    - `Counts are of energy certificates, not homes. Certificates amount to {q8q9_coverage} of homes and show more recent homes than actually exist, so the figures tend to be optimistic.`
    - `Each share counts only the certificates that record that element: almost all record walls, {coverage_glass} record windows and {coverage_roof} the roof.`
    - `Walls are always a range, because one very common wall type doesn't say whether it is insulated.`
    - `In parishes with few certificates, the map shows an adjusted estimate, pulled toward the municipality's value, with its uncertainty range.`
    - `Climate zones are those on each certificate; the hotter-summers exercise uses today's zones and is not a forecast.`
  - The method page is Markdown, so it can't use the variables directly. Either render the box from `pt.json`/`en.json` in `Method.svelte` above the Markdown (preferred, so the numbers stay generated), or have the notebook substitute the numbers into the Markdown.
- **Option (the decision tables):** (a) keep them inline. Fully open, but heavy. (b) put each "Alternativas" / "Escolhas em aberto" table inside a `<details>` titled pt `Alternativas consideradas` / en `Alternatives considered`. Same content; the reader's path is shorter. (c) move them to a separate page, "Notas técnicas". Cleanest for readers, but splits the method in two.
- **Priority:** should (summary); Option (tables)

### D43. Method question titles that differ from, or go beyond, the site's
- **Where:** `methods.pt.md` / `methods.md` headings.
- **Problem:** "Q3. Envolventes fracas nos invernos mais frios" is jargon (*envolvente*) and not a question. "Q6. Quem pode pagar a melhoria?" promises an affordability analysis; the section compares income with past renovations. "Q1. Onde estão as casas mais mal isoladas?" differs from the chapter's "Onde estão as casas mal isoladas?".
- **Change:**
  - P1 pt `Onde estão as casas mal isoladas?` / en `Where are the poorly insulated homes?`
  - P3 pt `As casas das zonas mais frias estão mais isoladas?` / en `Are homes in the coldest zones better insulated?`
  - P6 pt `O rendimento conta na renovação das casas?` / en `Does income show in home renovation?`
  - Update the intro list and the table from D5 to match.
- **Priority:** should

### D44. The method glossary defines "Percentagem" by itself
- **Where:** `methods.pt.md` "Palavras usadas aqui": "**Percentagem**: a percentagem de certificados com uma dada característica".
- **Change:** pt: `**Percentagem**: de todos os certificados de uma freguesia que registam um elemento (por exemplo, as janelas), quantos em cada 100 têm uma dada característica (por exemplo, vidro simples).` en (methods.md, same entry): `**Share**: of all the certificates in a parish that record an element (for example, windows), how many in every 100 have a given feature (for example, single glazing).`
- **Priority:** could

---

## H. Maps and charts (interaction)

### D45. On a phone the readout appears below the map, out of sight
- **Where:** `MapSwitch.svelte` `.layout` (one column under 760 px); `Readout.svelte`.
- **Problem:** On a phone, tapping a parish highlights it, but its values appear below the whole map and foot notes, off screen. Readers will think nothing happened.
- **Change:** under 760 px, show a compact readout strip pinned to the map's bottom edge (name, value, "muito provavelmente entre …"), with a link pt `Ver detalhe` / en `See details` that scrolls to the full readout. Alternatively, scroll the full readout into view on selection (`scrollIntoView({block:'nearest'})`), but that moves the page under the reader's finger.
- **Priority:** should

### D46. The table shows no uncertainty
- **Where:** `ParishTable.svelte`.
- **Problem:** The table, which is what "Procure a sua freguesia" opens, shows the adjusted estimate and the observed value, but not the interval. A resident who looks up their parish in the table never sees the uncertainty the map works so hard to show.
- **Change:** add a column, pt `Muito provavelmente entre` / en `Very probably between`, showing `lo–hi`, when the indicator has `lo`/`hi`. With D3, a row also opens the full readout.
- **Priority:** should

### D47. The legend doesn't show where Portugal sits
- **Where:** `Legend.svelte`.
- **Problem:** Readers compare their parish to the national figure, which is only in the title and the readout.
- **Change:** draw a small tick above the legend bar at the national value, labelled pt `Portugal {pt}` / en `Portugal {pt}`, when `fact` is set.
- **Priority:** could

### D48. "Média do município" is not an average of parishes
- **Where:** `map.mun`, `map.mun.only`, `map.tick.mun`.
- **Problem:** The value is the municipality's pooled share over all its certificates, not an average of its parishes. "Média" invites the question "average of what?".
- **Change:** pt `Município {mun} · Portugal {pt}` and `Município {mun}`; en `Municipality {mun} · Portugal {pt}` and `Municipality {mun}`.
- **Priority:** could

### D49. "Toque numa cor" on a desktop
- **Where:** `map.legend.help`.
- **Change:** pt `Toque ou clique numa cor para destacar essas freguesias`; en `Tap or click a colour to highlight those parishes`.
- **Priority:** could

---

## I. Texts, pt (small fixes not covered above)

### D50. Names and readings, used consistently
- **Where:** `ind.any_weak_low.name`/`.long` "Pelo menos um elemento fraco (mínimo)"; wall maps use "(leitura mínima)".
- **Problem:** "mínimo" on its own reads as "minimum value". Elsewhere the same idea is "leitura mínima".
- **Change:** pt `Pelo menos um elemento fraco (leitura mínima)`; en `At least one weak element (lower reading)` (already so).
- **Priority:** could

### D51. Small pt wording
- **Where / Change:**
  - `glass.def.counts` pt "Conta" → `O que se conta`; en "Counts" → `What is counted`.
  - `glass.why` pt: "…numa casa já habitada, por isso este mapa mostra onde ainda há mais por fazer." → `…numa casa já habitada. Este mapa mostra onde ainda há mais por fazer.` en: `…in an occupied home. This map shows where most remains to be done.` ("por isso" / "so" claims a causal link that isn't there.)
  - `data.point.2` pt "Isto vale em todas as versões do cálculo." → `Isto mantém-se com todas as formas de fazer a conta que foram testadas.`; en `This holds in every version of the calculation that was tested.`
- **Priority:** could

## J. Texts, en (small fixes not covered above)

### D52. Unidiomatic English
- **Where / Change:**
  - `ind.over65_share.title` en: "weigh most inland" → `Residents aged 65 or over make up a larger share inland ({q6q7_over65_share_interior} in the inland districts, {q6q7_over65_share_rest} elsewhere)`.
  - `data.point.1` en: drop "i.e. usual residence" (see D33).
  - `ind.coverage.legend` en: "Darker = more certificates per home" is fine; keep it consistent with D6.
  - `about.licence` en: "with credit" → `provided you credit the source`.
- **Priority:** could

---

## K. Accessibility

### D53. The map's alt text doesn't give the finding when the title is generic
- **Where:** `fig.map.alt`.
- **Problem:** The alt text repeats title and subtitle. That works when the title states a finding (most do after D22, D24, D25, D28). For the "Face à idade" maps, whose titles are descriptive ("onde há mais e menos … do que o esperado"), a screen-reader user gets no finding.
- **Change:** give each `*_resid` indicator a finding title from facts: the share of parishes clearly above zero (interval above 0) and clearly below. These need new facts keys `resid_above_<x>` and `resid_below_<x>`. pt e.g. `Descontada a idade das casas, {resid_above_glass_single} das freguesias têm claramente mais vidro simples do que o esperado e {resid_below_glass_single} claramente menos`; en `Allowing for building age, {…} of parishes have clearly more single glazing than expected and {…} clearly less`.
- **Priority:** should

### D54. The people ramp hasn't been checked
- **Where:** `tokens.css` line 9 comment: "provisional … not yet run through the validator".
- **Problem:** Three of the people maps rely on this ramp. Its steps 1–2 (`#f1e9f1`, `#d6c2d9`) are close to each other and to `--nodata`.
- **Change:** run the ramp through the same ordinal checks as the winter and summer ramps (monotone lightness, step gaps, colour-blind ΔE), in light and dark, and adjust before the people chapter is shared.
- **Priority:** should

---

## L. Trust and citation

### D55. The citation's version is a machine id
- **Where:** `about.cite`.
- **Problem:** "versão 20261130T120011" is exact but unreadable. Citation styles also expect an access date for web sources.
- **Change:**
  - pt: `{author} ({year}). Casas para viver: atlas da habitação e do clima. Dados SCE (ADENE) de {release}; versão de {built_date} ({build_id}). {url} (consultado em [data]).`
  - en: `{author} ({year}). Casas para viver: an atlas of housing and climate. SCE data (ADENE), {release} release; version of {built_date} ({build_id}). {url} (accessed [date]).`
  - `{built_date}` is the formatted build date, as in the footer. Leave `[data]` / `[date]` for the reader to fill in.
- **Priority:** should

### D56. The boundary source in the figure credits
- **Where:** `fig.source`, `fig.source.climate`: "INE, freguesias 2013".
- **Problem:** The geometry comes from INE's BGRI 2021, which follows the 2013 boundaries (CAOP). "INE, freguesias 2013" sounds like a 2013 INE dataset.
- **Change:** pt `Fonte: ADENE, SCE, certificados energéticos válidos ({release}); INE, BGRI 2021 (limites das freguesias de 2013).`; en `Source: ADENE, SCE, valid energy certificates ({release}); INE, BGRI 2021 (2013 parish boundaries).`
- **Priority:** could

### D57. Option: a line on independence and funding
- **Where:** `about.who`.
- **Problem:** *Autarcas* and NGOs will ask who paid for it before quoting it.
- **Option:** (a) add, if true, pt `Sem financiamento externo.` / en `No external funding.`; (b) name any funder or employer; (c) leave as is. The owner decides.
- **Priority:** Option

---

Sources consulted for D2 and D35: [Lei n.º 25-A/2025, Diário da República](https://diariodarepublica.pt/dr/detalhe/lei/25-a-2025-910933580); [ECO: Parlamento vota a separação de freguesias](https://eco.sapo.pt/descodificador/parlamento-vota-esta-sexta-feira-a-separacao-de-freguesias-saiba-o-que-esta-em-causa/); [DN: só há novas freguesias depois das eleições autárquicas](https://www.dn.pt/política/só-há-novas-freguesias-depois-das-eleições-autárquicas); [Decreto-Lei n.º 101-D/2020, consolidated text](https://diariodarepublica.pt/dr/legislacao-consolidada/decreto-lei/2020-150571263); [secondary summary of certificate validity](https://forms-legal.com/portugal/real-estate/property/energy-certificate-request-portugal).
