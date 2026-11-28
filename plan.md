# Plan: answering the questions in *Can we fix our homes in time?*

Companion to `can-we-fix-our-homes.md`. Covers the method sketch per question, the data each needs, and the results of downloading and checking that data (28 Nov 2026). No indicators have been calculated yet.

## 1. How Embarriados answers its questions

From the atlas PDF (v5) and their open data model on Zenodo (`model_web.sqlite`, 3,214 areas):

- **One unit, one number per indicator.** Each of the 7 indicators is one ratio per area, *min-max scaled to 0–1* across all areas (checked in the data: every indicator spans exactly 0 to 1).
- **Composite index = equal-weight mean of the 7 scaled indicators, rescaled to 0–1.** Rebuilding it from the published columns gives correlation 1.000 with their `indicador` field. No weighting scheme and no PCA. Areas with a missing indicator have no index (247 of 3,214).
- **8 clusters**, numbered in order of mean index (cluster 0 has mean 0.26, cluster 7 has 0.77). Each has a distinct indicator profile, and the algorithm isn't named. The types are named after their dominant indicators ("barrios urbanos" = small, poor-quality housing; "desconectados" = no transit).
- **Headline = the index read against income.** The share of area and population in "high risk", then split by income quartile (73% of the lowest quartile against 6% of the highest). This is the move that answers "who".
- **Unit design:** every area has at least 5,000 inhabitants. Small municipalities are grouped together, so no ratio rests on a tiny base. Our equivalent problem is parishes with few certificates.
- **Each indicator spread:** expert quote, a one-sentence definition with its source, the "reto" (why it matters), policies, then the national map. Indicators are always "share of X" or a mean, so they read in plain language.

**What we take from it:** one table of parish × indicators (shares, scaled 0–1), an equal-weight mean as the first-pass index (weights can be tested later), k-means or Ward clustering on the scaled indicators, and a headline that crosses the index with income. Unlike Embarriados we can't enforce a population floor (parishes are fixed units), so we need a certificate floor or shrinkage instead (see §3).

## 2. Data downloaded and verified

All of it is in `data/raw/` (gitignored, 1.9 GB). Re-download with `scripts/download_data.sh`; checks are in `scripts/verify/`.

| Dataset | File(s) | Check | Result |
|---|---|---|---|
| SCE characteristics | `sce/caracteristicas/…/*.csv` (zip 112 MB) | rows, IDs, categories, coverage | ✅ Row counts match the doc: 1,711,592 residential, 231,314 non-residential. **The release on the site is still dated 9–10 Feb 2026**, the same as the local copy the doc mentions |
| SCE monthly statistics | `sce/estatisticas/` (21 files, 2014 to 2026Q3) | headers, months, regions | ✅ UTF-16, one header set throughout, 153 months (2014-01 to 2026-09), 289 concelhos (278 mainland + 11 Madeira) |
| SCE non-residential consumption | `sce/consumo_e_comerciais.xlsx` | sheets | ✅ Sheets Tipologia (186,373 rows), simulated consumption, improvement measures. Only needed for the optional layer |
| BGRI 2021 mainland | `bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg` | totals, codes | ✅ 203,264 subsections, 2,882 parishes, 278 municípios, 9,855,909 residents, 5.73M family dwellings. EPSG:3763 |
| BGRI 2021 Madeira | `bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg` | totals, codes | ✅ 2,444 subsections, 54 parishes, 250,744 residents. **EPSG:5016**, not 3763 |
| INE 0011500 overcrowding | `ine/ind_0011500.json` | codes | ✅ 3,092 parishes, 7 occupancy levels + total, no gaps |
| INE 0011624 rooms per occupant | `ine/ind_0011624.json` | codes | ✅ 3,092 parishes, 8 bands (now pulled) |
| INE 0012748 mean income | `ine/ind_0012748.json` (2024), `_2021.json` | codes | ✅ 3,092 parishes, no withheld values |
| INE 0012757 median income | `ine/ind_0012757.json` (2024) | withheld | ✅ 2,314 of 3,092 parish values withheld (75%), as the doc says; not usable at parish level |
| Embarriados (reference) | scratchpad only | | Atlas PDF + Zenodo data model |

**Joins:** all 2,936 BGRI parish codes (mainland + Madeira) appear in every INE table. Re-running the doc's name normalisation gives an exact match for **90.3% of mainland** and **93.3% of Madeira** certificates, which confirms the feasibility figure.

### Findings that change or add to the doc

1. **The envelope files are not split cleanly by building type.** The residential walls file holds 111,779 certificate IDs that aren't in the residential detail file; 72,372 of them are non-residential certificates. That's the "113k extra IDs" the doc flagged. In the other direction, the non-residential envelope files hold residential IDs (541k in walls), but every such row is an exact duplicate of a row in the residential file. **Rule:** use only the residential envelope files, filtered to IDs in `Residenciais - Delhalhe.csv`. After filtering, the doc's category counts drop: for example "posterior a 1960" walls go from 1,299,320 to 1,248,322, single glazing from 747,151 to 739,131 + 258,954 (wood). Coverage figures are unchanged (walls 99.6%, windows 76.7%, roofs 30.9%, floors 13.1%).
2. **Windows are missing in a pattern, not at random.** Coverage is 32% for pre-1918 certificates, 47% for 1919–45, 56% for 1946–60 and 51% for 2011–13, against about 82% for 1971–2000. By distrito it runs from 64% (Évora, Beja) to 86% (Bragança). Fração (77%) and Edifício (75%) are similar. The old stock most likely to have single glazing is the stock most likely to lack window rows, so treating missing as "no single glazing" would flatter old centres.
3. **Roofs can't be tied to top-floor homes.** There is no floor-of-dwelling field, and only 53% of whole buildings (Edifício) have a roof row, against 21% of fractions. Indicator 3 has to be "share of certificates *with a roof element* whose roof is uninsulated", not "top-floor homes".
4. **Exact duplicate rows inside the residential files:** 5,849 in walls, 893 in roofs, 44,762 in windows. They may be genuine repeated elements (same type and area). Certificate-level shares are unaffected; area-weighted shares would count them.
5. **`Nr de pisos` has junk values:** 0, 775, 11935, and years such as 1985–2004. Treat as unreliable or cap it.
6. **Small blanks:** 58 certificates with no `Tipo_Edificio`, 35 with no `Freguesia_Fiscal`.
7. **The climate zones are lopsided.** I3 has only 45,969 certificates (2.7%) and V1 only 14,061 (0.8%); V2 has 991,931 and V3 705,600. Two consequences: Q3 (I3) will rest on few parishes, and Q5's what-if is almost entirely V2→V3 (V1→V2 moves under 1% of dwellings). Zones on envelope rows agree with the detail file in 100% of cases.
8. **Window orientation areas sum to the total area** in 99.9% of rows that have them; 8.8% have no orientation at all. Both as expected.
9. **BGRI construction bands count buildings, not dwellings** (`N_EDIFICIOS_CONSTR_*`; the five bands sum exactly to classic buildings). Certificates are mostly dwellings (69% are Fração), so stock weighting in Q2 mixes units. Options: weight by buildings, or approximate dwellings per band (not available by band). The field names also differ from the doc: `N_INDIVIDUOS_0_14 / 15_24 / 25_64 / 65_OU_MAIS` and `N_EDIFICIOS_CONSTR_ANTES_1945 / 1946_1980 / 1981_2000 / 2001_2010 / 2011_2021`. BGRI also has `N_EDIFICIOS_COM_NECESSIDADES_REPARACAO` (1.2M buildings), an independent census measure of condition worth using as a cross-check.
10. **2013 parish geometry is solved.** BGRI 2021 follows CAOP 2020 boundaries, and its 2,936 `DTMNFR21` codes all match INE. Dissolving subsections by `DTMNFR21` gives the geometry, so CAOP isn't needed.
11. **Monthly statistics:** `NUTS III` uses the pre-2015 NUTS names (for example "Baixo Vouga"), so aggregate by concelho, not NUTS. 2026 is partial (January to September). Building types are only Habitação and Serviços. Document types: Existentes, Projeto/Concluídos Novos, Projeto/Concluídos Renovação.
12. **INE API:** parallel requests get HTTP 429, and without `Dim1` only the latest year is returned.
13. **Coverage, first look:** 1.71M certificates against about 5.86M family dwellings (mainland + Madeira), about 29%.

## 3. Common building blocks (before any question)

1. **Residential certificate table** (1 row per certificate): detail file + parish code via the name crosswalk (90% exact; the rest by manual crosswalk, using distrito to tell apart Calheta and Lagoa, which are both Madeira/Azores and Algarve/Azores names) + merged construction period ("após 2006" + 2006–10 + 2011–13 + 2014–20 + "após 2021" → "post-2006", keeping the original label).
2. **Per-certificate envelope flags** from the filtered envelope files:
   - walls: `any_uninsulated_wall`, `all_walls_uninsulated`, plus a 3-way class for the ambiguous "rebocadas (posterior a 1960)" (insulated / uninsulated / unknown). Run indicator 1 under both readings as a sensitivity band rather than pick one silently.
   - roofs: `has_roof`, `uninsulated_roof`.
   - windows: `has_windows`, `single_glazing_share` (area-weighted), `any_single_glazing`, south/west glazed area (S + SO + O) and its share of total glazing.
   - certificate-level shares first; area-weighted as a robustness check (open decision).
3. **Parish table** on 2013 codes: certificate counts, BGRI aggregates (dwellings, residents, age, buildings by band, buildings needing repair), INE overcrowding, income.
4. **Small-sample rule:** hatch parishes under 30 certificates (or under 30 *element-specific* rows; roofs will fail this far more often). For the index and clustering, use empirical-Bayes shrinkage of parish shares toward their município (beta-binomial), so small parishes don't produce extreme values. This replaces Embarriados' 5,000-inhabitant floor.

## 4. Method sketch per question

| Q | Measure | Method sketch | Data | Main risk |
|---|---|---|---|---|
| **1. Worst-insulated homes** | Per parish: % certificates with any uninsulated wall; % with single glazing (among those with windows); % uninsulated roof (among those with a roof element) | Three separate shares, each with its own denominator, then a combined "any weak element" flag. Two readings of the ambiguous wall class | SCE detail + walls/roofs/windows | Ambiguous wall class (53% of wall rows); window gaps follow building age (finding 2) |
| **2. Is it just age?** | Within-period variation | (a) Share uninsulated by period × parish; between-parish spread inside each period. (b) Simple decomposition: logistic model `uninsulated ~ period + parish` (or period + município random effect); how much variance the parish adds beyond period. (c) Residual = observed − expected-given-period-mix → "upgraded old stock" vs "poor new stock". (d) Stock weighting: re-weight parish shares to BGRI's 5 building bands (map SCE periods onto ≤1945, 1946–80, 1981–2000, 2001–10, 2011–21) | SCE period + envelope; BGRI building bands | BGRI counts buildings not dwellings (finding 9); 1946–80 band can't separate masonry from concrete frame |
| **3. Poor envelopes × coldest winters** | Uninsulated-wall certificates in I3 (count and share by parish); also I2 | Filter + count; mostly a map of the interior north. Report I2+I3 as well because I3 is only 46k certificates | SCE winter zone + walls | Thin I3 sample |
| **4. Overheating** | Certificate-level "high risk" flag: uninsulated roof **and** large S/SO/O glazing (e.g. above the national median share, or above a fixed share of glazing) in V2/V3 (V3 alone for the strict version) | Define flag, aggregate share by parish. Threshold for "large" set from the distribution (median/top tercile), tested for sensitivity | SCE roofs, windows (orientation), summer zone | Needs both roof and window rows: only certificates with both count (at most 31%; overlap not yet measured); orientation missing 8.8%; shading unusable |
| **5. Sensitivity to warming** | Change in high-risk count under V1→V2, V2→V3 | Re-assign each certificate's summer zone one class up, recompute Q4 flag; transition table (stays/enters risk group); parishes ranked by change. Clearly labelled what-if | Q4 inputs only | Shift is almost all V2→V3 (finding 7); V3 has no "next class", so the hottest areas can't worsen in this framing. Say so explicitly |
| **6. Who can pay** | Mean income (2021 to match census, 2024 as latest) vs insulation score | Rank correlation; scatter; bivariate classes (income tercile × insulation tercile); flag off-diagonal parishes ("rich-poor housing", "poor-good housing"). Embarriados-style cut: share of residents in high-insulation-deficit parishes by income quartile | INE 0012748; Q1 shares | Mean income is per taxpayer, not per household; median withheld |
| **7. Who is exposed** | % overcrowded households (occupancy levels "sobrelotado", codes 1–3 in 0011500; check code-to-label mapping); % residents 65+ | Same bivariate/quartile treatment against Q1 (cold) and Q4 (heat); people counts in the worst parishes | INE 0011500, 0011624; BGRI ages | Ecological inference: parish-level co-location, not proof the same people are in the bad homes |
| **8. Coverage** | Certificates / family dwellings (BGRI), by parish; also / vacant+secondary | Map ratio; regress coverage on income, % rented, share of post-2001 buildings, urban/rural to show what drives it; use as a weight/caveat everywhere else | SCE counts; BGRI dwellings, tenancy, building age; INE income | Certificate validity (10 years assumed) still unverified; no issue date per certificate |
| **9. Is the flow improving** | Class mix of "Edifícios Existentes" (and Renovação) residential certificates by year × município | Share of A+–B- vs E–F per year; mean class score (A+=1 … F=8) weighted by count; trend per município (slope) with a minimum count | SCE monthly statistics | Flow, not stock; mix of transactions changes year to year; 2026 partial |

**Composite index and types (chapter 04).** Following Embarriados: scale each of the 7 indicators (uninsulated walls, single glazing, uninsulated roofs, overheating risk, overcrowding, 65+, inverted income) 0–1. Use min-max on the shrunk shares, or percentile ranks, which resist outliers better. Index = equal-weight mean, rescaled. "High" = top tercile or a fixed cut, reported as % of parishes and % of residents. Types: k-means (k = 6–8, chosen by silhouette and interpretability) or Ward on the same scaled indicators. Name the types after their dominant indicators, as Embarriados does, and order them by mean index.

## 5. Order of work

1. Build the parish crosswalk (90% automatic, then manual for the rest) and the BGRI-dissolved 2013 parish layer.
2. Build the certificate table and envelope flags (filtering rule from finding 1).
3. Look into the missing windows (finding 2) and decide how to handle them before Q1.
4. Settle the open decisions with a short sensitivity check each: the ambiguous wall class, certificate vs area weighting, the certificate threshold.
5. Q8 coverage first: it determines where every other map can be trusted.
6. Q1–Q4, then Q5 what-if, then Q6–Q7 crossings, then the index and types, with Q9 in parallel (independent data).

## 6. Still unverified, or missing

- The certificate validity period (10 years for housing). Check ADENE's rules or the decree (DL 101-D/2020) before writing Q8.
- The meaning of occupancy-level codes 1–7 in 0011500. Labels are present; map overcrowded = the three "sobrelotado" levels explicitly by label, not by code.
- The INE 2012→2013 parish correspondence table, for the manual crosswalk (not downloaded).
- Climate projections (Portal do Clima / EURO-CORDEX): not downloaded, per the doc's scope.
- `scripts/sce_parish_match.py`, `notebooks/P_energy_meps_nonres.ipynb` and `../Retrofit/` aren't in this repo, so they still need to be copied over.
