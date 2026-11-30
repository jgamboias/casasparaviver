# Data-science review: Casas para viver (Q1–Q9 pipeline, data contract, site texts)

Reviewed on 29 Nov 2026 against the working tree: `pipeline/*.py`, the four notebooks (jupytext `.py` plus executed `.ipynb` outputs), `site/static/data/*`, `site/src/lib/{indicators.js,server/data.js,data/contract.js}` and `site/src/lib/i18n/{pt,en}.json`.

Every finding is marked **[verified]** (I recomputed it from `data/interim/certificates.parquet`, `data/raw/*` or the published contract files; the scratch scripts are in `/tmp/claude-1000/-home-joao-casasparaviver/e39b2d6d-91d4-4607-a5ce-0a78b99487dd/scratchpad/review/`) or **[judgement]** (a method opinion that has not been tested numerically).

## Summary

The pipeline is careful in most places. Element-specific denominators, the wall range, explicit `show_*` flags, checks before writing, and notebook findings printed from computed values rather than typed in by hand are all good practice. The weaknesses are of three kinds:

- a few places where the computation doesn't support the sentence written about it;
- one matching gap that silently zeroes 14 parishes, including two district capitals;
- no treatment of small-area noise, even though the class breaks are as wide as the confidence intervals.

The Q9 step in January 2016 is real and almost certainly comes from a change in the method. A second, smaller step in January 2017 has not been flagged.

**Top 5 issues by severity**

1. **C1 (Critical): Q6's conclusion on the starting hypothesis is contradicted by the data.** The notebook and site say the hypothesis "whether a home is fixed follows income" is "not visible". The test used correlates income with *levels* of weak elements. Measured as *retrofit of old stock*, which is what "being fixed" means, income correlates positively: Spearman +0.22 for glazing, +0.25 for walls and +0.47 for roofs. The glazing effect holds within distrito and after controlling for density.
2. **C2 (Critical): Q5 adds nothing beyond Q4.** The "one class hotter" strict flag is identical, certificate by certificate, to today's V2/V3 flag. The headline "50,316 → 113,084" just compares two definitions that already exist, and the `heat_strict_change` map is simply the V2 part of the Q4 flag. The texts present it as a scenario result.
3. **M1 (Major): 14 parishes show 0 certificates because matching failed.** They include *União de freguesias da cidade de Santarém* (16,349 dwellings) and *Vila Real* (10,464). On the coverage map they appear as 0% coverage (shown, not hatched). On every other map they are hatched as "fewer than 30 certificates".
4. **M2 (Major): Q9 is noise around the class cut and has an unflagged second break.** About 1 in 2 municípios have a sampling-only standard error on the 2022–25 slope above the ±0.05 cut. The improving/worsening counts (80 against 78) are what noise around zero produces. The series also has a second abrupt step in January 2017 (−0.19), which matches a second amendment of the same Portaria. The January 2016 step itself: the class mix changes overnight in 98% of municípios while CO₂ per m² stays flat. That points to a change in the reference used to compute the class, not in the homes.
5. **M3 (Major): Parish maps have no uncertainty treatment.** At MIN_N = 30, 71% of shown parishes for single glazing (76% for roofs) have a 95% interval that crosses at least one class break. Empirical-Bayes shrinkage toward the município changes the class of 11% of parishes (24% of those with n < 60). The "top 20" lists are dominated by small-n parishes.

Also Major: M4 (the Q2 archetype claim overreaches because of the ambiguous wall class), M5 (the Q4 flag is fragile: its two ingredients are strongly anti-correlated across parishes, and the absolute m² threshold favours houses), M6 (the Q8 coverage-bias test can't support the published sentence), M7 (Madeira's wall values are a classification artefact but drive a published claim) and M8 (reproducibility: order dependencies, cache invalidation, manifest).

---

## Critical

### C1. Q6: the "fixing follows income" hypothesis is tested on the wrong quantity, and the stated conclusion is contradicted

**Location:** `notebooks/q6_q7_people.py` §2a (lines 107–116) and the Q6 findings cell (lines 201–206); `pt.json`/`en.json` `people.standfirst`.

**What is wrong.** The study's hypothesis (can-we-fix-our-homes.md §02) is that *whether a home gets fixed* follows income. §2a correlates income with the *share of weak elements*. That share is dominated by building age, which is itself correlated with rurality and income. A parish of 2010 flats and a parish of retrofitted 1950s houses can have the same level for opposite reasons. The finding then says: "The hypothesis that whether a home is fixed follows income is not visible in these data." The notebook already computes the right quantity (`old_upgraded_*`: pre-1961 certificates with an upgraded element) but never correlates it with income.

**Evidence [verified]** (`q6.py`, from `parish_q1q2.csv` and `parish_q6q7.csv`, parishes with n ≥ 30 in the cohort):

| Indicator vs income 2021 (Spearman) | Parishes | ρ |
|---|---|---|
| `old_upgraded_glass` (pre-1961 with multiple glazing) | 588 | **+0.22** |
| `old_upgraded_wall` | 834 | **+0.25** |
| `old_upgraded_roof` | 558 | **+0.47** |
| `new_poor_glass` | 1,637 | 0.00 |
| `new_poor_roof` | 1,302 | +0.18 |
| `glass_single_resid` (age-adjusted) | 2,207 | −0.07 |

- Within-distrito rank correlation of `old_upgraded_glass` with income: **+0.19**.
- Weighted least squares of `old_upgraded_glass` on log income, log density and distrito fixed effects (weights `n_old_upgraded_glass`): coefficient on log income **+0.22**, so 10% more income goes with about 2 percentage points more upgraded old homes. The density coefficient is about 0.

There is also a mechanical effect in the wall "low" reading, whose correlation with income is −0.27: `wall_ambiguous` correlates with income at +0.24. Richer parishes get more ambiguous classifications, which lowers their explicit-uninsulated share by construction.

**Impact.** The headline answer to the study's central question is reversed for the one measure that actually captures fixing. The `people.standfirst` sentence "A parish's mean income barely ranks the quality of its homes" is true for levels. Read next to the hypothesis, though, it misleads.

**Fix.**
1. In `q6_q7_people.py` §2a, add a second block, "Does *upgrading* follow income?":
   ```python
   UPG = {k: f"n_{k}" for k in ["old_upgraded_glass", "old_upgraded_wall", "old_upgraded_roof",
                               "new_poor_glass", "new_poor_wall", "new_poor_roof"]}
   up = {}
   for k, n in UPG.items():
       s = all_[all_[n] >= MIN_N]
       up[k] = {"parishes": len(s), "rho_2021": rho(s[k], s.income_2021),
                "rho_within_distrito": s.assign(d=s.index.str[:2]).groupby("d")[[k, "income_2021"]]
                     .rank(pct=True).corr().iloc[0, 1]}
   up = pd.DataFrame(up).T
   ```
   Also add the WLS with distrito fixed effects (code in `q6.py` in the scratchpad). Report the log-income coefficient with a parish-cluster bootstrap 95% CI (1,000 resamples of parishes, seeded).
2. Pool by income decile, as in §2b: for each decile, `Σ(old_upgraded_glass × n_old_upgraded_glass) / Σ n_old_upgraded_glass`, and the same for roofs. Write this to `figures/q6_income_deciles.csv` as new columns `old_upgraded_glass`, `old_upgraded_roof`, `n_old_upgraded_*`.
3. Rewrite the Q6 findings cell: levels of weak elements are flat across income; *upgrades of pre-1961 homes* rise with income (quote ρ and the decile range). State that this is ecological, rests on the pre-1961 certificate subsample (`certificates` column), and that pre-1961 windows are 45–60% missing (see M9).
4. Add facts: `rho_upgraded_glass_income`, `rho_upgraded_roof_income`, `decile_upgraded_glass_poorest`, `decile_upgraded_glass_richest`. Update `people.standfirst` (see the claims table).
5. Validate: rerun the notebook; the new ρ values should match the table above to ±0.01.

### C2. Q5: the strict "one class hotter" flag is identical to today's V2/V3 flag

**Location:** `notebooks/q3_q5_climate.py` §4 (lines 289–342); facts `heat_strict_shifted`, `heat_strict_change`; indicator `heat_strict_change` in `indicators.js`; texts `climate.point.3`, `ind.heat_strict_change.def`.

**What is wrong.** Shifting V2→V3 and V1→V2 and then asking "is it V3?" is the same as asking "is it V2 or V3 today?". So `heat_risk_strict_shifted ≡ heat_risk`.

**Evidence [verified]** (`v1.py`): `(strict_shifted == risk).all()` is True, with 113,084 = 113,084 certificates. The facts file shows it too: `heat_strict_shifted` = 0.2987 = `heat_risk`. `heat_strict_change` = `heat_risk` − `heat_risk_strict` = the share of the base that is V2 *and* has the envelope risk factors.

**Impact.** `climate.point.3` ("would go from 50,316 to 113,084") and the Q5-A/Q5-B figures present a definition switch as a scenario result. The ×2.2 headline only says that V2 holds slightly more risky envelopes than V3. The V2/V3 reading of Q5 moves 1,614 certificates (V1→V2), so the what-if is close to empty as currently framed. Neither is wrong arithmetic, but the framing claims information the computation doesn't add.

**Fix.**
1. State the identity in the notebook (an assert plus a markdown note): `assert (det.heat_risk_strict_shifted == det.heat_risk).all()`.
2. Either (a) drop `heat_strict_change` as a separate indicator and present Q5 honestly: "Today, X certificates in V2 have the V3-risk envelope; if V2 summers became V3 summers, they would join the hot-zone group." That is a *count of V2 exposure*, so name it `heat_v2_exposed` and keep the same values. Or (b) build a non-trivial what-if from the regulation's continuous variables. The SCE summer zone comes from the reference summer temperature θ_ext,v of the NUTS III plus an altitude correction (Despacho 15793-F/2013). Recompute zones with θ_ext,v + Δ (Δ = +1 °C, +2 °C) so that V3 parishes can also gain intensity, through a continuous "degrees above threshold" score. Option (b) needs the Despacho tables plus parish altitudes, and is a method change, not a bug fix.
3. Rename the indicator and rewrite `ind.heat_strict_change.def` and `climate.point.3` (see the claims table). Rename facts `heat_strict_shifted` and `heat_strict_change` to `heat_v2_exposed_share` and `heat_v2_exposed_count`, and update `indicators.js` (`fact`, `code`) and the i18n keys together.
4. Validate: `npm run check:data` and a site build; confirm the map values are unchanged under the new name if option (a) is used.

---

## Major

### M1. Fourteen parishes have zero certificates because the name match failed, and the coverage map shows them as 0%

**Location:** `pipeline/parishes.py` `build_crosswalk`; consumers `q8_q9_coverage_flow.py` (lines 67–73) and `site/src/lib/server/data.js` line 102 (`show` is `value != null` when the indicator has no show column).

**Evidence [verified].** `parish_q8.csv` has 14 parishes with `certificates == 0`: 141633 *União de freguesias da cidade de Santarém* (16,349 dwellings), 171438 *Vila Real* (10,464), 130147 Vila Meã, 090625 Gouveia, 180208 Carregal do Sal, 170505 São Cristóvão de Mondim de Basto, 011807 Sosa, 081504 Sagres, 160904 Anha, 182337 Coutos de Viseu, 031406 Vizela (Santo Adrião), 030719 Paços, 171203 Algeriz and 180716 Vila da Rua. They match the largest unmatched SCE names: "MARVILA, RIBEIRA SANTARÉM, S.SALVADOR, S.NICOLAU" (5,839), "NOSSA SENHORA DA CONCEIÇÃO, SÃO PEDRO E SÃO DINIS" (Vila Real, 3,011), "REAL, ATAÍDE E OLIVEIRA" (535), "GOUVEIA (SÃO PEDRO E SÃO JULIÃO)" (516), "CURRELOS, PAPÍZIOS E SOBRAL" (490), "VILA DE SAGRES" (475), "MONDIM DE BASTO" (405) and others.

- The `coverage` indicator has `show: null`, so these 14 parishes are drawn in the lowest class as genuine 0% coverage.
- The Alandroal union (070107: 6 certificates, 1,630 dwellings) is the same failure, matched only partly.
- The Q8 regression silently drops them (`query("certificates > 0")`).

I also audited the `multi` rule: 38 of 41 multi pairs had at least one unresolved component, but the top 25 targets I inspected are all correct. Fuzzy and prefix matches looked correct too. The rule is not a source of error.

**Fix.**
1. Add `pipeline/crosswalk_manual.csv` (columns `Concelho, Freguesia_Fiscal, code, note`) and apply it in `build_crosswalk` *before* the automatic steps (match label `manual`). Fill it for every unmatched pair with n ≥ 20, using INE's 2012→2013 correspondence table (already listed as missing in plan.md §5). The first rows are clear from the names: SANTAREM / "MARVILA, RIBEIRA SANTARÉM, S.SALVADOR, S.NICOLAU" → 141633; VILA REAL / "NOSSA SENHORA DA CONCEIÇÃO, SÃO PEDRO E SÃO DINIS" → 171438; VILA DO BISPO / "VILA DE SAGRES" → 081504; MONDIM DE BASTO / "MONDIM DE BASTO" → 170505; GOUVEIA / "GOUVEIA (SÃO PEDRO E SÃO JULIÃO)" → 090625; CARREGAL DO SAL / "CURRELOS, PAPÍZIOS E SOBRAL" → 180208; AMARANTE / "REAL, ATAÍDE E OLIVEIRA" → its 2013 union; VIANA DO CASTELO / "VILA NOVA DE ANHA" → 160904; ALANDROAL / "N.S. CONCEIÇÃO, S.BRÁS MATOS, JUROMENHA" → 070107. Check each code against `ine_parishes()`.
2. Add an assert in `pipeline/certificates.py` and in q1_q2 §1: every INE parish with ≥ 500 family dwellings has ≥ 1 certificate, or appears in an explicit allow-list.
3. Delete `data/interim/certificates.parquet` (the cache does not notice pipeline changes, see M8), rerun all four notebooks in order, and regenerate every `parish_*.csv` and facts file.
4. Add a defensive rule in the site: in `indicators.js`, give `coverage` a show column `show_coverage` (= `certificates > 0`, or better, written by the notebook as "match OK"), so a structural zero can never be drawn as a measured 0%.
5. Validate: `parish_q8.csv` should have `certificates == 0` only in parishes with very few dwellings; the unmatched share should fall from 1.29% to below about 0.5%.

### M2. Q9: the município slopes are within noise, the ±0.05 cut is arbitrary, and a second break (January 2017) is missed

**Location:** `q8_q9_coverage_flow.py` §2b–2c (lines 211–251); facts `q9_mun_improving_2022`, `q9_mun_worsening_2022`; `municipio_q9.csv`.

**Evidence [verified]** (`q9.py`, `q9b.py`):

*The break.*
- The monthly class mix changes overnight. December 2015: C 34.7%, E 14.0%, F 5.4%. January 2016: C 21.5%, E 21.6%, F 17.1%. The month-to-month step in the mean score is +0.645. No other month exceeds about 0.2.
- It happens in both regions (mainland E+F 19.9% → 40.3%; Madeira 11.9% → 32.3%).
- Of 259 municípios with ≥ 30 certificates in both years, 97.7% worsened from 2015 to 2016 (median +0.62).
- The mix of homes didn't change: mean floor area 99.4 → 99.0 m², and certificate volume is stable.
- The physical outcome didn't change either. Total CO₂ per certificate is 3.37 in both 2015 and 2016, and CO₂ per m² of floor area is 33.85 against 34.0. Within each class, CO₂ per certificate *fell* in 2016, so the same homes were put in worse classes.
- New buildings did not jump (mean score 2.44 → 2.38). Services existing rose only a little (4.52 → 4.70).

All of this points to a change in the reference used to compute the class, not in the homes.

*Regulation [judgement, moderately confident].* Portaria 379-A/2015 (published 22 Oct 2015) amended Annex I of Portaria 349-B/2013 (REH). It has provisions dated 1 January 2016 for the reference-building calculation (solar-gain term) and the envelope requirements, and a Table I.20 that sets reference values by date ([Diário da República](https://diariodarepublica.pt/dr/detalhe/portaria/379-a-2015-70789581), summarised via [informador.pt](https://informador.pt/legislacao/diploma/portaria-n-o-379-a-2015/)). In the REH the class comes from the ratio Ntc/Nt, so tightening the reference building (Nt) worsens the class of an unchanged home. That matches the data. The second amendment, Portaria 319/2016 of 15 December 2016 ([Diário da República](https://diariodarepublica.pt/dr/detalhe/portaria/319-2016-105371722)), matches the second step found in the data: December 2016 6.13 → January 2017 5.94 (−0.19), followed by another −0.08 in February. I could not read the image-only tables, so the exact mechanism (which reference values changed, and by how much) still needs checking against the consolidated text. Treat the attribution as probable, not confirmed. Also note that the July 2021 "new decree" dip is one month long (5.80 → 5.65 → 5.73), not a step.

*The slopes.*
- 2022–2025 gives 4 yearly points per município.
- The median sampling-only SE of the slope is 0.052, the same size as the cut; 54% of municípios have an SE > 0.05.
- 158 of 271 have |slope| > 0.05, but only 79 are beyond 1.96 × sampling SE: 37 improving, 33 worsening, a nearly symmetric split around zero.
- Using residual-based SEs (t with 2 degrees of freedom), only 12 of 271 are significant.
- Month-to-month noise is also overdispersed. A typical monthly change is about 0.1 against a sampling SE of about 0.012, so yearly means carry extra variance (batches of certificates, certifier effects) that sampling-only SEs understate.

*Also:* "After the step, the national mix drifts slowly … about 0.02 class points better a year" uses 2017 as the base. That happens to sit after the 2017 step, which isn't mentioned. The 2024 rise (5.67 → 5.76) goes the other way, and floor area falls from 97 to 93 m² in the same period (smaller flats tend to get worse classes), so composition moves together with the trend.

**Impact.** The município map and the "80 improving, 78 worsening" fact present noise as findings. The 2014 vs last-year comparison in `facts_q8q9` (`q9_poor_2014`, `q9_poor_last`) compares across two method breaks.

**Fix.**
1. Make the segments explicit: `SEGMENTS = [("2014-01","2015-12"), ("2016-01","2016-12"), ("2017-01", LAST)]`. Compute trends only inside a segment. Drop the automatic `BREAK = step.abs().idxmax()` as a *definition* and keep it as a diagnostic: list every month with a |Δ| greater than 5× the median absolute monthly change. That flags 2016-01 and 2017-01.
2. For each município, fit a weighted regression of the yearly mean score on year for 2017–LAST_FULL (9 points, rather than 4). Use weights n/var and a robust SE (or a binomial/ordinal GLM on the class counts, e.g. `statsmodels` OrderedModel with a município × year design). Classify as improving or worsening only when the 95% CI excludes 0, and report the "no clear trend" group as the majority it is. Store `slope`, `slope_se`, `slope_lo`, `slope_hi` and `trend_class` in `municipio_q9.csv`.
3. Shrink município slopes toward the national slope (empirical Bayes: `b_eb = w·b + (1−w)·b_nat` with `w = τ² / (τ² + se²)`, and τ² estimated by method of moments). Map `b_eb`, hatching municípios whose CI includes 0.
4. Control composition: recompute the national series after direct standardisation on floor-area band (use `Área Média Útil de Pavimento` per row as a proxy; bins < 60, 60–90, 90–120, ≥ 120 m²) and region. Report the standardised trend next to the raw one.
5. Replace `q9_good_2014`/`q9_poor_2014` in any text that compares them with the last year. Use within-segment values (2017 vs LAST_FULL) instead.
6. Rewrite the Q9 findings: two method breaks (January 2016, probably Portaria 379-A/2015; January 2017, probably Portaria 319/2016, both to be confirmed); within 2017–2025 a slow national drift of −0.02/yr, partly offset after 2023. Say that flow statistics can't show stock improvement: the certified-existing flow is set by which homes change hands, not by renovation.
7. Validate: the sum of |slope| > 1.96 SE should be reported, along with the number expected under the null (5% × number of municípios ≈ 14).

### M3. Parish values carry no uncertainty: 30 certificates is too few for 20-point classes

**Location:** MIN_N = 30 in all notebooks; `BREAKS = [0.2,0.4,0.6,0.8]` in `indicators.js`; "worst parishes" tables in q1_q2 §3, q3 §2b, q4 §3c and q5 §4; Q6 exception lists.

**Evidence [verified]** (`eb.py`):

| Indicator | Shown parishes | 95% Wilson CI crosses a class break | Median CI width | Share with n < 100 | EB changes class (all / n < 60) | Top-20 overlap raw vs EB |
|---|---|---|---|---|---|---|
| glass_single | 2,207 | 71% | 16 pp | 42% | 11% / 24% | 11 of 20 |
| roof_uninsulated | 1,799 | 76% | 17 pp | 51% | 12% / 23% | 14 of 20 |
| wall_uninsulated_low | 2,401 | 63% | 13 pp | 35% | 9% / 21% | 16 of 20 |

The median n in the raw top-20 for glazing is 62, against 129 across all shown parishes: the extremes are mostly small samples. These intervals count sampling error only. Selection (coverage of 6–32% by parish) adds more.

Checked and *not* a problem: in Q2 §4c, binomial noise is only 2.2% (glass) and 3.4% (roof) of the weighted between-parish variance, so the "period mix explains 63% / 79%" figures are hardly attenuated (65% / 81% for the signal).

**Fix.** Implement the empirical-Bayes beta-binomial that plan.md §3.4 already specifies (details in "Method improvements" §1).
1. Write `<ind>_eb`, `<ind>_lo` and `<ind>_hi` for every share indicator into the parish CSVs.
2. Rank "top/worst" lists on `_eb`, or on the lower CI bound, and require n ≥ 100 for named examples (the q2 scatter already uses n ≥ 100 for labels).
3. Show `_lo`–`_hi` in the readout (`Readout.svelte`) as "between X and Y".
4. Either map `_eb` or keep the raw value but add a "low confidence" texture when the CI spans more than two classes; decide one and document it in the definition texts.

### M4. Q2: "the 1981–2005 cavity-wall band is not supported by SCE" overreaches

**Location:** q1_q2 Q2 findings (lines 438–440); Q2-E figure title "A faixa «parede dupla, 1981–2005» não aparece nos certificados".

**Evidence [verified].** The "double / cavity" share is computed over all certificates with walls. In 1981–2005, 60–79% of them are in the ambiguous class "Parede simples **ou duplas** rebocadas (posterior a 1960)" (1981–90 79%, 1991–95 79%, 1996–2000 75%, 2001–05 60%). Double walls could be most of that class. The data can't distinguish "no cavity walls" from "cavity walls recorded in the ambiguous class".

**Fix.** Restate the finding as "SCE can't confirm the band": among certificates with an *explicit* wall type, give the double-wall share by period (denominator excludes the ambiguous class) next to the ambiguous share. Retitle Q2-E, e.g. "Nos certificados de 1981–2005, a maioria das paredes não diz se é simples ou dupla". The single-glazing break inside the band (67% → 36% → 15%) is solid and can stay.

### M5. Q4 overheating flag: fragile construction, absolute m² threshold, partial orientation

**Location:** `q3_q5_climate.py` §3a–3c; `pipeline/envelope.py` `glazing_orientation`; `ind.heat_risk.def`; Q6 claim on heat vs income.

**Evidence [verified]** (`v1.py`, `q4.py`):
- Across parishes, the two ingredients are strongly anti-correlated: Spearman(share of uninsulated roofs, share of large S/SW/W glazing) = **−0.69**. Old rural stock has uninsulated roofs and small windows; recent stock has large glazing and insulated roofs. The conjunction therefore picks parishes in the middle, and its map is very sensitive to the threshold (median-area vs half-share flags: ρ = 0.56; top tercile vs half-share: 0.41).
- An absolute m² threshold favours bigger units. Within the base, 62.7% of Edifício (mostly 1–2-storey houses) against 51.9% of Fração pass it; the median S/SW/W area is 4.81 m² against 3.27 m². No floor area is held, so "large" partly means "big house".
- 11.7% of certificates with orientation have rows without orientation, so `glass_sw` understates their S/SW/W area (orientation sums < 99% of total area). Rescaling (`glass_sw / glass_area_oriented × glass_area`) changes the national rate only slightly (29.9% → 29.5%), but it is the correct estimator.
- Heat vs income: +0.22 with the published flag, +0.25 with the rescaled area and +0.32 with a type-specific threshold (Edifício/Fração medians). Neither ingredient alone correlates with income (ρ = +0.05 for roof, +0.01 for large glazing). The Q6 sentence "Richer parishes have a higher share of certificates at heat risk" is an interaction artefact of a fragile flag, not a robust finding.

**Fix.**
1. In `glazing_orientation`, add `glass_sw_scaled = glass_sw / glass_area_oriented * glass_area` (NaN when `glass_area_oriented == 0`) and use it in Q4.
2. Make the threshold relative to unit type: compute medians per `Tipo_Edificio` (or per `Tipo_Edificio` × number-of-floors band, with `Nr de pisos` capped at 1, 2, 3+, after cleaning the junk values listed in plan.md finding 5) and flag `glass_sw_scaled >= median[type]`. Keep the national-median version as a sensitivity row in `q4_sensitivity.csv`.
3. Report the national rate and the parish rank correlation for all variants in `q4_sensitivity.csv`, and add `rho_vs_income` per variant.
4. Remove or qualify the Q6 bullet on heat vs income ("weak and threshold-dependent").
5. Validate: the asserts already present (shares in [0, 1], show only when n ≥ MIN_N) still pass; the rank correlation between the old and new flag should be printed.

### M6. Q8: the "low coverage doesn't flatter the envelope" test can't support the published sentence

**Location:** q8 §1c (lines 134–138), Q8 findings bullet 5; `data.point.3`.

**Evidence [verified]** (from the notebook output). The lowest coverage fifth has median single glazing of 48%, against 38% in the highest. This compares *different parishes*: low-coverage parishes are rural, old and depopulated (ρ of coverage with vacant/second homes = −0.64, with density +0.69). It says nothing about whether certified homes *within* a parish are better than uncertified ones, which is what `data.point.3` claims ("certified homes don't look better than the rest").

**Fix.**
1. Within-parish selection can be tested against BGRI. For each parish, compare the period mix of certificates with the BGRI building-age mix (5 bands; `stock_weighted` already aligns them). Compute a dissimilarity index `D = ½ Σ |cert_share_b − bgri_share_b|` and the mean "newer than stock" shift. Report D by coverage quintile. If low-coverage parishes certify disproportionately new homes, D is higher there.
2. Compare `glass_single` and `glass_single_stock` by coverage quintile (the stock-weighted value corrects for period selection). The difference is the period-selection bias.
3. Replace `data.point.3` with what this shows (claims table). Until then, delete the sentence.

### M7. Madeira's wall values are a classification artefact but drive a published claim

**Location:** `indicators.standfirst`; `fig.q1a.alt`; `fig.q1b.title`; the default wall map, which uses `wall_uninsulated_low`.

**Evidence [verified]** (`figures/q1_distrito.csv`). Madeira uses the ambiguous wall class for 6.8% of certificates against 55% on the mainland. Its "low" wall reading is 73.2%, far above any mainland distrito (next: Beja 39.2%), but its "high" reading (80.0%) ranks 7th. On roofs Madeira ranks 7th (69.6%; Portalegre 83.1%, Beja 82.1%, Évora 79.0%, Faro 72.6%, Santarém 71.1% and Guarda 70.7% are higher). So "the inland south and Madeira lead on all three elements" is false for Madeira on roofs, and its wall lead is an artefact. Portalegre, Évora and Beja are in the top 4 on all three, so the inland-south part holds. Element agreement across parishes is moderate, not "the same map": Spearman 0.63–0.73 (glass–wall low 0.65, glass–roof 0.73, wall low–roof 0.65).

**Fix.** Rewrite the texts (claims table). In the wall map, mark Madeira with a note, or use `wall_uninsulated_known` (explicit classes only) as the map default for cross-region comparison. That variable is already in `parish_q1q2.csv`.

### M8. Reproducibility: order dependencies, a cache that ignores most inputs, and an incomplete manifest

**Location:** all notebooks; `pipeline/certificates.py` line 240; `manifest.json`; facts files.

**Evidence [verified].**
- **Order dependencies.** q3_q5, q6_q7 and q8_q9 read `parish_q1q2.csv`, and q6_q7 also reads `parish_q3q5.csv`. File times: `parish_q3q5.csv` was written at 15:04:50, *after* q6_q7 read it at 15:01:59. The current heat–income ρ (0.222) still matches, so the published numbers are consistent today, but nothing enforces the order.
- **Two loaders.** q1_q2 does not use `pipeline.certificates.load`; it rebuilds the table inline. A fix to one path won't reach the other.
- **Cache.** The cache is rebuilt only when `Residenciais - Delhalhe.csv` is newer. It ignores the envelope CSVs, `ind_0011500.json` (the parish list), and changes to `parishes.py`, `envelope.py` or `census.py`. M1's crosswalk fix would therefore *not* reach q3–q9 unless the parquet is deleted by hand.
- **Manifest.** `manifest.json` is written only by q1_q2 (built 2026-11-28 20:32, md5 of the detail file only). `facts.json` has no `built` field, while the other facts files do. The footer shows one build date for data from four runs a day apart.
- `facts.json["parishes"]` = 2,936 is the INE list *without Azores*. That's fine, but the name suggests all parishes.

**Fix.**
1. Make q1_q2 call `pipeline.certificates.load(ROOT)`, and delete its inline build (lines 52–62, 82–83). Move the `assert` on concelho → município into `load`.
2. Cache key: store a JSON sidecar `certificates.meta.json` holding the md5 of every input file (detail, walls, roofs, windows, `ind_0011500.json`, `crosswalk_manual.csv`) and of the three pipeline modules (`hashlib.md5(Path(m.__file__).read_bytes())`). Rebuild when any hash differs.
3. Add `scripts/build_data.sh`, which runs the notebooks in a fixed order with `jupyter nbconvert --execute --to notebook --inplace`: q1_q2 → q3_q5 → q6_q7 → q8_q9. Each later notebook asserts that its input CSVs' `built` stamp (written into a `build_id` column or the facts) equals the current run's id.
4. Let every notebook update one `manifest.json` (merge rather than overwrite) with `{notebook: {built, inputs: {file: md5}}}`, and write `built` into `facts.json`. Update `contract.js` to require `built` in every facts file and to check that all of them share one `build_id`.
5. Re-run after M1 and commit the regenerated contract.

---

## Minor

### m1. Window missingness: the non-random pattern is documented but not propagated
[verified] Window coverage is 30–40% for ≤ 1918, 39–54% for 1919–45, about 80% for 1971–2005 and 50% for 2011–13, similar for Fração and Edifício. In 1961–2005, certificates without windows have worse walls (16–34% against 12–19%). The text admits single glazing "is likely understated". **Fix:** add a period-adjusted single-glazing estimate per parish: impute missing-window certificates with the parish × period rate (falling back to município × period, then national × period), and publish `glass_single_imputed` beside `glass_single`. Report the national value for both.

### m2. Stock weighting mixes units and drops weight silently
[verified] `stock_weighted` (q1_q2 lines 398–408) uses the município rate whenever the parish has fewer than 10 certificates in a band, with no minimum for the município. Bands with no rate are dropped, and the denominator is renormalised over the remaining bands. 729 parishes with n_glass < 30, 14 of them with no glass certificates at all, get a published `glass_single_stock` built entirely from município rates. **Fix:** require ≥ 10 certificates for the município fallback too, then fall back to the distrito; write `glass_single_stock_coverage` (the share of BGRI buildings whose band got a rate); give the stock columns a show flag (`show_glass`), or NaN them when coverage < 0.8. National `nat_stock` should use the same weights as the parish sum (`Σ rate × bld / Σ bld` over bands with a rate) rather than `N_EDIFICIOS_CLASSICOS`. Keep the "buildings, not dwellings" caveat.

### m3. The coverage numerator includes homes built after the census
[verified] 5.3% of matched certificates are "após 2021", homes that are not in the 2021 dwelling count. They inflate coverage in growth areas and mechanically correlate with `new_buildings`. **Fix:** compute `coverage` excluding `period == "após 2021"`, keep `coverage_all` as a second column, and rerun the driver model.

### m4. The Q8 driver model is weighting-sensitive and presented without standard errors
[verified] Weighted R² is 0.71 and unweighted 0.66. The income coefficient goes from +0.07 (weighted) to +0.20 (unweighted), and `flats` from −0.01 to −0.09. VIFs are up to 4.8 (density). With no SEs, "the strongest drivers are rented and density" can't be judged. **Fix:** report the coefficients with heteroskedasticity-robust SEs (statsmodels WLS, `cov_type="HC1"`) and with distrito-cluster SEs, both weighted and unweighted; add distrito fixed effects as a robustness row; store all of them in `q8_drivers.csv`. Remove "sold" from the texts (no sales variable is used; `rented` is the rented share of the stock, not a flow).

### m5. Q3: crude rather than age-standardised comparisons
[verified] Age-standardised to the national period mix, uninsulated walls (low/high) are I1 20.9/75.7%, I2 19.3/73.4% and I3 21.9/74.0%; single glazing I1 44.7%, I2 43.8%, I3 41.8%. The "not better insulated" conclusion holds, but the published numbers are crude: I2+I3 18.4–69.7% against national 20.5–75.2% reads as "slightly better". I1 also contains 34,478 Madeira certificates, which inflate its "low" wall reading (M7). **Fix:** add `by_winter_std` (direct standardisation; code in `q3.py`) to `q3_winter_zone.csv` and quote it in `climate.point.1`; exclude Madeira from the zone comparison or show it separately.

### m6. Hatching conflates "not applicable" with "too few"
[verified by code reading] For `i23_wall_high`, parishes with no I2/I3 certificates (coastal and southern) get `n_i23 = 0`, so `show_i23 = False` and they are hatched and counted by `thinCount` under "fewer than 30 certificates". **Fix:** write a third state in the contract (`na_i23 = n_i23 == 0 & n > 0`) and render it as "not applicable" (blank paper colour); exclude these parishes from `fig.note.thin`'s count. Do the same for the 14 match-failure parishes (M1) if any remain.

### m7. Deciles and quartiles: whole parishes are assigned by cumulative population including themselves
[verified] Assignment uses `cumsum/sum*10` *including* the parish's own residents, so a large parish that straddles a cut goes to the upper group. The shares come out at 9.8–10.4%, which is acceptable. **Fix (optional):** use the mid-point, `(cumsum − N/2)/sum`, and break income ties by code for determinism.

### m8. The Q6 Embarriados cut mixes a parish-based cut with a resident-based measure
[verified] "High single glazing" means the top tercile of *parishes* (≥ 50%), while the quartiles are of *residents*. The quartile-3 peak (47%) is 44% Lisboa, 20% Setúbal and 14% Porto, a few large urban parishes near the cut. **Fix:** define "high" as the resident-weighted top tercile (or a fixed published cut), compute it on `_eb` values (M3), and report bootstrap CIs on the four quartile shares (resample parishes). Without CIs, the "quartile 3 peaks" sentence must not be published.

### m9. The "old stock upgraded" cohorts rest on windows that are 45–60% missing
[verified] Pre-1961 window coverage is 30–58%. The 36% "multiple glazing" in old stock is computed only on certificates with window rows, and those may be the renovated ones. Fração has 42% against Edifício 30%. **Fix:** report the cohort coverage beside each cohort share (`n_old_upgraded_glass / n_pre1961`) and the split by `Tipo_Edificio`. Treat the share as an upper bound in the texts.

### m10. Published values for hidden parishes
[verified] `parish_q1q2.csv` carries values (`glass_single`, `_resid`, `_expected`) for 715 parishes below MIN_N. The site masks them, but the downloads don't. **Fix:** keep them, but put `n_*` and `show_*` next to every column in the download README, or NaN them in a separate public download.

### m11. Município pooling uses only matched certificates; the "Portugal" value includes unmatched ones
[verified by code reading] `mapValues` pools parish values (matched certificates only), while `pt` comes from national facts that include the 1.3% unmatched. The difference is small, but for a município that contains a match-failure parish (Santarém, Vila Real) the pooled value excludes thousands of its certificates. **Fix:** after M1, also write `municipio_<group>.csv` from the notebooks (computed from certificates by `code[:4]`, matched or matched via concelho) and use it instead of the client-side pool.

### m12. Small things
- `period` "anterior a 1918" has only 1,021 certificates against 76k for 1919–45 [verified]. Merge it into a "≤ 1945" display group for every per-period figure; its rates are noisy.
- `q1_shares` puts glazing class `other` (glass block, curtain wall; 0.0%) in the denominator. Harmless.
- `GLASS_CLASS` and `ROOF_CLASS` would raise on NaN. Today there are no NaNs, but add `fillna("")` or an assert with a clear message.
- `dominant()` breaks area ties toward the worse class. Zero and NULL areas sum to 0, so a certificate whose rows all lack area takes the worst class. Count these (`a.groupby(id).a.sum()==0`) and report it.
- Q3 "half of I3 problem in 41 parishes" counts certificates, not dwellings. Already said in the notebook; keep it in any text.
- Dominant-class vs area-weighted single glazing: 44.4% against 44.4% (mean area share), and 46.8% "any single" [verified]. The open decision has negligible national impact; document it and close it.

---

## Claims in the site texts that must change

| Key (pt/en) | Current text (en) | Problem | Corrected wording or computation |
|---|---|---|---|
| `people.standfirst` | "A parish's mean income barely ranks the quality of its homes. Age matters more: the parishes with the worst windows and walls are the oldest." | (a) Ignores C1: upgrades of old homes do rise with income. (b) "Oldest" is ambiguous (residents or buildings). Over-65 vs single glazing is ρ +0.46, but mostly via building age: over-65 vs age-expected glazing is +0.60, vs the age-adjusted residual +0.11. | "How many homes are poorly insulated barely changes with a parish's income, because building age decides most of it. Where old homes have been upgraded, though, richer parishes have done more: {rho} for windows, {rho_roof} for roofs. Parishes with older housing also have older residents." Feed the numbers from the new C1 facts. |
| Q6 findings cell (notebook) | "The hypothesis that whether a home is fixed follows income is not visible in these data." | Contradicted (C1). | Replace with the C1 result. |
| Q6 findings cell; any future text | "Richer parishes have a higher share of certificates at heat risk" | Interaction artefact; depends on the threshold (M5). | Drop it, or "weak and threshold-dependent (ρ +0.22 to +0.32)". |
| `climate.point.3` | "…would go from {heat_risk_strict_count} to {heat_risk_count}…" | Definitional identity (C2). | "{heat_v2_exposed_count} certificates in zone V2 already combine an uninsulated roof with a lot of south- and west-facing glazing. If V2 summers became as hot as V3, they would join the {heat_risk_strict_count} already at risk there. The hottest zone, V3, can't get worse in this reading." |
| `ind.heat_strict_change.def` / `.long` | "How much the share … in the hottest zone (V3) would rise…" | Same identity (C2). | Rename to "Exposed if summers warm". Def: "Share of each parish's certificates in summer zone V2 with an uninsulated roof and at least {m²} of south/west glazing: the homes that would join the overheating-risk group if V2 summers became V3 summers. A what-if on today's zones, not a projection." |
| `climate.standfirst` | "In the coldest winter zones, walls are no better insulated than in the rest of the country." | Holds only after age standardisation; the crude numbers quoted next to it (point.1) look slightly better (m5). | Keep the sentence, but quote age-standardised values in `climate.point.1` ("Taking building age into account, uninsulated walls are as common in I2 and I3 ({i23_std_low}–{i23_std_high}) as in I1 ({i1_std_low}–{i1_std_high})"). |
| `climate.point.1` | "…Nationally, between {wall_uninsulated_low} and {wall_uninsulated_high}." | The national figure includes the I2/I3 certificates being compared and Madeira's artefact. | Compare with I1 (mainland), age-standardised; see m5. |
| `climate.point.2` | "…{heat_risk} are at risk in zones V2 and V3…" | Correct, but the flag favours houses through an absolute m² threshold (M5). | Add "Large glazing is measured in m², so bigger homes pass the threshold more easily." Update the m² value if M5 changes the threshold. |
| `indicators.standfirst` | "Walls, windows and roofs draw almost the same map: the inland south and Madeira lead on all three elements." | Madeira ranks 7th on roofs, and its wall lead is a classification artefact (M7); parish agreement is ρ 0.63–0.73. | "Walls, windows and roofs draw similar maps: Portalegre, Évora and Beja are among the four worst districts on all three. Madeira has the most single glazing; its walls are recorded differently, so they can't be compared with the mainland." |
| `fig.q1b.title` | "Walls, windows and roofs draw the same map" | Overstated (ρ 0.63–0.73). | "Walls, windows and roofs draw similar maps". |
| `fig.q1a.alt` | "The inland south and Madeira are among the darkest areas" | True for glazing (Madeira 59%, Portalegre 58%). | OK. Keep. |
| `fig.q1a.title` | "Almost half of certified homes still have single glazing" | 44% of certificates *with windows*, which are missing non-randomly (m1). Stock-weighted it is 57%. | "Almost half of certified homes with recorded windows have single glazing", or quote the imputed value from m1. |
| `home.standfirst` | "{any_weak_low} of energy certificates have at least one weak element…" | 55% is the lower bound (ambiguous walls counted as insulated; missing windows and roofs counted as not weak). | "At least {any_weak_low} of energy certificates, and up to {any_weak_high}, have a weak element…" |
| `data.standfirst` | "Coverage follows the housing market: it is higher where more homes are sold and rented." | No sales variable; `rented` is a stock share. Income's conditional effect depends on weighting (m4). | "Coverage follows the housing market: it is higher in dense parishes with more rented homes, and in richer ones." |
| `data.point.2` | "Coverage is higher in dense parishes, with more rented homes and more recent construction. Together, these explain most of the differences between parishes." | `new_buildings` has marginal ρ +0.30 and is inflated by post-2021 certificates (m3); income is left out although it is the second-largest coefficient unweighted. | Rewrite from the m4 table: name the drivers whose robust CI excludes 0, and give R² as "about two thirds to 70% of the differences (weighted by dwellings)". |
| `data.point.3` | "Where coverage is low, certified homes don't look better than the rest: single glazing is if anything more common." | The test compares different parishes, not certified vs uncertified homes (M6). | Delete until M6 is done; then e.g. "Where coverage is low, certificates over-represent [newer/older] homes than the census stock (dissimilarity {D})." |
| `ind.coverage.def` | "Valid residential energy certificates per family dwelling…" | 14 parishes show 0 because of matching failures (M1); post-2021 homes are in the numerator (m3). | After M1 and m3: "…excluding homes built after the 2021 census. Parishes where certificate names couldn't be matched are hatched." |
| `ind.i23_wall_high.def` | "Parishes with no certificates in those zones … are hatched." | Hatching also means "too few" (m6). | After m6: "…are left blank: these zones don't occur there." |
| `fig.note.thin` | "{count} parishes with fewer than {min_n} certificates are hatched." | The count includes structural zeros (m6, M1). | Count only `n > 0 & n < min_n`. |
| Q9 findings (notebook) and any future Q9 text | "…80 of 271 municípios improve…, 78 worsen" | Noise (M2). | "In most municípios the trend since 2017 can't be told apart from zero; {k} improve and {j} worsen with 95% confidence." |
| Q9 findings and figure Q9-A label | "salto brusco (mudança de regras ou método, a confirmar)" | A second break is missing; the attribution can now be made more specific. | "Jan. 2016 and Jan. 2017: changes in the calculation rules (probably the amendments to Portaria 349-B/2013), not in the homes." Mark both lines. Keep "a confirmar" until the consolidated tables are read. |
| Q9 findings | "…about 0.02 class points better a year" | 2017 base; no SE; composition change in floor area. | Report the within-segment slope with CI, raw and standardised (M2 step 4). |
| Q2 findings and the Q2-E title | "The 1981–2005 'cavity wall' band is not supported by SCE" | Can't be judged (M4). | "SCE can't confirm it: in 1981–2005 most walls are recorded as 'single or double'." |
| `people.point.2` | "The fifth of parishes with the most single glazing holds 16% of residents but 18% of people aged 65 or over." | Correct [verified]. The ratio (1.10) is small, and the cut is on raw values (M3). | Keep; recompute on `_eb` ranking. |
| `people.point.3` | "Overcrowding affects 12.7% of households and is concentrated in urban parishes…" | Correct (ρ overcrowding vs single glazing −0.15, vs cold walls −0.33). The notebook adds that the worst glazing fifth still holds 1.13× its share of overcrowded households; the text omits that. | Optionally add "but the fifth of parishes with the most single glazing holds slightly more than its share of overcrowded households (×{ratio})". |

All other numeric placeholders I checked (`glass_single`, `coverage_glass`, `roof_uninsulated`, `certificates`, `min_n`, `heat_base`, `heat_base_share`, `heat_risk`, `heat_risk_strict`, `zone_share.I3`, `i23_*`, `overcrowded_share`, `over65_share`, `decile_glass_*`, `coverage`, `coverage_usual`, `coverage_median_parish`) match the computed values. pt and en carry the same claims.

---

## Method improvements (not bugs)

### 1. Empirical-Bayes beta-binomial shrinkage for every parish share
For each indicator with counts `k = round(value × n)`:
1. Group parishes by município (fall back to distrito when the município has fewer than 3 parishes with n > 0).
2. Estimate the group mean `μ = Σk/Σn` and the intra-group overdispersion `ρ` by method of moments:
   `s² = Σ n_i (p_i − μ)² / Σn × G/(G−1)`, `ρ = clip((s²/(μ(1−μ)) − 1/n̄)/(1 − 1/n̄), 1e−4, 0.5)`.
   The prior strength is `M = (1−ρ)/ρ`, so α = μM and β = (1−μ)M.
3. Posterior: `p_eb = (k + α)/(n + M)`. 95% interval: `scipy.stats.beta.ppf([.025,.975], k+α, n−k+β)` (scipy is not a dependency yet: add it, or use a Wilson interval on the raw values).
4. Write `<ind>_eb`, `<ind>_lo` and `<ind>_hi`. Keep MIN_N as a display floor but lower it to 15 for `_eb`, since shrinkage protects small samples.
5. Validate: posterior means sum to about the município pool (Σ n·p_eb ≈ Σ k within about 1%); the class-change rate should be about 9–12% (see M3).

Sample code is in `eb.py` in the scratchpad (it uses the moment estimator above).

### 2. A hierarchical model for Q2 instead of the share-based R²
Fit `bad ~ period + (1 | município/parish)` with a logistic GLMM (e.g. `statsmodels` BinomialBayesMixedGLM, or `glmmTMB` via R if available), on certificates, per element. Report:
- the variance components (parish and município) on the logit scale;
- the median odds ratio between parishes within a period;
- parish random effects with intervals as the "not just age" map.

This replaces both the overdispersion ratio (§4b) and the "variance explained" (§4c), and gives uncertainty per parish. Add `Tipo_Edificio` as a fixed effect, because roofs and windows differ by type.

### 3. Selection correction for coverage (post-stratification)
Weight certificates to the BGRI stock by parish × band (already in `stock_weighted`) *and* by building type. BGRI has `N_EDIFICIOS_CLASS_CONST_1_OU_2_ALOJAMENTOS` and `…3_OU_MAIS_ALOJAMENTOS`; map Edifício to the 1–2 dwelling group and Fração mostly to 3+. Rake to both margins (iterative proportional fitting, at most 50 iterations, tolerance 1e−6). Publish `<ind>_raked` as the "stock estimate" and the certificate share as the "certificate share". This also gives Q8 a direct measure of how far the certificates are from the stock.

### 4. Multiple comparisons in lists and exceptions
For any "top N" list or "exceptions" count (Q1 worst parishes, Q2 old upgraded / new poor, Q6 wealthy-poor-housing cells, Q9 municípios), rank on `_eb` and keep only parishes whose interval sits wholly inside the class claimed (e.g. lower bound ≥ tercile cut). For Q6's 3×3, report how many parishes are in a corner with 95% confidence on both axes (income has no sampling error; glazing does).

### 5. Q9 as an ordinal model with segments
On the class counts, fit cumulative logit `class ~ segment + year_within_segment × município + log(floor area)`, weighted by counts. The segment terms absorb the 2016 and 2017 method changes; the município slopes come with SEs and can be shrunk (random slopes). This gives "improving" a defensible definition and separates composition (floor area) from trend.

### 6. Spatial checks for the ecological correlations
Q6, Q7 and Q8 correlations treat 2,000+ parishes as independent. Report Moran's I of the residuals (libpysal and esda, queen contiguity from the BGRI geometry) and, where it is high, use distrito-clustered SEs or a spatial lag/error model for the few coefficients quoted in text. At minimum, give within-distrito correlations next to the national ones, as done in C1.

### 7. Sensitivity log
Create `figures/sensitivity.csv` with one row per (indicator, choice, value, national value, parish ρ with the default). Choices: wall reading (low/high/known), dominant vs area-weighted vs any-single, MIN_N (15/30/60), raw vs EB, threshold variants (Q4), coverage numerator (with/without post-2021). The notebooks append to it; the site's method page can then cite one table instead of scattered sentences.
