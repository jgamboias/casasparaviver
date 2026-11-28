# Can We Fix Our Homes in Time?

A parish-level study of Portugal's housing stock and the climate it has to withstand, modelled on the Spanish *Embarriados* atlas. Built on open data only: SCE energy certificates (ADENE) plus INE census and income tables.

**Scope:** mainland Portugal, optionally Madeira. The SCE files have no Azores; Madeira is present (distrito FUNCHAL). Decide before building.

## Title options

1. Will our homes survive the climate that's coming?
2. Who's left out in the cold, or the heat?
3. **Can we fix our homes in time?** (preferred)
4. Yesterday's homes, tomorrow's climate.
5. Who pays to stop being cold, or hot?

## Overarching question

Who in Portugal lives in homes that can't protect them from a warming climate, and can't afford to fix them?

## Framing questions

**The homes**

1. **Where are the worst-insulated homes?** Per parish, the share of certified dwellings with single glazing, uninsulated walls or an uninsulated roof.
   *SCE envelope tables (walls, roofs, floors, windows), joined to the certificate's tax parish. Each element has its own denominator: walls cover 99.6% of certificates, windows 76.7%, roofs 30.9%.*
2. **Is it just building age?** Within each construction period, how much does insulation differ between parishes? Where has old housing been upgraded, and where is newer housing still poor? Tests the archetype bands (pre-1960 masonry, 1960–80 concrete frame, 1980–2006 cavity wall).
   *SCE construction period and envelope; BGRI 2021 construction bands to weight by the real stock. BGRI's bands are coarser (its 1946–1980 band mixes pre-1960 masonry with 1960–80 concrete frame), so stock weighting only works at BGRI resolution.*

**The climate, today and tomorrow**

3. **Where do poor envelopes meet the coldest winters?** Certified dwellings with uninsulated walls in winter zone I3.
   *Winter zone on each certificate.*
4. **Where will homes overheat?** Uninsulated roofs and large south/west glazing in the hottest summer zone (V3). Warming makes this worse.
   *SCE roofs, window type, glazed area by orientation (missing for 8.7% of window rows), summer zone. The shading field can't be used: every row has the same value, "Com proteção solar pelo exterior".*
5. **How sensitive is the picture to warming?** If summer zones shift one class hotter (V1→V2, V2→V3), how many dwellings move into the high overheating-risk group, and which parishes change most?
   *SCE zones only. A what-if, not a projection: no climate projection data is held locally.*

**The people**

6. **Who can pay to fix it?** Parish mean income against insulation quality, and the places that break the pattern (wealthy parishes with poor housing, poor parishes with good housing).
   *INE 0012748, mean gross declared income per taxpayer, all 3,092 parishes.*
7. **Who is exposed?** Are overcrowded households and people over 65 concentrated where homes are worst insulated?
   *INE 0011500 overcrowding; BGRI 2021 age groups.*

**How far to trust it, and whether it's improving**

8. **How much of the stock does the data see?** Certificates per dwelling by parish, and whether coverage itself follows the housing market or income. Certificates are issued for homes that are built, sold, rented or renovated (and voluntarily), and the file holds only currently valid ones. Certificates expire (believed to be 10 years for housing; unverified), so the data covers roughly homes that changed hands in the last decade.
   *SCE certificate counts vs BGRI 2021 dwellings.*
9. **Are newly certified existing homes getting better?** Is the class mix of certificates issued for existing and renovated homes improving from 2014 to 2026, by município? This measures the flow of new certificates, not the whole stock, so it can't say whether Portugal is on track for the EU residential target (average primary energy of the stock down at least 16% by 2030 against 2020).
   *Monthly SCE statistics (certificates issued). Município level only; the weakest fit to the overarching question.*

Possible extra layer: the non-residential minimum-standards ranking already built in `notebooks/P_energy_meps_nonres.ipynb` (worst 16% / 26%), to find parishes under pressure on both housing and non-residential buildings.

## Available data

| Dataset | Publisher | Finest unit | Years |
|---|---|---|---|
| SCE building characteristics: 1.71M residential and 231k non-residential certificates; construction period, building/fraction, floors, winter and summer climate zones | ADENE | Tax parish (name only) | Currently valid certificates |
| SCE envelope tables: walls, roofs, floors (solution, area); windows (frame and glass type, shading, area by orientation) | ADENE | Certificate | Currently valid certificates |
| SCE monthly statistics: energy class A+ to F, CO2, mean floor area, certificate type (certificates issued, not stock) | ADENE | Município | 2014–2026 Q3 |
| SCE non-residential consumption and recommended measures | ADENE | Parish | Valid at 1/1/2026 |
| BGRI 2021 construction period (5 bands), dwellings, age groups | INE | Subsection | 2021 |
| Overcrowding (households by occupancy level) | INE 0011500 | Parish | 2021 |
| Rooms per occupant | INE 0011624 | Parish | 2021 (parish values not yet pulled) |
| Mean gross declared income per taxpayer | INE 0012748 | Parish | 2018–2024 |
| Median income after IRS | INE 0012757 | Parish (about 75% withheld) | 2018–2024 |
| CAOP 2025 parishes (held locally); 2013 parish geometry not held (see Joining to parishes) | DGT | Parish | |

Source: `https://www.sce.pt/estatisticas/download-de-informacao-estatistica/`. INE tables via `https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd=<code>`.

### Known limits

- **No energy class below município level.** The parish-level file has building characteristics but no class, no energy demand and no date. Class per certificate needs a formal ADENE request.
- **Certificates are not the whole stock.** 1.71M currently valid certificates against all dwellings; they over-represent homes that changed hands in roughly the last decade (certificate validity believed to be 10 years for housing; unverified). Around 800 parishes have fewer than 30 certificates.
- **Envelope elements cover different shares of certificates.** Walls 99.6%, windows 76.7%, roofs 30.9% (low roof coverage is expected for flats). Why 23% of certificates have no window rows is unknown; check whether it follows region or building type.
- **The window shading field is unusable.** All 2,330,808 rows read "Com proteção solar pelo exterior".
- **No observed shock.** Unlike Embarriados (before/during COVID), the data has no before and after. Warming enters only as a what-if on today's zones.
- **Parish names, not codes.** 5,771 name variants for about 3,092 parishes. Simple normalisation matches about 90% of mainland residential certificates to the 2013 parishes; the rest needs a manual crosswalk.
- **Use the 2013 parish geography.** Census and income data are on 2013 parishes; 135 of them were split again in CAOP 2025.
- **No Azores** in the SCE files; Madeira is included.
- **Overlapping construction periods** in the SCE data ("após 2006" alongside "2006–2010").
- **Climate is today's zones only.** Projections (Portal do Clima, EURO-CORDEX, ERA5) are not held locally.
- **EU minimum standards bind non-residential buildings only.** Housing gets a national average trajectory, not per-building obligations.
- **The largest wall category is ambiguous.** "Parede simples ou duplas rebocadas (posterior a 1960)" covers 1.30M of 2.52M residential wall rows and doesn't say whether the wall is insulated. How it is treated decides indicator 1. See the category tables below.

## Atlas structure

Mirrors Embarriados: credits and advisory committee, introduction, starting hypothesis, three framing chapters, one spread per indicator, composite index and types, conclusions. Each indicator spread follows the same pattern: expert quote, indicator and data, challenge, policies, one national map and one chart. The site carries interactive maps and open data; the PDF carries the narrative and recommendations.

**00. Credits and advisory committee.** Embarriados gets much of its authority from a named committee that includes public administration. Equivalent profiles here: ADENE, LNEG, a university building-physics group, a municipal housing company (Gebalis, Domus Social), an energy-poverty NGO. Suggestions only; none approached.

**01. Introduction: why now.** EPBD recast deadline; Portugal's high EU ranking for people unable to keep their home warm (Eurostat figure to cite); more frequent heatwaves.

**02. Starting hypothesis.** Portugal's homes were built for a mild climate that's no longer mild. They fail in winter and in summer, and whether a home gets fixed follows income, not need.

**03. How do our homes hold up?** Three framing chapters:

| Chapter | Content | Main visual |
|---|---|---|
| What are our homes like? | Housing stock by construction period; walls, roofs and windows per era | Stacked bars of envelope solutions by period; cut-away house diagram per era (masonry, 1960–80 concrete frame, cavity wall, post-2006) |
| What climate do they face? | Winter and summer zones; what a one-class summer shift would mean | Two national zone maps; flow diagram of dwellings moving between overheating-risk groups under the what-if |
| Who lives in them? | Income, age, overcrowding | Bivariate map: insulation quality × income |

Then seven indicator spreads:

| # | Indicator | Data | Chart |
|---|---|---|---|
| 1 | Uninsulated walls | SCE walls | Distribution by construction period |
| 2 | Single glazing | SCE windows | The 20 worst parishes |
| 3 | Uninsulated roofs (top-floor homes) | SCE roofs | Split by winter and summer zone |
| 4 | Overheating risk: large south/west glazing + uninsulated roof in V2/V3 | SCE windows (orientation), roofs, summer zone | Today vs one-class-hotter what-if |
| 5 | Overcrowding | INE 0011500 | Overcrowding vs insulation scatter |
| 6 | Older residents (65+) | BGRI 2021 | 65+ share vs overheating risk |
| 7 | Ability to pay (mean income, inverted) | INE 0012748 | Income deciles × insulation |

**04. Can we fix them in time?**
- Composite index, "unprotected homes". National headline: X% of parishes, home to Y people, score high.
- Types (6–8 groups, from clustering), each with a name, map, profile chart and one example parish. Illustrative guesses until the data decides: cold interior, old and uninsulated; 1970s coastal boom; 1960–80 suburbs, overcrowded; renovated historic centres; post-2006 suburbs; hot south, exposed roofs.
- Pace: class mix of newly issued certificates for existing homes, 2014–2026, by município. Not a measure of the stock, so no claim about the 2030 target.
- Warming what-if: which types get worse when summer zones shift.

**05. Conclusions and recommendations.** By type, not by indicator: what each type needs, from whom (state, municipality, owners), through which instrument (PRR, IFRRU, municipal programmes).

**Annex: method and limits.** Certificate-coverage map (question 8) as a full map: it shows where the atlas can't see. Parish-name matching rate, small-sample parishes, 2013 geography.

### Visual language

- Parish choropleths: large rural Alentejo parishes dominate, Lisbon and Porto become specks. Use Lisbon and Porto insets on indicator maps; a hex tile map of parishes (or a population-weighted dot map) for the index and types.
- One colour family per section: cold blues for winter indicators, warm oranges for summer, a bivariate palette for the people chapters.
- Parishes below a certificate threshold (e.g. fewer than 30) hatched grey on every map, never coloured.
- EPSG:3763 (Portugal TM06); background `#f5f5f0`; no basemap tiles. Static exports `figsize=(12, 6.28)`, `dpi=150`, resized to 1200×628 for LinkedIn.

### Formats

| Format | Role |
|---|---|
| PDF atlas (about 25 pages) | Narrative and recommendations; what gets cited and passed around |
| Website | Map explorer with indicator switcher; "my parish" search opening a parish card (profile, type, comparison with its município); types page; downloads |
| Open data | Parish indicators, index and types as CSV/GeoPackage, plus the parish-name crosswalk |
| LinkedIn | One post per indicator spread, then the index, then the types; atlas launch as the synthesis post |

## Build notes for the new repo

### Where the data already is

| What | Location |
|---|---|
| SCE characteristics (10 CSVs), monthly statistics, non-residential consumption | `data/raw/Características_Edificios_Portugal/` (files dated 9 Feb 2026; subfolders `Estatisticas/`, `consumo_e_comerciais/`) |
| BGRI 2021 and 2011 (only some municípios held locally) | `data/raw/bgri_2021/`, `bgri_2011/` |
| CAOP 2025 | `data/raw/caop/` |
| INE local income | `data/raw/ine_rendimento_local/` |
| Parish-name matching script from the feasibility run | `scripts/sce_parish_match.py` |
| INE pulls from the feasibility run (overcrowding 0011500, income, INE 2013 parish list, CAOP 2025 list) | `data/raw/sce_feasibility/ine/` (gitignored, local only) |

Re-download from source rather than relying on the copies: `https://www.sce.pt/estatisticas/download-de-informacao-estatistica/` (`caracteristicas_edificios_portugal.zip`, 112 MB zipped, 1.05 GB unzipped; `EstatisticasSCE_<period>.csv`; `consumo_e_comerciais.xlsx`). The local copy is dated February 2026 and may be an older release than the November 2026 download the row counts below come from.

### SCE files

| File | Rows | Key | Notes |
|---|---|---|---|
| `Residenciais - Delhalhe.csv` (sic) | 1,711,592 | `Det_ID_Certificado` | Distrito, Concelho, `Freguesia_Fiscal` (name), `Período_Construcao_Geral`, `Tipo_Edificio` (Fração/Edifício), `Nr de pisos`, winter and summer zone |
| `Residenciais - Envolventes Paredes.csv` | 2,519,262 | `Env_ID_Certificado` | `Solucao_implementada`, `Area_Total_Envolvente`; several rows per certificate |
| `Residenciais - Envolventes Coberturas.csv` | 695,739 | `Env_ID_Certificado` | as above |
| `Residenciais - Envolventes Pavimentos.csv` | 238,972 | `Env_ID_Certificado` | as above |
| `Residenciais - Envidraçados.csv` | 2,330,808 | `Env_ID_Certificado` | `Tipo de Solução` (frame + glass), `Solução implementada` (shading; single value, unusable), total area, area per orientation (N…NO, horizontal; all null in 8.7% of rows) |
| `Não Residenciais - *` | 231,313 detail rows | same | Same layout for non-residential (not checked column by column). Note the trailing space in `Não Residenciais - Envidraçados .csv` |
| `Pressupostos.xlsx` | | | ADENE's assumptions sheet; read before defining indicators |
| `EstatisticasSCE_<period>.csv` | e.g. 10,229 (2026Q3) | | **UTF-16.** Month, region, NUTS III, distrito, concelho, document type/context, building type, energy class, CO2, mean floor area, certificate count. Yearly 2014–2023, quarterly after |

The characteristics CSVs are UTF-8.

**Coverage of the residential detail file by each envelope table:** walls 99.6%, windows 76.7%, roofs 30.9%. Missing roof rows are probably flats in the middle of a building (inference, not verified). The walls file has 1,817,362 distinct certificate IDs, about 113k more than the detail file; the cause is unknown, so check it before joining.

**Residential wall solutions (row counts):**
| Solution | Rows |
|---|---|
| Parede simples ou duplas rebocadas (posterior a 1960) | 1,299,320 |
| Parede simples rebocadas (anteriores a 1960) | 280,430 |
| Parede dupla com isolamento térmico no espaço de ar | 272,762 |
| Parede simples com isolamento térmico pelo exterior | 212,329 |
| Parede simples sem isolamento térmico | 149,347 |
| Parede dupla sem isolamento térmico | 101,378 |
| Parede simples com isolamento térmico pelo interior | 61,084 |
| Parede dupla com isolamento termico pelo exterior | 47,595 |
| Parede simples de alvenaria de pedra e argamassa | 38,971 |
| Parede simples de cantaria e de alvenaria aparelhada | 30,735 |
| Parede dupla com isolamento termico pelo interior | 13,476 |
| Parede simples de alvenaria de pedra seca | 4,088 |
| (4 more, smaller) | |

**Residential roof solutions:**
| Solution | Rows |
|---|---|
| Cobertura horizontal sem isolamento térmico | 255,762 |
| Cobertura horizontal com isolamento térmico pelo exterior | 187,381 |
| Cobertura inclinada sem isolamento térmico | 149,825 |
| Cobertura inclinada com isolamento nas vertentes inclinadas | 70,051 |
| Cobertura horizontal com isolamento térmico pelo interior | 27,852 |
| Cobertura inclinada com isolamento no desvão | 4,868 |

**Residential window solutions (top):**
| Solution | Rows |
|---|---|
| Caixilharia metálica sem corte térmico com vidro simples | 747,151 |
| Caixilharia metálica sem corte térmico com vidro duplo | 728,689 |
| Caixilharia metálica com corte térmico com vidro duplo | 404,331 |
| Caixilharia de madeira com vidro simples | 262,012 |
| Caixilharia plástica com vidro duplo | 158,913 |
| Caixilharia de madeira com vidro duplo | 17,120 |
| (8 more, under 5k each) | |

**Construction periods (residential certificates):** anterior a 1918 (1,021) · 1919–1945 (76,255) · 1946–1960 (113,197) · 1961–1970 (103,122) · 1971–1980 (163,728) · 1981–1990 (323,835) · 1991–1995 (149,631) · 1996–2000 (175,631) · 2001–2005 (244,629) · após 2006 (103,894) · 2006–2010 (67,773) · 2011–2013 (14,994) · 2014–2020 (83,353) · após 2021 (90,529). "após 2006" overlaps the later bands; merge to "post-2006" or keep only as a separate class.

### Joining to parishes

- `Freguesia_Fiscal` is free text: 5,771 distinct (concelho, freguesia) pairs, mixing pre-2013 parishes, post-2013 unions and truncated names. Lisbon alone has 128 names for 24 parishes.
- `scripts/sce_parish_match.py` normalises names (strip accents, uppercase, "S." → "SAO", drop non-letters and the "União das freguesias de" prefix) and matches (concelho, freguesia) pairs against INE's 2013 parish list taken from indicator 0011500. Exact matches cover about 90.2% of mainland residential certificates (Madeira excluded in that run). The rest needs a manual crosswalk plus INE's 2012→2013 parish-reform correspondence table.
- Work on the 2013 geography (3,092 parishes, 2,882 mainland). CAOP 2025 has 3,049 mainland parishes: 302 new codes, 135 former unions split. Aggregate split 2025 parishes back to their 2013 union for display.
- **2013 parish geometry isn't held locally.** Options: an older CAOP release from DGT, or dissolve BGRI 2021 subsections by `DTMNFR21` (BGRI 2021 uses the earlier parish map). Check either against the 3,092 INE codes.
- Certificates per 2013 parish (all 3,091 INE parishes, islands included, in the matching run): median 89; about 1,636 under 100, about 824 under 30.

### INE tables

- API: `https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd=<code>` (add `&Dim1=S7A<year>` for a year). No login. Large indicators are slow; use long timeouts.
- Geocodes differ by indicator (NUTS-2024 prefix vs plain codes); normalise before joining.
- Codes used: 0011500 (overcrowding, all 3,092 parishes), 0011624 (rooms per occupant), 0012748 (mean gross declared income per taxpayer, all parishes, 2018–2024), 0012757 (median income after IRS, about 75% withheld).
- BGRI 2021 fields: construction bands, `N_INDIVIDUOS`, age groups `N_INDIVIDUOS_0A14 / 15A24 / 25A64 / 65_OU_MAIS`, `N_ALOJAMENTOS_FAM_CLASS_RHABITUAL`; parish code `DTMNFR21`. National files: one GeoPackage per município at `mapas.ine.pt/download/filesGPG/2021/municipios/BGRI2021_{code}.zip`.

### Code and work to reuse

- `notebooks/P_energy_meps_nonres.ipynb` and `notebooks/output/energy_meps_nonres_ranking.csv`: non-residential worst 16% / 26% by typology, with primary-energy conversion factors from Despacho 15793-D/2013. Finding to carry over: Albufeira and Portimão's flagged stock is concentrated in 1971–1980 tourism construction, before the 1990/91 thermal regulation.
- `../Retrofit/src/archetypes/`: archetype bands and `climate.py` (monthly climate for LNEG zones; values are placeholders, flagged TODO to replace with Despacho 15793-F/2013 tables).
- `../Retrofit/docs/references.md`: two SCE quality papers to read first ("Buildings Energy Certification System in Portugal: Ten Years Later"; "Labels' Standard Deviation in Portuguese EPC").

### Open decisions

- How to classify "Parede simples ou duplas rebocadas (posterior a 1960)" for indicator 1.
- Certificate-level vs area-weighted shares (envelope rows carry areas).
- Minimum certificates per parish before a value is shown.
- Weights for the composite index and the clustering method.
- Whether to add real climate projections (Portal do Clima, EURO-CORDEX) or keep the one-class what-if.
- Scope: mainland only, or mainland plus Madeira.
- How to handle certificates with no window rows in the single-glazing indicator.

## Why this idea, and how it relates to Embarriados

Embarriados worked because one new nationwide dataset (open phone-based mobility matrices) was read through one sharp, timely question, then joined with census, income and transit layers on a consistent unit. Portugal has no open phone data, so the study can't be copied. The SCE certificates are the closest Portuguese equivalent: a large national file barely used analytically. Climate change gives the question its urgency, the way COVID did, but unlike COVID it isn't observed in the data: there is no before and after, only a what-if on today's climate zones.

Other candidates considered, using the same template:

| Candidate | Why not chosen |
|---|---|
| SNS patients without a family doctor | Only 55 ACES / 39 ULS areas; nothing open below that (per-unit BI-CSP pages not confirmed), and the 2024 reform breaks the series |
| Census commuting 2011 vs 2021 | Complete at parish level (average commute time) but not new data; flows only município-level and two-way combined; 2021 Census day fell during COVID telework |
| RNAL short-term rentals | Full current stock by parish, but no cancellation dates, so the Mais Habitação effect can't be seen; Lisbon and Porto already well studied |

## Reference: Embarriados

*Embarriados: Atlas de la nueva vulnerabilidad urbana y social de España*, by 300.000 Km/s (Barcelona) and Fundación COTEC. Atlas PDF v5, January 2024.

**Question:** if daily mobility had to shrink sharply, which neighbourhoods would lose? The COVID lockdown is used as the limit scenario: on a typical Wednesday, travel fell from 27 to 9 km per inhabitant.

**Unit:** 3,215 areas across Spain, each with at least 5,000 inhabitants (neighbourhoods in big cities; whole municipalities or groups elsewhere).

**Indicators and sources:**

| # | Indicator | Source |
|---|---|---|
| 1 | Share of dwellings with less than 30 m² per person | INE Census 2021 |
| 2 | Housing construction quality, weighted by residential floor area | Catastro 2023 |
| 3 | Residents in jobs needing physical presence (CNAE codes regressed on the COVID mobility drop) | INE employment data + phone matrices |
| 4 | Share of trips leaving the area doable by public transport | Google Routes API between area centroids |
| 5 | Land-use mix vs the area's commuting zone | Catastro land uses + commuting zones from phone matrices |
| 6 | Average daily distance per inhabitant (up to 10 km) | INE mobile-phone mobility studies 2020–21 |
| 7 | Social clustering risk: change in daytime income mix (with visitors) under lockdown | Phone matrices × INE Atlas de Distribución de Renta de los Hogares |

**Method:** composite index from the 7 indicators; 8 neighbourhood clusters (algorithm not named); policy recommendations validated by an expert panel.

**Headline:** 57% of Spain's urban area is high risk, home to 37% of the population (16M people). 73% of people in the lowest-income quartile are high risk, against 6% in the highest.

**Open data:** indicators and clusters on Zenodo (record 10500420). No code repository mentioned on the site.

**Links:**
- Atlas PDF: https://www.embarriados.cotec.es/opendata/Embarriados_v5.pdf
- Site: https://www.embarriados.cotec.es/
- datos.gob.es entry: https://datos.gob.es/es/aplicaciones/embarriados
- Data: https://zenodo.org/records/10500420
