# Casas para viver: data files (technical notes)

Technical notes for re-users. The plain-language data dictionary, in Portuguese and English, is on the site
(`/dados/dicionario/`, `/en/data/dictionary/`). **Licence:** the files in this folder are published under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); cite *Casas para viver* and the build id in `manifest.json`.
The source data (ADENE SCE, INE, Eurostat) keep their own terms of use.

Built by the notebooks in `notebooks/` and `scripts/class_mix.py` (run in order by `scripts/build_data.sh`) from ADENE SCE energy certificates
(valid residential certificates, February 2026 release), INE Censos 2021 (BGRI) and INE income statistics.
`manifest.json` lists, per notebook, the build, the md5 of every input and output, and the build time.

## Rules that apply to every parish file

- One row per parish (`code`: INE 2013 parish code, 6 characters; `mun_code`: its first 4 characters). Azores are not
  included (no certificates published for the region).
- **Shares from certificates are noisy in small parishes.** Each share column has its denominator `n_*` (certificates)
  and a display flag `show_*`. The raw share is published for every parish with at least one certificate, **including
  parishes the site hides**; use it only where `show_*` is `True` (at least 30 certificates). The site maps `*_eb` from 15 certificates (`show_*_eb`); the raw share alone is considered usable from 30 (`show_*`). The two thresholds are deliberate.
- `*_eb` is the same share estimated with **empirical-Bayes beta-binomial shrinkage** toward the município's pooled
  share (the whole distrito's for municípios with fewer than 3 parishes; Porto Santo uses Madeira's), with one
  intra-class correlation per indicator estimated over all municípios; `*_lo`, `*_hi` are its 95% interval, which
  includes the uncertainty in that correlation and in the município mean. `show_*_eb` is `True` from 15 certificates. The site maps `*_eb` and shows
  the observed share next to it.
- `na_*` = `True`: the indicator does not apply (e.g. no certificate in a cold winter zone), which is different from
  "too few".
- Counts are certificates, not dwellings. All shares are 0–1.

## Files

The site's download links save the files under readable names (pt / en); the names on the server are below.

| File | Download name (pt / en) | What | Key columns |
|---|---|---|---|
| `parish_q1q2.csv` | `casas-para-viver_freguesias_isolamento_2026-02.csv` / `casas-para-viver_parishes_insulation_2026-02.csv` | Q1–Q2: insulation by element; effect of building age | `wall_uninsulated_high` (main wall without insulation in the certificate: recorded as uninsulated, or the default type «simples ou dupla … posterior a 1960», which the Manual SCE calculates as uninsulated; the site's wall indicator) and its parts `wall_uninsulated_low` (recorded explicitly as uninsulated) and `wall_ambiguous` (default type), `wall_uninsulated_known` (among explicit types), `glass_single`, `roof_uninsulated`, `any_weak_high` (the site's combined indicator) and `any_weak_low` (walls recorded explicitly only) (+ `n_*`, `show_*`, `*_eb`, `*_lo`, `*_hi`); `glass_single_imputed` (missing windows imputed by parish × period × issue-date band from the certificate ID); `*_stock` (re-weighted to census buildings by band, with «após 2006» certificates split over the bands pro rata; blank when band coverage < 80% or not shown), `*_stock_coverage`; `glass_single_raked` (raked to band × building size); `*_expected`, `*_resid` (age-expected share and residual), `*_resid_eb/lo/hi` (shrunk residual, for glazing, roofs and walls without insulation in the certificate, with `n_*_resid` and `show_*_resid_eb` from 15 certificates with the element and a period: the site's "allowing for age" maps); `*_age_effect_pp/lo/hi` (logit-scale random-effects estimate of the parish's difference from what period and building type predict, município + parish, in percentage points); `old_upgraded_*`, `new_poor_*` (cohort shares, blank below 30 certificates; old-stock shares are upper bounds), with unmasked counts `k_*` / `n_*` for pooling |
| `parish_q3q5.csv` | `casas-para-viver_freguesias_clima_2026-02.csv` / `casas-para-viver_parishes_climate_2026-02.csv` | Q3–Q5: climate zones, cold-zone walls, overheating | `zone_winter/summer` (dominant), `i3_*`, `i23_*` (+ `na_i3`, `na_i23`), `heat_risk`, `heat_risk_strict`, `heat_v2_exposed` (+ `_eb/_lo/_hi`: the at-risk share among base certificates in the zones counted is shrunk toward the município, then multiplied by the parish's observed share of the base in those zones, so no value exceeds what the zone mix allows), `n_zone_*` (base certificates in those zones), `na_heat_risk` (every assessable home in V1), `na_heat_v2`, `na_heat_v3` |
| `parish_q6q7.csv` | `casas-para-viver_freguesias_pessoas_2021.csv` / `casas-para-viver_parishes_people_2021.csv` | Q6–Q7: income, age, crowding | `income_2021/2024` (€ per taxpayer), `over65_share`, `overcrowded_share`, `under1_room_share`, `bivar_income_glass` (0–8 = income tercile × 3 + glazing tercile), `bivar_income_glass_sure` (glazing tercile certain at 95%), `bivar_65_heat` |
| `parish_q8.csv` | `casas-para-viver_freguesias_certificados-por-casa_2026-02.csv` / `casas-para-viver_parishes_certificates-per-home_2026-02.csv` | Q8: certificates per home (coverage) | `coverage` (certificates without post-2021 homes ÷ family dwellings), `coverage_all`, `coverage_usual`, `show_coverage`, drivers, `D` (dissimilarity of certificate vs census age mix), `newer_than_stock`; `D_houses`, `newer_than_stock_houses` (whole-building certificates only, ≥ 30; closer to the census unit, which counts buildings) |
| `municipio_q1q2.csv`, `municipio_q3q5.csv` | not offered for download (used by the site's readout) | município values from **all** the município's certificates (matched to a parish or not) | as the parish files; `municipio_q1q2.csv` also has `*_resid` (observed minus age-expected, for glazing, roofs and walls without insulation in the certificate) |
| `municipio_q6q7.csv`, `municipio_q8.csv` | not offered for download (used by the site's readout) | município income (INE series), age, crowding, coverage | |
| `municipio_q9.csv` | `casas-para-viver_municipios_tendencia-das-classes_2014-2025.csv` / `casas-para-viver_municipalities_class-trend_2014-2025.csv` | Q9: class of newly issued certificates for existing homes, by município and year (the site's "The change" map) | `n_<year>`, `score_<year>` (A+ = 1 … F = 8), `poor_<year>` (E–F share), `slope`, `slope_se`, `slope_lo`, `slope_hi`, `trend_class`, `slope_eb` (2017 to last full year, with a step term at the July 2021 rule change, reported as `step`; before 2017 the calculation rules changed twice); for the map: `trend` (−1 improving, 0 no clear trend, +1 worsening: the 95% interval excludes zero), `n_trend` (certificates behind the trend), `slope_decade`, `slope_decade_lo`, `slope_decade_hi` (class steps per decade; negative = better) |
| `municipio_classes.csv` | `casas-para-viver_municipios_classes-energeticas_2021-2026.csv` / `casas-para-viver_municipalities_energy-classes_2021-2026.csv` | Energy classes of the certificates issued for existing homes from July 2021 (the current calculation rules) to the last month published, by município (the site's "Energy classes" page). Built by `scripts/class_mix.py` from the SCE monthly statistics, which give the class but not the parish | `certificates`, `cls_Ap`, `cls_A`, `cls_B`, `cls_Bm`, `cls_C`, `cls_D`, `cls_E`, `cls_F` (counts per class: Ap = A+, Bm = B-), `good` (A+ to B- share), `poor` (E–F share, the map), `mean_class` (A+ = 1 … F = 8); national figures in `facts_classes.json` |
| `figures/sensitivity.csv` | | every method choice and its effect | `metric` says what `result` is: `share`, `count`, `spearman`, `r2`, `slope`, `ratio` or `pp`; `build_id` of the run that wrote the row |
| `facts*.json` | | every number quoted in the site texts, with the build id | |
| `figures/*.csv` | | slices behind individual figures; `figures/sensitivity.csv` logs each method choice and what it changes | |
| `parishes.topo.json` | | 2013 parish boundaries (dissolved from BGRI 2021), EPSG:3763, simplified | |
