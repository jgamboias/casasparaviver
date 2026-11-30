# Data-science review 2: Casas para viver (after the first-review fixes)

Reviewed 29 Nov 2026 against the working tree and the build `20261129T192125`: `pipeline/*.py` and `pipeline/crosswalk_manual.csv`, `scripts/build_data.sh`, the four notebooks (jupytext `.py` and the executed `.ipynb` outputs), `site/static/data/*`, and the site code that reads it (`indicators.js`, `server/data.js`, `data/contract.js`, `i18n/index.js`, `figures/*`, `viz/Readout.svelte`, `pt.json`, `en.json`).

Each finding is marked **[verified]** or **[judgement]**:

- **[verified]** means I recomputed it from `data/interim/certificates.parquet`, `data/raw/*` or the published contract.
- **[judgement]** means it is a method opinion I did not test numerically.

The scratch scripts are in `/tmp/claude-1000/-home-joao-casasparaviver/e39b2d6d-91d4-4607-a5ce-0a78b99487dd/scratchpad/review2/`. File names are cited per finding.

## Summary

Most of the first review was implemented, and implemented well:

- the manual crosswalk, which brings unmatched certificates from 1.29% to 0.18% and passes the ≥500-dwelling assertion;
- the shared loader with a hash-keyed cache;
- build ids and a manifest that merges per notebook;
- the Q5 identity, stated and asserted;
- the Q6 upgrade analysis;
- Q9 segments with conservative SEs;
- `show_coverage` and `na_i23`;
- municipal files computed from all certificates.

The numpy substitutes are numerically sound. `beta_ppf` matches Monte Carlo quantiles to about 1e-4 (`eb.py`). The OLS sandwich and cluster formulas are correct.

What remains wrong falls into three groups:

1. **The empirical-Bayes layer the site now maps has a failure mode.** When the moment estimator hits its floor, the published 95% interval is about 2 points wide where the data support about 24.
2. **One data-reading bug silently removes Madeira** from two regression models and publishes `inf` in the contract.
3. **Several site sentences rest on comparisons whose units or bases don't match.** These are: the certificate period mix (dwellings) against BGRI buildings; decile upgrade shares pooled only over large parishes; and the factVars formatter, which turns non-shares into percentages.

### Status of the first review's issues

| ID | Status | Evidence |
|---|---|---|
| C1 Q6 tested on levels, not upgrades | **Fixed**; new problems in N2, N4 and N7 | §2b reproduces ρ +0.22 / +0.25 / +0.47; WLS with distrito FE gives +2.1 pp per +10% income; texts rewritten. But Madeira is dropped from the WLS (N2), the decile pools are biased (N4) and the CI ignores spatial dependence (N7). |
| C2 Q5 identity | **Fixed** | `assert heat_risk_strict_shifted == heat_risk`; renamed `heat_v2_exposed` (59,356); `climate.point.3` reworded honestly. |
| M1 14 parishes at zero | **Fixed** (small leftovers in N11) | 18,925 certificates matched `manual`; 0 parishes with no certificate; codes spot-checked against INE names and the reform (Lisbon, Amadora, Paredes, Carregal do Sal). Reboleira and Buraca were split parishes. |
| M2 Q9 noise and second break | **Fixed** (minor items in N9) | Breaks detected as 2016-01 (+0.645) and 2017-01 (−0.192); 2023-11 diagnosed as a dip; 9-point slopes; 184/254 "no clear trend", 64 improving, 6 worsening (13 expected by chance); EB slopes; standardised series. |
| M3 no uncertainty | **Fixed, but introduced a problem** (N1) | `_eb`, `_lo`, `_hi` published and mapped, top lists ranked on EB with n ≥ 100. But 152 roof and 106 glazing parishes get prior strength M = 9,999, which gives near-zero-width intervals. The fallback group isn't the distrito. |
| M4 cavity-wall claim | **Fixed** | `q2_wall_explicit.csv`; finding and Q2-E title restated. |
| M5 Q4 flag | **Fixed** | `glass_sw_scaled`, a type-specific median threshold (4.9 / 3.57 m²), and a sensitivity table with `rho_vs_income` (+0.14 to +0.32); the Q6 claim is qualified. |
| M6 coverage-bias test | **Partly fixed** (N3) | The within-parish D is implemented, but it compares dwelling certificates with BGRI *buildings*; the coverage gradient in D comes from flats; `data.point.3` overclaims. |
| M7 Madeira walls | **Fixed** | Texts rewritten; the wall definition carries the Madeira note. |
| M8 reproducibility | **Fixed** (minor items in N10) | One loader, md5 sidecar cache, `build_data.sh`, `require_same_build`, merged manifest, `build_id` checked in `contract.js`. The manifest keeps stale top-level keys and its input lists are incomplete. |
| m1 window imputation | **Fixed** | `glass_single_imputed` (44.3% vs 44.4%). |
| m2 stock weighting | **Fixed** | Fallback chain parish → município → distrito, with ≥10 certificates at each level; `*_stock_coverage`; 80% rule; `nat_stock` on the same weights. |
| m3 post-2021 in coverage | **Fixed** | `coverage` excludes them; `coverage_all` kept. |
| m4 Q8 SEs | **Fixed**; new problem (N2) | HC1, distrito-cluster, unweighted and FE fits; "sold" removed. Madeira is silently excluded (2,882 parishes in the model). |
| m5 Q3 standardisation | **Fixed** | Age-standardised I1 19–76% vs I2+I3 20–74%, mainland only. |
| m6 n/a vs thin | **Fixed** | `na_i23`; `thinCount` excludes n/a parishes. |
| m7 midpoint deciles | **Fixed** | `by_resident_groups` uses the midpoint and breaks ties by code. |
| m8 Embarriados cut | **Fixed** | Resident-weighted top third on `_eb`, bootstrap CIs; the "quartile 3 peaks" sentence is not published. |
| m9 cohort coverage | **Fixed** | `q2_cohort_coverage.csv` (52% of pre-1961 certificates have windows; split by type). |
| m10 hidden values | **Fixed (documented)** | README says raw values exist for hidden parishes. |
| m11 município pooling | **Fixed** | `municipio_*.csv` are built from all certificates by `mun_code`. |
| m12 small items | **Fixed** | ≤1918 merged into ≤1945; asserts on NaN solutions; `*_zero_area` counted (109 / 42 / 12); dominant vs area-weighted logged. |
| Method 2 (GLMM) | **Substitute acceptable** | Beta-binomial shrinkage of the observed share toward the *age-expected* share, with one national ICC. The moment algebra is right to first order (see N13). It has no município level and no `Tipo_Edificio` term, and the notebook says so. |
| Method 5 (ordinal Q9) | **Substitute acceptable** | WLS on yearly means with SE = max(sampling, residual) and t(7). Conservative and well documented. Composition is handled only nationally. |
| Method 6 (Moran's I) | **Implemented, not used** | I = 0.37–0.57 for the residuals, but no reported interval is adjusted (N7). |

### Top 5 new issues

1. **N1 (Major): the EB intervals show false precision where the moment estimator hits its floor, and the fallback prior is not the distrito.** In 39 municípios (roofs) and 18 (glazing), the estimated ICC is clipped at 1e-4, so every parish gets prior strength M = 9,999. These parishes have a median n of 44–58. Their published 95% interval is 1.8–1.9 points wide, against a Wilson width of about 24. For 132 roof and 84 glazing parishes the raw share lies *outside* the published interval. The site readout shows this interval.
2. **N2 (Major): Madeira's area is read as 0, so density is `inf`.** The Madeira BGRI layer names the column `SHAPE_Area`, not `Shape_Area`. All 54 Madeira parishes therefore get `density_log = inf`. The consequences:
   - they are dropped from the Q6 upgrade WLS and the Q8 driver model (2,882 parishes = mainland only);
   - the Q8 marginal ρ for density ranks them as the densest parishes;
   - `parish_q8.csv` publishes `inf`.
3. **N3 (Major): the Q8 "period selection" measures compare dwellings with buildings.** With whole-building certificates only (a unit close to BGRI buildings), D *falls* with coverage (0.21 → 0.18) instead of rising (0.22 → 0.29). The "newer than stock" excess is a flat 12–13 pp, not 13–18 pp. `data.point.3` attributes the whole 44% → 57% stock-weighting gap to period selection, but part of it is the building-vs-dwelling weighting.
4. **N4 (Major): the decile upgrade shares pool only parishes with ≥30 old certificates.** In the poorest decile that uses 19% of the old-window certificates (1,825 of 9,748) and 32% of the old-roof certificates. Pooled over all certificates, the poorest decile is 31% (published 29%) for windows and 13% (published 10%) for roofs. `people.point.2` quotes the biased numbers.
5. **N5 (Major): `factVars` formats every non-integer ≤ 1 as a percentage and every other number with 1 decimal.** Three published sentences render wrongly today:
   - "22%" of over-65s for 21.5%, next to "20%" of residents: the ratio reads as 1.10 when it is 1.06;
   - "1.2 times" for 1.15;
   - "13% to 18% (percentage points)".

   Any future ρ, slope or D placed in a text would become a percentage. For example, `q9_slope` −0.027 would render as "−3%".

---

## Major

### N1. EB shrinkage: false-precision intervals when ρ hits the floor; the fallback prior isn't the distrito

**Location:** `pipeline/stats.py` `eb_shares` (lines 69–104), used for every `*_eb/_lo/_hi` in `parish_q1q2.csv` and `parish_q3q5.csv`; shown by `viz/Readout.svelte` and `Choropleth.svelte` (`map.ci`).

**What is wrong.**

1. *Floor clipping.* The intra-class correlation is estimated separately for each município from its parishes: G is often 3–10, and the median G is 4–5 among the affected municípios. With so few parishes the moment estimate is very noisy. When the observed spread is below binomial noise, r is clipped to 1e-4, so M = (1−r)/r = 9,999. The prior then outweighs any parish sample. The posterior mean becomes the município mean, and the posterior interval is about ±0.9 pp whatever the parish's own n. A simulation with G = 5, n = 60 and a true ICC of 0.03 hits the floor in 14% of draws. This is the estimator's sampling error, not a property of the data.
2. *Fallback group.* `grp = "f" + distrito` collects only the parishes of *small* municípios (fewer than 3 parishes) in that distrito, not the whole distrito. Of the 8 fallback groups, 4 have a single parish (`'01'`, `'08'`, `'10'`, `'32'`). With G = 1 the code sets r = 0.05 and μ = the parish's own share. The posterior mean then equals the raw share, but 19 pseudo-observations narrow the interval. This affects 16 parishes. The docstring and README say "fallback: distrito".
3. *Hyperparameter uncertainty* is ignored: the intervals treat μ and M as known. That is acceptable once (1) is fixed, but it should be stated.

**Evidence [verified]** (`eb.py`, `eb2.py`, recomputed from `parish_q1q2.csv`; matches the stored `_eb` to 1e-4):

| Indicator | Shown (EB) parishes with M = 9,999 | Municípios | Median n | Median EB CI width | Median Wilson width | Raw share outside the EB 95% interval |
|---|---|---|---|---|---|---|
| roof_uninsulated | 152 of 2,240 | 39 | 44 | 1.8 pp | 23.9 pp | 132 (80 with n ≥ 30) |
| glass_single | 106 of 2,605 | 18 | 58 | 1.9 pp | 23.7 pp | 84 (61 with n ≥ 30) |

Examples:

- **Mexilhoeira Grande (Portimão):** n = 633, raw 40.8%. Published 42.9% [42.0, 43.9]; Wilson [37.0, 44.6].
- **Golegã:** n = 562, raw 55.7%. Published 56.8% [55.9, 57.8].

Overall, the prior strength M ranges from 10.8 (P5) to 687 (P95) for glazing; 10.8% of roof parishes have M = 9,999.

**Impact.**

- About 150 parishes on the roof map and about 100 on the glazing map show the município value with an interval that claims ±1 point.
- The "CI crosses a class break" share in q1_q2 §3 (59% for glazing) is understated.
- `bivar_income_glass_sure` counts some parishes as "certain".
- Q6 §2d "certain" counts (146 / 82) are inflated.
- The same code drives `i23_wall_high_eb`, `heat_risk_eb`, `heat_risk_strict_eb` and `heat_v2_exposed_eb`.

**Fix.**

1. Estimate the ICC by pooling across groups, and keep the município-specific means. In `eb_shares`, replace the per-group r with one r per indicator, from a pooled moment estimator over all groups with G ≥ 2:
   ```python
   # pooled method of moments: within-group spread around each group's own mean
   num = den = 0.0
   for _, x in d.groupby("grp"):
       K, N = x.k.values, x.n.values
       if len(x) < 2: continue
       mu = K.sum() / N.sum()
       if not 0 < mu < 1: continue
       num += np.sum(N * (K / N - mu) ** 2) - (len(x) - 1) * mu * (1 - mu)   # excess over binomial
       den += mu * (1 - mu) * (N.sum() - np.sum(N ** 2) / N.sum())
   r_pool = float(np.clip(num / den, 1e-3, 0.5))
   ```
   This is the standard unbiased ANOVA-type estimator for ρ, where E[Σn(p−μ)²] = μ(1−μ)[(G−1) + ρ(Σn − Σn²/Σn)]. Use `M = (1−r_pool)/r_pool` for every group. Optionally estimate r per distrito with the same formula and fall back to `r_pool` when the distrito has fewer than 30 parishes. Keep a floor of 1e-3 (M ≤ 999), not 1e-4.
2. Fix the fallback: for municípios with fewer than `min_parishes` parishes, use the **whole distrito** (all its parishes) to estimate μ:
   ```python
   g_ok = d.g.map(size) >= min_parishes
   d["grp"] = np.where(g_ok, "m" + d.g.astype(str), "f" + d.f.astype(str))
   mu_f = d.groupby("f").apply(lambda x: x.k.sum() / x.n.sum())          # whole distrito
   # when building priors: mu = (K.sum()/N.sum()) for "m" groups, mu_f[f] for "f" groups
   ```
   Never centre a prior on the parish's own share.
3. Return `prior_m` and `r` in the output, and add `<ind>_prior_m` to a diagnostics CSV rather than the public contract.
4. Add checks in q1_q2 §3 and q3_q5 §2b/§3c:
   ```python
   assert (e.prior_m < 1000).all()
   lo_w, hi_w = wilson(k, n)
   wide = (e.hi - e.lo) >= 0.25 * (hi_w - lo_w)       # EB interval may be narrower, not 4× narrower
   assert wide[n >= MIN_N_EB].mean() > 0.99
   ```
5. Regenerate `parish_q1q2.csv`, `parish_q3q5.csv`, `parish_q6q7.csv` (`bivar_income_glass_sure`), `facts_q6q7.json` (`wealthy_poor_housing_sure`, `poor_good_housing_sure`) and the q1_q2 crossing table.
6. Validate:
   - the share of shown parishes whose raw share is outside its EB interval should fall to about 5% or less (from 132/2,240);
   - the class-change rate should stay near 9–12%;
   - the "Σn·eb / Σk" pooled check should stay within ±1%.

### N2. Madeira's area is read as zero: density is `inf`, Madeira drops out of two models, and `inf` is published

**Location:** `pipeline/census.py` `attributes` (pyogrio column list); `q6_q7_people.py` §1 (`age["density_log"]`) and §2b (`upgrade_model`); `q8_q9_coverage_flow.py` §1b (`cv["density_log"]`, `m = cv.replace([inf], nan).dropna(...)`); `parish_q8.csv` column `density_log`.

**What is wrong.** The Madeira BGRI layer names its area field `SHAPE_Area`, not `Shape_Area`. `pyogrio.read_dataframe(..., columns=[..., "Shape_Area"])` silently omits the missing column. After `pd.concat`, `groupby.sum` turns the NaN into 0. Every Madeira parish then gets area 0 and density `log10(x/0) = inf`.

**Evidence [verified]** (`area.py`, `area2.py`, `wls.py`):

- `attributes(..., ["Shape_Area"])` gives 54 parishes with area 0, all with codes 31 and 32.
- The Q8 output says "parishes in the model: 2,882". That is 2,936 − 54, so the model is mainland only. The printed reason, "no certificates or a missing driver", hides this.
- The Q6 WLS: 593 → 565 parishes for `old_upgraded_glass`.
- `ppl.describe()` shows `density_log` max = `inf`.
- `parish_q8.csv` has 54 rows with `density_log = inf`.
- In Q8 §1b, `rho(density_log, coverage)` = +0.68 ranks Madeira as the densest parishes.

**Impact.**

- The Q8 R² (65–80%), the "robust drivers" and the published `data.standfirst` and `data.point.2` describe the mainland only, without saying so.
- The Q6 income coefficient excludes Madeira.
- The contract carries a non-numeric value that a downstream user may not expect.

**Fix.**

1. In `census.attributes`, resolve column names case-insensitively per file, and fail when one is missing:
   ```python
   def attributes(bgri_paths, cols):
       import pyogrio
       parts = []
       for p in bgri_paths:
           have = {f.upper(): f for f in pyogrio.read_info(p)["fields"]}
           missing = [c for c in cols if c.upper() not in have]
           assert not missing, f"{p}: missing BGRI fields {missing}"
           df = pyogrio.read_dataframe(p, columns=["DTMNFR21"] + [have[c.upper()] for c in cols], read_geometry=False)
           parts.append(df.rename(columns={have[c.upper()]: c for c in cols}))
       ...
   ```
   Alternatively, compute area from geometry (`census.parishes(...).geometry.area`, EPSG:3763), which is safer than an attribute.
2. In q6_q7 and q8_q9, assert before modelling: `assert np.isfinite(cv.density_log).all()`. Remove the silent `replace([inf], nan)`, or keep it only after the assert.
3. Rerun q6_q7 and q8_q9. Regenerate `parish_q8.csv`, `figures/q8_drivers.csv`, `figures/q6_upgrades_income.csv`, `facts_q8q9.json` (`coverage_r2_*`) and `facts_q6q7.json` (`upgraded_glass_pp_per_10pct_income`).
4. Validate:
   - "parishes in the model" should be 2,936 minus parishes with no certificates (0 today);
   - Q6 `old_upgraded_glass` should have 593 parishes;
   - re-check `data.point.2` and `data.standfirst` against the new robust-driver list.

### N3. Q8 selection: certificate period mix (dwellings) compared with BGRI building mix

**Location:** `q8_q9_coverage_flow.py` §1c (`cb`, `bs`, `sel`); facts `coverage_D_median`, `coverage_newer_lowest/highest`; `data.point.3`; `parish_q8.csv` `D`, `newer_than_stock`; also q1_q2 §4f, where the stock-weighted value uses building weights.

**What is wrong.** Certificate shares count *dwellings* (69% are Fração, i.e. flats). BGRI bands count *buildings* (92% have 1–2 dwellings). Newer bands contain more flats per building, so the certificate mix looks "newer than the stock" partly because of units, not selection. The gradient with coverage is a flat effect: high-coverage parishes are urban.

**Evidence [verified]** (`dsel.py`; parishes shown for glazing, medians by coverage fifth):

| | D, lowest → highest fifth | newer-than-stock, lowest → highest |
|---|---|---|
| All certificates (published) | 0.22, 0.22, 0.23, 0.24, 0.29 | +13, +14, +15, +18, +18 pp |
| Edifício certificates only (n ≥ 30), closer to the building unit | 0.21, 0.21, 0.20, 0.19, 0.18 | +12, +12, +12, +13, +13 pp |

Nationally, the two newest bands hold 31.7% of all certificates, 29.8% of Edifício certificates and 17.8% of BGRI buildings. So a real over-representation of recent homes of about 12 pp survives the unit check. The *increase* with coverage does not: it reverses.

BGRI 2021 has no dwellings by building age (field list checked). `stock_weighted` has the same mismatch: the 57% figure weights a block of flats like a house. That is stated in q1_q2 §4f, but `data.point.3` drops the caveat.

**Impact.** `data.point.3` says "the two newest periods weigh 13% to 18% (percentage points) more among certificates, whether coverage is low or high. That is why single glazing weighted to the stock (57%) is above the certificate share (44%)." There are three problems:

- the range mixes units;
- "that is why" attributes the whole 13-point gap to period selection;
- the 57% is per building, not per dwelling.

**Fix.**

1. Compute the selection measures for Edifício certificates as well, and publish both:
   ```python
   def selection(d):
       cb = d.dropna(subset=["code", "band"]).groupby(["code", "band"]).size().unstack().reindex(columns=BANDS).fillna(0)
       cs = cb.div(cb.sum(axis=1), axis=0); b = bs.reindex(cs.index)
       return pd.DataFrame({"D": 0.5 * (cs - b).abs().sum(axis=1),
                            "newer_than_stock": cs[BANDS[-2:]].sum(axis=1) - b[BANDS[-2:]].sum(axis=1), "n": cb.sum(axis=1)})
   sel = selection(det); sel_h = selection(det[det.Tipo_Edificio.eq("Edifício")]).add_suffix("_houses")
   sel = sel.join(sel_h.where(sel_h.n_houses >= MIN_N))
   ```
   Add `D_houses` and `newer_than_stock_houses` to `parish_q8.csv` and `q8_selection.csv`, and the facts `coverage_newer_houses_lowest/highest`.
2. If a like-for-like comparison is wanted, download INE Censos 2021 dwellings of usual residence by period of construction of the building, at parish level. INE publishes such a table in its Censos 2021 indicator catalogue; I am confident it exists but have not checked the code. Use that table as `bs` instead of building bands.
3. Rewrite `data.point.3` (see the texts table). Drop "that is why", and give the dwelling/building caveat for the 57%.
4. In q1_q2 §4f, rename the published fact `glass_single_stock_weighted` in text as "weighted to the census buildings". Keep the caveat wherever it is quoted.
5. Validate: print both readings in the Q8 findings cell. The houses-only gradient should be what is described.

### N4. Decile upgrade shares are pooled only over parishes with ≥30 old certificates

**Location:** `q6_q7_people.py` §2c (`pooled(g, "old_upgraded_glass", "n_old_upgraded_glass")`), which reads `old_upgraded_*` from `parish_q1q2.csv`, where it is NaN below MIN_N. Facts `decile_upgraded_*`; `people.point.2`; Q6-A figure.

**What is wrong.** A decile's share should pool every pre-1961 certificate of its parishes. NaN-ing small parishes first keeps only larger, more urban parishes. This matters most in the poorest deciles, which have many small rural parishes (1,278 parishes in decile 1).

**Evidence [verified]** (`dec.py`, pooled directly from the certificate table):

| Decile | Glass published (n) | Glass, all certificates (n) | Roof published (n) | Roof, all certificates (n) |
|---|---|---|---|---|
| 1 | 28.6% (1,825) | **31.3%** (9,748) | 9.9% (2,919) | **12.8%** (9,171) |
| 2 | 28.2% (4,363) | 30.4% (9,357) | 13.0% (5,453) | 14.5% (9,433) |
| 3 | 27.3% | 28.5% | 11.8% | 13.7% |
| 5 | 29.6% | 29.4% | 17.7% | 17.9% |
| 9 | 38.3% | 38.1% | 37.7% | 37.3% |
| 10 | 49.9% (21,017) | 49.9% (21,119) | 30.3% (10,841) | 30.3% (10,907) |

The direction of the finding holds. The gradient is overstated at the bottom: windows 31→50%, not 29→50%; roofs 13→30%, not 10→30%. Roofs are not monotonic: decile 9 (37%) is above decile 10 (30%).

**Fix.**

1. In q1_q2 §5, publish the cohort counts, not only the masked share. Add `k_old_upgraded_*` (hits) next to `n_old_upgraded_*` in `parish_q1q2.csv`, unmasked:
   ```python
   for k, v in coh.items():
       par[k] = v.share.where(v.n >= MIN_N); par[f"n_{k}"] = v.n; par[f"k_{k}"] = (v.share * v.n).round()
   ```
2. In q6_q7 §2c, pool from counts: `old_upgraded_glass = g.k_old_upgraded_glass.sum() / g.n_old_upgraded_glass.sum()`. Do the same for roof and wall, and for the level shares, which use `glass_single * n_glass` (already unmasked, so fine).
3. Regenerate `figures/q6_income_deciles.csv` and `facts_q6q7.json` (`decile_upgraded_*`). Re-render `people.point.2`, and mention the decile-9 roof peak or say "rises to about 30–38% in the two richest tenths".
4. Validate: the pooled `n_old_upgraded_glass` summed over deciles should equal the national cohort's matched certificates (≈ 99,615 minus unmatched).

### N5. `factVars` formats by magnitude, not by meaning

**Location:** `site/src/lib/i18n/index.js` `factVars` (last function). Every `{q…_…}` placeholder in `pt.json` and `en.json`.

**What is wrong.** The rule is: a non-integer with |v| ≤ 1 becomes a percentage with 0 decimals, and anything else gets 1 decimal. Facts that aren't shares, or that need more precision, render wrongly.

**Evidence [verified]** (`fv.mjs` re-implements `factVars` with Node's Intl and renders every message):

- `people.point.3`: "holds «20%» of residents and «22%» of people aged 65 or over". The facts are 0.202 and 0.215; 21.5% rounds to 22%. The ratio reads as 1.10, but the computed ratio is 1.06 (95% 1.02–1.11).
- `people.point.4`: "«1.2» times" for 1.15.
- `data.point.3`: "weigh «13%» to «18%» (percentage points) more". These are pp differences, rendered as %.
- `climate.point.1`: "I3 holds only «3%»" for 2.69%. Acceptable, but the notebook says 2.7%.
- Latent problems, not in any text today, would break as soon as someone uses them: `q9_slope` (−0.027) → "−3%"; `rho_*` (0.22) → "22%"; `heat_ingredients_rho` → "−71%"; `coverage_D_median` → "25%"; `element_rho_*` → "65%".

**Fix.**

1. Make formatting explicit. Add a small format map next to the facts, for example in `indicators.js` or a new `site/src/lib/data/factFormats.js`:
   ```js
   // key pattern → formatter; first match wins
   export const FACT_FORMATS = [
     [/(^|_)rho(_|$)|_r2_|_D_/, (lang, v) => num(lang, v, 2)],
     [/_slope/, (lang, v) => num(lang, v, 3)],
     [/_newer_|_pp_/, (lang, v) => `${int(lang, Math.round(v * 100))} ${t(lang, 'unit.pp')}`],
     [/_ratio_/, (lang, v) => num(lang, v, 2)],
     [/_share$|in_worst|_m2_/, null]  // fall through to the defaults below
   ];
   ```
   In `factVars`, apply the first matching formatter, and only then use the integer / share / 1-decimal defaults.
2. Alternatively, have the notebooks write a `"_formats": {"key": "pct1" | "pp" | "ratio2" | "rho" | "int"}` object into each facts file and drive `factVars` from it. That keeps the meaning next to the computation.
3. Use 1 decimal (`pct(lang, v, 1)`) for any pair of percentages compared in one sentence: `residents_in_worst_glass` / `over65_in_worst_glass`, `residents_in_worst_heat` / `over65_in_worst_heat`.
4. Add a test in `tools/check-data.mjs`: render every message in both languages with the real facts, and fail if a key matching `rho|slope|ratio|_D_` renders with a `%`.
5. Re-render the affected texts (see the texts table).

---

## Minor

### N6. `data.point.2` attributes the 80% R² to the six drivers; it includes distrito fixed effects [verified]

**Location:** `data.point.2`; facts `coverage_r2_min/max`.

**Evidence:** the R² values are 0.71 (weighted), 0.65 (unweighted) and 0.80 (weighted + distrito FE), so `coverage_r2_max` comes from the FE model. The sentence reads "Together with density, vacant homes and blocks of flats, they explain 65% to 80%". These are mainland figures only (N2).

**Fix:**

1. Write `coverage_r2_drivers_min/max` from the two specifications without FE (0.65–0.71) and `coverage_r2_fe` separately.
2. Text: "…they account for about two thirds to 70% of the differences between parishes (more once the district is taken into account)."
3. Rerun after N2.

### N7. Q6 upgrade CI ignores spatial dependence [verified]

**Location:** `q6_q7_people.py` §2b (`bootstrap(s, …)` resamples parishes iid); §4 reports Moran's I = 0.37 for the `old_upgraded_glass ~ income` residuals, but nothing uses it.

**Evidence** (`wls.py`, recomputed WLS):

| SE or interval | Value |
|---|---|
| HC1 SE | 0.030 |
| Município-cluster SE | 0.027 |
| Município block bootstrap (400 reps), 95% interval | **1.0 to 2.4 pp** per +10% income |
| Published iid bootstrap, 95% interval | 1.5 to 2.7 pp |
| Roofs, block bootstrap | 0.8 to 1.9 pp |
| Roofs, published | 0.75 to 1.88 pp |

The sign is robust, and the size is less certain than printed.

**Fix:**

1. In `pipeline/stats.py`, add a cluster bootstrap:
   ```python
   def cluster_bootstrap(df, cluster, stat, reps=1000, seed=20261129):
       rng = np.random.default_rng(seed); groups = {g: d for g, d in df.groupby(cluster)}; keys = np.array(list(groups))
       vals = [stat(pd.concat([groups[k] for k in rng.choice(keys, len(keys))])) for _ in range(reps)]
       return np.nanpercentile(vals, [2.5, 97.5], axis=0)
   ```
2. Use it with `cluster=s.mun_code` for the Q6 model and for the §3b representation ratios.
3. Report the município-cluster SE beside the distrito one. Twenty distrito clusters with distrito FE is a weak basis.
4. If a CI is ever quoted in text, quote this one.

### N8. Q7 representation ranks the cold-zone walls on the raw value [verified by code reading]

**Location:** `q6_q7_people.py` §3b, `RANK_ON["i23_wall_high"] = "i23_wall_high"`. `all_` never joins `i23_wall_high_eb` from `parish_q3q5.csv`.

**Fix:** join `i23_wall_high_eb` and `show_i23_wall_high_eb` in §2a, and set `RANK_ON["i23_wall_high"] = "i23_wall_high_eb"` with `show_i23_wall_high_eb` as its filter. This matches the markdown ("ranked on the shrunk value where one exists"). Rerun §3b and `q7_representation.csv`.

### N9. Q9 details

**Location:** `q8_q9_coverage_flow.py` §2c–2d.

1. **[verified]** `national_slope` reports "± 1.96·se" from an OLS on 9 points. The interval should use t(7) = 2.36: −0.027 ± 0.014, not ± 0.011. It also ignores serial correlation. Fix: `T975[len(years) - 2] * se`. Optionally add a Newey–West SE with lag 1 (simple to write in numpy) or a moving-block bootstrap on years.
2. **[judgement]** The standardisation bins each *row's* mean floor area. Rows are município × month × class, so the area band is computed within class. It partly conditions on the outcome and is only a crude proxy. State this in the markdown. Prefer bands of the município × month mean area across classes:
   ```python
   ex2["area_cell"] = ex2.groupby(["month", "mun_code"]).apply(lambda g: (g.area * g.n).sum() / g.n.sum()).reindex(...)
   ```
3. **[verified by code reading]** `std_series = (cell_score × cellw).sum(axis=1) / cellw.sum()` divides by the full weight even when a cell is missing in a year. Fix: divide by `cellw[cell_score.unstack(...).notna()]` per row, as `standardised()` in q3_q5 does.
4. The `co2_per_m2` numerator includes rows with NaN area while the denominator doesn't. Fix: filter `g.area.notna()` in both.

### N10. Manifest leftovers and incomplete input lists [verified]

**Location:** `manifest.json`; `contract.update_manifest` calls in each notebook.

- The top-level keys `"notebook": "notebooks/q1_q2_insulation.ipynb"` and `"sce_detail_md5"` survive from the old manifest, because the merge never removes them. They now contradict the per-notebook entries.
- Inputs that are used but not listed:
  - q1_q2: BGRI gpkg, `crosswalk_manual.csv`, `pipeline/*.py`;
  - q3_q5: walls and roofs CSVs (via the cache), `parish_q1q2.csv` is listed but BGRI is not;
  - q8_q9: BGRI gpkg and `certificates.meta.json`.

**Fix:**

1. In `update_manifest`, rebuild the top level: `m = {"notebooks": m.get("notebooks", {}), "sce_release": ...}`.
2. Pass `pipeline.certificates.inputs(ROOT)` (already a dict of md5s) as `extra={"certificates_cache": inputs(ROOT)}` from every notebook.
3. Add the BGRI paths to each notebook's `inputs`.

### N11. Crosswalk leftovers and split parishes

**Location:** `pipeline/crosswalk_manual.csv`.

- **[verified via pt.wikipedia, which cites a UTRAT/Amadora municipal document; moderately confident]** Reboleira was split. Its south went to Águas Livres and its north to Venteira. Only the north of Buraca went to Águas Livres. The file maps all of REBOLEIRA (110 certificates) and BURACA (46) to 111513 Águas Livres. The impact is small (156 of about 7,000 certificates), but add a note: `split parish: assigned to the larger part`. The same applies to the Lisbon parishes that Lei 56/2012 split (Pena, Coração de Jesus, São João de Deus, Campo Grande, Santa Isabel). Those mappings are to the main successor and are correct as approximations.
- **[verified]** The other mappings I checked against INE names and the reform are correct: Vila Meã, Gouveia, Carregal do Sal (Currelos, Papízios e Sobral, renamed in 2015), Paredes (includes Castelões de Cepeda), Encosta do Sol (Brandoa), Mina de Água (Mina, São Brás) and all 32 Lisbon rows.
- **[verified]** The n ≥ 20 cut left siblings of names already handled. Add:

  | Concelho | Freguesia_Fiscal | Certificates | Code |
  |---|---|---|---|
  | COVILHÃ | COVILHÃ (S. PEDRO) | 16 | 050335 |
  | COVILHÃ | COVILHÃ (SANTA MARIA) | 15 | 050335 |
  | PENICHE | PENICHE (S. PEDRO) | 11 | 101407 |
  | LISBOA | SOCORRO | 18 | 110665 |
  | LISBOA | S. CRISTOVÃO E S. LOURENÇO | 18 | 110665 |
  | BEJA | BEJA (SANTA MARIA DA FEIRA) | 19 | the Beja (Salvador e Santa Maria da Feira) union; check the code with `ine_parishes()` |
  | LOURES | SANTO ANTÃO DO TOJAL | 17 | the Santo Antão e São Julião do Tojal union |
  | GUIMARÃES | GUIMARÃES (OLIVEIRA DO CASTELO) | 15 | its union |
  | GUIMARÃES | GUIMARÃES (S. PAIO) | 12 | its union |

  ALMADA / CORROIOS is a Seixal parish filed under the wrong concelho. Add it to the "left out on purpose" note, like Quinta do Conde.
- Validate: rebuild the cache (the md5 of the CSV changes, so it rebuilds automatically). Unmatched certificates should go from 3,161 to about 3,000.

### N12. The readout shows the shrunk value as if it were the share of n certificates [judgement]

**Location:** `viz/Readout.svelte`: value, then `ind.*.n` ("of 31 certificates with windows recorded").

For a 15–29-certificate parish, the median weight on its own data is 0.35–0.45 and |raw − EB| averages 7 pp (`eb.py`). A reader can compute 52% × 31 and get a non-integer, or compare with the CSV's raw column.

**Fix:**

1. Add the raw share to `mapValues` (`raw: num(row[i.code])`).
2. In the readout, show "Estimated {eb} (95%: {lo}–{hi}) · observed {raw} of {n} certificates".
3. Add the i18n key `map.observed`.

### N13. Q2 "clearly worse / better than age predicts" without the false-positive baseline [verified]

**Location:** q1_q2 §4c (`shrunk_residual`) and the Q2 findings.

With about 2,900 parishes, 95% intervals produce about 70 per side by chance. The reported 333 / 260 (glazing) and 225 / 140 (roofs) are well above that, but the reader can't tell.

The moment step uses `r = (s2 − binom)/v`. The unbiased form is `(s2 − binom)/(v − binom)`, which is 1–3% larger. That difference is negligible, but write the exact form.

**Fix:**

1. Print "expected by chance ≈ {0.025 × len(g):.0f} per side" next to the counts.
2. Use `r = (s2 - binom) / (v - binom)`.
3. State in the markdown that the age expectation uses national period rates, with no município level and no building-type term. That is the gap to the GLMM.

### N14. Small items

- **[verified]** `sensitivity.csv` puts parish counts (2,605 / 2,220 / 1,709) in the `national` column for the "MIN_N" rows, and Spearman values in `national` for the q6_q7 rows. Add a `metric` column (`share`, `count`, `spearman`, `r2`, `slope`), and fill `national` only with national values of the indicator.
- **[verified]** In the Q5-A notebook figure, the title "Na zona V2 há outras tantas casas…" says "as many", but there are 59,356 against 48,232. Write "Na zona V2 há mais casas com o mesmo risco do que na V3 (59 mil contra 48 mil)".
- **[verified by code reading]** In q6_q7 §2e, the bootstrap keeps `HIGH_CUT` and the quartile membership fixed. That is acceptable, but say so. The non-overlap test "some quartiles differ beyond sampling noise" is conservative; keep it unpublished.
- **[verified]** `ind.heat_risk.def` says "above the median", but the code uses `>=`. Write "at or above".
- **[judgement]** The default Q4 threshold (type median) is also the variant with the highest income correlation (+0.32). It is justified on other grounds (unit size), but note that it was not chosen for that correlation, and keep the range +0.14 to +0.32 wherever heat and income appear together.

---

## Site texts that must change

| Key (pt/en) | Current text (en, as rendered) | Problem | Corrected wording or computation |
|---|---|---|---|
| `people.point.2` | "In homes built before 1961, double glazing goes from 29% in the poorest tenth to 50% in the richest, and insulated roofs from 10% to 30%. These are upper bounds…" | Pools only parishes with ≥30 old certificates (N4). Also "double" means double or triple. | After N4: "…double or triple glazing goes from {31%} in the poorest tenth to {50%} in the richest, and insulated roofs from {13%} to about {30%} (higher still in the second-richest tenth). These are upper bounds…" |
| `people.point.3` | "…holds 20% of residents and 22% of people aged 65 or over: slightly more than its share." | 21.5% rounded up; the ratio is 1.06 (N5). | Format with 1 decimal: "…20.2% of residents and 21.5% of people aged 65 or over: slightly more than its share." |
| `people.point.4` | "…holds 1.2 times its share of overcrowded households, because it includes large urban parishes." | 1.15 rounded (N5); the causal clause is not computed. | "{1.15} times its share" (2 decimals). Either verify the clause (list the five largest overcrowded-household contributors in the worst fifth and check they are urban) or drop "because…". |
| `data.point.2` | "…Together with density, vacant homes and blocks of flats, they explain 65% to 80%…" | 80% includes distrito FE; mainland only (N2, N6). | After N2: "…Together with density, vacant homes and blocks of flats, they account for {65%}–{71%} of the differences between parishes." |
| `data.point.3` | "…the two newest periods weigh 13% to 18% (percentage points) more among certificates, whether coverage is low or high. That is why single glazing weighted to the stock (57%) is above the certificate share (44%)." | Mixed units; certificates are dwellings and the census bands are buildings; the gradient is a flat effect; "that is why" overclaims (N3, N5). | "Certificates over-represent recent homes: even counting only whole-house certificates, the two newest periods weigh about {12} percentage points more than in the census buildings, wherever coverage is. Re-weighted to the census buildings by age, single glazing rises from {44%} to {57%}; part of that gap is because the census counts buildings, not homes." |
| `data.standfirst` | "…higher where there are more rented homes, more recent construction and higher incomes." | Mainland-only model (N2). | Recheck after N2; keep if the three drivers stay robust with Madeira included. |
| `ind.heat_risk.def` | "…glazing above the median for its type…" | The code uses ≥ (N14). | "…glazing at or above the median for its type…" (pt: "igual ou acima da mediana"). |
| `climate.point.1` | "The coldest zone, I3, holds only 3% of certificates." | Rounded from 2.69% (N5). | Format `zone_share` with 1 decimal: "2.7%". |
| `glass.def.min.v` and every `ind.*.def` ending "Estimated with shrinkage toward the município…" | "…selecting a parish shows its 95% interval." | The interval is falsely narrow for about 250 parish-indicator pairs (N1). | Keep the wording after N1 is fixed; until then, don't display `map.ci`. |
| Readout (`ind.*.n`) | "{eb value} … of {n} certificates with windows recorded" | The shrunk value is presented as a share of n (N12). | "Estimated {eb} (95%: {lo}–{hi}) · {raw} observed in {n} certificates". |
| Q5-A title (notebook preview; any future site figure) | "Na zona V2 há outras tantas casas com o mesmo risco que já existe na V3" | 59,356 against 48,232 (N14). | "Na zona V2 há mais casas com este risco do que na V3". |

I checked every other rendered placeholder and found it consistent with the facts and the notebooks, in both pt and en: `home.standfirst`, `glass.*`, `fig.q1a.*`, `indicators.standfirst` (ranks: Portalegre 3/1/2/1, Évora 4/3/3/3, Beja 2/2/4/2 on walls low / walls high / glazing / roofs), `climate.standfirst`, `climate.point.2–3`, `people.standfirst`, `people.point.1`, `people.point.5`, `data.point.1`, `data.point.4`, `ind.coverage.*`, `ind.i23_wall_high.*` and `ind.heat_v2_exposed.*`.

---

## Method improvements (not bugs)

1. **Hierarchical EB with a pooled ICC and hyperparameter uncertainty** (numpy only). After N1, add a parametric bootstrap for the intervals:
   - draw `r*` from the sampling distribution of the pooled estimator by resampling municípios (cluster bootstrap, 200 reps);
   - recompute the posterior for each draw;
   - take the 2.5 / 97.5 percentiles of the mixture, by sampling 50 beta draws per replicate.

   This widens the intervals where few parishes inform the prior. Cost: a few minutes per indicator, vectorised with `rng.beta`.
2. **A logit-scale random-effects approximation for Q2** (numpy only), closer to the GLMM:
   - fit `bad ~ period` by IRLS logistic regression on certificates (numpy, about 10 iterations; `Tipo_Edificio` can be added as a fixed effect);
   - per parish, compute the observed-minus-expected sum `Σ(y − p̂)` and its information `Σp̂(1−p̂)`;
   - apply a normal-normal EB on the logit offset: `u_i = Σ(y−p̂) / (Σp̂(1−p̂) + 1/σ²)`, with σ² by method of moments.

   This adds the building-type term and a município level (a second stage on município sums) that the current beta-binomial lacks. A full GLMM still needs statsmodels or R.
3. **Like-for-like selection check for Q8:** obtain INE dwellings by building period per parish (N3 fix 2), and recompute D, newer-than-stock and the stock-weighted glazing on *dwellings*. This removes the largest remaining unit mismatch in the atlas. No new libraries are needed.
4. **Spatially robust inference for the quoted ecological numbers:** use the município-cluster bootstrap (N7) for every ρ that appears in the findings, not only the WLS coefficient. Report within-distrito ρ beside national ρ, as is done now. A spatial-lag model would need libpysal/spreg, which are not installed; the cluster bootstrap is the feasible substitute.
5. **Q9 ordinal model:** this still needs statsmodels (`OrderedModel`). A numpy substitute: fit a cumulative logit with segment dummies, a município × year slope and log mean area, by Newton–Raphson on the grouped counts. The likelihood and gradient for 8 classes are short to write. Only do this if the município map becomes a published figure.
6. **Sensitivity log:** add a `metric` column (N14). Also add rows for the EB floor choice (MIN_N_EB 15 vs 30) and for houses-only vs all certificates in the Q8 selection measures.
