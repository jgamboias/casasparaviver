# Data-science review 3: Casas para viver (after the second-review fixes)

Reviewed 29 Nov 2026 against the working tree and build `20261129T215133`, which all four facts files and the manifest carry. The review covers:

- `pipeline/*.py` and `pipeline/crosswalk_manual.csv`, and `scripts/build_data.sh`;
- the four notebooks: the jupytext `.py` files, which are in sync with the `.ipynb`, and the executed outputs;
- `site/static/data/*`, including `figures/sensitivity.csv` and `README.md`;
- the site code that reads the data: `indicators.js`, `server/data.js`, `data/contract.js`, `i18n/{index,format}.js`, `viz/{Readout,Legend,Choropleth,ParishTable}.svelte`;
- every message in `pt.json` and `en.json`, rendered with the real facts through `format.js`'s `factVars`.

Each finding is marked:

- **[verified]**: recomputed from `data/interim/certificates.parquet`, `data/raw/*` or the published contract, or tested by simulation;
- **[judgement]**: a method opinion I did not test numerically.

Scratch scripts are in `/tmp/claude-1000/-home-joao-casasparaviver/e39b2d6d-91d4-4607-a5ce-0a78b99487dd/scratchpad/review3/`. File names are cited per finding.

## Summary

The second review was implemented carefully:

- **Empirical Bayes.** The pooled ICC, the whole-distrito fallback and the ρ-mixture intervals are in place.
- **Madeira is back** in the Q6 and Q8 models.
- **Decile pooling** now uses unmasked counts.
- **Q8** has the whole-building measures.
- **Q9** uses t(7) and Newey–West.
- **Format map.** The meaning-based `FACT_FORMATS` is in place, with a render check.
- **Manifest.** The top level is rebuilt on every run.

I tested the new EB intervals with a simulation built on the real parish sizes and município structure. They are close to nominal: 94% coverage overall, 93% at n = 15–29 and 95% for large n. The false-precision failure from review 2 is gone.

What is wrong now falls into three groups:

1. **The heat indicators are shrunk as if every parish could have any value.** The share depends deterministically on the parish's mix of summer zones. Shrinking it toward the município publishes impossible values: for example, 23% [14–33%] heat risk for a parish whose assessable homes are all in V1. The new exclusions in `checked_eb` remove these cases from the width check instead of fixing the model.
2. **The new logit-scale random-effects step (q1_q2 §4c) is anti-conservative.** It also has the same floor-collapse failure mode that N1 had. Simulated coverage of its 95% intervals is 88%. Its parish variance is about 30% too low. If the parish variance is truly zero, its intervals collapse and flag half of all parishes. Its outputs are published in `parish_q1q2.csv` (`*_age_effect_*`).
3. **`data.point.3` explains the 44% → 57% stock-weighting gap with the wrong cause.**
   - The two figures have different bases: 44% includes post-2021 certificates, and the like-for-like value is 47.0%.
   - Weighting by dwellings instead of buildings moves 57% by only 0.3 points, so "part of that gap is because the census counts buildings, not homes" is not supported.

### Status of the second review's issues

| ID | Status | Evidence |
|---|---|---|
| N1 EB floor and fallback | **Fixed, but the fix exposed a new problem** (R1, R4) | Pooled ICC 0.035–0.065, floor 1e-3, `assert prior_m < 1000`, whole-distrito `mu_f`, ρ bootstrap mixture. q1_q2 §3: raw share outside the EB interval 0.3–2.9% (was 132/2,240). Simulated coverage 0.93–0.95 (`sim_eb.py`). In q3_q5, the Wilson width check passes only after excluding 1,312 of 2,004 parishes for `heat_risk_strict` and 592 for `heat_v2_exposed` (R1). Porto Santo's prior is still its own share (R4). |
| N2 Madeira area | **Fixed** | `census.attributes` matches fields case-insensitively and asserts. The only BGRI field differences between the files are `Shape_Area`/`SHAPE_Area` and `Shape_Length`/`SHAPE_Length`. Q8: 2,936 parishes in the model, 54 in Madeira. Q6: 593 parishes. `density_log` is finite. |
| N3 Q8 dwellings vs buildings | **Partly fixed** (R3) | `D_houses` and `newer_than_stock_houses` are published. The per-fifth medians (12.0–13.3 pp, flat) hold on a common sample (2,211 of 2,220 parishes). But the text quotes the national pooled 14 pp as if it were the per-fifth value, and keeps an unsupported "buildings, not homes" attribution. |
| N4 decile pooling | **Fixed** | `k_old_upgraded_*` are published unmasked (Σk = 35,733, Σn = 99,626). Deciles are 31.3% → 49.9% (glazing) and 12.8% → 30.3% (roofs), matching review 2's direct recomputation. The decile-9 roof peak (37.3%) is in the text. |
| N5 factVars | **Fixed** (latent leftovers in R9) | `FACT_FORMATS` covers ρ, D, slope, ratio, pp, m², `in_worst` and `zone_share`. `check-data.mjs` renders every message and passes. Rendered: "18.5% / 19.9% … 1.08 times", "1.14 times", "2.7%", "about 14 percentage points". |
| N6 R² drivers vs FE | **Fixed** | `coverage_r2_drivers_min/max` = 0.64/0.71 and `coverage_r2_fe` = 0.79; the text separates them. |
| N7 spatial dependence | **Mostly fixed** | `cluster_bootstrap` (municípios) is used for the WLS, the quoted Spearman correlations and the representation ratios. The §2e quartile bootstrap is still iid (notebook only). See R6 for a leverage problem the new bootstrap reveals. |
| N8 Q7 ranking | **Fixed** | `RANK_ON["i23_wall_high"] = "i23_wall_high_eb"`, and the EB columns are joined. |
| N9 Q9 details | **Fixed** | t(7); max(classical, Newey–West lag-1) SE (classical wins: ±0.0127 vs ±0.0109); bands of município × month mean area; standardisation over the cells present; CO₂ numerator filtered. |
| N10 manifest | **Partly fixed** (R5) | The top level is rebuilt, `certificates_cache` is added and the BGRI inputs are listed. But no notebook lists its `figures/*.csv` or `sensitivity.csv` outputs, and the shared `data/interim/parishes.geojson` is not an input anywhere. |
| N11 crosswalk | **Fixed** | All 21 new rows checked against INE 2013 names: every code is the right union (Covilhã e Canhoso, Peniche, Santa Maria Maior, Beja (Salvador e Santa Maria da Feira), Santo Antão e São Julião do Tojal, Oliveira, São Paio e São Sebastião, Moura, Penela, Porto de Mós, Óbidos, Trancoso, Odemira, Bragança, Bougado, Encosta do Sol, Alcácer do Sal, Porto (Sé)). The split-parish note is added. Unmatched certificates: 2,902 (0.17%). |
| N12 readout | **Fixed** (wording nit in R12) | `raw_*` is in `mapValues`; the readout and tooltip show "Estimate … Observed: {raw}, {n}". |
| N13 Q2 baselines | **Fixed** | "Expected by chance ≈ 73 per side" is printed; the moment form is `(s2 − binom)/(v − binom)`. The new logit step has its own problems (R2). |
| N14 small items | **Fixed** | `metric` column in `sensitivity.csv`; Q5-A title conditional on the counts; §2e caveat; "at or above"; the threshold-choice note in q3_q5 §3a. |
| Texts: `people.point.2` | **Fixed**, wording issue R7 | 31% → 50% and 13% → 30% (37% in decile 9). |
| Texts: `people.point.3` | **Fixed** | "18.5% … 19.9% … 1.08 times". The CI is 1.00–1.17, so "slightly more" is borderline (R14). |
| Texts: `people.point.4` | **Fixed** | "1.14 times"; the causal clause was removed. |
| Texts: `data.point.2` | **Fixed** | 64%–71% (79% with distrito); Madeira included. |
| Texts: `data.point.3` | **Fixed, but introduced a problem** (R3) | Units handled, but different bases are compared and the gap is attributed to the wrong cause. |
| Texts: `data.standfirst` | **Fixed** | The robust drivers with Madeira are still income, rented and new buildings. |
| Texts: `ind.heat_risk.def` | **Fixed** | "at or above" / "igual ou acima". |
| Texts: `climate.point.1` | **Fixed** | "2.7%". |
| Texts: `glass.def.min.v` / `map.ci` | **Fixed** for Q1; R1 remains for the heat maps | The intervals are now honest for the Q1 maps. |
| Texts: readout | **Fixed** | — |
| Texts: Q5-A title | **Fixed** | "há mais casas com este risco do que na V3" when 59,356 > 48,232. |

### Does the first review's work still hold?

Yes, on every item I spot-checked:

- **C2:** the Q5 identity assert and `heat_v2_exposed` are in place.
- **M1:** 2,936 of 2,936 parishes are reached, and the ≥500-dwelling assert holds.
- **M4 / M5 / M7:** wall-explicit table, `glass_sw_scaled`, type-median threshold and Madeira wall note are all present.
- **M8:** `build_data.sh`, `require_same_build`, the md5 cache key (which includes the crosswalk and the pipeline modules) and `build_id` in `contract.js`.
- **m1–m3, m6, m7, m11, m12:** imputation, the stock fallback chain and the 80% rule, `coverage` without post-2021 homes, `na_i23`, midpoint deciles, município files built from all certificates, and the zero-area counts (109 / 42 / 12).

The one regression is in the first review's M6 thread (the coverage-bias test): R3.

### Top 5 new issues

1. **R1 (Major): heat-risk shrinkage ignores the zone structure.** 23 shown parishes on the `heat_risk` map have an estimate above the largest value their zone mix allows, 15 of them with the whole interval above it. The worst is Folgosinho: 23% [14–33%] where the true value is 0. On the `heat_v2_exposed` map, 28 parishes are above the maximum possible value. The `checked_eb` exclusions hide this.
2. **R2 (Major): the logit random-effects approximation (q1_q2 §4c) has three faults.**
   - Its intervals cover 88% in simulation (86% for parishes with n < 50).
   - σ²_parish is about 30% too low, so the median odds ratio (MOR) is understated.
   - If σ²_parish is truly zero, the floor of 1e-6 makes coverage collapse to 0.3–2.6% and about 2,900 parishes get flagged.

   The intervals ignore the município's uncertainty. The output is published as `*_age_effect_*`, with "pp" in the column names for values that are fractions.
3. **R3 (Major): `data.point.3` compares unlike bases and gives the wrong cause.** 44% includes post-2021 certificates; the band-matched certificate share is 47.0%. A dwelling-weighted stock value is 56.3% against 56.6% for the building-weighted one. So about 3 of the 12 points come from the post-2021 base, under 1 point from buildings vs dwellings, and about 9.6 from age selection.
4. **R4 (Minor): the EB intervals treat the município mean as known.** Simulated coverage is 0.89 for true shares under 3%, 0.915 in municípios with under 200 certificates and 0.92 where the ICC is high. Porto Santo still gets its own share as prior.
5. **R6 (Minor): the Q6 upgrade coefficient leans on Lisboa.** The Lisboa município carries 33% of the WLS weight. Dropping it moves 2.12 to 1.70; unweighted, it is 1.35. The cluster-bootstrap median is 1.94, against the point estimate of 2.12. The coefficient is not quoted on the site, but it is in the facts and figures.

---

## Major

### R1. Heat indicators: shrinking a zone-constrained share toward the município produces impossible values; the width-check exclusions hide it [verified]

**Location:**

- `notebooks/q3_q5_climate.py` §3c, lines 327–343: `heat()`, `zb`, `na_heat_v3/v2`, `APPLIES`, `checked_eb(...)`;
- `checked_eb`, lines 61–76;
- `parish_q3q5.csv`: `heat_risk_eb/_lo/_hi`, `heat_risk_strict_eb/…`, `heat_v2_exposed_eb/…`;
- the site maps `heat_risk` (no `na`) and `heat_v2_exposed` (`na: 'na_heat_v2'`) in `indicators.js`.

**What is wrong.**

- **The share has a hard upper bound.** `heat_risk` = certificates at risk ÷ the whole heat base, in every zone. A certificate can count only if it is in V2 or V3, so a parish's share is capped by its V2+V3 share of the base. The zone is set by the regulation from location and altitude, so it is not random. `heat_risk_strict` is capped by the V3 share and `heat_v2_exposed` by the V2 share.
- **The model ignores that bound.** `eb_shares` treats every parish's true share as Beta(μ_município, M) and pulls each parish toward its município mean. A parish whose assessable homes are all in V1 (or mostly not in V2) then gets a positive estimate. Its interval can lie entirely above the maximum possible value.
- **The exclusions hide the symptom.** In q3_q5 they were added to make the Wilson width check pass:
  - parishes whose município has no case;
  - for `heat_risk_strict` and `heat_v2_exposed`, parishes with fewer than 10 base certificates in the zone (`APPLIES`).

  They remove the symptom (narrow intervals at structural zeros) from the check. They don't fix the model. For `heat_risk` there is no exclusion at all, and the impossible values pass because they are a small share of shown parishes.

**Evidence** (`c1.py`, `c2.py`, `c6.py`; zone counts of the heat base recomputed from the parquet):

`heat_risk` (mapped, no `na`):

- 23 shown parishes (n ≥ 15) have `heat_risk_eb` above their V2+V3 share of the base; 15 of them have `heat_risk_lo` above it.
- 11 shown parishes have their whole base in V1, so their true value is 0.
- Examples:

| Parish | n | Base in V1 | Raw | Published estimate [95%] | Maximum possible |
|---|---|---|---|---|---|
| Folgosinho | 22 | 22 | 0% | 22.7% [13.8–32.9] | 0% |
| Sabugueiro | 27 | 27 | 0% | 20.7% [12.2–30.0] | 0% |
| Castro Laboreiro e Lamas de Mouro | 19 | 19 | 0% | 18.7% [10.2–28.7] | 0% |
| Jardim da Serra | 30 | 30 | 0% | 12.4% [6.0–20.6] | 0% |
| Abiul | 37 | 31 | 10.8% | 18.4% [11.0–27.2] | 16.2% |

`heat_v2_exposed` (mapped, `na` = no V2 certificate in the base):

- The `na` mask hides the 441 shown parishes with no V2 base certificate. Without it, 43 would show more than 1% and 24 would have an interval excluding 0. Folgosinho, for example, would show 18.6% [8.5–30.7].
- Of the parishes the map does show, 28 have an estimate above the maximum possible value and 3 have the whole interval above it. Examples:
  - Vale de Amoreira: 1 V2 certificate of 17, so at most 5.9%. Published 12.7% [4.6–23.3].
  - Rio Mau: at most 2.1%. Published 7.9% [2.8–14.8].

The `checked_eb` exclusions cover a large part of the shown parishes:

| Indicator | Shown (n ≥ 15) | Excluded: município has no case | Excluded: < 10 base certificates in the zone | Narrow intervals among the excluded |
|---|---|---|---|---|
| `heat_risk_strict` | 2,004 | 853 (274 of them in municípios with 1–2 V3 base certificates) | 459 | 853 + 199 |
| `heat_v2_exposed` | 2,004 | 309 | 283 | 305 + 91 |

Some exclusions are legitimate structural zeros: a município with no V3 at all. Others are not: a parish with 1–9 in-zone certificates is not a structural zero, it has a known cap.

**Judgement on the exclusions.** "Structural zero" is the right idea, but it is applied as a filter on a diagnostic instead of as a constraint in the estimator. Once the estimator respects the zone mix (fix below), no exclusion is needed.

**Impact:**

- The `heat_risk` map and readout show non-zero risk with "95%" intervals for mountain parishes in V1 (Serra da Estrela, Peneda, Madeira highlands).
- The `heat_v2_exposed` map overstates small-V2 parishes.
- Q7 §3b ranks parishes on `heat_risk_eb`, so `rep.loc['heat_risk']` and the facts `over65_in_worst_heat` and `residents_in_worst_heat` can change slightly.
- The top-15 lists in q3_q5 §3c and §4 are not affected (n ≥ 100, mostly single-zone).

**Fix (condition on the zone, shrink only the envelope part):**

1. In `q3_q5_climate.py` §3c, compute per parish the base count in the zones each indicator needs:
   ```python
   zb = det[det.heat_base].dropna(subset=["code"]).groupby(["code", "zone_summer"]).size().unstack().reindex(ref.index).fillna(0)
   ZONES = {"heat_risk": ["V2", "V3"], "heat_risk_strict": ["V3"], "heat_v2_exposed": ["V2"]}
   n_zone = {k: zb.reindex(columns=z, fill_value=0).sum(axis=1) for k, z in ZONES.items()}
   ```
2. Shrink the **conditional** share (at-risk among in-zone base certificates), then multiply by the known zone share:
   ```python
   for k, z in ZONES.items():
       nz = n_zone[k]; frac = (nz / q4.n_heat_risk).where(q4.n_heat_risk > 0)
       e = checked_eb(q4[f"{k}_count"].fillna(0), nz, f"{k} | zone")      # k/n_zone, no APPLIES, no structural exclusion
       q4[f"{k}_eb"] = (e.eb * frac).where(nz > 0, 0.0)
       q4[f"{k}_lo"] = (e.lo * frac).where(nz > 0, 0.0)
       q4[f"{k}_hi"] = (e.hi * frac).where(nz > 0, 0.0)
       q4[f"{k}_zone_n"] = nz
   ```
   - The conditional share has no structural zeros. Its prior mean is the município's conditional rate (at-risk among in-zone base certificates); where the município has under 3 parishes with in-zone certificates, it falls back to the distrito's conditional rate. A parish's own data enter only through `k` and `n_zone`.
   - Multiplying by the known fraction keeps every estimate and both interval ends inside [0, frac].
3. In `checked_eb`, remove the `applies` argument and the município structural-zero mask. Run the Wilson width check on the conditional shares for parishes with `n_zone ≥ MIN_N_EB`. It should pass without exclusions; if it doesn't, that is a real problem to report.
4. Add `na_heat_risk = (n_zone["heat_risk"] == 0) & (n_heat_risk > 0)`: all assessable homes are in V1. Publish it and set `na: 'na_heat_risk'` on `heat_risk` in `indicators.js`. Add `ind.heat_risk.na` / `na_legend` messages in pt and en, for example "No assessable home in a hot summer zone (V2 or V3)".
5. Add asserts before writing:
   ```python
   for k in ZONES:
       cap = (n_zone[k] / q4.n_heat_risk).where(q4.n_heat_risk > 0)
       assert (q4[f"{k}_hi"] <= cap + 1e-9).where(cap.notna(), True).all(), f"{k}: interval above the zone cap"
   ```
6. Regenerate `parish_q3q5.csv`, then rerun q6_q7 (Q7 §3b and `bivar_65_heat` use heat values) and q8_q9 for the build id.
7. Validate:
   - no parish has `*_eb` above its cap;
   - Folgosinho, Sabugueiro and Jardim da Serra are `na_heat_risk`;
   - the national pooled check Σ n·eb ≈ Σ k stays within ±1%;
   - the Spearman of the new `heat_risk_eb` with the old one is > 0.98 for parishes with n ≥ 100.

### R2. The logit-scale random-effects step (q1_q2 §4c) is anti-conservative, under-estimates σ²_parish and collapses at its floor [verified by simulation]

**Location:** `notebooks/q1_q2_insulation.py`, lines 405–455: `irls_logit`, `eb_offset`, `logit_effects`. Published as `glass_single_age_effect_pp/lo/hi` and `roof_uninsulated_age_effect_pp/lo/hi` in `parish_q1q2.csv`, and described in the README. The Q2 findings sentence quotes the MOR.

**What the code does.**

1. IRLS fit of `bad ~ period + Fração`. This is correct.
2. Município offsets: û_m = (O−E)/I, a one-step score estimate that is fine for small effects. Normal–normal shrinkage with σ²_m = [Σ(O−E)²/I − G]/ΣI. The information-weighted moment is algebraically right to first order.
3. Parish offsets, around p̂ shifted by the **shrunk** município offset, and the same moment estimator for σ²_p.
4. Interval: total effect = û_m + û_p ± 1.96·sd(û_p). **Only the parish posterior SD is used.**

**What is wrong.**

1. **The interval ignores the município's uncertainty.** It also ignores the correlation between û_m and û_p: both come from the same certificates.
2. **σ²_p is biased low.** The município offset is estimated from the same data, including the parish. In municípios with one dominant parish, or few parishes, û_m absorbs part of each parish's own deviation. The moment then sees less parish variance: the ANOVA degrees-of-freedom correction (G−1)/G is missing.
3. **Floor collapse, the same failure mode as N1.** `s2 = max(…, 1e-6)`. When the parish variance is estimated at or near zero, `sdp = 1/√(I + 1e6) ≈ 0.001`. Every parish's "interval" is then the município offset ± 0.002, so every parish in a município with a non-zero offset is "clearly" worse or better.
4. **Units.** `effect_pp` and its bounds are stored as fractions (−0.25 … 0.52), but named `_pp` and described as "in percentage points" in the README.

**Evidence** (`sim_logit.py`).

Setup: the real 1.31M glazing certificates (period, type, parish and município). A known truth is simulated on the logit scale, `y ~ Bernoulli(expit(η̂ + u_m + u_p))`, and the notebook's `logit_effects` code is rerun unchanged. Three draws per scenario:

| Truth σ²_m, σ²_p | Estimated σ²_m | Estimated σ²_p | 95% coverage of the total effect | Coverage, n < 50 | Flagged worse / better |
|---|---|---|---|---|---|
| 0.15, 0.08 (≈ the real estimates) | 0.14–0.23 | **0.054–0.063** | **0.88–0.89** | 0.86 | 657–732 / 542–718 |
| 0.15, 0 (no parish variance) | 0.11–0.15 | 0 (floor) | **0.003–0.026** | 0.001–0.06 | **1,476–1,576 / 1,360–1,460** |
| 0, 0.08 (no município variance) | 0.017–0.021 | 0.052–0.055 | 0.89–0.91 | 0.87–0.89 | 230–291 / 219–268 |

- With σ²_p underestimated by about 30%, the MOR is understated. At a true σ²_p of 0.08 the true MOR is 1.31; the estimator reports about 1.25.
- The published glazing value, σ²_p = 0.079 (MOR 1.31), therefore probably corresponds to a true σ²_p near 0.11 (MOR about 1.37). That is a [judgement] extrapolation of the simulated bias.
- The published "582 / 509 clearly worse / better" counts come from intervals that cover about 88%, not 95%.

**A corrected estimator, tested** (`sim_logit2.py`). This is a nested method of moments on one-step offsets against the national fit, with a BLUP for the total effect whose variance includes the município's posterior variance:

| Truth σ²_m, σ²_p | Estimated σ²_m | Estimated σ²_p | Coverage | Coverage, small n |
|---|---|---|---|---|
| 0.15, 0.08 | 0.12 | **0.069–0.070** | 0.86–0.93 | 0.92–0.94 |
| 0.15, 0 | 0.11–0.13 | 0 (floor) | **0.82–0.85** (was 0.003–0.026) | 0.86–0.88 |
| 0, 0.08 | 0.000–0.002 | **0.073–0.080** | 0.95 | 0.95 |

It is not exact: σ²_m is still somewhat low, so coverage is 0.82–0.93 where the município variance is large. But it removes the collapse and most of the σ²_p bias.

**Impact:**

- The `*_age_effect_*` columns in the downloadable `parish_q1q2.csv` ("insulation by parish: … effect of age") have intervals that are too narrow.
- The notebook counts (582/509 for glazing, 546/497 for roofs) and the MOR sentence in the Q2 findings are overstated or understated accordingly.
- No site text quotes them today.

**Fix:**

1. Replace steps 2–3 of `logit_effects` with the nested estimator, against the national fit only, and keep IRLS as it is:
   ```python
   def nested_effects(code, mun, y, p0):
       """Nested normal–normal EB on one-step logit offsets d_p = (O−E)/I (sampling variance 1/I), relative to the
       national period + type fit. σ²_p from the within-município moment, σ²_m from the between-município moment;
       total effect t_p = u_m + u_p by BLUP, with Var(t_p | data) = (1−B_p)²/A_m + B_p·v_p."""
       g = pd.DataFrame({"mun": mun, "code": code, "y": y, "p": p0, "i": p0 * (1 - p0)})
       gp = g.groupby("code").agg(O=("y", "sum"), E=("p", "sum"), I=("i", "sum"), mun=("mun", "first"), E0=("p", "mean"), n=("y", "size"))
       gp = gp[gp.I > 0]
       gp["d"] = (gp.O - gp.E) / gp.I; gp["v"] = 1 / gp.I
       gm = gp.groupby("mun").agg(Im=("I", "sum"), G=("I", "size"), I2=("I", lambda s: (s ** 2).sum()))
       gm["dm"] = (gp.I * gp.d).groupby(gp.mun).sum() / gm.Im
       gp = gp.join(gm, on="mun")
       # within municípios: E[Σ I_p (d_p − d_m)²] = (G − 1) + σ²_p (I_m − Σ I_p²/I_m)
       s2p = max(((gp.I * (gp.d - gp.dm) ** 2).sum() - (gm.G - 1).sum()) / (gm.Im - gm.I2 / gm.Im).sum(), 1e-3)
       # between municípios: E[Σ I_m (d_m − d̄)²] ≈ (M − 1) + σ²_p (Σ I2/I_m − Σ I2/ΣI_m) + σ²_m (ΣI_m − ΣI_m²/ΣI_m)
       dbar = (gm.Im * gm.dm).sum() / gm.Im.sum()
       nb = (gm.Im * (gm.dm - dbar) ** 2).sum() - (len(gm) - 1) - s2p * ((gm.I2 / gm.Im).sum() - gm.I2.sum() / gm.Im.sum())
       s2m = max(nb / (gm.Im.sum() - (gm.Im ** 2).sum() / gm.Im.sum()), 1e-3)
       w = 1 / (s2p + gp.v)
       A = 1 / s2m + w.groupby(gp.mun).sum()                 # posterior precision of u_m
       um = (w * gp.d).groupby(gp.mun).sum() / A
       B = s2p / (s2p + gp.v)
       gp["t"] = (1 - B) * gp.mun.map(um) + B * gp.d
       gp["t_sd"] = np.sqrt((1 - B) ** 2 / gp.mun.map(A) + B * gp.v)
       gp.attrs.update(s2_mun=s2m, s2_parish=s2p)
       return gp
   ```
   Floor both variances at 1e-3, not 1e-6. Even at the floor, the interval keeps the município term `(1−B)²/A_m`.
2. Report two MORs. The within-município one is `exp(0.6745·√(2σ²_p))`. The between-any-two-parishes one is `exp(0.6745·√(2(σ²_m+σ²_p)))`. The findings sentence "two parishes with the same age and type mix differ by a median odds ratio of …" describes the second; today it prints the first.
3. Publish the effect in percentage points as the name says: `*_age_effect_pp = 100 × (expit(lb + t) − base)`, with `_lo`/`_hi` from `t ± 1.96·t_sd`. Alternatively rename the columns `*_age_effect` and keep fractions. Update the README either way. Then extend the bounds assert in q1_q2 §5 to these columns.
4. Add a simulation check to the notebook, cheap at 2 draws: simulate from the fitted σ² values with the real design, refit, and print coverage of the total-effect interval. Assert coverage > 0.90; this is the numpy substitute for validating a GLMM.
5. Print the "clearly worse / better" counts with the corrected intervals, and rerun.

### R3. `data.point.3`: the stock-weighting gap compares unlike bases and is attributed to the wrong cause [verified]

**Location:**

- `q1_q2_insulation.py` §4f: `nat_stock` (line 618), fact `glass_single_stock_weighted` (line 811);
- `facts.json`: `glass_single` 0.444;
- `q8_q9_coverage_flow.py` §1c and the fact `coverage_newer_houses_pp_national` (line 501);
- `data.point.3` in pt and en.

**What is wrong.**

1. **The two figures have different bases.** `glass_single` (44.4%) is computed over all certificates with windows, including the 5.3% built after 2021, which are almost all multiple-glazed. `glass_single_stock_weighted` (56.6%) uses only certificates with a census band, so post-2021 certificates drop out. The like-for-like certificate share is **47.0%**, not 44%.
2. **The "buildings, not homes" cause is not supported.** I allocated each BGRI subsection's family dwellings to its buildings' age bands, which is a fair approximation because subsections are small blocks. A **dwelling-weighted** stock value is **56.3%**, against 56.6% weighted by buildings. The building-size raking in q1_q2 also changes nothing (56.55% vs 56.62%). The notebook's own Q8 numbers point the same way: whole-building certificates are as new as all certificates nationally (31.6% vs 31.7% in the two newest bands).
3. **"About 14 percentage points … whether coverage is high or low" mixes two estimands.** The 14 is the national pooled gap (31.6% vs 17.8%). The per-coverage-fifth medians, which carry the "whether high or low" claim, are 12.0–13.3.

**Evidence** (`c7.py`): national band shares (buildings vs dwellings allocated by subsection), the rates per parish × band with the same fallback chain as `stock_weighted`, and the certificate share with a band (47.0%).

| Reading | Single glazing |
|---|---|
| All certificates with windows (published) | 44.4% |
| Certificates with windows and a census band (like-for-like base) | 47.0% |
| Stock-weighted, census buildings by band (published) | 56.6% |
| Stock-weighted, census dwellings by band (subsection allocation) | 56.3% |

The 12-point gap therefore splits into:

- about 2.6 points from the post-2021 base;
- about 0.3 points from buildings vs dwellings;
- about 9.3 points from period selection.

**Impact.** The sentence "single glazing rises from 44% to 57%; part of that gap is because the census counts buildings, not homes" overstates the gap and attributes part of it to something that accounts for almost none of it.

**Fix:**

1. In q1_q2 §4f, add the like-for-like base and a dwelling-weighted variant:
   ```python
   cert_band = det.dropna(subset=["band"]).glass.dropna().eq("single").mean()      # 0.470
   # dwellings by band: allocate each subsection's family dwellings to its buildings' bands
   sub = pd.concat([pyogrio.read_dataframe(p, columns=["DTMNFR21", "N_ALOJAMENTOS_FAMILIARES", *BANDS], read_geometry=False) for p in BGRI])
   tot = sub[BANDS].sum(axis=1)
   dw_band = sub[BANDS].div(tot.where(tot > 0), axis=0).mul(sub.N_ALOJAMENTOS_FAMILIARES, axis=0).groupby(sub.DTMNFR21).sum()
   ```
   Generalise `stock_weighted` to take the weight table, `geo[BANDS]` or `dw_band`. Publish the facts `glass_single_with_band` (0.470) and `glass_single_stock_dwellings` (0.563), and add both rows to `sensitivity.csv`.
2. In q8_q9, publish the per-fifth houses-only range as `coverage_newer_houses_pp_min/max`, rounded to 0 dp, and keep `_national` separately. Quote the range where the sentence says "whether coverage is high or low".
3. Rewrite `data.point.3` (see the texts section).
4. Validate: the printed decomposition (base, unit, selection) should add up to the published gap within 0.5 points.

---

## Minor

### R4. EB intervals: the município mean is treated as known; Porto Santo is still its own prior [verified]

**Location:** `pipeline/stats.py` `eb_shares`, lines 91–133.

**Evidence** (`sim_eb.py`, `sim_eb2.py`). The simulation uses the real `n_glass` or `n_heat_risk` per parish and the real município grouping, with 20–40 replications.

- Homogeneous ICC (0.0425): coverage is 0.942 overall, 0.93 at n = 15–29 and 0.947 at n ≥ 150; fallback parishes 0.95.
- ICC varying by distrito (0.01–0.12): coverage is 0.956 where the true ICC is low and **0.923** where it is above 0.09.
- Low shares (município means ~ Beta(2, 14), like `heat_v2_exposed`):

| Condition | Coverage |
|---|---|
| Overall | 0.934 |
| n = 15–29 | **0.918** |
| True share < 3% | **0.894** |
| Município total n < 200 | **0.915** |

Porto Santo is the only parish of distrito 32, so the "whole-distrito" fallback is the parish itself. `glass_single_eb` = raw = `roof_uninsulated_eb` (0.7741). The impact is negligible at n = 992, but it contradicts the docstring ("a prior is never centred on the parish's own share").

**Fix:**

1. Add μ uncertainty to the bootstrap. In each of the `reps` resamples, also resample parishes with replacement **within** each município (keep the município set from the ICC bootstrap). Recompute μ_m from the resample, then draw from the posterior with that μ_m.
   ```python
   # inside the reps loop, after r_:
   idx = d.groupby("g").sample(frac=1, replace=True, random_state=int(rng.integers(1 << 31))).index
   mu_m_ = d.loc[idx].groupby("g").k.sum() / d.loc[idx].groupby("g").n.sum()
   mu_ = np.clip(np.where(small, d.f.map(mu_f), d.g.map(mu_m_)), 1e-4, 1 - 1e-4)
   ```
2. Define the fallback group so that it always has at least 3 parishes and never only the parish itself. Use the distrito, but merge distritos 31 and 32 (Madeira) for this purpose: `fallback = code[:2].replace({"32": "31"})`.
3. Rerun `sim_eb2.py` after the change. Target coverage ≥ 0.93 in every row of the low-share table. Add one compact version of it (5 replications) to q1_q2 §3 as a calibration printout.

### R5. Manifest outputs and inputs are still incomplete [verified]

**Location:** the `update_manifest(...)` calls, `outs` in `q1_q2_insulation.py` (lines 823–826), `q3_q5_climate.py` (line 521), `q6_q7_people.py` (line 500) and `q8_q9_coverage_flow.py` (line 511).

**Evidence:**

- No notebook lists the `figures/*.csv` files it writes:
  - q1_q2: 7 files;
  - q3_q5: 4;
  - q6_q7: 7;
  - q8_q9: 6.
- None lists `figures/sensitivity.csv`, which all four write.
- `data/interim/parishes.geojson`, written by q1_q2 and read by q3_q5 and q6_q7 (and q8_q9's figure cells), is not an input anywhere.
- `sensitivity.csv` carries no build id, so rows from an older run of one notebook survive a partial rebuild unnoticed.

**Fix:**

1. In each notebook, build `outs` from what was actually written: keep a list `written = []`, append every path passed to `to_csv` or `json.dump`, and pass `outputs=written`.
2. Add `ROOT / "data/interim/parishes.geojson"` to the inputs of q3_q5, q6_q7 and q8_q9.
3. In `stats.log_sensitivity`, add a `build_id` column (from `pipeline.contract.BUILD_ID`). In `contract.js` / `check-data.mjs`, check that every row's `build_id` equals `manifest.build_id`.

### R6. The Q6 upgrade coefficient is leveraged by Lisboa; the point estimate sits at the top of its bootstrap interval [verified]

**Location:** `q6_q7_people.py` §2b `upgrade_model`, line 162; facts `upgraded_glass_pp_per_10pct_income` (2.1, lo 1.0, hi 2.5); `figures/q6_upgrades_income.csv`.

**Evidence** (`c5.py`; windows, 593 parishes):

| Fit | Points per +10% income |
|---|---|
| WLS weighted by `n_old_upgraded_glass` (published) | 2.12 |
| Without the Lisboa município (32.8% of the weight) | 1.70 |
| Without Porto (4.5%) | 2.15 |
| Unweighted | 1.35 |
| Município cluster bootstrap (300 reps) | median 1.94, 95% 1.06–2.48 |

The sign is robust. The size depends on Lisboa's 21 parishes in the model: the bootstrap distribution is skewed, so the point estimate is near its upper end.

**Fix:**

1. Add to the §2b table: an "unweighted" row, a "without Lisboa" row and the bootstrap median.
2. Either weight by `sqrt(n)`, or cap each parish's weight at, for example, the 95th percentile of `n`. Then log both to `sensitivity.csv` (metric `slope`).
3. If the coefficient is ever quoted, quote the range across specifications ("1.4 to 2.1 points"), not 2.1 (1.0–2.5).

### R7. `people.point.2` implies a gradient across tenths; the windows figure is flat until the top fifth [verified]

`figures/q6_income_deciles.csv`:

- `old_upgraded_glass` by decile: 31, 30, 29, 30, 29, 31, 35, 32, 38, 50%.
- `old_upgraded_roof`: 13, 14, 14, 15, 18, 21, 21, 21, 37, 30%.

"Goes from 31% in the poorest tenth to 50% in the richest" is literally true, but it reads as a steady rise. For windows, the first eight tenths are within 29–35%. See the texts section for the wording.

**Fix:** publish the facts `decile_upgraded_glass_d1_8_min/max` (0.285 / 0.352) and `decile_upgraded_glass_d9` (0.381), then reword the text.

### R8. `heat_v2_exposed` "not applicable" is decided from the heat base, but the message talks about the zone [verified]

**Location:** `q3_q5_climate.py` line 335, `na_heat_v2 = zb.V2 == 0`, where `zb` counts **heat-base** certificates only. The message is `ind.heat_v2_exposed.na`: "No certificates in summer zone V2: this zone doesn't occur here".

**Evidence** (`c3.py`): of the 441 shown parishes flagged `na_heat_v2`, 145 do have V2 certificates outside the base. For example, Alto do Seixalinho has 24 V2 and 8,164 V3; Amora has 16 V2. These are probably zone-coding noise, but the sentence is literally false for them.

**Fix.** Keep the flag, since it is right for the indicator. Reword the messages (see the texts section). Alternatively, set the flag from all certificates with a tolerance, `V2 share < 1%`, and say "almost no homes in zone V2".

Also, after R1, a parish whose município has 1–2 in-zone certificates currently shows "95% interval: 0% to 0%". With the conditional estimator, the interval is proportional to the zone share and is no longer a point.

### R9. `FACT_FORMATS` leftovers: shares close to 0 or 1 round to "0%" / "100%" [verified]

**Location:** `site/src/lib/i18n/format.js`, `FACT_FORMATS` and the default branch of `factVars`.

**Evidence:** the default renders any share with 0 decimals.

- `parishes_matched_share` (0.9983) → "100%", while 2,902 certificates are unmatched.
- `q3q5_zone_share_V1` (0.0082) → "0.8%" through the `zone_share_` rule, which is correct. But `heat_v1_enter` is a count and fine.
- Nothing in today's texts is wrong.

The check in `check-data.mjs` only guards ρ, slope, ratio and D.

**Fix:**

1. In the default branch, use 1 decimal when `0 < |v| < 0.05` or `0.95 < |v| < 1`:
   ```js
   : Math.abs(v) <= 1 ? pct(lang, v, (Math.abs(v) > 0 && Math.abs(v) < 0.05) || (Math.abs(v) > 0.95 && Math.abs(v) < 1) ? 1 : 0)
   ```
2. In `check-data.mjs`, fail when a non-zero fact renders as "0%" or a fact below 1 renders as "100%".

### R10. Remaining floors and iid resampling [verified by code reading]

- `shrunk_residual` (q1_q2, line 381) clips at **1e-4** (M up to 9,999), the N1 failure mode. It does not bind today: the signal SD is 7.7 / 6.0 points. Use 1e-3 and `assert M < 1000`, as in `eb_shares`.
- `eb_offset` (line 425) floors σ² at 1e-6. This is replaced by R2's fix.
- q6_q7 §2e's quartile bootstrap resamples parishes iid while everything else now uses município blocks. It is not in the site text. For consistency, switch it to `cluster_bootstrap(q, q.mun_code, quart_shares, reps=1000)`.

### R11. Small definition and wording mismatches in the data chapter [verified]

1. **`data.point.1`:** "Certificates matched to a parish amount to 28% of family dwellings". The numerator `nat_cov = pre.sum() / …` counts **all** pre-2021 certificates, matched or not. The difference is 0.17%, so the number is right but the wording is not. Write "Valid certificates amount to …".
2. **`data.point.2`:** "explain 64% to 71% of the differences in coverage between parishes". The R² is of **log** coverage, and 0.71 is dwelling-weighted. Write "of the variation in coverage between parishes (on a log scale)".
3. **`data.point.1`, "40% of homes of usual residence":** the numerator includes certificates for vacant and second homes. A reader can take it as "40% of lived-in homes have a certificate". Add "(certificates of all homes divided by homes of usual residence)", or drop the figure.

### R12. The readout and tooltip wording for the observed share [judgement]

`map.observed` is "Observed: {raw}, {n}". It renders as "Observed: 48%, of 31 certificates with windows recorded" (pt: "Observado: 48%, de 31 certificados…"). The comma breaks the phrase.

`ParishTable.svelte` sorts and shows the shrunk value under "Value" with no label.

**Fix:**

- Use "Observed: {raw} {n}" (no comma), so it reads "Observed: 48% of 31 certificates with windows recorded".
- In the table, name the column `t(lang, 'map.estimated')` when `ind.col` ends in `_eb`. Optionally add an "observed" column.

### R13. Crosswalk leftovers [verified for the concelho; moderately confident for Tuías]

- **PORTO / "PERAFITA, LAVRA E SANTA CRUZ DO BISPO" (18 certificates)** is a Matosinhos union filed under the wrong concelho. Add it to the "left out on purpose" note.
- **MARCO DE CANAVESES / TUIAS (16 certificates).** Tuías was merged in 2013. From memory it went to the Marco union (INE 2013 name "Marco"), but I have not checked the annex of Lei 11-A/2013. Check the annex, then add the row.

### R14. `people.point.3` "slightly more" rests on an interval that touches 1 [verified]

The ratio is 1.08 with a 95% município-block interval of 1.00–1.17. The statement is defensible, but "slightly more" reads as established. Write "about the same or slightly more (1.08 times its share)". Alternatively, publish the interval ends (`ratio_over65_worst_glass_lo/hi`) and say "1.08 times (95% interval 1.00 to 1.17)".

---

## Site texts that must change

| Key (pt/en) | Current (en, rendered) | Problem | Corrected wording or computation |
|---|---|---|---|
| `data.point.3` | "…the two newest periods weigh about 14 percentage points more than among the census buildings, whether coverage is high or low. Re-weighted to the census buildings by age, single glazing rises from 44% to 57%; part of that gap is because the census counts buildings, not homes." | 14 is the national pooled gap, while the per-fifth range is 12–13; 44% includes post-2021 certificates (the like-for-like base is 47%); dwelling weighting gives 56%, so the building/home difference explains almost none of the gap (R3). | After R3: "Certificates over-represent recent homes: even counting only whole-building certificates, the two newest periods weigh {12} to {13} percentage points more than among the census buildings, whether coverage is high or low. Among certificates of homes built before the census, {47%} have single glazing; re-weighted to the census age mix it is {57%} ({56%} weighting by dwellings instead of buildings)." pt: "Os certificados representam mais as casas recentes do que o parque: mesmo contando só os certificados de edifícios inteiros, os dois períodos mais recentes pesam {12} a {13} pontos percentuais mais do que nos edifícios dos Censos, seja a cobertura alta ou baixa. Entre os certificados de casas construídas antes dos Censos, {47%} têm vidro simples; ponderado pela idade do parque dos Censos, {57%} ({56%} se se contarem alojamentos em vez de edifícios)." |
| `people.point.2` | "In homes built before 1961, double or triple glazing goes from 31% in the poorest tenth to 50% in the richest, and insulated roofs from 13% to 30% (reaching 37% in tenth 9)…" | Windows are flat at 29–35% across tenths 1–8 (R7). | "In homes built before 1961, double or triple glazing stays between {29%} and {35%} in the eight poorest tenths and rises to {38%} and {50%} in the two richest; insulated roofs go from {13%} to {30%} (reaching {37%} in tenth 9). These are upper bounds: only about half of these certificates record the windows, and 40% the roof." |
| `ind.heat_v2_exposed.na` / `na_legend` | "No certificates in summer zone V2: this zone doesn't occur here" | 145 flagged shown parishes do have V2 certificates outside the assessable base (R8). | en: "None of the assessable homes (roof and oriented windows recorded) is in summer zone V2" / legend "No assessable home in V2". pt: "Nenhuma das casas avaliáveis (com cobertura e janelas orientadas registadas) está na zona de verão V2" / "Sem casas avaliáveis na V2". |
| `ind.heat_risk.def` and the new `ind.heat_risk.na` | — (V1-only parishes show 13–23% today) | R1. | Add `ind.heat_risk.na`: en "All assessable homes here are in the mild summer zone V1: the risk doesn't apply"; pt "Todas as casas avaliáveis estão na zona de verão amena V1: o risco não se aplica". Legend: "Only zone V1" / "Só zona V1". |
| `ind.*.def`, sentence "Estimated with shrinkage toward the município" for `heat_risk` and `heat_v2_exposed` | "…parishes with few certificates move closer to it." | After R1 the shrinkage applies to the envelope part only. | en: "…Estimated with shrinkage toward the município for the envelope part; the share of homes in each zone is taken as it is." pt: "…Valor estimado com aproximação ao do município na parte da envolvente; a parte das casas em cada zona é a observada." |
| `data.point.1` | "Certificates matched to a parish amount to 28% of family dwellings and 40% of homes of usual residence." | The numerator is all certificates; 40% divides certificates of all homes by usual-residence homes (R11). | "Valid certificates amount to {28%} of family dwellings (and to {40%} if divided by homes of usual residence only). In the median parish, {15%}." pt: "Os certificados válidos equivalem a {28%} dos alojamentos familiares (e a {40%} se divididos só pelos de residência habitual). Na freguesia mediana, {15%}." |
| `data.point.2` | "…they explain 64% to 71% of the differences in coverage between parishes (79% once the district is added)." | R² of log coverage (R11). | "…they account for {64%} to {71%} of the variation in coverage between parishes, on a log scale ({79%} once the district is added)." pt: "…explicam {64%} a {71%} da variação da cobertura entre freguesias, em escala logarítmica ({79%} juntando o distrito)." |
| `people.point.3` | "…19.9% of people aged 65 or over: 1.08 times its share, slightly more." | The 95% interval is 1.00–1.17 (R14). | "…{19.9%} of people aged 65 or over: {1.08} times its share, about the same or slightly more." pt: "…{1,08} vezes a sua parte: praticamente o mesmo, ou um pouco mais." |
| `map.observed` | "Observed: 48%, of 31 certificates with windows recorded" | The comma breaks the phrase (R12). | en "Observed: {raw} {n}"; pt "Observado: {raw} {n}". |

I checked every other rendered placeholder in both languages against the facts and the notebook outputs, and found it consistent:

- `home.standfirst` (55% / 77%);
- `indicators.standfirst` (district ranks on walls low / walls high / glazing / roofs: Portalegre 3/1/2/1, Évora 4/3/3/3, Beja 2/2/4/2; Madeira 1st on glazing);
- `glass.*`, `fig.q1a.*`, `fig.note.thin` (rendered with `min_n_eb` by `Q1A.svelte`);
- `climate.standfirst` and `climate.point.1–3`;
- `ind.heat_risk.def` (4.9 / 3.6 m²);
- `people.standfirst`, `people.point.1` (deciles 44 / 44 / 44 / 42 / 46 / 48 / 47 / 48 / 41 / 40%, so "no steady fall" is right), `people.point.4` (1.14, 95% 1.04–1.22) and `people.point.5`;
- `data.standfirst` and `data.point.4`.

---

## Method improvements (not bugs)

1. **Leave-one-out prior means in `eb_shares`** (numpy). The município prior mean includes the parish itself. In municípios with one dominant parish, that parish's prior is essentially its own share (double use of the data), and its small neighbours shrink toward it.
   - Use μ_{m,−i} = (K_m − k_i)/(N_m − n_i) when the município has ≥ 3 parishes.
   - Check with `sim_eb.py` that coverage at n ≥ 500 stays ≥ 0.94.
   - Cost: one vector operation.
2. **One calibration printout per EB indicator** (numpy). Simulate once from the fitted (μ_m, ρ) with the real n, refit with `eb_shares`, and print coverage by n band. The printout needs 5 replications and about 30 s per indicator. This would have caught R1, where the fitted model cannot reproduce the zone caps.
3. **The conditional heat model generalises.** Apply the same "shrink the conditional rate, multiply by the known exposure share" structure to `i3_*` if an I3-only map is ever published. It is also the right structure for any future indicator defined as envelope flag × location.
4. **A proper GLMM for Q2 still needs statsmodels or R** (`BinomialBayesMixedGLM` or `lme4::glmer`). The nested moment estimator in R2 is the numpy substitute. A closer substitute is PQL: iterate working-response linear mixed-model fits, with the nested variance components estimated by the same moment formulas on the working residuals, 3–5 iterations. It is about 60 lines of numpy and removes most of the remaining σ²_m bias. Validate it with `sim_logit2.py`.
5. **Dwelling-based stock weights everywhere a stock value is published.** The subsection allocation in R3 (dwellings in each BGRI subsection spread over its buildings' age bands) gives a dwelling count per parish × band without new data. Use it as an alternative weight in `stock_weighted` and `raked`, and in the Q8 `selection()` census mix. That removes the unit caveat from three places. The INE table of dwellings by building period (review 2, N3 fix 2) would still be the exact source.
6. **Influence diagnostics for the ecological regressions** (numpy). For the Q6 WLS and the Q8 coverage model, print the share of the total weight held by the largest município and the coefficient without it (R6). Also print Cook's distance for the top 10 parishes: `h_ii` from the hat matrix `Xw (XᵀWX)⁻¹ Xwᵀ`, which is cheap at n ≈ 600–2,900.
7. **Q9 ordinal model.** This still needs statsmodels `OrderedModel`, or a hand-written cumulative logit by Newton–Raphson on grouped counts (8 classes, a few hundred lines of numpy). It is only worth doing if the município map becomes a published figure. The current WLS with conservative SEs is adequate for the national sentences.
