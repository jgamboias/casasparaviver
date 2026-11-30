# Communication review: Casas para viver

Reviewed: the whole repo at commit `c9da308`, which covers the brief, plans, `methods.md`, the data README, the facts files, the site source (`site/src`, both message files, layouts, figures and viz components) and the prerendered HTML in `site/build`. The build in `site/build` is from 29 Nov and older than the current `pt.json`/`en.json`, so every quoted text below comes from the **source** message files. I could not run a fresh build here, so nothing was checked visually at phone width. Claims were checked against `site/static/data/facts*.json` and `figures/q1_distrito.csv`.

Message keys are written as `pt.json › key`. "Both files" means the same key in `pt.json` and `en.json`. New keys must go into both files, because `tools/check-i18n.mjs` fails otherwise. Placeholders such as `{q3q5_heat_risk}` are existing fact variables, flattened by `factVars`.

---

## Verdict

**What works.** The numbers are honest and traceable. No number is typed by hand; every one comes from the facts files. The site keeps saying "certificates, not homes", "what-if, not a projection" and "co-location, not proof", and the readout shows the estimate, its interval and the observed share side by side. The plain-English `methods.md` is unusually good. The visual system is sober, uses no traffic-light colours, and has the hatch for thin data and a separate blank for "does not apply". Each page opens with a question and a standfirst.

**The changes that matter most:**

1. **The home page asks a question the site never answers** ("…a tempo?"). It also has no map and no way to find your own parish, which is the first thing most readers want (C1–C3).
2. **The method sentences sit where the finding should be.** Every map subtitle is a long definition that ends in "Valor estimado com aproximação ao do município…", a phrase a resident won't understand. Map titles name topics ("Frio, calor e…", "Rendimento, idade e sobrelotação…") instead of stating findings (C8, C17, C19).
3. **Three claims say more than the data support.** The people standfirst generalises a glazing-only result to "mal isoladas" and implies cause ("as freguesias mais ricas fizeram mais"). The heat what-if doesn't tell readers that the 59,356 V2 homes are already inside the 28% headline. The walls map shows only the lowest reading (21%) under the label "Paredes sem isolamento" (C10–C12).
4. **Nothing on the site says who made it, how to cite it, under what licence, or where the full method is.** The method exists only in English and only in the repo (C23, C24).
5. **Navigation is half-built in a way readers can see.** Numbering starts at 3, a kicker names a chapter that doesn't exist ("As casas"), and three of the four indicator cards on the home page look like links but aren't (C4, C5).

Count: 49 instructions. 15 must, 23 should, 11 could. Anything marked **Option** is a choice for the owner, not a fix.

---

## A. Whole site: framing, home page, navigation

### C1. The home title promises an answer the site doesn't give · **must** · **Option**

- **Where:** `pt.json › home.title`, `en.json › home.title`; `Home.svelte`.
- **Problem:** "Conseguimos arranjar as nossas casas a tempo?" asks about pace ("in time"). Nothing on the site measures pace. Q9 (the flow of new certificates) isn't published, and `methods.md` says it can't speak to the stock or the 2030 target. A reader who reads the title, standfirst and tiles leaves without an answer to the title question. A journalist will quote the title back as if the atlas had answered it. "Arranjar" is also colloquial ("fix up, tidy"). In pt-PT policy language the work is *reabilitar* or *melhorar o isolamento*.
- **Change:** choose one of these options.
  - **Option A: keep the question and answer it honestly in the standfirst.** Add a new key `home.answer` before the current standfirst. Trade-off: it keeps the hook, but the answer is "we can't tell yet", which is weaker for headlines.
    - pt: «Ainda não se sabe: os dados não dizem a que ritmo as casas estão a ser melhoradas. Dizem onde estão as mais frágeis, quem lá vive e onde a melhoria está a chegar menos.»
    - en: "We can't tell yet: the data don't show how fast homes are being improved. They show where the weakest homes are, who lives there, and where improvements are reaching least."
  - **Option B: retitle to something the site does answer.** Trade-off: it loses the brief's "preferred" title and the time hook, but every word becomes true to the data.
    - pt: «Onde as casas não protegem do frio nem do calor» · en: "Where homes don't keep out the cold or the heat"
    - pt: «Que casas precisam de ser melhoradas, e onde?» · en: "Which homes need improving, and where?"
  - **Option C: keep the title and change the verb only.** Do this only if a pace page (Q9) will be published. pt: «Vamos conseguir melhorar as nossas casas a tempo?» · en unchanged.

### C2. The home standfirst gives a range with no reason for it · **must**

- **Where:** both files › `home.standfirst`.
- **Problem:** "Pelo menos 55%… e até 77%" reads as sloppiness unless the reader learns why there is a range: one wall category doesn't say whether the wall is insulated. "Dos certificados energéticos" is correct, but "Este atlas mostra onde" leads people to read the figures as homes. It is also the `<meta description>`, so it is what appears in search results and link previews.
- **Change:**
  - pt: «Entre {any_weak_low} e {any_weak_high} dos certificados energéticos de habitação registam pelo menos um ponto fraco: paredes ou cobertura sem isolamento, ou vidro simples. O intervalo existe porque um tipo de parede muito comum não diz se tem isolamento. Este atlas mostra onde estão estas casas, freguesia a freguesia, a partir de {certificates} certificados.»
  - en: "Between {any_weak_low} and {any_weak_high} of residential energy certificates record at least one weak point: uninsulated walls or roof, or single glazing. There is a range because one very common wall type doesn't say whether it is insulated. This atlas shows where these homes are, parish by parish, from {certificates} certificates."
  - If C7's "ponto fraco" option is not taken, use "elemento fraco" / "weak element".

### C3. The home page has no map and no way to find your parish · **must**

- **Where:** `site/src/lib/layouts/Home.svelte`.
- **Problem:** The proposal's home page (map, search, then contents) is the right one. The built page is a title, three numbers and a list. Most readers come to look up their own parish, on a phone, and there is no route to it. The only one is opening "Ver dados" under a map and scrolling a table of 2,936 rows, sorted by value.
- **Change:**
  1. Under the standfirst, place the existing `MapSwitch` with `inGroup('homes')`, defaulting to `any_weak_low`. Use the title from C17.
  2. Until the parish search exists, add a name filter to `ParishTable`: a text field above the table that matches accent- and case-insensitively on parish and município. Then put a visible link under the home map that opens the table with the field focused. Label it pt «Procure a sua freguesia na tabela» / en "Find your parish in the table". This doubles as the accessible route.
  3. New keys:
     - `table.filter.label`: pt «Procurar freguesia ou município» / en "Search parish or municipality"
     - `table.filter.empty`: pt «Nenhuma freguesia com esse nome.» / en "No parish with that name."

### C4. Chapter numbering and kickers point to things that don't exist · **must**

- **Where:** `routes.js` (`num: 3`, `num: 4`), `AtlasMenu.svelte` and `Home.svelte` (hard-coded `5`, unnumbered data page), `pt.json › glass.kicker`.
- **Problem:** The menu and contents read "3 O clima · 4 As pessoas · 5 Indicadores". Readers will think chapters 1–2 are missing or broken. The glass page kicker says "Indicadores · As casas", but there is no "As casas" chapter. The reading order also puts climate and people before the indicators page that defines "weak element", which those pages depend on.
- **Change:**
  - Number only what exists, in reading order: **1 Onde estão as casas mal isoladas? (Indicadores) · 2 O clima · 3 As pessoas · 4 Quanto o atlas vê (Dados)**. Give `indicadores` `num: 1`, `o-clima` `num: 2`, `as-pessoas` `num: 3`, `dados` `num: 4`. Remove the hard-coded `5` in `AtlasMenu.svelte` and `Home.svelte`, and render every item from `num`.
  - Menu labels:
    - pt «1 As casas · 2 O clima · 3 As pessoas · 4 O que os dados veem»
    - en "1 The homes · 2 The climate · 3 The people · 4 What the data see"
    - So set `indicators.kicker`: pt «As casas» / en "The homes". The indicator list stays indented under it.
  - `glass.kicker`: pt «As casas · Indicador» / en "The homes · Indicator".
  - Add previous/next links at the end of each page (proposal §1). New keys `nav.prev` pt «Anterior» / en "Previous" and `nav.next` pt «Seguinte» / en "Next".

### C5. Indicator cards on the home page look like links but three aren't · **must**

- **Where:** `Home.svelte`, `.ind-grid`.
- **Problem:** Four bordered cards with colour swatches. Only "Vidro simples" is a link; the other three are grey text in the same box. On a phone, people tap them and nothing happens, and they conclude the site is broken.
- **Change:** link every card. Cards without their own page go to `href('indicadores', lang)` with that indicator selected: add `?i=<code>` and have `MapSwitch` read it on load. If that can't be done now, drop the borders from the non-link cards and add the suffix `ind.soon` pt «(mapa na página As casas)» / en "(map on The homes page)". Linking is better.

### C6. Stat tiles: missing denominators and an odd verb · **should**

- **Where:** both files › `home.tile.glass`, `home.tile.roof`, `home.tile.certs`; `Home.svelte`.
- **Problem:** Tiles get screenshotted on their own. "62% dos certificados com cobertura têm a cobertura sem isolamento" hides that only 31% of certificates record a roof. "certificados energéticos lidos" ("read") sounds odd in both languages.
- **Change:**
  - `home.tile.glass`: pt «dos certificados com janelas registadas têm vidro simples (as janelas estão registadas em {coverage_glass})» / en "of certificates that record windows have single glazing (windows are recorded in {coverage_glass})"
  - `home.tile.roof`: pt «dos certificados com cobertura registada têm a cobertura sem isolamento (só {coverage_roof} registam a cobertura)» / en "of certificates that record a roof have an uninsulated roof (only {coverage_roof} record one)"
  - `home.tile.certs`: pt «certificados energéticos de habitação analisados (fev. 2026)» / en "residential energy certificates analysed (Feb 2026)"
  - Render the tiles with `t(lang, key, vars)` so the placeholders resolve.

### C7. One fixed set of terms, the same in pt and en · **must**

- **Where:** every message, `methods.md`, the data README.
- **Problem:** The same thing has several names. "Combinado" / "Pelo menos um elemento fraco"; "Risco de calor" / "Risco de sobreaquecimento"; "fração" / "apartamento"; "município" in en prose but "Municipality" in the en table; "Parte dos certificados" (a calque of "share") alongside "percentagem"; "casas certificadas" alongside "certificados". Readers who meet two names assume two things.
- **Change:** adopt this glossary and apply it everywhere. The items marked Option are the owner's choice.

| Concept | pt-PT (use) | en (use) | Avoid |
|---|---|---|---|
| unit of the data | certificado (energético de habitação) | (residential energy) certificate | "casas certificadas" in a number sentence; "homes" in a number sentence |
| share | percentagem de certificados | share of certificates | «parte dos certificados» |
| any weak element | **Option:** «ponto fraco» (natural pt-PT) or keep «elemento fraco» | weak point / weak element (match the pt choice) | «Combinado» as a label |
| walls, lower / upper reading | leitura mínima / leitura máxima, glossed once per page | lower / upper reading | "low/high" without a gloss |
| shrunk value | **estimativa ajustada** | **adjusted estimate** | «valor estimado com aproximação ao do município» |
| 95% interval | **margem de incerteza** (glossed: intervalo de 95%) | **uncertainty range** (95% interval) | bare «intervalo de 95%» in the readout |
| overheating | risco de sobreaquecimento (short label: «Sobreaquecimento») | overheating risk (short: "Overheating") | «Risco de calor» / "Heat risk" |
| Tipo_Edificio = Edifício / Fração | moradia ou edifício inteiro / apartamento | house or whole building / flat | «fração» in public text |
| sujeito passivo | contribuinte | taxpayer | «sujeito passivo» outside the source line |
| alojamento familiar (clássico) | alojamento (Censos 2021) | dwelling (2021 census) | |
| residência habitual | residência habitual | main home (usual residence) | "homes of usual residence" |
| município | município | **Option:** "municipality" everywhere, or "município" everywhere with one gloss on the method page. Either way, the same in the table and in prose | mixing the two |
| distrito | distrito (Madeira: «Região Autónoma da Madeira», not distrito) | district | |

### C8. Plain wording for shrinkage, used everywhere · **must**

- **Where:** both files, the last sentence of `ind.wall_uninsulated_low.def`, `ind.glass_single.def`, `ind.roof_uninsulated.def`, `ind.any_weak_low.def` and `ind.i23_wall_high.def`; the envelope sentence of `ind.heat_risk.def` and `ind.heat_v2_exposed.def`; `glass.def.min.v`.
- **Problem:** «Valor estimado com aproximação ao do município: as freguesias com poucos certificados aproximam-se mais dele» is opaque. It is repeated on every map, which is where readers look hardest. The en "shrinkage toward the município" is jargon.
- **Change:** delete those sentences from every `*.def`. Add one key, `map.adjusted`, and show it once per figure in the foot notes (after the source) for every indicator whose `col` ends in `_eb`:
  - pt: «Estimativa ajustada: nas freguesias com poucos certificados, o valor é puxado para o do município, para que o acaso não crie extremos. Quanto mais certificados, menos muda.»
  - en: "Adjusted estimate: in parishes with few certificates the value is pulled toward the município's, so chance doesn't create extremes. The more certificates, the less it moves."
  - For `heat_risk` and `heat_v2_exposed` add `map.adjusted.heat`:
    - pt: «Só a parte das casas com cobertura e janelas fracas é ajustada; a parte de casas em cada zona de verão é a observada, por isso nenhuma freguesia mostra mais risco do que as suas zonas permitem.»
    - en: "Only the share of homes with a weak roof and windows is adjusted; the share of homes in each summer zone is as observed, so no parish shows more risk than its zones allow."
  - `glass.def.min.v`:
    - pt: «{min_n_eb} certificados com janelas registadas por freguesia; com menos, a freguesia aparece tracejada. O mapa mostra a estimativa ajustada; ao escolher uma freguesia vê-se também a margem de incerteza e o valor observado.»
    - en: "{min_n_eb} certificates with windows recorded per parish; with fewer, the parish is hatched. The map shows the adjusted estimate; choosing a parish also shows its uncertainty range and the observed value."

### C9. Readout labels: uncertainty in resident language · **must**

- **Where:** both files › `map.estimated`, `map.ci`, `map.observed`, `map.mun`, `map.selected`; `Readout.svelte`.
- **Problem:** "Intervalo de 95%: 31% a 46%" means nothing to most residents. "Observado: 38% de 212 certificados…" under a different big number looks like a contradiction. "Município 45%" doesn't say whether that is the município's average.
- **Change:**
  - `map.estimated`: pt «Estimativa ajustada» / en "Adjusted estimate"
  - `map.ci`: pt «Muito provavelmente entre {lo} e {hi}» / en "Very probably between {lo} and {hi}"
  - Give the `.ci` line a `title` from a new key `map.ci.help`: pt «Margem de incerteza de 95%: tem em conta quantos certificados há na freguesia.» / en "95% uncertainty range: it accounts for how many certificates the parish has."
  - `map.observed`: pt «Nos certificados da freguesia: {raw} {n}» / en "In the parish's own certificates: {raw} {n}"
  - `map.mun`: pt «Média do município {mun} · Portugal {pt}» / en "Municipality average {mun} · Portugal {pt}"
  - `map.pt`: pt «Portugal {pt}» (unchanged)
  - In the bar SVG, add a two-item key under the bar: a solid tick labelled «município» / "municipality" and a dashed tick labelled «Portugal». Today the ticks are unlabelled.

### C10. The walls map shows only the lowest reading under a plain label · **must**

- **Where:** both files › `ind.wall_uninsulated_low.name`, `.long`, `.def`; `ind.any_weak_low.*`; `indicators.js`.
- **Problem:** "Paredes sem isolamento", 21% nationally, is the reading most favourable to the homes. The other reading is 75%. A journalist taking the parish value from the readout will publish the minimum as the figure. The range is the finding.
- **Change:**
  - `ind.wall_uninsulated_low.name`: pt «Paredes (mínimo)» / en "Walls (lower reading)"
  - `ind.wall_uninsulated_low.long`: pt «Paredes sem isolamento, leitura mínima» / en "Uninsulated walls, lower reading"
  - `ind.any_weak_low.name`: pt «Pelo menos um ponto fraco (mínimo)» / en "At least one weak point (lower reading)"
  - `ind.any_weak_low.long`: same as `.name`.
  - Add a foot note `map.note.walls`, shown on the walls and any-weak maps:
    - pt: «Leitura mínima: um tipo de parede muito comum, «simples ou dupla rebocada, posterior a 1960», não diz se tem isolamento e aqui conta como isolado. Se contar como sem isolamento, o valor nacional passa de {wall_uninsulated_low} para {wall_uninsulated_high}. O valor real está entre os dois.»
    - en: "Lower reading: a very common wall type, 'single or double rendered wall, after 1960', doesn't say whether it is insulated and counts here as insulated. Counted as uninsulated, the national value goes from {wall_uninsulated_low} to {wall_uninsulated_high}. The true value lies between the two."
  - **Option:** add the upper reading as a second indicator (`wall_uninsulated_high`, already in the contract) next to it in the switcher, so readers can flip between them. Trade-off: one more map, but the ambiguity becomes visible instead of footnoted.

### C11. The heat what-if double-counts without saying so · **must**

- **Where:** both files › `climate.point.3`, `ind.heat_v2_exposed.long`, `ind.heat_v2_exposed.def`, `climate.standfirst`.
- **Problem:** The 28% "at risk" (`heat_risk`, V2 or V3) already includes the 59,356 V2 homes: 48,232 + 59,356 = 107,588 = `heat_risk_count`. The what-if only moves them from the broad group into the strict (V3) group. As written, readers will add the two numbers, or believe 59,356 new homes would become at risk. That is the most likely misquote on the site.
- **Change:**
  - `climate.point.3`:
    - pt: «Na zona V2 há hoje {q3q5_heat_v2_exposed_count} certificados com cobertura sem isolamento e muito vidro virado a sul e poente. Já contam nos {q3q5_heat_risk} em risco, que juntam as zonas V2 e V3. Se os verões da V2 passassem a ser como os da V3, a zona mais quente passaria a ter {q3q5_heat_risk_count} certificados em risco em vez de {q3q5_heat_risk_strict_count}. É um exercício sobre as zonas de hoje, não uma previsão do clima. Como a V3 já é a zona mais quente, neste exercício os sítios mais quentes não podem piorar.»
    - en: "Zone V2 has {q3q5_heat_v2_exposed_count} certificates today with an uninsulated roof and a lot of south- and west-facing glass. They are already counted in the {q3q5_heat_risk} at risk, which covers zones V2 and V3. If V2 summers became like V3 summers, the hottest zone would have {q3q5_heat_risk_count} certificates at risk instead of {q3q5_heat_risk_strict_count}. It is an exercise on today's zones, not a climate forecast. Since V3 is already the hottest zone, the hottest places can't get worse in this exercise."
  - `ind.heat_v2_exposed.name`: pt «Se a V2 aquecer» / en "If V2 warms"
  - `ind.heat_v2_exposed.long`: pt «Casas que passariam ao risco mais alto se os verões da V2 aquecessem» / en "Homes that would move to the highest risk if V2 summers warmed"
  - `ind.heat_v2_exposed.def`:
    - pt: «Percentagem de certificados de cada freguesia que estão na zona de verão V2 e têm cobertura sem isolamento e muito vidro virado a sul e poente, entre os que registam cobertura e janelas orientadas. Estas casas já contam no risco de sobreaquecimento; passariam ao grupo da zona mais quente se os verões da V2 ficassem como os da V3. Exercício sobre as zonas de hoje, não uma previsão.»
    - en: "Share of each parish's certificates that are in summer zone V2 and have an uninsulated roof and a lot of south- and west-facing glass, among those that record a roof and oriented windows. These homes already count in the overheating risk; they would join the hottest-zone group if V2 summers became like V3 summers. An exercise on today's zones, not a forecast."

### C12. The people standfirst overclaims · **must**

- **Where:** both files › `people.standfirst`.
- **Problem:**
  1. "Quantas casas estão mal isoladas quase não depende do rendimento" rests on single glazing only (`rho_glass_income` −0.08; deciles 44% vs 40%). Walls and roofs weren't tested this way in the facts.
  2. "as freguesias mais ricas fizeram mais" turns a co-location into an action by the parishes. The upgrade gap also appears only in the two richest tenths.
  3. The page asks "Quem vive nas casas mais frágeis?" but the standfirst never answers *who*.
- **Change:**
  - pt: «Não é sobretudo uma questão de rendimento: as freguesias ricas e as pobres têm quase tanto vidro simples umas como as outras, e o que mais pesa é a idade das casas. O rendimento conta na renovação: nas freguesias mais ricas há mais casas antigas com vidro duplo e cobertura isolada. As pessoas com 65 ou mais anos vivem nas freguesias com mais vidro simples quase na mesma proporção que o resto da população.»
  - en: "It is not mainly about income: rich and poor parishes have almost as much single glazing as each other, and building age matters most. Income shows in renovation: the richest parishes have more old homes with double glazing and an insulated roof. People aged 65 or over live in the parishes with the most single glazing in about the same proportion as everyone else."

### C13. Unbacked claim and wrong verb in people point 4 · **should**

- **Where:** both files › `people.point.4`.
- **Problem:** "concentra-se nas freguesias urbanas" / "the homes with the weakest elements are mostly inland" have no fact behind them in `facts_q6q7.json`. That breaks the project's own "every number from facts" rule in spirit. «Toca» is not the pt-PT verb for this.
- **Change:** either add a fact (for example the rank correlation of overcrowding with density, or its share in Lisboa/Porto metropolitan parishes) and quote it, or drop the clause:
  - pt: «A sobrelotação afeta {q6q7_overcrowded_share} dos agregados. O quinto de freguesias com mais vidro simples tem {q6q7_overcrowded_ratio_worst_glass} vezes a sua parte de agregados sobrelotados: um pouco mais do que seria de esperar.»
  - en: "Overcrowding affects {q6q7_overcrowded_share} of households. The fifth of parishes with the most single glazing holds {q6q7_overcrowded_ratio_worst_glass} times its share of overcrowded households: a little more than expected."

### C14. The "upper bound" caveat doesn't say why · **should**

- **Where:** both files › `people.point.2`.
- **Problem:** "São máximos: só cerca de metade destes certificados regista as janelas" doesn't explain why missing windows make the share a maximum. It also says nothing about roofs, which rest on 40% (methods.md Q6, open item).
- **Change:** replace the last sentence. pt: «São máximos: só cerca de metade destes certificados regista as janelas, e menos ainda a cobertura, e as casas antigas que as registam podem ser justamente as que foram renovadas.» / en: "These are upper bounds: only about half of these certificates record the windows, and fewer still the roof, and the old homes that record them may be the very ones that were renovated." If the roof figure is published as a fact (`old_roof_recorded`), say «e cerca de {old_roof_recorded} a cobertura» / "and about {old_roof_recorded} the roof".

### C15. The representation ratio in plain words · **should**

- **Where:** both files › `people.point.3`.
- **Change:**
  - pt: «O quinto das freguesias com mais vidro simples tem {q6q7_residents_in_worst_glass} dos residentes do país e {q6q7_over65_in_worst_glass} das pessoas com 65 ou mais anos. Ou seja, os mais velhos estão lá quase na mesma proporção que o resto da população ({q6q7_ratio_over65_worst_glass} vezes), talvez um pouco mais.»
  - en: "The fifth of parishes with the most single glazing has {q6q7_residents_in_worst_glass} of the country's residents and {q6q7_over65_in_worst_glass} of people aged 65 or over. So older people live there in about the same proportion as everyone else ({q6q7_ratio_over65_worst_glass} times), perhaps a little more."

### C16. The Azores note is wrong on the people and coverage maps · **must**

- **Where:** `Chapter.svelte` passes `fig.note.azores` to every chapter map.
- **Problem:** On the income, age and crowding maps, "A ADENE não publica certificados" is not the reason: INE publishes those data for the Azores. A reader from the Azores will see the note as an error.
- **Change:** keep `fig.note.azores` for certificate maps. Add `fig.note.azores.people` for the people maps:
  - pt: «Os Açores não aparecem: a ADENE não publica certificados para a região, e o atlas mostra só as freguesias que os certificados cobrem.»
  - en: "The Azores are not shown: ADENE publishes no certificates for the region, and the atlas only shows the parishes the certificates cover."

---

## B. Maps and charts

### C17. Map titles must state the finding, and change with the indicator · **must**

- **Where:** `MapSwitch.svelte` takes one `title` for all options; both files › `climate.fig.title`, `people.fig.title`, `data.fig.title`, `fig.q1b.title`.
- **Problem:** When the reader switches the map from I2/I3 walls to overheating to the V2 what-if, the title stays "Frio, calor e o que mudaria se a zona V2 aquecesse". The screenshot carries a topic, not a finding. "Paredes, janelas e coberturas desenham mapas parecidos" sits above a single map.
- **Change:** add `ind.<code>.title` for every indicator and use it as the figure title in `MapSwitch` (`title={t(lang, \`ind.${code}.title\`, vars)}`). Drop the shared titles. The texts:

| Key | pt | en |
|---|---|---|
| `ind.wall_uninsulated_low.title` | Pelo menos {wall_uninsulated_low} das casas certificadas têm paredes sem isolamento, e podem ser até {wall_uninsulated_high} | At least {wall_uninsulated_low} of certified homes have uninsulated walls, and it may be up to {wall_uninsulated_high} |
| `ind.glass_single.title` | {glass_single} dos certificados com janelas registadas ainda têm vidro simples | {glass_single} of certificates that record windows still have single glazing |
| `ind.roof_uninsulated.title` | {roof_uninsulated} das coberturas registadas não têm isolamento, mais no Alentejo | {roof_uninsulated} of recorded roofs are uninsulated, more so in the Alentejo |
| `ind.any_weak_low.title` | Mais de metade dos certificados regista pelo menos um ponto fraco | More than half of certificates record at least one weak point |
| `ind.i23_wall_high.title` | Nas zonas de inverno frio, as paredes não estão mais isoladas do que no resto do continente | In the cold winter zones, walls are no better insulated than in the rest of the mainland |
| `ind.heat_risk.title` | {q3q5_heat_risk} das casas avaliáveis juntam cobertura sem isolamento e muito vidro ao sol | {q3q5_heat_risk} of assessable homes combine an uninsulated roof with a lot of sun-facing glass |
| `ind.heat_v2_exposed.title` | Se os verões da V2 aquecessem, {q3q5_heat_v2_exposed_count} casas passariam ao risco mais alto | If V2 summers warmed, {q3q5_heat_v2_exposed_count} homes would move to the highest risk |
| `ind.income_2021.title` | O rendimento médio por contribuinte vai de menos de 9000 € a mais de 14 000 € entre freguesias | Mean income per taxpayer ranges from under €9,000 to over €14,000 across parishes |
| `ind.over65_share.title` | Os residentes com 65 ou mais anos pesam mais no interior | Residents aged 65 or over weigh most inland |
| `ind.overcrowded_share.title` | {q6q7_overcrowded_share} dos agregados vivem em casas sobrelotadas | {q6q7_overcrowded_share} of households live in overcrowded homes |
| `ind.coverage.title` | Os certificados cobrem {q8q9_coverage} das casas, mas muito menos no interior | Certificates cover {q8q9_coverage} of homes, but far fewer inland |

Before publishing, verify three of these against the data, because they make a geographic claim that no fact holds yet: roofs and the Alentejo (supported by `q1_distrito.csv`: Portalegre, Beja and Évora are the top 3), over-65 inland, and coverage inland. Better still, add a fact for each.

### C18. Q1-B claims "similar maps" but shows one at a time · **should** · **Option**

- **Where:** `Indicators.svelte`, `Q1B.svelte`, `indicators.standfirst`.
- **Option A:** show the three element maps as small multiples sharing one zoom, as the proposal plans. Trade-off: the claim becomes visible at a glance, but the maps are small on phones (they would stack).
- **Option B:** keep the switcher, retitle per C17, and give the similarity as a number in the standfirst. Add this sentence at the end of `indicators.standfirst`:
  - pt: «Entre freguesias, as três ordenações concordam bastante (correlação de {element_rho_min} a {element_rho_max}, numa escala de −1 a 1).»
  - en: "Across parishes the three rankings agree fairly well (correlation {element_rho_min} to {element_rho_max}, on a scale from −1 to 1)."
  - Check that `element_rho_*` is formatted as a decimal: the `rho` rule in `FACT_FORMATS` matches `_rho_` and so covers it.

### C19. Subtitles are definitions; make them short and move the rest into "Como ler" · **should**

- **Where:** `MapSwitch.svelte` subtitle = `ind.<code>.def`.
- **Problem:** On a phone the subtitle runs to 6–8 lines before the map appears. The finding (title) and the map are pushed below the fold.
- **Change:** add `ind.<code>.sub`, one line each, and use it as the subtitle. Move `.def` into a `<details>` under the legend, with summary `fig.howto` pt «Como ler este mapa» / en "How to read this map".

| Key | pt | en |
|---|---|---|
| `ind.wall_uninsulated_low.sub` | Percentagem de certificados cuja parede principal não tem isolamento (leitura mínima) | Share of certificates whose main wall is uninsulated (lower reading) |
| `ind.glass_single.sub` | Percentagem de certificados cuja janela principal tem vidro simples, entre os que registam janelas | Share of certificates whose main window is single-glazed, among those that record windows |
| `ind.roof_uninsulated.sub` | Percentagem de certificados cuja cobertura principal não tem isolamento, entre os que registam cobertura | Share of certificates whose main roof is uninsulated, among those that record a roof |
| `ind.any_weak_low.sub` | Percentagem de certificados com parede, janela ou cobertura fraca (leitura mínima) | Share of certificates with a weak wall, window or roof (lower reading) |
| `ind.i23_wall_high.sub` | Paredes sem isolamento nas zonas de inverno I2 e I3 (leitura máxima); em branco onde estas zonas não existem | Uninsulated walls in winter zones I2 and I3 (upper reading); blank where these zones don't occur |
| `ind.heat_risk.sub` | Cobertura sem isolamento e muito vidro a sul e poente, numa zona de verão quente (V2 ou V3) | Uninsulated roof and a lot of south- and west-facing glass, in a hot summer zone (V2 or V3) |
| `ind.heat_v2_exposed.sub` | Casas da zona V2 que passariam ao risco mais alto se os verões da V2 ficassem como os da V3 | Homes in zone V2 that would move to the highest risk if V2 summers became like V3 |
| `ind.income_2021.sub` | Rendimento bruto declarado por contribuinte, média da freguesia, 2021 | Gross declared income per taxpayer, parish mean, 2021 |
| `ind.over65_share.sub` | Percentagem de residentes com 65 ou mais anos, Censos 2021 | Share of residents aged 65 or over, 2021 census |
| `ind.overcrowded_share.sub` | Percentagem de casas de residência habitual com pelo menos uma divisão a menos do que o agregado precisa | Share of main homes with at least one room fewer than the household needs |
| `ind.coverage.sub` | Certificados válidos por cada 100 alojamentos dos Censos 2021 | Valid certificates per 100 dwellings in the 2021 census |

`ind.coverage.sub` says "per 100" because coverage is a ratio that can exceed 100% in a parish. A percentage with no ceiling confuses readers. The legend may keep %.

### C20. Legend: say what "darker" means and name the hatch plainly · **should**

- **Where:** `Legend.svelte`; both files › `map.legend.thin`.
- **Change:**
  - Add a legend caption from new keys `ind.<code>.legend`. For example `ind.glass_single.legend` pt «Mais escuro = mais vidro simples» / en "Darker = more single glazing"; `ind.income_2021.legend` pt «Mais escuro = rendimento mais alto» / en "Darker = higher income"; `ind.coverage.legend` pt «Mais escuro = mais certificados por casa» / en "Darker = more certificates per home". Write one per indicator in the same pattern.
  - `map.legend.thin`: pt «Poucos certificados (menos de {min_n})» / en "Too few certificates (under {min_n})".

### C21. Colour meaning is inconsistent across maps · **should** · **Option**

- **Where:** `indicators.js` (`ramp`), `palettes.js`.
- **Problem:** On deficit maps, darker means worse. The coverage map reuses the **winter** ramp, so "more certificates" reads as "colder or worse". On the income map, darker means richer, the opposite of "worse". Roofs use the summer ramp, but `roof_uninsulated` matters for winter heat loss too, so a reader could take the orange to mean "a heat problem".
- **Change:**
  - **Coverage:** give it a neutral grey ramp (paper to ink). It is a data-quality map, not a finding. This is a fix.
  - **Income, Option A:** keep darker = richer and rely on the C20 caption. **Option B:** invert it (darker = poorer) so that "darker = more vulnerable" holds on every map. Trade-off: one visual grammar site-wide, against the convention that darker means more.
  - **Roofs, Option A:** keep orange (roofs drive summer overheating, and the colour links to the heat maps). **Option B:** winter blue like walls and glazing, since this map is about heat loss in general. Either way, add to `ind.roof_uninsulated.def`: pt «Uma cobertura sem isolamento perde calor no inverno e deixa entrar calor no verão.» / en "An uninsulated roof loses heat in winter and lets heat in in summer."

### C22. Madeira walls are drawn although the text says they can't be compared · **should**

- **Where:** walls and any-weak maps; `Readout.svelte`.
- **Problem:** The definition says Madeira's walls "não se comparam", yet its parishes are the darkest on the walls map (Funchal distrito 73% vs about 39% at most on the mainland). A screenshot shows Madeira as the worst place, with the caveat cropped off.
- **Change:** in the readout for a Madeira parish (district codes 31/32) on `wall_uninsulated_low` and `any_weak_low`, add `map.note.madeira_walls`: pt «Na Madeira os certificadores quase não usam o tipo de parede ambíguo, por isso este valor não se compara com o do continente.» / en "In Madeira, certifiers rarely use the ambiguous wall type, so this value can't be compared with the mainland." **Option:** also outline the Madeira box with a dashed frame on those two maps.

### C23. Alt text is generic · **should**

- **Where:** both files › `fig.map.alt`; `MapSwitch.svelte`.
- **Problem:** "Mapa … {name}, em cinco classes." gives a screen-reader user no finding. Only Q1-A has a real alt.
- **Change:** build the alt from the C17 title plus the C19 subtitle:
  - `fig.map.alt`: pt «Mapa de Portugal continental e da Madeira por freguesia. {title}. {sub}. A tabela em «Ver dados» tem os valores de todas as freguesias.» / en "Map of mainland Portugal and Madeira by parish. {title}. {sub}. The table under 'See data' has every parish's value."

### C24. Table view: label the columns as readers will quote them · **could**

- **Where:** `ParishTable.svelte`; both files › `fig.table.estimated`, `fig.table.value`.
- **Change:**
  - `fig.table.estimated`: pt «{name}, estimativa ajustada» / en "{name}, adjusted estimate".
  - Add an "Observado" / "Observed" column next to it, and always show the certificate count.
  - Sort by name by default (A–Z), not by value. A default worst-first ranking invites league-table headlines built on the noisiest parishes.
  - Show hatched parishes as «poucos dados» / "too few data", not "–".

### C25. Map interaction hints · **could**

- **Where:** both files › `map.hint.wheel`, `map.label`.
- **Change:**
  - `map.hint.wheel`: pt «Para ampliar, use Ctrl (ou ⌘) e a roda do rato» / en "To zoom, hold Ctrl (or ⌘) and scroll". «Scroll» is an anglicism in pt-PT.
  - `map.readout.empty`: pt «Toque ou clique numa freguesia para ver aqui os valores.» / en "Tap or click a parish to see its values here." «Fixar» is unclear.

### C26. Climate map: default indicator vs order of the text · **could**

- **Where:** `inGroup('climate')` order.
- **Problem:** The standfirst and points go cold, then heat, then the what-if, which matches the switcher. Most people search for "calor", so the headline map could open on heat.
- **Option:** keep cold first (it matches the text) or open on `heat_risk` (higher interest, more shareable). The owner decides.

---

## C. Page by page

### C27. Climate page: answer first · **should**

- **Where:** both files › `climate.title`, `climate.standfirst`, `climate.point.1`, `climate.point.2`.
- **Change:**
  - `climate.standfirst`:
    - pt: «Não. Nas zonas de inverno mais frio do continente, as paredes não estão mais isoladas do que no resto do país. No verão, {q3q5_heat_risk} das casas que se podem avaliar juntam cobertura sem isolamento e muito vidro virado a sul e poente.»
    - en: "No. In the mainland's coldest winter zones, walls are no better insulated than in the rest of the country. In summer, {q3q5_heat_risk} of the homes that can be assessed combine an uninsulated roof with a lot of south- and west-facing glass."
  - `climate.point.1` (a comparison readers can follow, one reading at a time):
    - pt: «Comparando casas da mesma idade, as paredes sem isolamento são tão comuns nas zonas de inverno frio (I2 e I3) como na zona amena (I1): {q3q5_i23_std_low} contra {q3q5_i1_std_low} na leitura mínima, {q3q5_i23_std_high} contra {q3q5_i1_std_high} na máxima. A zona mais fria, I3, tem só {q3q5_zone_share_I3} dos certificados, por isso junta-se à I2.»
    - en: "Comparing homes of the same age, uninsulated walls are as common in the cold winter zones (I2 and I3) as in the mild zone (I1): {q3q5_i23_std_low} against {q3q5_i1_std_low} on the lower reading, {q3q5_i23_std_high} against {q3q5_i1_std_high} on the upper. The coldest zone, I3, holds only {q3q5_zone_share_I3} of certificates, so it is grouped with I2."
  - `climate.point.2`:
    - pt: «O risco de sobreaquecimento só se pode avaliar em {q3q5_heat_base} certificados ({q3q5_heat_base_share} do total): os que registam a cobertura e a orientação das janelas, sobretudo moradias e últimos andares. Desses, {q3q5_heat_risk} estão em risco nas zonas V2 e V3, e {q3q5_heat_risk_strict} na zona mais quente, V3. O mapa é sensível à regra usada: as casas com mais vidro costumam ter a cobertura isolada, e as que não a têm costumam ter pouco vidro, por isso um pequeno ajuste no que conta como «muito vidro» muda que freguesias aparecem.»
    - en: "Overheating risk can only be assessed for {q3q5_heat_base} certificates ({q3q5_heat_base_share} of all): those that record the roof and which way the windows face, mostly houses and top-floor flats. Of those, {q3q5_heat_risk} are at risk in zones V2 and V3, and {q3q5_heat_risk_strict} in the hottest zone, V3. The map is sensitive to the rule used: homes with more glass tend to have an insulated roof, and those without one tend to have little glass, so a small change in what counts as 'a lot of glass' changes which parishes show up."

### C28. Overheating definition in plain language · **should**

- **Where:** both files › `ind.heat_risk.def`.
- **Change:**
  - pt: «Percentagem de certificados em risco entre os que registam cobertura e janelas orientadas. Um certificado está em risco quando junta três coisas: cobertura sem isolamento; área de vidro virada a sul, sudoeste ou poente igual ou superior à mediana do seu tipo de casa ({q3q5_heat_large_sw_m2_edificio} m² nas moradias, {q3q5_heat_large_sw_m2_fracao} m² nos apartamentos); e uma zona de verão quente (V2 ou V3). As sombras e proteções solares não entram, porque os dados não as distinguem.»
  - en: "Share of certificates at risk among those that record a roof and oriented windows. A certificate is at risk when three things hold: an uninsulated roof; south-, south-west- or west-facing glass at or above the median for its type of home ({q3q5_heat_large_sw_m2_edificio} m² for houses, {q3q5_heat_large_sw_m2_fracao} m² for flats); and a hot summer zone (V2 or V3). Shading isn't taken into account, because the data don't tell it apart."
  - Then the `map.adjusted.heat` note from C8.

### C29. "Vidro simples" page: one finding, then why it matters · **should**

- **Where:** both files › `glass.standfirst`, `fig.q1a.title`; `Indicator.svelte`.
- **Problem:** The standfirst and the figure title say the same thing twice. The title says "casas certificadas" (C7). The page has no "why it matters" or "what can be done", which is what an autarca or NGO reader looks for. The proposal has "O desafio" and "Políticas".
- **Change:**
  - `fig.q1a.title`: use `ind.glass_single.title` from C17.
  - `glass.standfirst`:
    - pt: «Quase metade dos certificados com janelas registadas ({glass_single}) ainda tem vidro simples na janela principal. Nas casas anteriores a 1981 são cerca de dois terços, nas posteriores a 2006 quase nenhuma: o mapa é em boa parte um mapa da idade das casas.»
    - en: "Almost half of certificates that record windows ({glass_single}) still have single glazing in the main window. In homes built before 1981 it is about two-thirds; after 2006 almost none. The map is largely a map of building age."
    - The by-period figures (63–72% before 1981, 3% after 2006) are in `methods.md` Q2 and `figures/q2_period.csv` but not in facts. Add `glass_single_pre1981_min/max` and `glass_single_post2006` to `facts.json` and use them as placeholders instead of «cerca de dois terços» / «quase nenhuma».
  - Add a section after the definition box with heading `glass.why.h` pt «Porque importa» / en "Why it matters" and text `glass.why`:
    - pt: «Uma janela de vidro simples perde muito mais calor do que uma de vidro duplo e deixa a casa mais fria no inverno e mais quente no verão. Trocar janelas é uma das melhorias mais comuns e mais fáceis de fazer numa casa já habitada, por isso este mapa mostra onde ainda há mais por fazer.»
    - en: "A single-glazed window loses far more heat than a double-glazed one, and leaves the home colder in winter and hotter in summer. Replacing windows is one of the most common improvements, and one of the easiest to make in an occupied home, so this map shows where most remains to be done."
  - **Option:** add a short "O que existe para ajudar" / "What help exists" paragraph naming current support schemes, with links. The owner must decide whether the site names programmes, because they change and the site would have to be kept current. Trade-off: high value for residents and autarcas, against a maintenance burden and a risk of looking like advice.
  - Write these texts as plain descriptions with no recommendation, in line with "without the site telling people what to think".

### C30. Indicators page standfirst · **could**

- **Where:** both files › `indicators.title`, `indicators.standfirst`.
- **Change:** «Madeira… qualquer distrito» is correct by the data but treats Madeira as a distrito.
  - pt: «Paredes, janelas e coberturas desenham mapas parecidos: Portalegre, Évora e Beja estão entre os quatro piores distritos nos três elementos. A Madeira tem mais vidro simples do que qualquer distrito do continente; as suas paredes são registadas de outra forma e não se comparam com as do continente.»
  - en: "Walls, windows and roofs draw similar maps: Portalegre, Évora and Beja are among the four worst districts on all three. Madeira has more single glazing than any mainland district; its walls are recorded differently and can't be compared with the mainland."

### C31. Data page: move the model language into the method · **should**

- **Where:** both files › `data.point.2`, `data.point.3`, `data.point.4`, `data.kicker`.
- **Problem:** "explicam 64% a 71% da variação… em escala logarítmica" is for statisticians. Point 4 ("segundo se crê") undermines trust on a fact that can be checked in law.
- **Change:**
  - `data.point.2`:
    - pt: «Há mais certificados onde há mais casas arrendadas, mais construção recente e rendimentos mais altos: os certificados seguem o mercado da habitação. Isto vale em todas as versões do cálculo. Não quer dizer que estas coisas causem a cobertura, só que andam juntas.»
    - en: "There are more certificates where there are more rented homes, more recent construction and higher incomes: certificates follow the housing market. This holds in every version of the calculation. It doesn't mean these things cause coverage, only that they go together."
    - Move the R² sentence to the method page (C33).
  - `data.point.3`:
    - pt: «Os certificados mostram mais casas recentes do que as que existem: os dois períodos de construção mais recentes pesam {q8q9_coverage_newer_houses_pp_min} a {q8q9_coverage_newer_houses_pp_max} pontos mais nos certificados de edifícios inteiros do que nos edifícios dos Censos. Por isso os números do atlas são, em geral, otimistas: contando as casas pela idade real do parque, o vidro simples passa de {glass_single_with_band} para {glass_single_stock_weighted}.»
    - en: "Certificates show more recent homes than actually exist: the two newest construction periods weigh {q8q9_coverage_newer_houses_pp_min} to {q8q9_coverage_newer_houses_pp_max} points more among whole-building certificates than among census buildings. So the atlas's figures are, in general, optimistic: counting homes by the real age of the stock, single glazing goes from {glass_single_with_band} to {glass_single_stock_weighted}."
    - This is the single most important caveat for journalists, and it belongs on the home page too. Add it as a fourth tile or a line under the tiles, `home.caveat`: pt «Os certificados representam mais as casas recentes; no conjunto das casas, a situação é provavelmente pior.» / en "Certificates over-represent recent homes; across all homes, the picture is probably worse."
  - `data.point.4`: confirm the validity rule in the consolidated text of Decreto-Lei n.º 101-D/2020 (secondary sources point to art. 23.º, 10 years for housing; it was amended since, most recently by DL 11/2025 according to one source). Then write:
    - pt: «Os certificados de habitação valem 10 anos (Decreto-Lei n.º 101-D/2020, art. 23.º), por isso o ficheiro mostra sobretudo casas vendidas, arrendadas, construídas ou renovadas na última década. O ficheiro não traz a data de emissão de cada certificado.»
    - en: "Residential certificates are valid for 10 years (Decree-Law 101-D/2020, art. 23), so the file mostly shows homes sold, let, built or renovated in the last decade. The file has no issue date per certificate."
    - If confirmation fails, keep the current hedge but replace «segundo se crê» with «por confirmar» / "not yet confirmed".
  - Check the same consolidated text for the exemption of small dwellings (reportedly ≤ 50 m² in art. 18.º, unverified). If it exists, it is a coverage caveat worth one sentence, because it would under-represent small homes.

### C32. Data page naming · **should**

- **Where:** `data.kicker`, the route `dados`, the menu label.
- **Problem:** The page is called "Dados e método" but holds coverage and downloads only, with no method.
- **Change:** rename to pt «O que os dados veem» / en "What the data see" (kicker and menu). Reserve "Dados e método" / "Data and method" for the page in C33, or merge both into one page with sections **Cobertura · Método · Descarregar · Como citar**.

---

## D. Trust, method and citation

### C33. Publish the method on the site, in pt and en · **must**

- **Where:** `methods.md` (repo only, English only).
- **Problem:** The site's method is invisible. Journalists and researchers need a link to it, and the main audience reads Portuguese.
- **Change:**
  1. Publish a "Método" / "Method" page (route `metodo` / `method`), built from `methods.md`, with a pt-PT translation. Link to it from every figure foot: new key `fig.method` pt «Como foi calculado» / en "How this was calculated", pointing to the indicator's anchor.
  2. Edit for a public reader before publishing:
     - Remove internal remarks: "It is a small code change"; "because the usual statistics library isn't installed" (say "a simplified version of the standard model, checked by simulation"); "About 3–4 more minutes per build"; "Notebook output only"; "needs software not installed here".
     - Rename "Status: open" to «Em aberto» / "Under review" and explain once at the top: «Escolhas que ainda podem mudar; os valores publicados usam o método descrito.» / "Choices that may still change; published values use the method described."
     - Put the "Words used here" glossary in the same terms as C7 (adjusted estimate, uncertainty range).
     - Title: pt «Como o atlas responde às suas perguntas» / en "How the atlas answers its questions". Drop "nine" until all nine are on the site, or list the nine questions at the top with the ones not yet published marked «em preparação» / "in preparation".
     - Q1 point 3: write walls as "21% (lower reading) to 75% (upper reading)", matching the site.

### C34. Who made it, contact, licence, citation · **must**

- **Where:** no "Sobre" page; `Footer.svelte`.
- **Problem:** Without an author, a contact and a citation, a journalist can't attribute the work, and an autarca can't report a misnamed parish. `site-proposal.md` §5 still leaves the licence and contact to the owner.
- **Change:** add a "Sobre" / "About" page and a footer block with:
  - Who made it (name or organisation; the owner decides). Funding, if any. Independence statement: pt «Projeto independente; não é uma publicação da ADENE nem do INE.» / en "An independent project; not a publication of ADENE or INE."
  - Contact for corrections: pt «Encontrou um erro ou uma freguesia mal identificada? Escreva para {email}.» / en "Found an error or a misidentified parish? Write to {email}."
  - Licence for data and text. **Option:** CC BY 4.0 (simple; allows reuse with credit) or CC BY-SA 4.0 (derivatives must share alike). For code, an OSI licence.
  - How to cite (with a copy button):
    - pt: «{Autor} ({ano}). *Casas para viver: atlas da habitação e do clima*. Dados SCE (ADENE) de fev. 2026; versão {build_id}. {URL}»
    - en: "{Author} ({year}). *Casas para viver: an atlas of housing and climate*. SCE data (ADENE), Feb 2026 release; version {build_id}. {URL}"
  - Sources with links: ADENE SCE statistics download page; INE indicators 0012748, 0011500, 0011624; BGRI 2021. Today the sources are named but never linked.
  - Footer: pt «Dados SCE de fev. 2026 · atlas atualizado a {built} · Sobre · Como citar · Licença» / en "SCE data from Feb 2026 · atlas updated {built} · About · How to cite · Licence". Change `footer.data` to pt «Dados SCE de {release} · atlas atualizado a {built}» / en "SCE data from {release} · atlas updated {built}", so readers don't think ADENE updated its data on that date.

### C35. Downloads: names, language, spreadsheets · **should**

- **Where:** `Chapter.svelte` (downloads list), `site/static/data/README.md`.
- **Problem:** File names carry internal question codes (`parish_q1q2.csv`). The data dictionary is English-only Markdown, served raw (the browser shows plain text). In pt-PT Excel, a comma-separated file with dot decimals opens as one column or with wrong numbers, which is what most autarquia staff will use.
- **Change:**
  - Keep the contract file names, but set the `download` attribute to readable names: `casas-para-viver_freguesias_isolamento_2026-02.csv`, `…_clima_2026-02.csv`, `…_pessoas_2021.csv`, `…_cobertura_2026-02.csv`, with en equivalents on the en page (`…_parishes_insulation_…`).
  - Publish the data dictionary as a page in both languages (the column table rendered as HTML), not as raw `README.md`.
  - Add `data.excel`: pt «Para abrir no Excel em português: Dados › Obter dados › De Texto/CSV, e escolha vírgula como separador e ponto como separador decimal.» / en "To open in Excel: Data › From Text/CSV, comma separator, full stop as decimal separator."
  - Add the data version and licence to each download line: pt «CSV · {size} · versão {build_id} · CC BY 4.0».
  - In the README, the sentence "use it only where `show_*` is `True` (at least 30 certificates)" conflicts with the site showing estimates from 15. Add: "The site maps `*_eb` from 15 certificates (`show_*_eb`); the raw share alone is considered usable from 30 (`show_*`)." The two thresholds then read as deliberate.

### C36. Link previews and identity in shares · **should**

- **Where:** `+page.svelte` `<svelte:head>`; `app.html` (`<link rel="icon" href="data:,">`).
- **Problem:** Links shared on WhatsApp, LinkedIn or X show no image and a generic title. That is the main way this kind of site spreads.
- **Change:** add `og:title` (the page title), `og:description` (the standfirst), `og:image` (the static map SVG rasterised to 1200×628, or the planned social card), `og:locale` (`pt_PT` / `en_GB`), `twitter:card=summary_large_image`, and a real favicon (a simple house glyph or the initials "CV" in the serif). The proposal already plans the cards.

---

## E. Texts: Portuguese (pt-PT) line edits

### C37. pt-PT wording that reads as translated · **should**

Apply in `pt.json`. Keys not listed here keep their current text, apart from the changes in other instructions.

| Key | Now | Change to |
|---|---|---|
| `site.tagline` | Atlas da habitação e do clima | **Option:** keep, or «Atlas das casas e do clima» (plainer; "habitação" is policy language) |
| every `ind.*.def` starting «Parte dos…» | Parte dos certificados de cada freguesia… | Percentagem de certificados de cada freguesia… |
| `fig.q1a.subtitle` | Parte dos certificados de cada freguesia cuja janela predominante… | Percentagem de certificados de cada freguesia cuja janela principal tem vidro simples, entre os que registam janelas. |
| `ind.*.n` | de {n} certificados com janelas registadas | de {n} certificados que registam janelas (same pattern for paredes and cobertura) |
| `ind.*.thin` | Só {n} certificados…: poucos para mostrar um valor | Só {n} certificados…: poucos para dar um valor fiável |
| «predominante» (everywhere) | janela/parede/cobertura predominante | janela/parede/cobertura principal (and add once in the method: «a de maior área») |
| `ind.heat_risk.name` | Risco de calor | Sobreaquecimento |
| `ind.any_weak_low.name` | Combinado | see C10 |
| `ind.income_2021.long` | Rendimento médio por sujeito passivo | Rendimento médio por contribuinte |
| `ind.income_2021.def` | …por sujeito passivo… | Rendimento bruto declarado por contribuinte (IRS), média da freguesia, 2021, o ano dos Censos. É uma média por contribuinte, não por família. |
| `fig.source.people` | …por sujeito passivo (2021)… | Fonte: INE, rendimento bruto declarado por sujeito passivo (2021) e Censos 2021. Keep the official term in the source line only. |
| `people.point.5` | …a mediana não é publicada para três quartos das freguesias. | O rendimento é a média por contribuinte. A mediana, que seria melhor, está em segredo estatístico em três quartos das freguesias. |
| `data.point.2` | fogos vagos | alojamentos vagos (the INE term; «fogos» is used elsewhere for the same thing) |
| `climate.fig.note` | As zonas climáticas são as do certificado… | As zonas climáticas são as indicadas em cada certificado; dentro de uma freguesia podem variar com a altitude. |
| `people.fig.note` | Coincidência no território, não prova… | Mostra o que coincide no território, não prova que sejam as mesmas pessoas a viver nas casas mais frágeis. |
| `map.places` | Ver | Ir para |
| `fig.data` | Ver dados | Ver tabela |
| `fig.download` | Descarregar | Descarregar dados (CSV) |
| `ind.coverage.thin` | Nenhum certificado associado a esta freguesia ({n} alojamentos) | Nenhum certificado foi associado a esta freguesia ({n} alojamentos nos Censos) |
| `ind.heat_risk.na` | Todas as casas avaliáveis estão na zona de verão amena V1: o risco não se aplica | Todas as casas avaliáveis estão na zona de verão mais amena (V1): aqui o risco não se aplica |

---

## F. Texts: English line edits

### C38. English wording that reads as translated · **should**

| Key | Now | Change to |
|---|---|---|
| `site.tagline` | An atlas of housing and climate | **Option:** keep, or "Homes and climate in Portugal, parish by parish" (says where, for international readers) |
| `home.tile.roof` | …have it uninsulated | see C6 |
| `ind.*.n` | of {n} certificates with windows recorded | of {n} certificates that record windows (same pattern) |
| `ind.overcrowded_share.n` | of {n} homes of usual residence | of {n} main homes |
| `ind.overcrowded_share.def` | …homes of usual residence… i.e. at least one room short… | Share of each parish's main homes that are overcrowded: at least one room fewer than the household needs (INE occupancy index, 2021 census). |
| `data.point.1` | …homes of usual residence only… | …main homes only (usual residence)… |
| `ind.heat_risk.def` / `.heat_v2_exposed.def` | …is taken as it is. | see C8 and C28 ("as observed") |
| "main window/wall/roof" | keep | add once on the method page: "the one with the largest area" |
| `fig.table.mun` | Municipality | match the C7 choice |
| `people.point.4` | Overcrowding affects… | see C13 |
| `map.places` | Show | Go to |
| `fig.data` | See data | Show table |
| `fig.download` | Download | Download data (CSV) |
| `ind.i23_wall_high.na` | …this winter zone doesn't occur here | No certificates in zones I2 or I3: these winter zones don't occur here |
| `climate.title` | Are homes ready for the climate they are in? | Are homes built for their climate? (shorter, and works as a headline) |
| `people.title` | Who lives in the most fragile homes? | keep; the answer comes in the C12 standfirst |

The site uses en-GB number formatting (`LOCALE.en = 'en-GB'`), so use British spelling throughout: "analysed", "licence" (noun), "programme".

---

## G. Accessibility

### C39. Hover-only legend dimming and readout on touch · **could**

- **Where:** `Legend.svelte` (`onpointerenter`).
- **Change:** make each legend bin a focusable button that toggles the dimming on tap or Enter, with `aria-pressed`. Add `map.legend.help` pt «Toque numa cor para destacar essas freguesias» / en "Tap a colour to highlight those parishes".

### C40. Colour-only encoding of thin and not-applicable parishes · **could**

- **Where:** `Legend.svelte`, `Choropleth`.
- **Problem:** "Not applicable" is drawn in the paper colour with a thin stroke, so on the map it looks like sea or missing data.
- **Change:** draw not-applicable parishes with a dotted pattern, distinct from the 45° hatch, so the two states differ by texture as well as colour. Add the same pattern to the legend swatch.

### C41. The language switch needs a visible name · **could**

- **Where:** `LangSwitch.svelte`.
- **Change:** wrap the switch in `role="group"` with `aria-label` from new key `nav.lang`: pt «Idioma» / en "Language". The current link already has `aria-label="English"`, which is good.

### C42. The theme toggle state is unclear · **could**

- **Where:** `ThemeToggle.svelte`.
- **Problem:** The label announces the current state ("Tema: sistema"), but sighted users can't tell what clicking will do.
- **Change:** set `title` to the next state, for example pt «Mudar para tema claro» / en "Switch to light theme", and keep `aria-label` describing the current state plus the action.

### C43. Readout updates on every pan in the live region · **could**

- **Where:** `Readout.svelte` (`aria-live="polite"` on the whole block).
- **Change:** put `aria-live` only on the parish name and value lines, so screen readers don't re-read the bar and the comparison text on every selection.

---

## H. Project documents

### C44. The brief and plans describe a site the public won't see · **could**

- **Where:** `can-we-fix-our-homes.md`, `site-proposal.md`.
- **Problem:** These are internal documents, which is fine. But three things in them reach readers through the site and are now out of date:
  - the home stat tile examples (proposal §1, "44% · 62% · 1.71M") without denominators (C6);
  - "Indicador 2 de 7" kickers, which assume seven indicators;
  - "Use dois dedos para mover o mapa" (fine) next to "Use Ctrl + scroll" (C25).
- **Change:** when the C-items are applied, update the proposal's example texts so future pages copy the corrected wording rather than the old one.

### C45. The data README is written for the analyst · **should**

- **Where:** `site/static/data/README.md`.
- **Problem:** It is linked from the public page as the "Dicionário de dados".
- **Change:** split it in two. (1) A public dictionary: one table per file, with column, meaning in plain words, unit, and denominator, in pt and en (C35). (2) The current technical notes, kept as `README.md` for re-users who want the shrinkage details. Plain-language column meanings, for example:
  - `glass_single`: pt «percentagem de certificados com vidro simples na janela principal (0–1)» / en "share of certificates with single glazing in the main window (0–1)"
  - `glass_single_eb`: pt «a mesma percentagem, estimativa ajustada (ver Método)» / en "same share, adjusted estimate (see Method)"
  - `glass_single_lo`, `glass_single_hi`: pt «margem de incerteza de 95%» / en "95% uncertainty range"
  - `show_glass_single_eb`: pt «verdadeiro se a freguesia tem certificados suficientes para o mapa (15 ou mais)» / en "true if the parish has enough certificates for the map (15 or more)"

### C46. "Is it just age?" is the strongest finding, and it isn't on the site · **should** · **Option**

- **Where:** `methods.md` Q2; no route.
- **Problem:** The period mix explains 63% of parish differences for glazing and 78% for roofs. Single glazing is 63–72% before 1981 and 3% after 2006. That is the sentence that makes every other map readable: "darker mostly means older". It also answers the obvious objection to the atlas, "isn't this just old houses?". The site mentions it only in passing («Descontada a idade das casas…»).
- **Option A:** add one paragraph and a small chart (single glazing by construction period) to the "As casas" page (indicators). Trade-off: small effort, and the key context sits where the maps are.
- **Option B:** add the planned "Face à idade" view switch (`*_resid` columns already exist) to the walls, glazing and roofs maps. Trade-off: richer, but residuals are hard for lay readers and need their own explanation and diverging legend.
- **Option C:** leave it for a later chapter. Trade-off: the maps stay open to the "it's just age" reading.
- Paragraph text for Option A (`homes.age`):
  - pt: «Boa parte do mapa é a idade das casas: o vidro simples está em cerca de dois terços dos certificados de casas anteriores a 1981 e em quase nenhuma posterior a 2006, e a mistura de idades explica cerca de {period_mix_r2_glass_single} das diferenças entre freguesias. O resto, sobretudo a renovação das casas antigas, varia de freguesia para freguesia.»
  - en: "Much of the map is building age: single glazing is in about two-thirds of certificates for homes built before 1981 and almost none after 2006, and the age mix explains about {period_mix_r2_glass_single} of the differences between parishes. The rest, mainly the renovation of old homes, varies from parish to parish."
  - Check that `period_mix_r2_*` formats as a percentage: under the current `FACT_FORMATS` it falls through to the share rule, which is correct here.

### C47. "Why now" context is missing · **should**

- **Where:** no page; `can-we-fix-our-homes.md` §01 plans one.
- **Problem:** Readers outside the field don't know why insulation matters or why now. The site jumps straight into percentages of certificates.
- **Change:** until a full chapter exists, add a two-sentence context paragraph on the home page under the tiles, `home.context`, with figures to be filled from the latest Eurostat release ("Inability to keep home adequately warm", dataset `ilc_mdes01`) and checked before publishing:
  - pt: «Portugal está entre os países da União Europeia onde mais pessoas dizem não conseguir manter a casa adequadamente aquecida ({eurostat_pt} em {ano}, contra {eurostat_eu} na UE). Com verões mais quentes, as mesmas casas também aquecem demais.»
  - en: "Portugal is among the EU countries where most people say they cannot keep their home adequately warm ({eurostat_pt} in {year}, against {eurostat_eu} in the EU). With hotter summers, the same homes also overheat."
  - Add the Eurostat values to a facts file, so the numbers follow the site's rule.

### C48. Keep certificates and homes apart in the tiles and readout counts · **should**

- **Where:** `data.fig.note`; every `ind.*.n`.
- **Change:** extend `data.fig.note` to cover every certificate map, not only coverage, as a shared foot note `fig.note.certs`:
  - pt: «Conta-se por certificado, não por casa: um certificado de edifício inteiro pode cobrir várias casas, e as casas sem certificado não entram.»
  - en: "Counted per certificate, not per home: a whole-building certificate can cover several homes, and homes without a certificate aren't counted."
  - Show it on the glass, walls, roofs, any-weak, cold-zone and heat maps, next to `map.adjusted`.

### C49. The 404 page should help people find their way · **could**

- **Where:** `routes/404/+page.svelte`.
- **Change:** add the atlas menu (`AtlasMenu`) under the message, so a broken shared link still leads somewhere useful. Text `404.lead`: pt «Esta página não existe, ou mudou de endereço. Estas existem:» / en "This page doesn't exist, or has moved. These do:".

---

Sources consulted for C31 (certificate validity, unconfirmed in the official text):
- [Diário da República: DL 101-D/2020, consolidated](https://diariodarepublica.pt/dr/legislacao-consolidada/decreto-lei/2020-150571263)
- [Literacia Financeira: certificado energético](https://www.literaciafinanceira.pt/artigos/certificado-energetico)
- [AC Arquitetos: validade dos certificados energéticos](https://www.ac-arquitetos.com/post/validade-dos-certificados-energeticos-em-portugal-o-que-precisa-de-saber)
- [IEA: Decree-Law 101-D/2020](https://www.iea.org/policies/19626)
