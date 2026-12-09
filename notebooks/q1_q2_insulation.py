# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Q1 and Q2: where are the worst-insulated homes, and is it just building age?
#
# **Q1.** Where are the worst-insulated homes? Per parish, the share of certified dwellings with single glazing,
# uninsulated walls or an uninsulated roof. Each element has its own denominator.
# **Q2.** Is it just building age? Within each construction period, how much does insulation differ between parishes?
# Where has old housing been upgraded, and where is newer housing still poor? Tests age groups set by the thermal
# regulation (before 1961, 1961–90 before the first regulation, 1991–2005 under RCCTE 1990, 2006–13 under RCCTE 2006,
# 2014 on under REH/SCE). BGRI 2021 construction bands weight by the real stock.
#
# Inputs: ADENE SCE characteristics (valid residential certificates, Feb 2026 release), INE 0011500 (2013 parish list),
# BGRI 2021 (stock by construction band, parish geometry). Outputs go to `site/static/data/` (the data contract).
#
# Diagnostic plots here are for checking only; the published figures are built in the site, not here.

# %%
import sys, json, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from pipeline.parishes import ine_parishes
from pipeline.certificates import load as load_certificates, sce_dir
from pipeline.census import parishes as bgri_parishes, PERIOD_ORDER as SCE_PERIOD_ORDER, BANDS
from pipeline.stats import eb_shares, eb_calibration, fallback_group, rho, log_sensitivity, beta_ppf, wilson
from pipeline.contract import BUILD_ID, NOW, update_manifest, written

RAW = ROOT / "data/raw"
SCE = RAW / "sce/caracteristicas/Características_Edificios_Portugal"
OUT = ROOT / "site/static/data"; (OUT / "figures").mkdir(parents=True, exist_ok=True)
MIN_N = 30          # minimum certificates (per element) before a raw parish value is shown
MIN_N_EB = 15       # display floor for shrunk (empirical-Bayes) values: shrinkage protects small samples
pd.set_option("display.width", 160, "display.max_columns", 30)
plt.rcParams.update({"figure.dpi": 90, "axes.spines.top": False, "axes.spines.right": False})

# %% [markdown]
# ## 1. Certificates and their parish
#
# Free-text `Freguesia_Fiscal` → INE 2013 parish code (`pipeline/parishes.py`: a manual table of pre-2013 names
# first, `pipeline/crosswalk_manual.csv`, then exact, union component, multi-parish list, prefix, fuzzy). Azores parishes
# are dropped from the lookup (no Azores in SCE; this also resolves the Lagoa and Calheta name clashes).
#
# All four notebooks share one loader, `pipeline/certificates.py`, which caches the table and rebuilds it when any
# input file or pipeline module changes. It also refuses to build if a parish with 500 or more family dwellings ends up
# with no certificate (a matching failure, not a measurement). Every certificate also gets its município
# (`mun_code`) through its concelho, matched to a parish or not, for município and national values.

# %%
det = load_certificates(ROOT)
ine = ine_parishes(RAW / "ine/ind_0011500.json")
SCE = sce_dir(ROOT)
# "anterior a 1918" has only ~1,000 certificates (76k for 1919–45): its rates are noise, so the two are merged
# into one "≤1945" period for every per-period table and figure. `period_raw` keeps the SCE label.
det["period"] = det.period.replace({"≤1918": "≤1945", "1919–1945": "≤1945"})
PERIOD_ORDER = ["≤1945"] + [p for p in SCE_PERIOD_ORDER if p not in ("≤1918", "1919–1945")]
match = (det.groupby("match").size() / len(det)).rename("share").to_frame()
match["certificates"] = det.groupby("match").size()
print(f"{len(det):,} certificates · matched {det.code.notna().mean():.2%} · parishes reached {det.code.nunique():,} of {len(ine):,}")
match.style.format({"share": "{:.2%}", "certificates": "{:,}"})

# %%
print("Largest unmatched names (left out of parish figures; they stay in município and national figures):")
un = det[det.code.isna()].groupby(["Concelho", "Freguesia_Fiscal"]).size().rename("n").sort_values(ascending=False)
un.head(10).reset_index()

# %% [markdown]
# ## 2. Envelope flags per certificate
#
# One class per certificate and element: the class covering the largest area (ties go to the worse class).
# Walls: insulated / uninsulated / **default** ("Parede simples ou duplas rebocadas (posterior a 1960)", coded
# `ambiguous`). Roofs: insulated / uninsulated. Glazing: single / multiple (double + triple) / other.
# Certificates whose element rows all lack an area take the worst class through the tie rule; they are counted here.
#
# **What the default wall type is.** «Parede simples ou dupla rebocada posterior a 1960» is a row of the regulation's
# table of *default* U-values for walls (Manual SCE, Tabela 25, p. 53: U 2.20 to 0.96 W/m²·°C for 11–35 cm), used
# "in the absence of better information" (§7.1.3.1). Every U in that row is a wall without insulation, and "single or
# double" is about the number of brick leaves. So the certificate computes such a wall, and the energy class, as
# uninsulated; what the label leaves open is whether the wall *is* uninsulated or its insulation *could not be
# documented*. The 2013 regime had no published default table with this wording; the label is used at the same rate
# before and after July 2021, and its link to a default U before 2021 is an inference (to be confirmed with ADENE).

# %%
cov = pd.Series({e: det[e].notna().mean() for e in ["wall", "glass", "roof"]}, name="coverage")
print(cov.map("{:.1%}".format).to_string())
print("certificates whose class rests only on the tie rule (all rows without area):",
      {e: int(det[f"{e}_zero_area"].eq(True).sum()) for e in ["wall", "roof", "glass"]})
pd.concat({e: det[e].value_counts(normalize=True) for e in ["wall", "glass", "roof"]}).map("{:.1%}".format)

# %% [markdown]
# ### The ambiguous wall class is tied to age by construction
#
# The SCE wall list encodes age in its labels: "rebocadas (anteriores a 1960)" is pre-1960 by definition and
# "rebocadas (posterior a 1960)" post-1960. So the wall indicator partly *restates* the construction period. That
# matters for Q2: walls are a weak test of "is it just age?", while glazing and roofs are independent of the label.

# %%
ct = pd.crosstab(det.period, det.wall_solution.where(det.wall_solution.isin([
        "Parede simples rebocadas (anteriores a 1960)", "Parede simples ou duplas rebocadas (posterior a 1960)"]),
        "other"), normalize="index").reindex(PERIOD_ORDER)
ct.map("{:.0%}".format)

# %% [markdown]
# ## 3. Q1: national picture
#
# **Walls.** The wall indicator is `wall_uninsulated_high`: main wall **not credited with insulation in the certificate**
# (recorded as uninsulated, or with the regulation's default value for an uninsulated rendered wall). It is the wall
# the energy class was computed with. Its two parts are kept as columns: `wall_uninsulated_low` (recorded explicitly as
# uninsulated) and `wall_ambiguous` (the default type). A third reading drops default-type certificates from the
# denominator ("known walls only"). Section 3b estimates how many default-type walls are physically uninsulated.
#
# **Combined ("or") indicator**, `any_weak_high`: share of certificates with at least one weak element (wall not
# credited with insulation, single glazing or uninsulated roof) among certificates with at least one element recorded.
# `any_weak_low` counts only explicitly uninsulated walls and is kept in the data file. It can only see elements that
# were recorded, so it is a lower bound where windows or roofs are missing; it is published with `glass_coverage` and
# `roof_coverage` beside it.

# %%
def sdiv(a, b):
    return a / b if b else np.nan

def q1_shares(df):
    w, g, r = df.wall, df.glass, df.roof
    weak_low = (w == "uninsulated") | (g == "single") | (r == "uninsulated")
    weak_high = weak_low | (w == "ambiguous")
    any_rec = w.notna() | g.notna() | r.notna()
    return pd.Series({
        "n_wall": w.notna().sum(),
        "wall_uninsulated_low": sdiv((w == "uninsulated").sum(), w.notna().sum()),
        "wall_uninsulated_high": sdiv(w.isin(["uninsulated", "ambiguous"]).sum(), w.notna().sum()),
        "wall_uninsulated_known": sdiv((w == "uninsulated").sum(), w.isin(["uninsulated", "insulated"]).sum()),
        "wall_ambiguous": sdiv((w == "ambiguous").sum(), w.notna().sum()),
        "n_glass": g.notna().sum(),
        "glass_single": sdiv((g == "single").sum(), g.notna().sum()),
        "n_roof": r.notna().sum(),
        "roof_uninsulated": sdiv((r == "uninsulated").sum(), r.notna().sum()),
        "n_any": any_rec.sum(),
        "any_weak_low": sdiv(weak_low.sum(), any_rec.sum()),
        "any_weak_high": sdiv(weak_high.sum(), any_rec.sum()),
        "glass_coverage": sdiv(g.notna().sum(), len(df)),
        "roof_coverage": sdiv(r.notna().sum(), len(df)),
        "n": len(df),
    })

nat = q1_shares(det)
nat.to_frame("Portugal (mainland + Madeira)").T.style.format("{:.1%}").format("{:,.0f}", subset=["n", "n_wall", "n_glass", "n_roof", "n_any"])

# %% [markdown]
# ### 3b. How many default-type walls are physically uninsulated?
#
# The certificate counts the default wall type as uninsulated. What the walls physically are can only be estimated:
# 1. **Construction period.** Before 1991 there was no thermal regulation (RCCTE, DL 40/90): insulation is rare unless
#    added later, and added insulation (ETICS, an inner lining) is visible and would be recorded with an «… com
#    isolamento» label. From 2006 (RCCTE 2006) insulation was unavoidable in practice. A **period bracket** counts the
#    default type as uninsulated before 1991 and as insulated from 2006, and lets 1991–2005 go either way.
# 2. **The other elements of the same certificate**, within a period (mainland): do default-type certificates look, on
#    roofs and windows, like explicitly uninsulated ones or like insulated ones? The "uninsulated-like" share is the
#    mixing weight x in p_default = x·p_uninsulated + (1 − x)·p_insulated. It assumes the link between walls and the
#    other elements is the same in every group, which this file can't check.
# 3. **Madeira**, where certifiers rarely use the default type and write out the wall they find.
#
# Also counted: walls whose label contradicts the construction period.

# %%
PRE1991 = ["≤1945", "1946–1960", "1961–1970", "1971–1980", "1981–1990"]
Y91_05 = ["1991–1995", "1996–2000", "2001–2005"]
w_ = det[det.wall.notna()]
un_, amb_ = w_.wall.eq("uninsulated"), w_.wall.eq("ambiguous")
bracket = {"lo": float((un_ | (amb_ & w_.period.isin(PRE1991))).mean()),
           "hi": float((un_ | (amb_ & w_.period.isin(PRE1991 + Y91_05))).mean())}
print(f"walls not credited with insulation {nat.wall_uninsulated_high:.1%}; physically uninsulated, period bracket "
      f"{bracket['lo']:.1%} to {bracket['hi']:.1%} (default type before 1991 counted uninsulated; 1991–2005 either way)")

ml_w = det[~det.madeira & det.wall.notna()]
share_of = lambda s, v: (s == v).sum() / s.notna().sum() if s.notna().any() else np.nan
co = ml_w.groupby(["period", "wall"]).agg(n=("wall", "size"), single_glazing=("glass", lambda s: share_of(s, "single")),
                                          uninsulated_roof=("roof", lambda s: share_of(s, "uninsulated")))
co = co.reindex(PERIOD_ORDER, level=0)
mixw = {}
for p_, g_ in co.groupby(level=0):
    g_ = g_.droplevel(0)
    if not {"ambiguous", "uninsulated", "insulated"} <= set(g_.index) or g_.loc["ambiguous", "n"] < 1000:
        continue
    mixw[p_] = {e: (g_.loc["ambiguous", e] - g_.loc["insulated", e]) / (g_.loc["uninsulated", e] - g_.loc["insulated", e])
                for e in ["single_glazing", "uninsulated_roof"]}
mixw = pd.DataFrame(mixw).T.rename(columns=lambda c: f"uninsulated-like, from {c.replace('_', ' ')}")
display(co.style.format({"n": "{:,.0f}", "single_glazing": "{:.1%}", "uninsulated_roof": "{:.1%}"})
        .set_caption("mainland, by period and main-wall class: single glazing and uninsulated roofs"))
display(mixw.style.format("{:.0%}").set_caption("default-type certificates: weight on the explicitly uninsulated profile"))

M_P = ["1961–1970", "1971–1980", "1981–1990", "1991–1995", "1996–2000", "2001–2005"]
mad_w = det[det.madeira & det.wall.notna() & det.period.isin(M_P)]
mad_by_p = mad_w.groupby("period").wall.value_counts(normalize=True).unstack().reindex(M_P)
madeira_un = float(mad_w.wall.eq("uninsulated").mean())
print(f"Madeira, 1961–2005: default type {mad_w.wall.eq('ambiguous').mean():.1%}; explicitly uninsulated {madeira_un:.1%} "
      f"(by period {mad_by_p.uninsulated.min():.0%}–{mad_by_p.uninsulated.max():.0%}); insulated {mad_w.wall.eq('insulated').mean():.1%}")

PRE_LBL, POST_LBL = "Parede simples rebocadas (anteriores a 1960)", "Parede simples ou duplas rebocadas (posterior a 1960)"
after60 = [p for p in PERIOD_ORDER if p not in ("≤1945", "1946–1960")]
contra = (w_.wall_solution.eq(PRE_LBL) & w_.period.isin(after60)) | (w_.wall_solution.eq(POST_LBL) & w_.period.isin(["≤1945"]))
contra_1946_60 = w_.wall_solution.eq(POST_LBL) & w_.period.eq("1946–1960")   # the band includes 1960 itself: kept apart
print(f"main-wall label contradicts the period: {int(contra.sum()):,} certificates ({contra.mean():.1%} of those with walls); "
      f"«posterior a 1960» in 1946–1960 (a band that ends in 1960): {int(contra_1946_60.sum()):,} ({contra_1946_60[w_.period.eq('1946–1960')].mean():.0%} of that band)")

# %% [markdown]
# ### Does missing window data bias single glazing?
#
# 23% of certificates have no window rows. Every home has windows, so these are gaps in the file. The gap is
# concentrated in old buildings and in the earliest certificates in the file (the certificate ID rises with the issue
# date; `vintage` "2016–17" is ID < 25 million). Within each construction period, compare certificates with and
# without window rows on explicitly uninsulated walls. If the no-window group has worse walls, the single-glazing share
# is likely understated where coverage is low.

# %%
det["has_glass"] = det.glass.notna()
bias = det.groupby(["period", "has_glass"]).wall.apply(lambda s: (s == "uninsulated").mean()).unstack().reindex(PERIOD_ORDER)
bias.columns = ["no window rows", "with window rows"]
bias["coverage"] = det.groupby("period").has_glass.mean().reindex(PERIOD_ORDER)
display(bias.style.format("{:.0%}"))
vint = pd.DataFrame({"certificates": det.groupby("vintage").size(), "describe windows": det.groupby("vintage").has_glass.mean(),
                     "single glazing (with windows)": det[det.has_glass].groupby("vintage").glass.apply(lambda s: s.eq("single").mean()),
                     "share of all certificates without windows": det[~det.has_glass].vintage.value_counts(normalize=True)})
vint.style.format({"certificates": "{:,.0f}", "describe windows": "{:.1%}", "single glazing (with windows)": "{:.1%}",
                   "share of all certificates without windows": "{:.1%}"}).set_caption("by issue-date band (certificate ID)")

# %% [markdown]
# **Period-adjusted single glazing (imputed).** Certificates without window rows get the single-glazing rate of
# certificates *with* windows in the same parish, period and issue-date band (falling back to município × period ×
# band, then national × period × band, then national × period, each needing at least 10 certificates). This corrects
# for windows missing more often in old stock and in early certificates. It assumes that, within a cell, missing
# windows are like recorded ones, which the wall comparison above suggests is optimistic, so the imputed value is still
# a lower bound.

# %%
def impute_glass(df, min_cell=10):
    d = df.assign(single=df.glass.eq("single").astype(float).where(df.glass.notna()), mun=df.mun_code)
    rates = {}
    for keys in (["code", "period", "vintage"], ["mun", "period", "vintage"], ["period", "vintage"], ["period"]):
        g = d.dropna(subset=["single"]).groupby(keys).single.agg(["mean", "size"])
        rates[tuple(keys)] = g["mean"].where(g["size"] >= min_cell)
    fill = pd.Series(np.nan, index=d.index)
    for keys, r in rates.items():
        need = fill.isna() & d.single.isna()
        idx = pd.MultiIndex.from_frame(d.loc[need, list(keys)]) if len(keys) > 1 else d.loc[need, keys[0]]
        fill.loc[need] = r.reindex(idx).to_numpy(dtype=float)
    return d.single.fillna(fill)

det["glass_single_imp"] = impute_glass(det)
nat_imputed = det.glass_single_imp.mean()
print(f"single glazing: certificates with windows {det.glass.eq('single')[det.glass.notna()].mean():.1%} · "
      f"period-adjusted over all certificates {nat_imputed:.1%} (imputed for {det.glass.isna().mean():.0%})")

# %% [markdown]
# ### By distrito (sanity check against known geography)

# %%
dist = det.groupby("Distrito").apply(q1_shares, include_groups=False)
dist.sort_values("glass_single", ascending=False).style.format("{:.0%}").format("{:,.0f}", subset=["n", "n_wall", "n_glass", "n_roof", "n_any"])

# %% [markdown]
# ### Per parish
#
# Each element has its own denominator and its own display flag (`show_*`: at least `MIN_N` certificates with that
# element).

# %%
par = det.dropna(subset=["code"]).groupby("code").apply(q1_shares, include_groups=False)
for e in ["wall", "glass", "roof", "any"]:
    par[f"show_{e}"] = par[f"n_{e}"] >= MIN_N
par = ine.set_index("code")[["name", "mun_code", "mun_name"]].join(par, how="left")
par["n"] = par.n.fillna(0).astype(int)
par["glass_single_imputed"] = det.dropna(subset=["code"]).groupby("code").glass_single_imp.mean()
print(f"parishes: {len(par):,} · shown walls {par.show_wall.sum():,} · glazing {par.show_glass.sum():,} · roofs {par.show_roof.sum():,} · combined {par.show_any.sum():,}")
par[[c for c in par if c.startswith("show_")]].fillna(False).mean().map("{:.0%}".format)

# %% [markdown]
# ### Small samples: shrinkage and intervals
#
# At 30 certificates a share has a 95% interval about ±17 points wide, as wide as a map class (20 points). Each parish
# share is therefore also estimated with **empirical-Bayes beta-binomial shrinkage** toward its município
# (`pipeline/stats.py`): the prior mean is the município's pooled share (the whole distrito's for municípios with fewer
# than 3 parishes; Porto Santo uses Madeira's), and the prior strength comes from **one intra-class correlation per indicator**, estimated by a
# pooled method of moments over all municípios (a per-município estimate from 3–10 parishes is too noisy and gave false
# precision). The 95% interval mixes the posterior over the uncertainty in that correlation (cluster bootstrap of
# municípios) and in the município mean (parishes resampled within each município). Small parishes move toward their município, large ones
# barely move. The site maps the shrunk value (`*_eb`) with its 95% interval (`*_lo`, `*_hi`), and shows it from
# `MIN_N_EB` = 15 certificates (`show_*_eb`).
#
# Checks: the prior strength stays below 1,000 pseudo-certificates; every shown interval is at least a quarter as wide
# as a plain Wilson interval; few raw shares fall outside their interval; and a calibration run (below) recovers 95%
# coverage on data simulated with the real parish sizes and município structure.

# %%
EB_IND = {"wall_uninsulated_low": "n_wall", "wall_uninsulated_high": "n_wall", "glass_single": "n_glass",
          "roof_uninsulated": "n_roof", "any_weak_low": "n_any", "any_weak_high": "n_any"}
crossing = {}
for ind, n in EB_IND.items():
    k = (par[ind] * par[n]).round()
    e = eb_shares(k, par[n], par.mun_code, fallback_group(par.index.to_series()))
    par[f"{ind}_eb"], par[f"{ind}_lo"], par[f"{ind}_hi"] = e.eb, e.lo, e.hi
    par[f"show_{ind}_eb"] = par[n].fillna(0) >= MIN_N_EB
    shown = par[par[n].fillna(0) >= MIN_N]; shown_eb = par[par[f"show_{ind}_eb"]]
    lo_w, hi_w = wilson((shown_eb[ind] * shown_eb[n]).round(), shown_eb[n])
    assert (e.prior_m.dropna() < 1000).all(), f"{ind}: prior strength at the floor"
    wide = (shown_eb[f"{ind}_hi"] - shown_eb[f"{ind}_lo"]) >= 0.25 * (hi_w - lo_w)
    assert wide.mean() > 0.99, f"{ind}: EB intervals far narrower than Wilson for {1 - wide.mean():.1%} of shown parishes"
    cls = lambda v: np.digitize(v, [0.2, 0.4, 0.6, 0.8])
    crossing[ind] = {"pooled ICC ρ": e.attrs["rho"], "ρ 95% (bootstrap)": f"{e.attrs['rho_boot'][0]:.3f}–{e.attrs['rho_boot'][1]:.3f}",
                     "prior strength (certificates)": (1 - e.attrs["rho"]) / e.attrs["rho"],
                     "shown (raw)": len(shown), "shown (EB)": len(shown_eb),
                     "raw share outside EB interval": ((shown_eb[ind] < shown_eb[f"{ind}_lo"] - 1e-9) | (shown_eb[ind] > shown_eb[f"{ind}_hi"] + 1e-9)).mean(),
                     "CI crosses a class break": (cls(shown[f"{ind}_lo"]) != cls(shown[f"{ind}_hi"])).mean(),
                     "EB changes class": (cls(shown[ind]) != cls(shown[f"{ind}_eb"])).mean(),
                     "pooled check Σn·eb / Σk": (shown[f"{ind}_eb"] * shown[n]).sum() / (shown[ind] * shown[n]).sum()}
pd.DataFrame(crossing).T

# %% [markdown]
# **Calibration of the intervals.** Shares are simulated from the fitted model (município means, pooled ICC) with the
# real `n_glass` per parish, refitted with `eb_shares`, and the coverage of the 95% intervals is counted (5 runs). A
# second scenario uses low município means (Beta(2, 14), like the heat indicators) to test small shares and small
# municípios.

# %%
k_ = (par.glass_single * par.n_glass).round()
mu_g = k_.groupby(par.mun_code).sum() / par.n_glass.groupby(par.mun_code).sum()
rho_g = crossing["glass_single"]["pooled ICC ρ"]
calib = pd.DataFrame({"fitted (single glazing)": eb_calibration(par.n_glass, par.mun_code, fallback_group(par.index.to_series()), rho_g, mu_g),
                      "low shares (Beta(2, 14) means)": eb_calibration(par.n_glass, par.mun_code, fallback_group(par.index.to_series()), rho_g, None)})
display(calib.style.format("{:.3f}", na_rep="–").set_caption("coverage of the 95% EB intervals (parishes with ≥ 15 certificates)"))
assert calib.loc["overall"].min() > 0.93, "EB intervals under-cover in simulation"

# %%
fig, ax = plt.subplots(1, 5, figsize=(16, 2.6), sharey=False)
for a, col, show, lab in zip(ax, ["wall_uninsulated_low", "wall_uninsulated_high", "glass_single", "roof_uninsulated", "any_weak_low"],
                             ["wall", "wall", "glass", "roof", "any"],
                             ["walls, low bound", "walls, high bound", "single glazing", "roof uninsulated", "any weak element (low)"]):
    s = par.loc[par[f"show_{show}"].fillna(False), col]
    a.hist(s, bins=40, color="#7094ba"); a.set_title(f"{lab} (n={len(s):,})", fontsize=9); a.set_xlim(0, 1)
fig.suptitle("Diagnostic: distribution of parish shares (shown parishes only)", fontsize=10, x=0.01, ha="left"); plt.tight_layout()

# %% [markdown]
# Worst parishes by single glazing, ranked on the shrunk value and limited to parishes with at least 100 certificates
# with windows, so the list is not a list of small samples. The interval is shown with each value.

# %%
cols = ["name", "mun_name", "n_glass", "glass_single", "glass_single_eb", "glass_single_lo", "glass_single_hi", "wall_uninsulated_low", "roof_uninsulated"]
par[par.n_glass.fillna(0) >= 100].sort_values("glass_single_eb", ascending=False)[cols].head(20).style.format(
    {c: "{:.0%}" for c in cols[3:]} | {"n_glass": "{:,.0f}"})

# %% [markdown]
# How much do the three elements agree? (Spearman correlation across shown parishes.)

# %%
both = par[par.show_glass.fillna(False) & par.show_roof.fillna(False)]
agree = both[["wall_uninsulated_low", "wall_uninsulated_high", "wall_uninsulated_known", "glass_single", "roof_uninsulated"]].corr("spearman")
agree_pairs = [agree.loc["glass_single", "wall_uninsulated_high"], agree.loc["glass_single", "roof_uninsulated"], agree.loc["wall_uninsulated_high", "roof_uninsulated"]]
agree.round(2)

# %% [markdown]
# ### Q1 findings (computed)

# %%
b = bias.loc[["1961–1970", "1971–1980", "1981–1990", "1991–1995", "1996–2000", "2001–2005"]]
mad = dist.loc["FUNCHAL"]; mainland_amb = det.loc[~det.madeira, "wall"].eq("ambiguous").sum() / det.loc[~det.madeira, "wall"].notna().sum()
print("\n".join([
    f"- Single glazing: {nat.glass_single:.0%} of certificates with windows ({nat.n_glass:,.0f}; window coverage {nat.glass_coverage:.0%}).",
    f"- Uninsulated roof: {nat.roof_uninsulated:.0%} of certificates with a roof ({nat.n_roof:,.0f}; roof coverage {nat.roof_coverage:.0%}).",
    f"- Walls not credited with insulation: {nat.wall_uninsulated_high:.0%} ({nat.wall_uninsulated_low:.0%} recorded as uninsulated, "
    f"{nat.wall_ambiguous:.0%} with the default type). Physically uninsulated, by the period bracket: {bracket['lo']:.0%}–{bracket['hi']:.0%}.",
    f"- At least one weak element (or): {nat.any_weak_high:.0%} of certificates ({nat.any_weak_low:.0%} counting only explicitly uninsulated walls).",
    f"- Missing windows are not neutral: in 1961–2005, certificates without window rows have uninsulated walls "
    f"{b['no window rows'].min():.0%}–{b['no window rows'].max():.0%} vs {b['with window rows'].min():.0%}–{b['with window rows'].max():.0%} with windows. "
    f"Single glazing is likely understated where window coverage is low.",
    f"- Madeira records walls explicitly: default type {mad.wall_ambiguous:.0%} of certificates vs {mainland_amb:.0%} on the mainland. "
    f"Its share not credited with insulation ({mad.wall_uninsulated_high:.0%}) is comparable with the mainland's ({nat.wall_uninsulated_high:.0%}); "
    f"in 1961–2005 homes {madeira_un:.0%} of its walls are explicitly uninsulated.",
    f"- Parishes with a value (≥{MIN_N} certificates): walls {par.show_wall.sum():,}, glazing {par.show_glass.sum():,}, roofs {par.show_roof.sum():,}, combined {par.show_any.sum():,} of {len(par):,}.",
    f"- The three elements draw similar, not identical, maps: Spearman {min(agree_pairs):.2f}–{max(agree_pairs):.2f} between parishes.",
    f"- Imputing missing windows by parish × period barely moves single glazing ({nat_imputed:.1%} over all certificates, {nat.glass_single:.1%} among those "
    "with windows): within a parish and period, the missing are assumed to be like the recorded, which the wall comparison suggests is optimistic.",
    f"- At {MIN_N} certificates the 95% interval often spans two classes ({crossing['glass_single']['CI crosses a class break']:.0%} of shown parishes for glazing); "
    f"shrinkage toward the município changes the class of {crossing['glass_single']['EB changes class']:.0%}.",
]))
# Madeira's walls: which distrito leads on each element (the "leads on all three" test)
ranks = dist[["wall_uninsulated_low", "wall_uninsulated_high", "glass_single", "roof_uninsulated"]].rank(ascending=False).astype(int)
ranks.loc[["FUNCHAL", "PORTALEGRE", "EVORA", "BEJA"]]

# %% [markdown]
# ## 4. Q2: is it just building age?
#
# ### 4a. Share by construction period, nationally

# %%
per = det.groupby("period").apply(q1_shares, include_groups=False).reindex(PERIOD_ORDER)
per.style.format("{:.0%}").format("{:,.0f}", subset=["n", "n_wall", "n_glass", "n_roof", "n_any"])

# %% [markdown]
# ### 4b. How much do parishes differ *within* a period?
#
# For parish × period cells with at least 20 certificates (per element), the spread between parishes (P10–P90).
# Some spread is pure sampling noise, so we compare the observed variance with the variance a binomial would give if
# every parish had the national rate for that period: **overdispersion > 1 means real between-parish differences**.

# %%
def within_period(df, elem, bad, min_cell=20):
    d = df.dropna(subset=["code", elem])
    d = d.assign(bad=d[elem].isin(bad))
    cell = d.groupby(["period", "code"]).bad.agg(["mean", "size"])
    cell = cell[cell["size"] >= min_cell]
    rows = []
    for p, c in cell.groupby(level=0):
        p0 = (c["mean"] * c["size"]).sum() / c["size"].sum()
        exp_var = (p0 * (1 - p0) / c["size"]).mean()
        rows.append({"period": p, "cells": len(c), "national": p0,
                     "p10": c["mean"].quantile(.1), "p50": c["mean"].median(), "p90": c["mean"].quantile(.9),
                     "overdispersion": c["mean"].var() / exp_var if exp_var > 0 else np.nan})
    return pd.DataFrame(rows).set_index("period").reindex(PERIOD_ORDER), cell

wp = {}
for elem, bad, key in [("glass", ["single"], "glass_single"), ("roof", ["uninsulated"], "roof_uninsulated"),
                       ("wall", ["uninsulated"], "wall_uninsulated_low"), ("wall", ["uninsulated", "ambiguous"], "wall_uninsulated_high")]:
    wp[key], _ = within_period(det, elem, bad)
pd.concat(wp, axis=1).style.format("{:.2f}")

# %% [markdown]
# ### 4c. How much of the parish-to-parish variation does the period mix explain?
#
# For each parish: **expected** share = its own mix of construction periods × the national rate per period.
# **Residual** = observed − expected. Positive = worse than the parish's age profile predicts; negative = better. Variance explained = 1 − var(residual) / var(observed), weighted by
# certificates, shown parishes only.

# %%
def age_adjusted(df, elem, bad):
    d = df.dropna(subset=[elem, "period"]).assign(bad=lambda x: x[elem].isin(bad))
    rate = d.groupby("period").bad.mean()
    d = d.dropna(subset=["code"]).assign(exp=lambda x: x.period.map(rate))
    g = d.groupby("code").agg(obs=("bad", "mean"), exp=("exp", "mean"), n=("bad", "size"))
    g["resid"] = g.obs - g.exp
    s = g[g.n >= MIN_N]
    w = s.n / s.n.sum()
    wvar = lambda x: (w * (x - (w * x).sum()) ** 2).sum()
    return g, 1 - wvar(s.resid) / wvar(s.obs)

adj, r2 = {}, {}
for elem, bad, key in [("glass", ["single"], "glass_single"), ("roof", ["uninsulated"], "roof_uninsulated"),
                       ("wall", ["uninsulated"], "wall_uninsulated_low"), ("wall", ["uninsulated", "ambiguous"], "wall_uninsulated_high")]:
    adj[key], r2[key] = age_adjusted(det, elem, bad)
pd.Series(r2, name="share of between-parish variance explained by period mix").map("{:.0%}".format)

# %% [markdown]
# **Age-adjusted parish effect, shrunk.** The residual of a small parish is mostly noise. A beta-binomial prior centred
# on each parish's *expected* share (from its period mix) shrinks the observed share toward what its age predicts; the
# prior strength comes from the spread of observed around expected beyond binomial noise (method of moments). The
# result, `*_resid_eb` with a 95% interval (`*_resid_lo`, `*_resid_hi`), is the "not just age" estimate per parish.
# The age expectation uses national period rates only: no município level and no building-type term. The next cell
# adds both on the logit scale, which is the numpy approximation of a logistic mixed model
# (`bad ~ period + type + (1 | município/parish)`; the full model needs statsmodels, not installed here).

# %%
def shrunk_residual(g, min_n=1):
    g = g[g.n >= min_n].copy()
    k = g.obs * g.n
    s2 = np.sum(g.n * (g.obs - g.exp) ** 2) / g.n.sum()
    binom = np.sum(g.exp * (1 - g.exp)) / g.n.sum()      # expected Σn·var/Σn under no parish effect
    v = np.average(g.exp * (1 - g.exp), weights=g.n)
    r = float(np.clip((s2 - binom) / (v - binom), 1e-3, 0.5)) if v > binom else 0.05   # unbiased moment form
    M = (1 - r) / r
    assert M < 1000, "age-adjusted residual: prior strength at the floor"
    a, b = k + g.exp.clip(1e-6, 1 - 1e-6) * M, g.n - k + (1 - g.exp.clip(1e-6, 1 - 1e-6)) * M
    g["eb"] = a / (a + b)
    g["resid_eb"], g["resid_lo"], g["resid_hi"] = g.eb - g.exp, beta_ppf(0.025, a.values, b.values) - g.exp, beta_ppf(0.975, a.values, b.values) - g.exp
    g.attrs["signal_sd"] = np.sqrt(max(s2 - binom, 0)); g.attrs["prior_m"] = M
    return g

shr = {k: shrunk_residual(adj[k]) for k in ["glass_single", "roof_uninsulated", "wall_uninsulated_high"]}
pd.DataFrame({k: {"between-parish SD of the age-adjusted effect (points)": v.attrs["signal_sd"] * 100,
                  "expected by chance per side (2.5% of parishes)": round(0.025 * len(v)),
                  "parishes clearly worse than age predicts (lower bound > 0)": int((v.resid_lo > 0).sum()),
                  "parishes clearly better (upper bound < 0)": int((v.resid_hi < 0).sum())} for k, v in shr.items()}).round(1)

# %% [markdown]
# **Logit-scale random effects (approximate GLMM).** The numpy substitute for `bad ~ period + type + (1 | município/parish)`:
# 1. Logistic regression of the bad class on construction period and building type (Edifício/Fração), fitted by
#    iteratively reweighted least squares on all certificates.
# 2. Per parish, the one-step score estimate of its logit offset from that national fit, d = Σ(y − p̂) / Σp̂(1 − p̂),
#    with sampling variance 1/Σp̂(1 − p̂).
# 3. **Nested method of moments** for the two variance components: σ²_p (parish within município) from the spread of
#    parish offsets around their município's information-weighted mean, with the (G − 1) degrees-of-freedom correction;
#    σ²_m (município) from the spread of município means, net of the parish and sampling parts. Both floored at 1e-3.
# 4. **Total effect** of each parish (município + parish) by BLUP, with a posterior variance that includes the
#    município's own uncertainty: Var = (1 − B)²/A_m + B·v_p, B = σ²_p/(σ²_p + v_p), A_m the município's posterior
#    precision. Even at the floor the interval keeps the município term, so it never collapses to a point.
#
# Reported: the variance components; two median odds ratios, within a município (exp(0.6745·√(2σ²_p))) and between any
# two parishes with the same period and type mix (exp(0.6745·√(2(σ²_m + σ²_p)))); and per parish the total effect in
# **percentage points** at the parish's expected share, with its 95% interval (`*_age_effect_pp`, `_lo`, `_hi`).
# A simulation from the fitted variances with the real design (2 runs) checks the intervals' coverage.

# %%
expit = lambda z: 1 / (1 + np.exp(-z))
def irls_logit(y, X, iters=25):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p_ = expit(X @ b); w = p_ * (1 - p_)
        step = np.linalg.solve(X.T @ (X * w[:, None]) + 1e-8 * np.eye(X.shape[1]), X.T @ (y - p_))
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return b

def nested_effects(code, mun, y, p0, floor=1e-3):
    """Nested normal–normal EB on one-step logit offsets d_p = (O − E)/I (sampling variance 1/I) against the national
    fit. Returns one row per parish with the total effect t (município + parish) and its posterior SD t_sd."""
    g = pd.DataFrame({"mun": mun, "code": code, "y": y, "p": p0, "i": p0 * (1 - p0)})
    gp = g.groupby("code").agg(O=("y", "sum"), E=("p", "sum"), I=("i", "sum"), mun=("mun", "first"), E0=("p", "mean"), n=("y", "size"))
    gp = gp[gp.I > 0].copy()
    gp["d"] = (gp.O - gp.E) / gp.I; gp["v"] = 1 / gp.I
    gm = gp.groupby("mun").agg(Im=("I", "sum"), G=("I", "size"), I2=("I", lambda x: (x ** 2).sum()))
    gm["dm"] = (gp.I * gp.d).groupby(gp.mun).sum() / gm.Im
    gp = gp.join(gm, on="mun")
    # within municípios: E[Σ I_p (d_p − d_m)²] = Σ(G − 1) + σ²_p Σ(I_m − Σ I_p²/I_m)
    s2p = max(((gp.I * (gp.d - gp.dm) ** 2).sum() - (gm.G - 1).sum()) / (gm.Im - gm.I2 / gm.Im).sum(), floor)
    # between municípios: E[Σ I_m (d_m − d̄)²] ≈ (M − 1) + σ²_p (Σ I2/I_m − Σ I2/ΣI_m) + σ²_m (ΣI_m − ΣI_m²/ΣI_m)
    dbar = (gm.Im * gm.dm).sum() / gm.Im.sum()
    nb = (gm.Im * (gm.dm - dbar) ** 2).sum() - (len(gm) - 1) - s2p * ((gm.I2 / gm.Im).sum() - gm.I2.sum() / gm.Im.sum())
    s2m = max(nb / (gm.Im.sum() - (gm.Im ** 2).sum() / gm.Im.sum()), floor)
    w = 1 / (s2p + gp.v)
    A = 1 / s2m + w.groupby(gp.mun).sum()                 # posterior precision of the município effect
    um = (w * gp.d).groupby(gp.mun).sum() / A
    B = s2p / (s2p + gp.v)
    gp["t"] = (1 - B) * gp.mun.map(um) + B * gp.d
    gp["t_sd"] = np.sqrt((1 - B) ** 2 / gp.mun.map(A) + B * gp.v)
    gp.attrs.update(s2_mun=s2m, s2_parish=s2p)
    return gp

def logit_design(df, elem, bad):
    d = df.dropna(subset=[elem, "period", "code"]).query("Tipo_Edificio in ['Edifício', 'Fração']")
    y = d[elem].isin(bad).astype(float).values
    X = np.column_stack([pd.get_dummies(d.period, dtype=float).values, d.Tipo_Edificio.eq("Fração").astype(float).values])
    return d.code.values, d.code.str[:4].values, y, X

def logit_effects(df, elem, bad):
    code, mun, y, X = logit_design(df, elem, bad)
    eta = X @ irls_logit(y, X)
    gp = nested_effects(code, mun, y, expit(eta))
    base = gp.E0.clip(1e-4, 1 - 1e-4); lb = np.log(base / (1 - base))
    gp["effect_pp"] = 100 * (expit(lb + gp.t) - base)
    gp["effect_lo"] = 100 * (expit(lb + gp.t - 1.96 * gp.t_sd) - base)
    gp["effect_hi"] = 100 * (expit(lb + gp.t + 1.96 * gp.t_sd) - base)
    s2m, s2p = gp.attrs["s2_mun"], gp.attrs["s2_parish"]
    gp.attrs.update(mor_within=np.exp(0.6745 * np.sqrt(2 * s2p)), mor_between=np.exp(0.6745 * np.sqrt(2 * (s2m + s2p))), eta=eta)
    return gp

def logit_calibration(df, elem, bad, s2m, s2p, reps=2, seed=20261130):
    """Simulate y ~ Bernoulli(expit(η̂ + u_m + u_p)) with the real design and the fitted variances, refit, and return
    the coverage of the 95% interval of the total effect (both sides centred on the information-weighted mean, since
    the national fit absorbs the mean of the simulated effects)."""
    rng = np.random.default_rng(seed)
    code, mun, y, X = logit_design(df, elem, bad)
    eta = X @ irls_logit(y, X)
    uc, ci = np.unique(code, return_inverse=True); um_, mi = np.unique(mun, return_inverse=True)
    out = []
    for _ in range(reps):
        u = rng.normal(0, np.sqrt(s2m), len(um_))[mi] + rng.normal(0, np.sqrt(s2p), len(uc))[ci]
        ys = (rng.random(len(y)) < expit(eta + u)).astype(float)
        g2 = nested_effects(code, mun, ys, expit(X @ irls_logit(ys, X)))
        truth = pd.Series(u, index=code).groupby(level=0).first().reindex(g2.index)
        c = lambda x: x - (x * g2.I).sum() / g2.I.sum()
        out.append((abs(c(g2.t) - c(truth)) <= 1.96 * g2.t_sd).mean())
    return float(np.mean(out))

lgt = {k: logit_effects(det, e, b_) for k, e, b_ in [("glass_single", "glass", ["single"]), ("roof_uninsulated", "roof", ["uninsulated"])]}
for k, e, b_ in [("glass_single", "glass", ["single"]), ("roof_uninsulated", "roof", ["uninsulated"])]:
    lgt[k].attrs["coverage_sim"] = logit_calibration(det, e, b_, lgt[k].attrs["s2_mun"], lgt[k].attrs["s2_parish"])
    assert lgt[k].attrs["coverage_sim"] > 0.90, f"{k}: logit effect intervals under-cover in simulation"
display(pd.DataFrame({k: {"σ² município (logit)": v.attrs["s2_mun"], "σ² parish within município (logit)": v.attrs["s2_parish"],
                          "median odds ratio, parishes of one município": v.attrs["mor_within"],
                          "median odds ratio, any two parishes": v.attrs["mor_between"],
                          "simulated coverage of the 95% intervals": v.attrs["coverage_sim"],
                          "expected by chance per side": round(0.025 * len(v)),
                          "parishes clearly worse (lower bound > 0)": int((v.effect_lo > 0).sum()),
                          "parishes clearly better (upper bound < 0)": int((v.effect_hi < 0).sum()),
                          "Spearman with the beta-binomial shrunk residual": rho(v.effect_pp, shr[k].resid_eb)} for k, v in lgt.items()}).round(3))

# %% [markdown]
# ### 4d. Old stock upgraded, new stock still poor
#
# Direct readings per parish, for each element:
# - **old stock upgraded**: pre-1961 certificates with multiple glazing, with explicitly insulated walls, with an
#   insulated roof. Pre-1961 buildings were built without insulation, so an insulated element means a retrofit.
# - **new stock still poor**: post-1990 certificates (after the 1990 thermal regulation, RCCTE) with single glazing,
#   explicitly uninsulated walls, or an uninsulated roof. The ambiguous wall class is excluded from both readings.

# %%
def cohort_share(df, periods, elem, bad):
    d = df[df.period.isin(periods)].dropna(subset=["code", elem])
    g = d.assign(b=d[elem].isin(bad)).groupby("code").b.agg(["mean", "size"])
    return g.rename(columns={"mean": "share", "size": "n"})

OLD_P = ["≤1945", "1946–1960"]
NEW_P = ["1991–1995", "1996–2000", "2001–2005", "após 2006", "2006–2010", "2011–2013", "2014–2020", "após 2021"]
COHORTS = {  # key: (periods, element, values counted, values in denominator)
    "old_upgraded_glass": (OLD_P, "glass", ["multiple"], ["single", "multiple"]),
    "old_upgraded_wall":  (OLD_P, "wall", ["insulated"], ["insulated", "uninsulated"]),
    "old_upgraded_roof":  (OLD_P, "roof", ["insulated"], ["insulated", "uninsulated"]),
    "new_poor_glass":     (NEW_P, "glass", ["single"], ["single", "multiple"]),
    "new_poor_wall":      (NEW_P, "wall", ["uninsulated"], ["insulated", "uninsulated"]),
    "new_poor_roof":      (NEW_P, "roof", ["uninsulated"], ["insulated", "uninsulated"]),
}
def cohort(df, periods, elem, hit, base):
    d = df[df.period.isin(periods) & df[elem].isin(base)]
    nat_ = d[elem].isin(hit).mean()
    g = d.dropna(subset=["code"]).assign(b=lambda x: x[elem].isin(hit)).groupby("code").b.agg(["mean", "size"])
    return nat_, g.rename(columns={"mean": "share", "size": "n"})

coh, coh_nat = {}, {}
for k, args in COHORTS.items():
    coh_nat[k], coh[k] = cohort(det, *args)
display(pd.DataFrame({"national": coh_nat, "certificates": {k: int(v.n.sum()) for k, v in coh.items()},
                      "parishes ≥ MIN_N": {k: int((v.n >= MIN_N).sum()) for k, v in coh.items()}})
        .style.format({"national": "{:.0%}", "certificates": "{:,}"}))
# How much of each cohort has the element recorded at all? Pre-1961 windows are largely missing, and those recorded
# may be the renovated ones, so the "old stock upgraded" shares are best read as upper bounds.
pre = det[det.period.isin(OLD_P)]; post = det[det.period.isin(NEW_P)]
cohort_cov = pd.DataFrame({k: {"recorded (share of cohort)": len(det[det.period.isin(a[0]) & det[a[1]].isin(a[3])]) / len(det[det.period.isin(a[0])]),
                               **{f"share, {t}": det[det.period.isin(a[0]) & det[a[1]].isin(a[3]) & det.Tipo_Edificio.eq(t)][a[1]].isin(a[2]).mean()
                                  for t in ["Edifício", "Fração"]}} for k, a in COHORTS.items()}).T
display(cohort_cov.style.format("{:.0%}"))
for k in ["old_upgraded_glass", "old_upgraded_wall", "new_poor_glass", "new_poor_roof"]:
    top = coh[k][coh[k].n >= 100].join(par[["name", "mun_name"]]).sort_values("share", ascending=False).head(8)
    display(top.style.format({"share": "{:.0%}"}).set_caption(k + " (parishes with ≥100 certificates in the cohort)"))

# %% [markdown]
# ### 4e. Do the age groups hold?
#
# The age groups follow the breaks of the thermal regulation, not construction methods: **before 1961** (masonry and
# early concrete frame; the SCE wall labels split at 1960), **1961–1990** (concrete frame and brick, before the first
# thermal regulation, RCCTE, DL 40/90), **1991–2005** (RCCTE 1990), **2006–2013** (RCCTE 2006, DL 80/2006) and
# **2014 on** (REH 2013 and the 2021 SCE). Portaria 349-B/2013, Tabela I.04, itself sets different limits for buildings
# from before 1960, 1960–1990 and after 1990. The open-ended "após 2006" (2006 to today) fits none and is left out.
# Two tests:
# 1. **Construction type by period**: single walls and masonry types should dominate before 1961; double walls should
#    spread later.
# 2. **Steps at the boundaries**: insulation shares should change *between* groups and stay roughly flat *within*
#    them. Measured as the share of the across-period variance (certificate-weighted) that the grouping explains, per
#    element. Close to 100% = the groups capture the age effect; low = the real breaks fall elsewhere.

# %%
ARCH = {**dict.fromkeys(["≤1945", "1946–1960"], "1 before 1961"),
        **dict.fromkeys(["1961–1970", "1971–1980", "1981–1990"], "2 1961–1990 (no thermal rules)"),
        **dict.fromkeys(["1991–1995", "1996–2000", "2001–2005"], "3 1991–2005 (RCCTE 1990)"),
        **dict.fromkeys(["2006–2010", "2011–2013"], "4 2006–2013 (RCCTE 2006)"),
        **dict.fromkeys(["2014–2020", "após 2021"], "5 2014 on (REH, SCE)")}   # "após 2006": open-ended, no group
det["archetype"] = det.period.map(ARCH)

sol = det.wall_solution.fillna("")
det["wall_build"] = np.select(
    [sol.str.contains("pedra|cantaria|taipa|adobe|tijolo maciço", regex=True), sol.str.startswith("Parede dupla"),
     sol.str.startswith("Parede simples ou duplas"), sol.str.startswith("Parede simples")],
    ["masonry (stone, earth, solid brick)", "double / cavity", "single or double (ambiguous)", "single, other"], default=None)
display(pd.crosstab(det.period, det.wall_build, normalize="index").reindex(PERIOD_ORDER).style.format("{:.0%}")
        .set_caption("Main wall construction by period (share of certificates with walls)"))
# The ambiguous class says "single OR double", so the double-wall share can only be read among explicit wall types.
explicit = det[det.wall_build.notna() & det.wall_build.ne("single or double (ambiguous)")]
wall_explicit = pd.DataFrame({"ambiguous share": det[det.wall_build.notna()].groupby("period").wall_build.apply(lambda s: s.eq("single or double (ambiguous)").mean()),
                              "double among explicit types": explicit.groupby("period").wall_build.apply(lambda s: s.eq("double / cavity").mean()),
                              "explicit certificates": explicit.groupby("period").size()}).reindex(PERIOD_ORDER)
wall_ins_explicit = det[det.wall.isin(["insulated", "uninsulated"])].groupby("period").wall.apply(lambda s: s.eq("insulated").mean()).reindex(PERIOD_ORDER)
wall_explicit["insulated among explicit types"] = wall_ins_explicit
wall_explicit.style.format({"ambiguous share": "{:.0%}", "double among explicit types": "{:.0%}", "insulated among explicit types": "{:.0%}",
                            "explicit certificates": "{:,.0f}"})

def archetype_r2(df, elem, bad):
    d = df.dropna(subset=[elem, "period"]).assign(b=lambda x: x[elem].isin(bad))
    pr = d[d.period.isin(ARCH)].groupby("period").agg(rate=("b", "mean"), n=("b", "size"))
    pr["arch"] = pr.index.map(ARCH)
    pr["arch_rate"] = pr.groupby("arch").apply(lambda g: (g.rate * g.n).sum() / g.n.sum(), include_groups=False).reindex(pr.arch).values
    w = pr.n / pr.n.sum(); mu = (w * pr.rate).sum()
    return 1 - (w * (pr.rate - pr.arch_rate) ** 2).sum() / (w * (pr.rate - mu) ** 2).sum()

arch_tbl = det.groupby("archetype").apply(q1_shares, include_groups=False)
display(arch_tbl[["n", "wall_uninsulated_low", "wall_uninsulated_high", "glass_single", "roof_uninsulated"]]
        .style.format("{:.0%}").format("{:,.0f}", subset=["n"]))
arch_r2 = {k: archetype_r2(det, e, b) for e, b, k in [("glass", ["single"], "glass_single"), ("roof", ["uninsulated"], "roof_uninsulated"),
                                                      ("wall", ["uninsulated"], "wall_uninsulated_low"), ("wall", ["uninsulated", "ambiguous"], "wall_uninsulated_high")]}
pd.Series(arch_r2, name="across-period variance explained by the 5 age groups").map("{:.0%}".format)

# %% [markdown]
# Within each archetype, how much do parishes differ? Same overdispersion test as 4b, with archetypes as the cells.

# %%
def within_arch(df, elem, bad, min_cell=20):
    d = df.dropna(subset=["code", elem, "archetype"]).assign(b=lambda x: x[elem].isin(bad))
    cell = d.groupby(["archetype", "code"]).b.agg(["mean", "size"]); cell = cell[cell["size"] >= min_cell]
    rows = {}
    for a, c in cell.groupby(level=0):
        p0 = (c["mean"] * c["size"]).sum() / c["size"].sum(); ev = (p0 * (1 - p0) / c["size"]).mean()
        rows[a] = {"parishes": len(c), "national": p0, "p10": c["mean"].quantile(.1), "p90": c["mean"].quantile(.9),
                   "overdispersion": c["mean"].var() / ev if ev > 0 else np.nan}
    return pd.DataFrame(rows).T
wa = {k: within_arch(det, e, b) for e, b, k in [("glass", ["single"], "glass_single"), ("roof", ["uninsulated"], "roof_uninsulated"),
                                                ("wall", ["uninsulated"], "wall_uninsulated_low")]}
pd.concat(wa, axis=1).style.format("{:.2f}")

# %% [markdown]
# ### 4f. Weighting by the real stock (BGRI 2021)
#
# Certificates over-represent some periods. Re-weight each parish's share to the census stock: share per BGRI
# construction band × the parish's buildings in that band. The band rate is the parish's own when it has at least 10
# certificates in that band, else the município's (also ≥ 10), else the distrito's. `*_stock_coverage` is the share of
# the parish's buildings whose band got a rate; the stock value is published only when it is at least 80% and the
# parish is shown for that element. **Caveat:** BGRI counts *buildings*, not dwellings, so a block of flats weighs the
# same as a house. Certificates "após 2021" are outside the census stock and drop out. "após 2006" is an open-ended
# SCE label (2006 to today): each such certificate is split over the bands 2001–2010 and 2011–2021, and the part
# after the census, pro rata to its município's certificates in 2006–2010, 2011–2013, 2014–2020 and "após 2021"
# (`pipeline/census.band_weights`); counts and rates below are weighted accordingly.

# %%
geo = bgri_parishes([RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"])
print(f"BGRI parishes {len(geo):,} · all in INE list: {set(geo.index) <= set(ine.code)} · INE not in BGRI: {len(set(ine.code) - set(geo.index))}")

from pipeline.census import band_weights
BW = band_weights(det)          # certificate × census band, weight w ("após 2006" split over bands)
print("certificates 'após 2006' split over bands:", BW[BW.row.isin(det.index[det.period.eq("após 2006")])].groupby("band").w.sum().round(0).to_dict())

def weighted(df, elem):
    """Rows of `df` with an element class and a parish, one per certificate × census band, with weight w."""
    d = df.dropna(subset=["code", elem]).drop(columns=["band"])
    return BW.merge(d, left_on="row", right_index=True)

def band_rates(df, elem, bad, min_band=10, by=("band",)):
    """Rate per parish × cell with fallback parish → município → distrito (each needs ≥ min_band certificates,
    counted with the band weights)."""
    d = weighted(df, elem).assign(b=lambda x: x[elem].isin(bad).astype(float), mun=lambda x: x.code.str[:4], dist=lambda x: x.code.str[:2])
    d["wb"] = d.w * d.b
    by = list(by)
    def rate(lvl):
        g = d.groupby([lvl] + by)[["wb", "w"]].sum()
        return (g.wb / g.w).where(g.w >= min_band)
    return {lvl: rate(lvl) for lvl in ["code", "mun", "dist"]}

def stock_weighted(df, elem, bad, min_band=10, weights=None):
    """weights: parish × band table of the stock (default: BGRI buildings, `geo[BANDS]`)."""
    r = band_rates(df, elem, bad, min_band)
    stock = (geo[BANDS] if weights is None else weights[BANDS]).stack().rename("bld"); stock.index.names = ["code", "band"]
    t = stock.to_frame()
    codes, bands = t.index.get_level_values(0), t.index.get_level_values(1)
    t["rate"] = r["code"].reindex(t.index).values
    for lvl, key in [("mun", codes.str[:4]), ("dist", codes.str[:2])]:
        t["rate"] = t.rate.fillna(pd.Series(r[lvl].reindex(pd.MultiIndex.from_arrays([key, bands])).values, index=t.index))
    has = t.rate.notna()
    val = (t.rate * t.bld)[has].groupby(level=0).sum() / t.bld[has].groupby(level=0).sum()
    covg = t.bld[has].groupby(level=0).sum() / t.bld.groupby(level=0).sum()
    return val, covg, t

sw, nat_stock_all = {}, {}
for key, elem, bad in [("glass_single", "glass", ["single"]), ("wall_uninsulated_high", "wall", ["uninsulated", "ambiguous"]), ("roof_uninsulated", "roof", ["uninsulated"])]:
    v, c, t = stock_weighted(det, elem, bad)
    sw[f"{key}_stock"], sw[f"{key}_stock_coverage"] = v, c
    has = t.rate.notna()
    nat_stock_all[key] = (t.rate * t.bld)[has].sum() / t.bld[has].sum()   # same weights as the parish sums
sw = pd.DataFrame(sw)
par = par.join(sw)
for key, e in [("glass_single", "glass"), ("wall_uninsulated_high", "wall"), ("roof_uninsulated", "roof")]:
    par[f"{key}_stock"] = par[f"{key}_stock"].where(par[f"{key}_stock_coverage"].ge(0.8) & par[f"show_{e}"].eq(True))
nat_stock = nat_stock_all["glass_single"]
cmp_ = par[par.show_glass.fillna(False)][["glass_single", "glass_single_stock"]].dropna()
print(f"single glazing: certificate share vs stock-weighted, Spearman {cmp_.corr('spearman').iloc[0,1]:.2f}; "
      f"median shift {(cmp_.glass_single_stock - cmp_.glass_single).median():+.1%} · parishes with a stock value {cmp_.shape[0]:,}")
print(f"national single glazing: certificates {nat['glass_single']:.0%} · stock-weighted (buildings) {nat_stock:.0%}")

# %% [markdown]
# **What the certificate → stock gap is made of.** The certificate share counts every certificate with windows,
# including homes built after the census; the stock value can't use those. So the gap splits into three parts: the
# **base** (certificates with a census band only), the **unit** (dwellings instead of buildings: each BGRI subsection's
# family dwellings are spread over its buildings' age bands) and what is left, the **period selection** of
# certificates.

# %%
from pipeline.census import dwellings_by_band
BGRI = [RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"]
dw_band = dwellings_by_band(BGRI)
_wg = BW.merge(det[det.glass.notna()][["glass"]], left_on="row", right_index=True)
cert_band = float((_wg.w * _wg.glass.eq("single")).sum() / _wg.w.sum())          # like-for-like certificate base (weighted)
_, _, t_dw = stock_weighted(det, "glass", ["single"], weights=dw_band)
has_dw = t_dw.rate.notna()
nat_stock_dw = (t_dw.rate * t_dw.bld)[has_dw].sum() / t_dw.bld[has_dw].sum()
decomp = pd.Series({"base: certificates with a census band": cert_band - nat.glass_single,
                    "period selection (to the dwelling-weighted stock)": nat_stock_dw - cert_band,
                    "unit: buildings instead of dwellings": nat_stock - nat_stock_dw})
print(f"single glazing: all certificates {nat.glass_single:.1%} · with a census band {cert_band:.1%} · "
      f"stock-weighted by dwellings {nat_stock_dw:.1%} · by buildings {nat_stock:.1%}")
assert abs(decomp.sum() - (nat_stock - nat.glass_single)) < 0.005
(decomp * 100).round(1).rename("points of the gap").to_frame()

# %% [markdown]
# **Raked to the stock by band and building type.** Certificates also over-represent flats (Fração) relative to the
# census, where most buildings are houses. Within each parish, iterative proportional fitting (IPF) adjusts the
# certificate counts in each band × type cell so that they match two census margins: buildings by band and buildings
# by size (1–2 dwellings ≈ Edifício, 3+ dwellings ≈ Fração). The raked share is Σ weight × cell rate / Σ weight, with
# cell rates falling back parish → município → distrito (≥ 10 certificates). The units are still buildings.

# %%
SIZE = {"Edifício": "N_EDIFICIOS_CLASS_CONST_1_OU_2_ALOJ", "Fração": "N_EDIFICIOS_CLASS_CONST_3_OU_MAIS_ALOJAMENTOS"}
from pipeline.census import attributes
size_m = attributes([RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"], list(SIZE.values()))

def raked(df, elem, bad, min_band=10, iters=50, tol=1e-6, rows_tbl=None, cols_tbl=None):
    """IPF of band × type cells to two parish margins. rows_tbl: parish × BANDS (default: census buildings by band);
    cols_tbl: parish × [Edifício, Fração] (default: buildings with 1–2 and with 3+ dwellings). Returns the raked share
    per parish, the national share, and the cells {code: (S, R)}: S the raked weights (band × type), R the cell rates."""
    d = df.dropna(subset=["code", elem]).query("Tipo_Edificio in ['Edifício', 'Fração']")
    r = band_rates(d, elem, bad, min_band, by=("band", "Tipo_Edificio"))
    seed = weighted(d, elem).groupby(["code", "band", "Tipo_Edificio"]).w.sum()
    rows_tbl = geo[BANDS] if rows_tbl is None else rows_tbl[BANDS]
    cols_tbl = size_m[list(SIZE.values())].set_axis(list(SIZE), axis=1) if cols_tbl is None else cols_tbl[list(SIZE)]
    out, w_all, cells = {}, [], {}
    for code in geo.index:
        rows = rows_tbl.loc[code].astype(float).values if code in rows_tbl.index else np.zeros(len(BANDS))
        cols = cols_tbl.loc[code].astype(float).values if code in cols_tbl.index else np.zeros(2)
        if rows.sum() == 0 or cols.sum() == 0:
            continue
        cols = cols * rows.sum() / cols.sum()
        S = np.array([[seed.get((code, b, t), 0) for t in SIZE] for b in BANDS], float) + 0.5
        S[rows == 0, :] = 0
        for _ in range(iters):
            S *= np.where(S.sum(1) > 0, rows / np.where(S.sum(1) > 0, S.sum(1), 1), 0)[:, None]
            S *= (cols / np.where(S.sum(0) > 0, S.sum(0), 1))[None, :]
            if np.abs(S.sum(1) - rows).max() < tol * max(rows.sum(), 1):
                break
        R = np.full(S.shape, np.nan)
        for i, b in enumerate(BANDS):
            for j, t in enumerate(SIZE):
                for lvl, key in [("code", code), ("mun", code[:4]), ("dist", code[:2])]:
                    v = r[lvl].get((key, b, t), np.nan)
                    if not np.isnan(v):
                        R[i, j] = v; break
        has = ~np.isnan(R) & (S > 0)
        cells[code] = (S, R)
        if S[has].sum() > 0:
            out[code] = (S[has] * R[has]).sum() / S[has].sum()
            w_all.append((S[has] * R[has]).sum()); w_all.append(-S[has].sum())
    num_, den_ = sum(x for x in w_all if x >= 0), -sum(x for x in w_all if x < 0)
    return pd.Series(out), num_ / den_, cells

par["glass_single_raked"], nat_raked, _ = raked(det, "glass", ["single"])
par["glass_single_raked"] = par.glass_single_raked.where(par.show_glass.eq(True))
print(f"national single glazing: certificates {nat.glass_single:.1%} · stock-weighted by band {nat_stock:.1%} · raked by band and building size {nat_raked:.1%}")

# %% [markdown]
# ### 4g. Homes, not certificates
#
# "X thousand homes have single glazing" is easier to grasp than a share of certificates. The unit is the **habitual
# residence** (BGRI `N_ALOJAMENTOS_FAM_CLASS_RHABITUAL`: classic family dwellings used as someone's usual home, 2021);
# vacant and second homes have nobody living in them.
# 1. Each BGRI subsection's habitual residences are spread over its buildings' age bands (`dwellings_by_band`, as for
#    the dwelling-weighted stock in 4f).
# 2. The band rates of 4f (parish → município → distrito, ≥ 10 certificates) are applied to them: the parish's share
#    weighted by homes lived in.
# 3. **Homes** = that share × the parish's habitual residences. A parish value is published under the rule of `*_stock`
#    (band coverage ≥ 80% and the parish shown for that element).
#
# Intervals. **Parish:** the empirical-Bayes 95% interval of the certificate share, moved by the stock adjustment
# (stock share − EB share), × homes; an approximation. **Município:** the Wilson interval of the município's
# certificate share, moved the same way. **National:** a cluster bootstrap of municípios (1,000 resamples): each
# resample sums the weak homes and the homes of the municípios drawn, and the ratio × all habitual residences is the
# national count.
#
# Census 2021 stock: homes built since are not counted. Windows (and roofs) are missing in many certificates, so each
# rate uses the certificates that record that element. Walls are given as a range, from walls recorded as uninsulated
# (`wall_uninsulated_low`) to walls not credited with insulation (`wall_uninsulated_high`).

# %%
dw_band_rh = dwellings_by_band(BGRI, col="N_ALOJAMENTOS_FAM_CLASS_RHABITUAL")
H = geo.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.astype(float)
print(f"habitual residences {H.sum():,.0f} · spread over an age band {dw_band_rh[BANDS].sum().sum():,.0f} "
      f"({dw_band_rh[BANDS].sum().sum() / H.sum():.2%}; the rest are in subsections without a building by age)")

# combined indicators as element columns, with the same definitions as q1_shares (among certificates with an element)
_w, _g, _r = det.wall, det.glass, det.roof
_rec, _orec = _w.notna() | _g.notna() | _r.notna(), _w.notna() | _r.notna()
_low = (_w == "uninsulated") | (_g == "single") | (_r == "uninsulated")
det["any_low"] = np.where(_rec, np.where(_low, "weak", "ok"), None)
det["any_high"] = np.where(_rec, np.where(_low | (_w == "ambiguous"), "weak", "ok"), None)
det["opaque_high"] = np.where(_orec, np.where(_w.isin(["uninsulated", "ambiguous"]) | (_r == "uninsulated"), "weak", "ok"), None)

HOMES = {  # key: (element column, classes counted, display flag of the element)
    "glass_single": ("glass", ["single"], "glass"),
    "wall_uninsulated_high": ("wall", ["uninsulated", "ambiguous"], "wall"),
    "wall_uninsulated_low": ("wall", ["uninsulated"], "wall"),
    "roof_uninsulated": ("roof", ["uninsulated"], "roof"),
    "any_weak_high": ("any_high", ["weak"], "any"),
    "any_weak_low": ("any_low", ["weak"], "any"),
}
mun_of = pd.Series(geo.index.str[:4], index=geo.index)
homes_nat, homes_mun, rh_share = {}, {}, {}
rng_h = np.random.default_rng(20261209)
for key, (elem, bad, e) in HOMES.items():
    v, c, _ = stock_weighted(det, elem, bad, weights=dw_band_rh)
    v, c = v.reindex(geo.index), c.reindex(geo.index)
    assert v.notna()[H > 0].all(), f"{key}: parishes with homes and no rate"
    cnt = v * H
    ok = c.ge(0.8) & par[f"show_{e}"].reindex(geo.index).eq(True)
    eb_, lo_, hi_ = (par[f"{key}_{x}"].reindex(geo.index) for x in ["eb", "lo", "hi"])
    par[f"homes_{key}"] = cnt.where(ok)
    par[f"homes_{key}_lo"] = ((v + (lo_ - eb_)).clip(0, 1) * H).where(ok)
    par[f"homes_{key}_hi"] = ((v + (hi_ - eb_)).clip(0, 1) * H).where(ok)
    X, D = cnt.groupby(mun_of).sum(), H.groupby(mun_of).sum()
    homes_mun[key] = (X / D, D)                              # município stock share and homes, for municipio_q1q2.csv
    pick = rng_h.integers(0, len(X), (1000, len(X)))         # cluster bootstrap: resample municípios
    boot = X.values[pick].sum(1) / D.values[pick].sum(1) * H.sum()
    homes_nat[key] = {"n": float(cnt.sum()), "lo": float(np.percentile(boot, 2.5)), "hi": float(np.percentile(boot, 97.5))}
    rh_share[key] = float(cnt.sum() / H.sum())
par["homes_rh"] = H
# checks: the national count is the sum of the parish counts, and national share × homes = national count
for key in HOMES:
    assert abs(rh_share[key] * H.sum() - homes_nat[key]["n"]) < 1
    assert homes_nat[key]["lo"] <= homes_nat[key]["n"] <= homes_nat[key]["hi"]
    pub = par[f"homes_{key}"].dropna()
    assert ((par.loc[pub.index, f"homes_{key}_lo"] <= pub + 1e-6) & (pub <= par.loc[pub.index, f"homes_{key}_hi"] + 1e-6)).all()
homes_tbl = pd.DataFrame({k: {"homes": v["n"], "lo": v["lo"], "hi": v["hi"], "share of homes": rh_share[k],
                              "certificate share": nat[k], "parishes published": int(par[f"homes_{k}"].notna().sum()),
                              "published parishes' share of homes": par.loc[par[f"homes_{k}"].notna(), "homes_rh"].sum() / H.sum()}
                          for k, v in homes_nat.items()}).T
homes_tbl.style.format({"homes": "{:,.0f}", "lo": "{:,.0f}", "hi": "{:,.0f}", "share of homes": "{:.1%}", "certificate share": "{:.1%}",
                        "published parishes' share of homes": "{:.0%}"}).set_caption(f"habitual residences, Censos 2021: {H.sum():,.0f}")

# %% [markdown]
# ### 4h. Houses or flats?
#
# Works on the walls and roof of a building with several homes need the condominium's agreement; windows are usually
# each owner's own decision. How much of the problem sits in such buildings?
#
# **What "Fração" means.** `Tipo_Edificio` is Edifício (a whole building certified) or Fração (a unit under horizontal
# property). A Fração is usually a flat, but a house can also be one. The file's `Nr de pisos` (floors) helps: a Fração
# in a building of 1–2 floors is "possibly a house under horizontal property". Two readings: **broad** (every Fração)
# and **strict** (a Fração in a building of 3 or more floors).

# %%
det["floors"] = pd.to_numeric(det["Nr de pisos"], errors="coerce")
fl = np.select([det.floors.isna() | det.floors.le(0), det.floors.le(2)], ["unknown", "1–2 floors"], "3+ floors")
display(pd.crosstab(det.Tipo_Edificio, fl, margins=True).style.format("{:,}").set_caption("certificates by type and floors"))
frac = det.Tipo_Edificio.eq("Fração")
frac_low = float((frac & det.floors.le(2)).sum() / (frac & det.floors.gt(0)).sum())
print(f"Fração: {frac.mean():.0%} of certificates; {frac_low:.0%} of those with floors recorded are in buildings of 1–2 floors "
      "(possibly a house under horizontal property)")
type_by_period = pd.crosstab(det.period, det.Tipo_Edificio, normalize="index").reindex(PERIOD_ORDER)
type_by_period.style.format("{:.0%}").set_caption("type of certificate by construction period")

# %% [markdown]
# **Certificate split.** For every weak element and the combined indicator, the share by type × age group (the
# regulation's groups of 4e), with Wilson 95% intervals. Three types: Edifício (a house, mostly), Fração (broad) and
# Fração in a building of 3+ floors (strict).

# %%
TYPES = {"house": det.Tipo_Edificio.eq("Edifício"), "flat_broad": frac, "flat_strict": frac & det.floors.ge(3)}
TYPE_IND = {"any_weak_high": ("any_high", ["weak"]), "glass_single": ("glass", ["single"]),
            "wall_uninsulated_high": ("wall", ["uninsulated", "ambiguous"]), "roof_uninsulated": ("roof", ["uninsulated"])}
ARCH_ORDER = sorted(det.archetype.dropna().unique())
tp_rows = []
for tname, tmask in TYPES.items():
    for ind_, (elem, bad) in TYPE_IND.items():
        d = det[tmask & det[elem].notna() & det.archetype.notna()]
        g = d.assign(b=d[elem].isin(bad)).groupby("archetype").b.agg(["sum", "size"]).reindex(ARCH_ORDER)
        lo_w, hi_w = wilson(g["sum"], g["size"])
        for a, r_, l_, h_ in zip(g.index, g.itertuples(), lo_w, hi_w):
            tp_rows.append({"archetype": a, "type": tname, "indicator": ind_, "n": int(r_.size), "share": r_.sum / r_.size, "lo": l_, "hi": h_})
type_period = pd.DataFrame(tp_rows)
type_period["flat_share"] = type_period.archetype.map(det[det.archetype.notna()].groupby("archetype").apply(lambda x: x.Tipo_Edificio.eq("Fração").mean(), include_groups=False))
type_period.pivot_table(index="archetype", columns=["indicator", "type"], values="share").style.format("{:.0%}")

# %% [markdown]
# **Stock split.** The raking of 4f, now with homes: within each parish, IPF fits the band × type cells to the habitual
# residences by age band (4g) and to the homes in buildings with 1–2 and with 3+ dwellings. The census counts
# *buildings* by size, not homes, so the homes in 3+ dwelling buildings are a range: classic family dwellings minus
# those in 1–2 dwelling buildings, which number between 1× and 2× `N_EDIFICIOS_CLASS_CONST_1_OU_2_ALOJ` (and at least
# 3 per building with 3+ dwellings). The share is applied to habitual residences, i.e. occupancy is assumed the same in
# both kinds of building. The cell rates are those of the raking (Edifício ≈ 1–2 dwellings, Fração ≈ 3+). The split is
# run at both ends of the range, for the combined indicator, for windows and for walls or roof.

# %%
bsz = attributes(BGRI, ["N_ALOJAMENTOS_FAM_CLASS_RHABITUAL", "N_ALOJAMENTOS_FAM_CLASS_VAGOS_OU_RESID_SECUNDARIA",
                        "N_EDIFICIOS_CLASS_CONST_1_OU_2_ALOJ", "N_EDIFICIOS_CLASS_CONST_3_OU_MAIS_ALOJAMENTOS"]).reindex(geo.index).fillna(0)
cls_dw = bsz.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL + bsz.N_ALOJAMENTOS_FAM_CLASS_VAGOS_OU_RESID_SECUNDARIA
b12, b3 = bsz.N_EDIFICIOS_CLASS_CONST_1_OU_2_ALOJ, bsz.N_EDIFICIOS_CLASS_CONST_3_OU_MAIS_ALOJAMENTOS
m_hi = (cls_dw - b12).clip(lower=0) / cls_dw.where(cls_dw > 0)
m_lo = np.minimum(np.maximum(cls_dw - 2 * b12, 3 * b3).clip(lower=0) / cls_dw.where(cls_dw > 0), m_hi)
multi_share = {"lo": float((m_lo * H).sum() / H.sum()), "hi": float((m_hi * H).sum() / H.sum())}
print(f"homes in buildings with 3+ dwellings: {multi_share['lo']:.1%} to {multi_share['hi']:.1%} of habitual residences "
      f"({multi_share['lo'] * H.sum():,.0f} to {multi_share['hi'] * H.sum():,.0f})")

SPLIT = {"any_weak_high": ("any_high", ["weak"]), "glass_single": ("glass", ["single"]), "opaque_high": ("opaque_high", ["weak"])}
split_nat, split_par = {}, {}
for key, (elem, bad) in SPLIT.items():
    for bound, m in [("lo", m_lo), ("hi", m_hi)]:
        cols_ = pd.DataFrame({"Edifício": (1 - m).fillna(0), "Fração": m.fillna(0)})
        _, _, cells = raked(det, elem, bad, rows_tbl=dw_band_rh, cols_tbl=cols_)
        pm = {}
        for code, (S, R) in cells.items():
            has = ~np.isnan(R) & (S > 0)
            pm[code] = ((S[:, 1] * np.nan_to_num(R[:, 1]))[has[:, 1]].sum(), (S * np.nan_to_num(R))[has].sum())
        pm = pd.DataFrame(pm, index=["multi", "all"]).T
        split_par[(key, bound)] = pm.multi / pm["all"].where(pm["all"] > 0)
        split_nat[(key, bound)] = float(pm.multi.sum() / pm["all"].sum())
split_tbl = pd.DataFrame({k: {b: split_nat[(k, b)] for b in ["lo", "hi"]} for k in SPLIT}).T
display(split_tbl.style.format("{:.1%}").set_caption("share of the homes with each problem that are in buildings with 3+ dwellings"))
# The two ends of the range: the larger the 3+ dwelling stock, the larger the share
for k in SPLIT:
    assert split_nat[(k, "lo")] <= split_nat[(k, "hi")] + 1e-9, k
s_lo = np.minimum(split_par[("any_weak_high", "lo")], split_par[("any_weak_high", "hi")]).reindex(geo.index)
s_hi = np.maximum(split_par[("any_weak_high", "lo")], split_par[("any_weak_high", "hi")]).reindex(geo.index)
pub = par["homes_any_weak_high"].notna()
par["share_weak_multi_lo"], par["share_weak_multi_hi"] = s_lo.where(pub), s_hi.where(pub)
par["homes_any_weak_multi_lo"] = (s_lo * par.homes_any_weak_high).where(pub)
par["homes_any_weak_multi_hi"] = (s_hi * par.homes_any_weak_high).where(pub)
weak_multi = {b: split_nat[("any_weak_high", b)] * homes_nat["any_weak_high"]["n"] for b in ["lo", "hi"]}
print(f"of ≈{homes_nat['any_weak_high']['n']:,.0f} homes with a weak element, {split_nat[('any_weak_high', 'lo')]:.0%}–"
      f"{split_nat[('any_weak_high', 'hi')]:.0%} ({weak_multi['lo']:,.0f}–{weak_multi['hi']:,.0f}) are in buildings with 3+ dwellings; "
      f"windows {split_nat[('glass_single', 'lo')]:.0%}–{split_nat[('glass_single', 'hi')]:.0%}, "
      f"walls or roof {split_nat[('opaque_high', 'lo')]:.0%}–{split_nat[('opaque_high', 'hi')]:.0%}")
par.loc[pub & par.n_any.ge(100), ["name", "mun_name", "homes_any_weak_high", "share_weak_multi_lo", "share_weak_multi_hi"]].sort_values(
    "share_weak_multi_lo", ascending=False).head(12).style.format({"homes_any_weak_high": "{:,.0f}", "share_weak_multi_lo": "{:.0%}", "share_weak_multi_hi": "{:.0%}"})

# %% [markdown]
# ### Q2 findings (computed)

# %%
wb = pd.crosstab(det.period, det.wall_build, normalize="index")["double / cavity"]
pg = per.glass_single
print("\n".join([
    f"- Age explains most, not all: the parish's mix of construction periods explains {r2['glass_single']:.0%} of between-parish variation in "
    f"single glazing and {r2['roof_uninsulated']:.0%} for roofs. Within a single period, parishes vary "
    f"{pd.concat(wp, axis=1).xs('overdispersion', axis=1, level=1)[['glass_single','roof_uninsulated']].loc[['≤1945','1946–1960','1961–1970','1971–1980','1981–1990','1991–1995','1996–2000','2001–2005']].min().min():.1f}–"
    f"{pd.concat(wp, axis=1).xs('overdispersion', axis=1, level=1)[['glass_single','roof_uninsulated']].loc[['≤1945','1946–1960','1961–1970','1971–1980','1981–1990','1991–1995','1996–2000','2001–2005']].max().max():.1f}× "
    f"more than sampling noise would give.",
    f"- Old stock upgraded (pre-1961): {coh_nat['old_upgraded_glass']:.0%} multiple glazing, {coh_nat['old_upgraded_wall']:.0%} insulated walls, "
    f"{coh_nat['old_upgraded_roof']:.0%} insulated roofs.",
    f"- New stock still poor (post-1990): {coh_nat['new_poor_glass']:.0%} single glazing, {coh_nat['new_poor_wall']:.0%} uninsulated walls (explicit classes only), "
    f"{coh_nat['new_poor_roof']:.0%} uninsulated roofs.",
    f"- Age groups set by the thermal regulation (before 1961, 1961–90, 1991–2005, 2006–13, 2014 on) explain {arch_r2['glass_single']:.0%} of the "
    f"across-period variation in single glazing and {arch_r2['roof_uninsulated']:.0%} for roofs (walls: {arch_r2['wall_uninsulated_high']:.0%}, "
    "but the wall labels are split by age, so that is circular).",
    f"- Insulated walls among explicit wall types: {wall_ins_explicit.loc['1981–1990']:.0%} in 1981–90, {wall_ins_explicit.loc['1991–1995']:.0%} in 1991–95, "
    f"{wall_ins_explicit.loc['1996–2000']:.0%} in 1996–2000, {wall_ins_explicit.loc['2001–2005']:.0%} in 2001–05: the first regulation (1991) is a break; "
    f"single glazing changes inside 1991–2005 too ({pg.loc['1991–1995']:.0%} in 1991–95, {pg.loc['2001–2005']:.0%} in 2001–05). "
    f"Default-type walls are {wall_explicit.loc[['1961–1970','1971–1980','1981–1990','1991–1995','1996–2000','2001–2005'], 'ambiguous share'].min():.0%}–"
    f"{wall_explicit.loc[['1961–1970','1971–1980','1981–1990','1991–1995','1996–2000','2001–2005'], 'ambiguous share'].max():.0%} of walls in 1961–2005.",
    f"- Old-stock upgrade shares rest on the certificates that record the element: {cohort_cov.loc['old_upgraded_glass', 'recorded (share of cohort)']:.0%} of "
    "pre-1961 certificates have windows, so the 'multiple glazing' share is an upper bound.",
    f"- Stock weighting (BGRI buildings by band) raises national single glazing from {cert_band:.0%} (certificates with a census band; "
    f"{nat.glass_single:.0%} with post-2021 homes) to {nat_stock:.0%}; weighting by dwellings gives {nat_stock_dw:.0%}, and raking by band and "
    f"building size {nat_raked:.0%}. Almost all of the gap is period selection, not the building/dwelling unit.",
    f"- After shrinkage, {int((shr['glass_single'].resid_lo > 0).sum())} parishes are clearly worse than their age predicts for glazing and "
    f"{int((shr['glass_single'].resid_hi < 0).sum())} clearly better (95% intervals; about {round(0.025 * len(shr['glass_single']))} per side would by chance). "
    f"With building type and a município level on the logit scale, two parishes with the same age and type mix differ by a median odds ratio of "
    f"{lgt['glass_single'].attrs['mor_between']:.2f} for single glazing ({lgt['glass_single'].attrs['mor_within']:.2f} within one município); "
    f"{int((lgt['glass_single'].effect_lo > 0).sum())} parishes are clearly worse and {int((lgt['glass_single'].effect_hi < 0).sum())} clearly better "
    f"(intervals with {lgt['glass_single'].attrs['coverage_sim']:.0%} simulated coverage).",
]))

# %% [markdown]
# ## 5. Write the data contract
#
# - `parishes.topo.json`: 2013 parishes, EPSG:3763 (Madeira reprojected), simplified with mapshaper.
# - `parish_q1q2.csv`: one row per parish, every indicator with its `n_*` and `show_*`, the shrunk values
#   (`*_eb`, `*_lo`, `*_hi`, `show_*_eb`), stock-weighted and raked values.
# - `municipio_q1q2.csv`: município values from *all* certificates of the município (matched to a parish or not).
# - `figures/q1_distrito.csv` (with a Portugal row), `figures/q2_period.csv`, `figures/q2_archetype.csv`,
#   `figures/q2_within_period.csv`, `figures/q2_parish_period_glass.csv`, `figures/q2_wall_explicit.csv`,
#   `figures/q2_cohort_coverage.csv`: slices for specific figures.
# - `figures/sensitivity.csv`: this notebook's rows of the shared sensitivity log.
# - `facts.json`: numbers quoted in text. `manifest.json`: this notebook's entry (inputs, outputs, build id).

# %%
for k in ["glass_single", "roof_uninsulated", "wall_uninsulated_low", "wall_uninsulated_high"]:
    par[f"{k}_expected"] = adj[k].exp; par[f"{k}_resid"] = adj[k].resid
for k, v in shr.items():
    for c in ["resid_eb", "resid_lo", "resid_hi"]:
        par[f"{k}_{c}"] = v[c]
    par[f"n_{k}_resid"] = v.n                                   # certificates with a construction period
    par[f"show_{k}_resid_eb"] = par[f"n_{k}_resid"].fillna(0) >= MIN_N_EB
for k, v in lgt.items():
    for c in ["effect_pp", "effect_lo", "effect_hi"]:
        par[f"{k}_age_{c}"] = v[c]
for k, v in coh.items():
    par[k] = v.share.where(v.n >= MIN_N); par[f"n_{k}"] = v.n; par[f"k_{k}"] = (v.share * v.n).round()   # counts unmasked, for pooling
par = par.join(geo[["N_INDIVIDUOS", "N_ALOJAMENTOS_FAMILIARES"]].rename(columns=str.lower))
par.index.name = "code"
out = par.drop(columns=["mun_name"]).reset_index()
ncols = [c for c in out if c.startswith("n_") or c.startswith("k_") or c == "n"]
hcols = [c for c in out if c.startswith("homes_")]           # counts of homes (blank where the parish isn't published)
out[hcols] = out[hcols].round().astype("Int64")
num = out.select_dtypes("float").columns.difference(ncols + hcols)
out[num] = out[num].round(4)
for c in ncols:
    out[c] = out[c].fillna(0).astype(int)
for c in [c for c in out if c.startswith("show_")]:
    out[c] = out[c].fillna(False).astype(bool)

# checks before writing
assert out.code.is_unique and len(out) == len(ine)
shares = [c for c in num if "_resid" not in c and "_age_effect" not in c and not c.startswith("n_")]
assert ((out[shares] >= 0) & (out[shares] <= 1) | out[shares].isna()).all().all()
for k in lgt:                                   # age effects in percentage points, with lo ≤ effect ≤ hi
    e_, lo_, hi_ = (out[f"{k}_age_effect_{c}"] for c in ["pp", "lo", "hi"])
    assert e_.dropna().between(-100, 100).all() and ((lo_ <= e_ + 1e-6) & (e_ <= hi_ + 1e-6) | e_.isna()).all()
for e in ["wall", "glass", "roof", "any"]:
    assert not out.loc[out[f"show_{e}"], f"n_{e}"].lt(MIN_N).any()
for ind, n in EB_IND.items():
    assert not out.loc[out[f"show_{ind}_eb"], n].lt(MIN_N_EB).any() and out.loc[out[f"show_{ind}_eb"], f"{ind}_eb"].notna().all()
    assert (out[f"{ind}_lo"].fillna(0) <= out[f"{ind}_eb"].fillna(0) + 1e-9).all() and (out[f"{ind}_eb"].fillna(0) <= out[f"{ind}_hi"].fillna(0) + 1e-9).all()
out.to_csv(OUT / "parish_q1q2.csv", index=False)

# município values from every certificate of the município (matched to a parish or not)
mun_tbl = det.groupby("mun_code").apply(q1_shares, include_groups=False)
mun_tbl.index.name = "mun_code"
mun_out = mun_tbl[[*EB_IND, *{v for v in EB_IND.values()}]].round(4)
for c in set(EB_IND.values()):
    mun_out[c] = mun_out[c].astype(int)
# município "compared with age": observed minus what the national period rates predict, from all its certificates
def mun_resid(df, elem, bad):
    d = df.dropna(subset=[elem, "period"]).assign(bad=lambda x: x[elem].isin(bad))
    d = d.assign(exp=d.period.map(d.groupby("period").bad.mean()))
    g = d.groupby("mun_code")[["bad", "exp"]].mean()
    return g.bad - g.exp
for elem, bad, key in [("glass", ["single"], "glass_single"), ("roof", ["uninsulated"], "roof_uninsulated"),
                       ("wall", ["uninsulated", "ambiguous"], "wall_uninsulated_high")]:
    mun_out[f"{key}_resid"] = mun_resid(det, elem, bad).reindex(mun_out.index).round(4)
# homes (4g): the município's stock share × its habitual residences, with the Wilson interval of its certificate share
# moved by the stock adjustment
for key in HOMES:
    sm, D = (x.reindex(mun_out.index) for x in homes_mun[key])
    p_, n_ = mun_tbl[key].reindex(mun_out.index), mun_tbl[EB_IND[key]].reindex(mun_out.index)
    wl, wh = wilson((p_ * n_).round(), n_)
    mun_out[f"homes_{key}"] = (sm * D).round().astype("Int64")
    mun_out[f"homes_{key}_lo"] = ((sm + (wl - p_)).clip(0, 1) * D).round().astype("Int64")
    mun_out[f"homes_{key}_hi"] = ((sm + (wh - p_)).clip(0, 1) * D).round().astype("Int64")
    assert abs(mun_out[f"homes_{key}"].sum() - homes_nat[key]["n"]) < len(mun_out), f"{key}: município counts don't add up"
mun_out["homes_rh"] = H.groupby(mun_of).sum().reindex(mun_out.index).round().astype("Int64")
mun_out.reset_index().to_csv(OUT / "municipio_q1q2.csv", index=False)

mun = ine.drop_duplicates("mun_code").set_index("mun_code").mun_name
g = geo[["geometry"]].copy(); g["geometry"] = g.geometry.simplify(150, preserve_topology=True)
g = g.join(par[["name"]]); g["mun"] = g.index.str[:4].map(mun); g["dist"] = g.index.str[:2]
(ROOT / "data/interim").mkdir(parents=True, exist_ok=True)
g.reset_index().to_file(ROOT / "data/interim/parishes.geojson", driver="GeoJSON")
import subprocess, os, shutil
npx = shutil.which("npx", path=os.path.expanduser("~/.local/lib/nodejs/current/bin") + os.pathsep + os.environ["PATH"])
subprocess.run([npx, "mapshaper", "data/interim/parishes.geojson", "-clean", "-simplify", "12%", "keep-shapes",
                "-o", "site/static/data/parishes.topo.json", "format=topojson", "quantization=1e5"], cwd=ROOT, check=True,
               env={**os.environ, "PATH": os.path.dirname(npx) + os.pathsep + os.environ["PATH"]})

nat_tbl = pd.concat({"Portugal": nat, **{d: r for d, r in dist.iterrows()}}, axis=1).T
nat_tbl.index.name = "area"; nat_tbl.round(4).to_csv(OUT / "figures/q1_distrito.csv")
per.round(4).rename_axis("period").to_csv(OUT / "figures/q2_period.csv")
pd.concat(wp, names=["indicator"]).round(4).reset_index().to_csv(OUT / "figures/q2_within_period.csv", index=False)
arch_tbl.round(4).rename_axis("archetype").to_csv(OUT / "figures/q2_archetype.csv")
cells = within_period(det, "glass", ["single"])[1].reset_index().rename(columns={"mean": "share", "size": "n"})
cells.round(4).to_csv(OUT / "figures/q2_parish_period_glass.csv", index=False)
wall_explicit.round(4).rename_axis("period").to_csv(OUT / "figures/q2_wall_explicit.csv")
co.join(mixw, on="period").round(4).reset_index().to_csv(OUT / "figures/q1_wall_default_evidence.csv", index=False)
cohort_cov.round(4).rename_axis("cohort").to_csv(OUT / "figures/q2_cohort_coverage.csv")
type_period.round(4).to_csv(OUT / "figures/q2_type_period.csv", index=False)

# sensitivity log (method choices and what they do to the national value and the parish ranking)
g_ = det[det.glass.notna()]
area_w = g_.single_glass_area_share.mean(); any_single = (g_.single_glass_area_share > 0).mean()
shown_g = par[par.show_glass.eq(True)]
sens_rows = [
    {"indicator": "walls", "choice": "not credited with insulation (default type = uninsulated, as in the certificate)", "value": "default", "metric": "share",
     "result": nat.wall_uninsulated_high, "rho_vs_default": 1.0},
    {"indicator": "walls", "choice": "recorded explicitly as uninsulated (default type = insulated)", "value": "", "metric": "share", "result": nat.wall_uninsulated_low,
     "rho_vs_default": rho(par.wall_uninsulated_high[par.show_wall.eq(True)], par.wall_uninsulated_low[par.show_wall.eq(True)])},
    {"indicator": "walls", "choice": "explicit classes only", "value": "", "metric": "share", "result": nat.wall_uninsulated_known,
     "rho_vs_default": rho(par.wall_uninsulated_high[par.show_wall.eq(True)], par.wall_uninsulated_known[par.show_wall.eq(True)])},
    {"indicator": "walls", "choice": "physically uninsulated, period bracket: low (default type uninsulated before 1991 only)", "value": "", "metric": "share",
     "result": bracket["lo"], "rho_vs_default": np.nan},
    {"indicator": "walls", "choice": "physically uninsulated, period bracket: high (default type uninsulated before 2006)", "value": "", "metric": "share",
     "result": bracket["hi"], "rho_vs_default": np.nan},
    {"indicator": "single glazing", "choice": "dominant class (certificates with windows)", "value": "default", "metric": "share", "result": nat.glass_single, "rho_vs_default": 1.0},
    {"indicator": "single glazing", "choice": "area-weighted share", "value": "", "metric": "share", "result": area_w, "rho_vs_default": np.nan},
    {"indicator": "single glazing", "choice": "any single-glazed window", "value": "", "metric": "share", "result": any_single, "rho_vs_default": np.nan},
    {"indicator": "single glazing", "choice": "missing windows imputed by parish × period", "value": "", "metric": "share", "result": nat_imputed,
     "rho_vs_default": rho(shown_g.glass_single, shown_g.glass_single_imputed)},
    {"indicator": "single glazing", "choice": "stock-weighted (BGRI buildings by band)", "value": "", "metric": "share", "result": nat_stock,
     "rho_vs_default": rho(shown_g.glass_single, shown_g.glass_single_stock)},
    {"indicator": "single glazing", "choice": "certificates with a census band (like-for-like base)", "value": "", "metric": "share", "result": cert_band, "rho_vs_default": np.nan},
    {"indicator": "single glazing", "choice": "stock-weighted (BGRI dwellings by band, subsection allocation)", "value": "", "metric": "share", "result": nat_stock_dw, "rho_vs_default": np.nan},
    {"indicator": "single glazing", "choice": "raked to BGRI band × building size", "value": "", "metric": "share", "result": nat_raked,
     "rho_vs_default": rho(shown_g.glass_single, shown_g.glass_single_raked)},
    {"indicator": "single glazing", "choice": "shrunk toward município (EB)", "value": "", "metric": "share", "result": nat.glass_single,
     "rho_vs_default": rho(shown_g.glass_single, shown_g.glass_single_eb)},
] + [{"indicator": "single glazing", "choice": "display floor (parishes shown)", "value": str(m), "metric": "count", "result": int((par.n_glass.fillna(0) >= m).sum()), "rho_vs_default": np.nan}
     for m in (15, 30, 60)] + [
    {"indicator": "single glazing", "choice": "EB shown from MIN_N_EB = 15 vs raw from 30: parishes gained", "value": "15 vs 30", "metric": "count",
     "result": int(par.show_glass_single_eb.sum() - par.show_glass.eq(True).sum()), "rho_vs_default": np.nan}]
log_sensitivity(OUT / "figures/sensitivity.csv", "q1_q2", sens_rows)

# by construction period, for the text: single glazing before 1981 (range of the periods) and after 2006 (pooled)
PRE1981 = ["≤1945", "1946–1960", "1961–1970", "1971–1980"]
POST2006 = ["após 2006", "2006–2010", "2011–2013", "2014–2020", "após 2021"]
post2006 = det.loc[det.period.isin(POST2006) & det.glass.notna(), "glass"].eq("single").mean()
# roofs: the three Alentejo distritos lead the mainland (the claim in the roofs map title)
ALENTEJO = {"PORTALEGRE", "ÉVORA", "EVORA", "BEJA"}
top3 = set(dist.drop(index=["FUNCHAL"], errors="ignore").roof_uninsulated.nlargest(3).index.str.upper())
assert len(top3 & ALENTEJO) == 3, f"roofs: top three mainland distritos are {top3}, not the Alentejo"
_r = det[det.Distrito.str.upper().isin(ALENTEJO) & det.roof.notna()]
roof_alentejo = _r.roof.eq("uninsulated").mean()

facts = {
    "certificates": int(len(det)), "parishes": int(len(ine)), "parishes_matched_share": round(float(det.code.notna().mean()), 4),
    "wall_uninsulated_low": round(float(nat.wall_uninsulated_low), 4), "wall_uninsulated_high": round(float(nat.wall_uninsulated_high), 4),
    "glass_single": round(float(nat.glass_single), 4), "roof_uninsulated": round(float(nat.roof_uninsulated), 4),
    "glass_single_stock_weighted": round(float(nat_stock), 4),
    "glass_single_with_band": round(float(cert_band), 4), "glass_single_stock_dwellings": round(float(nat_stock_dw), 4),
    "any_weak_low": round(float(nat.any_weak_low), 4), "any_weak_high": round(float(nat.any_weak_high), 4),
    "cohorts_national": {k: round(float(v), 4) for k, v in coh_nat.items()},
    "archetype_r2": {k: round(float(v), 3) for k, v in arch_r2.items()},
    "coverage_wall": round(float(cov.wall), 4), "coverage_glass": round(float(cov.glass), 4), "coverage_roof": round(float(cov.roof), 4),
    "period_mix_r2": {k: round(float(v), 3) for k, v in r2.items()}, "min_n": MIN_N, "min_n_eb": MIN_N_EB,
    "glass_single_imputed": round(float(nat_imputed), 4), "glass_single_raked": round(float(nat_raked), 4),
    "element_rho_min": round(float(min(agree_pairs)), 2), "element_rho_max": round(float(max(agree_pairs)), 2),
    "old_glass_recorded": round(float(cohort_cov.loc["old_upgraded_glass", "recorded (share of cohort)"]), 4),
    "old_roof_recorded": round(float(cohort_cov.loc["old_upgraded_roof", "recorded (share of cohort)"]), 4),
    "glass_single_pre1981_min": round(float(per.loc[PRE1981, "glass_single"].min()), 4),
    "glass_single_pre1981_max": round(float(per.loc[PRE1981, "glass_single"].max()), 4),
    "glass_single_post2006": round(float(post2006), 4),
    "roof_uninsulated_alentejo": round(float(roof_alentejo), 4),
    # "compared with age" maps: share of mapped parishes whose 95% interval is wholly above / below zero
    **{f"resid_{d}_{k}": round(float(((out[f"{k}_resid_lo"] > 0) if d == "above" else (out[f"{k}_resid_hi"] < 0))[out[f"show_{k}_resid_eb"]].mean()), 4)
       for k in ["glass_single", "roof_uninsulated", "wall_uninsulated_high"] for d in ["above", "below"]},
    # walls: the certificate's reading and its two parts, and what the walls physically are (section 3b)
    "wall_default": round(float(nat.wall_ambiguous), 4),
    "wall_physical_lo": round(bracket["lo"], 4), "wall_physical_hi": round(bracket["hi"], 4),
    "wall_default_roof_like_min": round(float(mixw.iloc[:, 1].min()), 2), "wall_default_roof_like_max": round(float(mixw.iloc[:, 1].max()), 2),
    "madeira_wall_default": round(float(mad.wall_ambiguous), 4), "madeira_wall_uninsulated_high": round(float(mad.wall_uninsulated_high), 4),
    "madeira_wall_explicit_uninsulated_1961_2005": round(madeira_un, 4),
    "wall_label_contradictions": int(contra.sum()), "wall_label_contradictions_share": round(float(contra.mean()), 4),
    "glass_coverage_2016_17": round(float(vint.loc["2016–17", "describe windows"]), 4),
    "glass_coverage_later_min": round(float(vint.drop(index="2016–17")["describe windows"].min()), 4),
    # homes, not certificates (4g): habitual residences (Censos 2021) with each problem; _mn in millions, for text
    "homes_rh_nat": int(H.sum()),
    **{f"homes_{k}_nat{s_}": int(round(v[x], -3)) for k, v in homes_nat.items() for x, s_ in [("n", ""), ("lo", "_lo"), ("hi", "_hi")]},
    **{f"homes_{k}{s_}_mn": round(v[x] / 1e6, 2) for k, v in homes_nat.items() for x, s_ in [("n", ""), ("lo", "_lo"), ("hi", "_hi")]},
    **{f"homes_{k}_share": round(v, 4) for k, v in rh_share.items()},
    # houses or flats (4h)
    "fracao_share": round(float(frac.mean()), 4), "fracao_low_floors": round(frac_low, 4),
    "fracao_share_1981_1990": round(float(type_by_period.loc["1981–1990", "Fração"]), 4),
    "fracao_share_pre1961_min": round(float(type_by_period.loc[["≤1945", "1946–1960"], "Fração"].min()), 4),
    "fracao_share_pre1961_max": round(float(type_by_period.loc[["≤1945", "1946–1960"], "Fração"].max()), 4),
    "multi_homes_lo": round(multi_share["lo"], 4), "multi_homes_hi": round(multi_share["hi"], 4),
    **{f"multi_{k}_{b}": round(split_nat[(k, b)], 4) for k in SPLIT for b in ["lo", "hi"]},
    "homes_any_weak_multi_lo_mn": round(weak_multi["lo"] / 1e6, 2), "homes_any_weak_multi_hi_mn": round(weak_multi["hi"] / 1e6, 2),
    "built": NOW(), "build_id": BUILD_ID, "notebook": "notebooks/q1_q2_insulation.ipynb",
}
json.dump(facts, open(OUT / "facts.json", "w"), indent=1, ensure_ascii=False)
update_manifest(ROOT, OUT, "q1_q2_insulation", inputs=[SCE / f for f in ["Residenciais - Delhalhe.csv", "Residenciais - Envolventes Paredes.csv",
                "Residenciais - Envolventes Coberturas.csv", "Residenciais - Envidraçados.csv"]] + [RAW / "ine/ind_0011500.json"] + [RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"],
                outputs=[f for f in written(OUT, ROOT / "data/interim/parishes.geojson") if f.name != "manifest.json"])
sorted((p.relative_to(OUT).as_posix(), f"{p.stat().st_size/1e6:.2f} MB") for p in OUT.rglob("*") if p.is_file())

# %% [markdown]
# ## 6. Figures: first look at how they would appear on the site
#
# Static previews with the provisional identity (`pipeline/viz.py`): the site's figure frame, fonts, colours and map
# conventions, without interaction (no hover, no switchers, no language toggle). Portuguese, desktop width (760 px).
# Each figure has a short note on what it answers and where it falls short, to decide which forms to keep.

# %%
from importlib import reload
import pipeline.viz as V
reload(V)
SRC = "Fonte: ADENE, SCE, certificados energéticos válidos (fev. 2026); INE, freguesias 2013."
SRC_BGRI = "Fonte: ADENE, SCE, certificados energéticos válidos (fev. 2026); INE, Censos 2021 (BGRI)."
G = g[["geometry"]]                       # parish polygons, EPSG:3763 (Madeira reprojected), simplified 150 m
MAINLAND = G[~G.index.str[:2].isin(["31", "32"])]
DIST_NAME = {"AVEIRO": "Aveiro", "BEJA": "Beja", "BRAGA": "Braga", "BRAGANCA": "Bragança", "C BRANCO": "Castelo Branco",
             "COIMBRA": "Coimbra", "EVORA": "Évora", "FARO": "Faro", "GUARDA": "Guarda", "LEIRIA": "Leiria", "LISBOA": "Lisboa",
             "PORTALEGRE": "Portalegre", "PORTO": "Porto", "SANTAREM": "Santarém", "SETUBAL": "Setúbal",
             "VIANA DO CASTELO": "Viana do Castelo", "VILA REAL": "Vila Real", "VISEU": "Viseu", "FUNCHAL": "Madeira"}
short = lambda p: {"após 2021": "2021+", "após 2006": "2006+"}.get(p, p.replace("–19", "–").replace("–20", "–") if p[:2] in ("19", "20") else p)

# %% [markdown]
# ### Q1-A · Map with insets, one element
# **Answers** "where", parish by parish. **Works:** national pattern at a glance; Lisboa, Porto and Madeira readable in
# fixed insets; thin parishes hatched, never blank. **Weak:** large rural parishes dominate the eye. On the site, a
# switcher would change the element (walls low/high, glazing, roofs, combined).

# %%
fr = V.Frame("Quase metade das casas certificadas com janelas registadas tem vidro simples",
             "Parte dos certificados de cada freguesia cuja janela predominante tem vidro simples, entre os que têm janelas registadas.",
             SRC, body_h=V.map_height(G, 470), legend=V.ramp_legend())
V.choropleth(fr, G, par.glass_single, par.show_glass);

# %% [markdown]
# ### Q1-B · Small multiples: the three elements and the combined indicator
# **Answers** "is it the same places for every element?" and shows the "or" indicator next to its parts. **Works:** one
# scale, direct comparison. **Weak:** no insets, so cities disappear; maps are small (on mobile they would stack).

# %%
w = (760 - 3 * 16) / 4
fr = V.Frame("Paredes, janelas e coberturas desenham mapas parecidos",
             "Parte dos certificados com cada elemento sem isolamento ou com vidro simples, por freguesia. Paredes: sem isolamento "
             "considerado no certificado (inclui o tipo de parede por defeito). Combinado: pelo menos um dos três.",
             SRC, body_h=V.map_height(G, w) + 20, legend=V.ramp_legend())
for i, (col, show, lab) in enumerate([("wall_uninsulated_high", "show_wall", "Paredes"), ("glass_single", "show_glass", "Vidro simples"),
                                      ("roof_uninsulated", "show_roof", "Coberturas"), ("any_weak_high", "show_any", "Combinado")]):
    x = i * (w + 16)
    fr.text(x, fr.top + 12, lab, fontproperties=V.F["sans_m"], fontsize=V.SIZE["label"], color=V.INK)
    V.choropleth(fr, G, par[col], par[show], x=x, y=20, w=w, insets=False, lw=0.05)

# %% [markdown]
# ### Q1-C · Circles weighted by dwellings
# **Answers** "where are most affected homes", correcting the area bias of Q1-A. **Works:** Lisboa, Porto, Setúbal and
# the coast regain their weight. **Weak:** circles overlap in dense areas; individual parishes hard to read; thin
# parishes are omitted rather than hatched.

# %%
h = V.map_height(G, 470)
fr = V.Frame("Pesado pelo número de casas, o litoral ganha peso",
             "Um círculo por freguesia, com área proporcional aos alojamentos familiares (Censos 2021); cor pela parte com vidro simples.",
             SRC_BGRI, body_h=h, legend=V.ramp_legend(hatch_label=None))
ax = fr.ax(0, 0, 470, h)
closed = MAINLAND.assign(geometry=MAINLAND.buffer(120))   # close slivers left by simplification
closed.dissolve().buffer(-120).plot(ax=ax, color=V.NODATA, linewidth=0)
closed.dissolve(MAINLAND.index.str[:2]).buffer(-120).boundary.plot(ax=ax, color=V.BORDER, linewidth=0.8)
d = par.loc[MAINLAND.index]; ok = d.show_glass.fillna(False).astype(bool)
c = MAINLAND.centroid[ok]; dd = d[ok]
size = dd.n_alojamentos_familiares / par.n_alojamentos_familiares.max() * 700
o = size.sort_values(ascending=False).index
ax.scatter(c[o].x, c[o].y, s=size[o], c=[V.classify(v, V.BREAKS, V.WINTER) for v in dd.loc[o, "glass_single"]],
           edgecolors=V.PAPER, linewidths=0.3)
x0, y0, x1, y1 = MAINLAND.total_bounds; ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.set_axis_off()

# %% [markdown]
# ### Q1-D · District dot plot, walls as a range
# **Answers** the regional summary, all three elements at once, with the wall ambiguity shown instead of hidden.
# **Works:** compact, exact, survives mobile; introduces the element colours (walls, windows, roofs). **Weak:** districts
# are administrative units; Madeira's wall range is narrow because its certifiers rarely use the ambiguous class.

# %%
dd = dist.copy(); dd.loc["Portugal"] = nat; dd["label"] = [DIST_NAME.get(i, i) for i in dd.index]
dd = dd.sort_values("glass_single")
rows = len(dd); body = rows * 20 + 30
fr = V.Frame("O interior sul lidera nos três elementos; a Madeira no vidro simples",
             "Por distrito. Paredes: a barra vai das paredes registadas como sem isolamento ao total sem isolamento considerado no "
             "certificado (inclui o tipo de parede por defeito).",
             SRC, body_h=body,
             legend=V.key_legend([("bar", V.ELEMENT["wall"], "Paredes sem isolamento"), ("dot", V.ELEMENT["glass"], "Vidro simples"),
                                  ("dot", V.ELEMENT["roof"], "Coberturas sem isolamento")]))
ax = fr.ax(120, 0, 760 - 140, body - 24)
yy = np.arange(rows)
ax.hlines(yy, dd.wall_uninsulated_low, dd.wall_uninsulated_high, color=V.ELEMENT["wall"], lw=3.2, alpha=0.8, capstyle="round")
ax.scatter(dd.roof_uninsulated, yy, s=34, color=V.ELEMENT["roof"], edgecolors=V.PAPER, linewidths=1.2, zorder=3)
ax.scatter(dd.glass_single, yy, s=34, color=V.ELEMENT["glass"], edgecolors=V.PAPER, linewidths=1.2, zorder=3)
ax.set_yticks(yy, dd.label); ax.set_xlim(0, 1); ax.set_ylim(-0.7, rows - 0.3)
ax.set_xticks([0, .2, .4, .6, .8, 1], [V.pct(v) for v in [0, .2, .4, .6, .8, 1]])
V.style_axis(ax, xgrid=True, ygrid=False); ax.spines["bottom"].set_visible(False)
ax.get_yticklabels()[list(dd.index).index("Portugal")].set_fontproperties(V.F["sans_b"])

# %% [markdown]
# ### Q2-A · Profile by construction period
# **Answers** "how strong is the age effect?", the national baseline. **Works:** the 1996–2005 drop in single glazing
# and the 2006+ drop in roofs are unmistakable; walls shown as a band. **Weak:** "após 2006" (open-ended SCE label) is
# left out; the wall band is wide because SCE wall classes encode age.

# %%
pp = per.drop(index="após 2006")
x = np.arange(len(pp))
fr = V.Frame("A grande viragem acontece entre 1996 e 2005",
             "Parte dos certificados com cada problema, por período de construção. Paredes: faixa entre as paredes registadas como "
             "sem isolamento e o total sem isolamento considerado no certificado.",
             SRC, body_h=300)
ax = fr.ax(40, 0, 690, 270)
ax.fill_between(x, pp.wall_uninsulated_low, pp.wall_uninsulated_high, color=V.ELEMENT["wall"], alpha=0.16, lw=0)
for col in ["wall_uninsulated_low", "wall_uninsulated_high"]:
    ax.plot(x, pp[col], color=V.ELEMENT["wall"], lw=0.8, alpha=0.6)
for col, el in [("glass_single", "glass"), ("roof_uninsulated", "roof")]:
    ax.plot(x, pp[col], color=V.ELEMENT[el], lw=2, marker="o", ms=3.5)
lab = dict(fontproperties=V.F["sans_m"], fontsize=V.SIZE["label"], color=V.INK)
ax.text(x[list(pp.index).index("1996–2000")] + 0.15, pp.glass_single["1996–2000"], "Vidro simples", va="center", **lab)
ax.text(x[list(pp.index).index("2006–2010")] + 0.15, pp.roof_uninsulated["2006–2010"], "Coberturas", va="center", **lab)
ax.text(0.05, (pp.wall_uninsulated_low.iloc[0] + pp.wall_uninsulated_high.iloc[0]) / 2 + 0.07, "Paredes", **lab)
ax.set_xticks(x, [short(p) for p in pp.index]); ax.set_ylim(0, 1); ax.set_xlim(-0.4, len(x) - 0.6)
ax.set_yticks([0, .25, .5, .75, 1], [V.pct(v) for v in [0, .25, .5, .75, 1]])
V.style_axis(ax)

# %% [markdown]
# ### Q2-B · Within-period strip plot
# **Answers** the literal Q2 question: within each period, how much do parishes differ? **Works:** every parish-period
# is a dot; the bar (10th–90th percentile) and the national tick show spread against baseline. **Weak:** dense; needs a
# sentence of explanation.

# %%
keep = [p for p in PERIOD_ORDER if p != "após 2006"]
cl = cells[cells.period.isin(keep)].copy()
xi = {p: i for i, p in enumerate(keep)}
import zlib
jit = cl.code.map(lambda s: zlib.crc32(s.encode()) % 1000 / 1000 - 0.5)  # deterministic jitter (codes can contain letters)
cl["x"] = cl.period.map(xi) + jit * 0.6
wpg = wp["glass_single"].loc[keep]
fr = V.Frame("Dentro do mesmo período, as freguesias diferem muito",
             "Vidro simples por freguesia, em cada período de construção (freguesias com pelo menos 20 certificados nesse período). "
             "Barra: do 10.º ao 90.º percentil; traço: valor nacional.", SRC, body_h=300)
ax = fr.ax(40, 0, 690, 270)
ax.scatter(cl.x, cl.share, s=3, color=V.WINTER[2], alpha=0.35, lw=0)
for p, r in wpg.iterrows():
    ax.vlines(xi[p], r.p10, r.p90, color=V.INK, lw=1.6)
    ax.hlines(r.national, xi[p] - 0.3, xi[p] + 0.3, color=V.INK, lw=2.2)
ax.set_xticks(range(len(keep)), [short(p) for p in keep]); ax.set_ylim(0, 1); ax.set_xlim(-0.6, len(keep) - 0.4)
ax.set_yticks([0, .25, .5, .75, 1], [V.pct(v) for v in [0, .25, .5, .75, 1]])
V.style_axis(ax)

# %% [markdown]
# ### Q2-C · Observed against expected from building age
# **Answers** "where has old housing been upgraded, and where is newer housing still poor?" in one chart. **Works:** the
# diagonal is "as age predicts"; distance from it is the story. **Weak:** a scatter asks more of general readers and
# needs annotation.

# %%
sc = par[par.show_glass.fillna(False) & par.glass_single_expected.notna()].copy()
big = sc[sc.n_glass >= 100].sort_values("glass_single_resid")
labs = []
for code, r in pd.concat([big.head(10), big.tail(10).iloc[::-1]]).iterrows():
    side = np.sign(r.glass_single_resid)
    if sum(np.sign(l.glass_single_resid) == side for _, l in labs) >= 3: continue
    if any(abs(l.glass_single_expected - r.glass_single_expected) < 0.1 and abs(l.glass_single - r.glass_single) < 0.05 for _, l in labs): continue
    labs.append((code, r))
fr = V.Frame("Há freguesias muito melhores, e piores, do que a idade das casas prevê",
             "Vidro simples observado contra o esperado pela mistura de períodos de construção de cada freguesia. "
             "Área do círculo proporcional aos certificados.", SRC, body_h=500,
             legend=V.ramp_legend(V.DIVERGING, ["", "−25", "−15", "−5", "+5", "+15", "+25", "p.p."], hatch_label=None))
ax = fr.ax(50, 0, 440, 440)
ax.plot([0, 1], [0, 1], color=V.AXIS, lw=1)
ax.scatter(sc.glass_single_expected, sc.glass_single, s=np.sqrt(sc.n_glass) * 0.9,
           c=[V.classify(v, V.DBREAKS, V.DIVERGING) for v in sc.glass_single_resid], edgecolors=V.PAPER, linewidths=0.3)
for code, r in labs:
    ax.annotate(r["name"], (r.glass_single_expected, r.glass_single), xytext=(6, 0), textcoords="offset points", va="center",
                fontproperties=V.F["sans"], fontsize=V.SIZE["small"], color=V.INK)
ax.text(0.98, 0.04, "melhor do que a idade prevê", ha="right", fontproperties=V.F["sans"], fontsize=V.SIZE["small"], color=V.INK2)
ax.text(0.02, 0.95, "pior do que a idade prevê", ha="left", fontproperties=V.F["sans"], fontsize=V.SIZE["small"], color=V.INK2)
ticks = [0, .25, .5, .75, 1]
ax.set_xticks(ticks, [V.pct(v) for v in ticks]); ax.set_yticks(ticks, [V.pct(v) for v in ticks])
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xlabel("Esperado pela idade"); ax.set_ylabel("Observado")
V.style_axis(ax, xgrid=True)

# %% [markdown]
# ### Q2-D · Map of the age-adjusted difference
# **Answers** "where is it not just age?", Q2's map. **Works:** neutral middle (±5 p.p. = as expected) so only real
# departures stand out. **Weak:** a residual is abstract; it needs Q2-C or a worked example beside it; the diverging
# palette is a second colour family to learn (teal = better than expected, purple = worse).

# %%
fr = V.Frame("Descontada a idade, o problema concentra-se em zonas específicas",
             "Diferença entre o vidro simples observado e o esperado pela idade das casas, em pontos percentuais. "
             "Verde: melhor do que a idade prevê; roxo: pior.",
             SRC, body_h=V.map_height(G, 470),
             legend=V.ramp_legend(V.DIVERGING, ["", "−25", "−15", "−5", "+5", "+15", "+25", "p.p."]))
V.choropleth(fr, G, par.glass_single_resid, par.show_glass, breaks=V.DBREAKS, colors=V.DIVERGING);

# %% [markdown]
# ### Q2-E · Do the age groups hold? Wall construction by period
# **Answers** how wall construction changes across the regulation's age groups (double walls only take over from
# 2006–10). **Weak:** depends on SCE wall labels; the default type mixes "single or double" in one class.

# %%
wbp = pd.crosstab(det.period, det.wall_build, normalize="index").reindex(PERIOD_ORDER).drop(index="após 2006")
cats = [("double / cavity", V.ELEMENT["wall"], "Parede dupla"), ("masonry (stone, earth, solid brick)", "#f47230", "Alvenaria (pedra, terra, tijolo maciço)"),
        ("single, other", "#b9b9b2", "Parede simples"), ("single or double (ambiguous)", "#dcdcd5", "Simples ou dupla (ambígua)")]
fr = V.Frame("Nos certificados de 1981–2005, a maioria das paredes não diz se é simples ou dupla",
             "Parede predominante por período de construção, parte dos certificados com paredes registadas. "
             "Faixas de fundo: os grupos de idade das regras térmicas.", SRC, body_h=300,
             legend=V.key_legend([("bar", c, l) for _, c, l in cats]))
ax = fr.ax(40, 20, 690, 250)
x = np.arange(len(wbp)); bottom = np.zeros(len(wbp))
for key, col, _ in cats:
    v = wbp[key].values; ax.bar(x, v, bottom=bottom, color=col, width=0.72, edgecolor=V.PAPER, linewidth=1); bottom += v
# wbp drops "após 2006": ≤1945, 1946–60 | 1961–70, 1971–80, 1981–90 | 1991–95, 1996–2000, 2001–05 | 2006–10, 2011–13 | 2014–20, 2021+
spans = [("Antes de 1961", 0, 1), ("1961–1990", 2, 4), ("RCCTE 1990", 5, 7), ("RCCTE 2006", 8, 9), ("REH", 10, len(x) - 1)]
for i, (name, a, b) in enumerate(spans):
    fr.text(40 + (a - (-0.6)) / (len(x) - 0.4 + 0.6) * 690, fr.top + 12, name, fontproperties=V.F["sans_m"], fontsize=V.SIZE["small"], color=V.INK)
    if i: ax.axvline(a - 0.5, color=V.INK2, lw=0.8)
ax.set_xticks(x, [short(p) for p in wbp.index]); ax.set_ylim(0, 1); ax.set_xlim(-0.6, len(x) - 0.4)
ax.set_yticks([0, .5, 1], ["0%", "50%", "100%"]); V.style_axis(ax, ygrid=False)

# %% [markdown]
# ### Q2-F · Old stock upgraded, new stock still poor
# **Answers** the two halves of Q2 ("where has old housing been upgraded, where is newer housing still poor?") as
# national figures by element. **Works:** six numbers, readable in seconds; element colours as in Q1-D. **Weak:**
# national only; the parish versions (in `parish_q1q2.csv`) would need maps.

# %%
groups = [("Casas anteriores a 1961 já melhoradas", [("old_upgraded_glass", "glass", "Vidro duplo ou triplo"),
                                                     ("old_upgraded_wall", "wall", "Paredes com isolamento"),
                                                     ("old_upgraded_roof", "roof", "Coberturas com isolamento")]),
          ("Casas posteriores a 1990 ainda fracas", [("new_poor_glass", "glass", "Vidro simples"),
                                                     ("new_poor_wall", "wall", "Paredes sem isolamento"),
                                                     ("new_poor_roof", "roof", "Coberturas sem isolamento")])]
fr = V.Frame("Poucas casas antigas foram melhoradas; muitas recentes nasceram fracas",
             "Parte dos certificados de cada grupo. Paredes: apenas categorias explícitas (sem a categoria ambígua).", SRC, body_h=200)
for gi, (gname, items) in enumerate(groups):
    x0 = gi * 390
    fr.text(x0, fr.top + 12, gname, fontproperties=V.F["sans_m"], fontsize=V.SIZE["label"], color=V.INK)
    ax = fr.ax(x0 + 150, 26, 210, 150)
    vals = [coh_nat[k] for k, _, _ in items][::-1]
    ax.barh(range(3), vals, height=0.55, color=[V.ELEMENT[e] for _, e, _ in items][::-1])
    for i, v in enumerate(vals):
        ax.text(v + 0.02, i, V.pct(v), va="center", fontproperties=V.F["sans_m"], fontsize=V.SIZE["label"], color=V.INK)
    ax.set_yticks(range(3), [l for _, _, l in items][::-1]); ax.set_xlim(0, 1); ax.set_xticks([])
    V.style_axis(ax, ygrid=False); ax.spines["bottom"].set_visible(False)
