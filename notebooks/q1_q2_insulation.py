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
# Where has old housing been upgraded, and where is newer housing still poor? Tests the archetype bands (pre-1960
# masonry, 1960–80 concrete frame, 1980–2006 cavity wall). BGRI 2021 construction bands weight by the real stock.
#
# Inputs: ADENE SCE characteristics (valid residential certificates, Feb 2026 release), INE 0011500 (2013 parish list),
# BGRI 2021 (stock by construction band, parish geometry). Outputs go to `site/static/data/` (the data contract).
#
# Diagnostic plots here are for checking only; the published figures are built in the site, not here.

# %%
import sys, json, hashlib, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from pipeline.parishes import ine_parishes, build_crosswalk
from pipeline.envelope import certificate_flags
from pipeline.census import parishes as bgri_parishes, PERIODS, PERIOD_ORDER, BANDS

RAW = ROOT / "data/raw"
SCE = RAW / "sce/caracteristicas/Características_Edificios_Portugal"
OUT = ROOT / "site/static/data"; (OUT / "figures").mkdir(parents=True, exist_ok=True)
MIN_N = 30          # minimum certificates (per element) before a parish value is shown
pd.set_option("display.width", 160, "display.max_columns", 30)
plt.rcParams.update({"figure.dpi": 90, "axes.spines.top": False, "axes.spines.right": False})

# %% [markdown]
# ## 1. Certificates and their parish
#
# Free-text `Freguesia_Fiscal` → INE 2013 parish code (`pipeline/parishes.py`: exact, union component, multi-parish
# list, prefix, fuzzy). Azores parishes are dropped from the lookup (no Azores in SCE; this also resolves the Lagoa and
# Calheta name clashes).

# %%
det = pd.read_csv(SCE / "Residenciais - Delhalhe.csv", dtype=str)
det = det.rename(columns={"Det_ID_Certificado": "id", "Período_Construcao_Geral": "period_raw",
                          "Zona Climática de Inverno": "zone_winter", "Zona Climática de Verão": "zone_summer"})
pairs = det[["Distrito", "Concelho", "Freguesia_Fiscal"]].value_counts(dropna=False).rename("n").reset_index()
ine = ine_parishes(RAW / "ine/ind_0011500.json")
cw = build_crosswalk(pairs, ine).merge(pairs, on=["Distrito", "Concelho", "Freguesia_Fiscal"])
det = det.merge(cw[["Distrito", "Concelho", "Freguesia_Fiscal", "code", "match"]],
                on=["Distrito", "Concelho", "Freguesia_Fiscal"], how="left")
det["period"] = det.period_raw.map({k: v[0] for k, v in PERIODS.items()})
det["band"] = det.period_raw.map({k: v[1] for k, v in PERIODS.items()})
det["madeira"] = det.Distrito.eq("FUNCHAL")

match = (det.groupby("match").size() / len(det)).rename("share").to_frame()
match["certificates"] = det.groupby("match").size()
print(f"{len(det):,} certificates · matched {det.code.notna().mean():.1%} · parishes reached {det.code.nunique():,} of {len(ine):,}")
assert det.code.dropna().str[:4].groupby(det.Concelho).nunique().max() == 1, "a concelho maps to two municípios"
match.style.format({"share": "{:.2%}", "certificates": "{:,}"})

# %%
print("Largest unmatched names (left out of parish figures; they stay in national figures):")
cw[cw.code.isna()].sort_values("n", ascending=False).head(10)[["Concelho", "Freguesia_Fiscal", "n"]]

# %% [markdown]
# ## 2. Envelope flags per certificate
#
# One class per certificate and element: the class covering the largest area (ties go to the worse class).
# Walls: insulated / uninsulated / **ambiguous** ("Parede simples ou duplas rebocadas (posterior a 1960)", which
# doesn't say). Roofs: insulated / uninsulated. Glazing: single / multiple (double + triple) / other.

# %%
flags = certificate_flags(SCE, det.id)
det = det.join(flags, on="id")
cov = pd.Series({e: det[e].notna().mean() for e in ["wall", "glass", "roof"]}, name="coverage")
print(cov.map("{:.1%}".format).to_string())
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
# Walls are reported as a **range**: lower bound counts the ambiguous class as insulated, upper bound as uninsulated.
# A third reading drops ambiguous certificates from the denominator ("known walls only").
#
# **Combined ("or") indicator**, `any_weak_low` / `any_weak_high`: share of certificates with at least one weak element
# (uninsulated wall, single glazing or uninsulated roof) among certificates with at least one element recorded. It can
# only see elements that were recorded, so it is a lower bound where windows or roofs are missing; it is published with
# `glass_coverage` and `roof_coverage` beside it.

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
# ### Does missing window data bias single glazing?
#
# 23% of certificates have no window rows, and that gap is concentrated in old buildings. Within each construction
# period, compare certificates with and without window rows on the wall indicator (low reading). If the no-window
# group has worse walls, the single-glazing share is likely understated where coverage is low.

# %%
det["has_glass"] = det.glass.notna()
bias = det.groupby(["period", "has_glass"]).wall.apply(lambda s: (s == "uninsulated").mean()).unstack().reindex(PERIOD_ORDER)
bias.columns = ["no window rows", "with window rows"]
bias["coverage"] = det.groupby("period").has_glass.mean().reindex(PERIOD_ORDER)
bias.style.format("{:.0%}")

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
print(f"parishes: {len(par):,} · shown walls {par.show_wall.sum():,} · glazing {par.show_glass.sum():,} · roofs {par.show_roof.sum():,} · combined {par.show_any.sum():,}")
par[[c for c in par if c.startswith("show_")]].fillna(False).mean().map("{:.0%}".format)

# %%
fig, ax = plt.subplots(1, 5, figsize=(16, 2.6), sharey=False)
for a, col, show, lab in zip(ax, ["wall_uninsulated_low", "wall_uninsulated_high", "glass_single", "roof_uninsulated", "any_weak_low"],
                             ["wall", "wall", "glass", "roof", "any"],
                             ["walls, low bound", "walls, high bound", "single glazing", "roof uninsulated", "any weak element (low)"]):
    s = par.loc[par[f"show_{show}"].fillna(False), col]
    a.hist(s, bins=40, color="#7094ba"); a.set_title(f"{lab} (n={len(s):,})", fontsize=9); a.set_xlim(0, 1)
fig.suptitle("Diagnostic: distribution of parish shares (shown parishes only)", fontsize=10, x=0.01, ha="left"); plt.tight_layout()

# %% [markdown]
# Worst parishes by single glazing (shown parishes only), with their wall and roof values for context.

# %%
cols = ["name", "mun_name", "n_glass", "glass_single", "wall_uninsulated_low", "wall_uninsulated_high", "roof_uninsulated"]
par[par.show_glass.fillna(False)].sort_values("glass_single", ascending=False)[cols].head(20).style.format(
    {"glass_single": "{:.0%}", "wall_uninsulated_low": "{:.0%}", "wall_uninsulated_high": "{:.0%}", "roof_uninsulated": "{:.0%}", "n_glass": "{:,.0f}"})

# %% [markdown]
# How much do the three elements agree? (Spearman correlation across shown parishes.)

# %%
both = par[par.show_glass.fillna(False) & par.show_roof.fillna(False)]
both[["wall_uninsulated_low", "wall_uninsulated_high", "wall_uninsulated_known", "glass_single", "roof_uninsulated"]].corr("spearman").round(2)

# %% [markdown]
# ### Q1 findings (computed)

# %%
b = bias.loc[["1961–1970", "1971–1980", "1981–1990", "1991–1995", "1996–2000", "2001–2005"]]
mad = dist.loc["FUNCHAL"]; mainland_amb = det.loc[~det.madeira, "wall"].eq("ambiguous").sum() / det.loc[~det.madeira, "wall"].notna().sum()
print("\n".join([
    f"- Single glazing: {nat.glass_single:.0%} of certificates with windows ({nat.n_glass:,.0f}; window coverage {nat.glass_coverage:.0%}).",
    f"- Uninsulated roof: {nat.roof_uninsulated:.0%} of certificates with a roof ({nat.n_roof:,.0f}; roof coverage {nat.roof_coverage:.0%}).",
    f"- Uninsulated walls: {nat.wall_uninsulated_low:.0%} to {nat.wall_uninsulated_high:.0%}; {nat.wall_ambiguous:.0%} of certificates have the ambiguous class as main wall.",
    f"- At least one weak element (or): {nat.any_weak_low:.0%} to {nat.any_weak_high:.0%} of certificates.",
    f"- Missing windows are not neutral: in 1961–2005, certificates without window rows have uninsulated walls "
    f"{b['no window rows'].min():.0%}–{b['no window rows'].max():.0%} vs {b['with window rows'].min():.0%}–{b['with window rows'].max():.0%} with windows. "
    f"Single glazing is likely understated where window coverage is low.",
    f"- Madeira records walls differently: ambiguous class {mad.wall_ambiguous:.0%} of certificates vs {mainland_amb:.0%} on the mainland, "
    f"so wall comparisons between Madeira and the mainland reflect classification practice as well as buildings.",
    f"- Parishes with a value (≥{MIN_N} certificates): walls {par.show_wall.sum():,}, glazing {par.show_glass.sum():,}, roofs {par.show_roof.sum():,}, combined {par.show_any.sum():,} of {len(par):,}.",
]))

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

OLD_P = ["≤1918", "1919–1945", "1946–1960"]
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
for k in ["old_upgraded_glass", "old_upgraded_wall", "new_poor_glass", "new_poor_roof"]:
    top = coh[k][coh[k].n >= MIN_N].join(par[["name", "mun_name"]]).sort_values("share", ascending=False).head(8)
    display(top.style.format({"share": "{:.0%}"}).set_caption(k))

# %% [markdown]
# ### 4e. Do the archetype bands hold?
#
# The study assumes three archetypes: **pre-1960 masonry**, **1960–80 concrete frame**, **1980–2006 cavity wall**, plus
# post-2006. Two tests:
# 1. **Construction type by period**: if the archetypes are right, single walls and masonry types should dominate
#    before 1960, and double (cavity) walls should take over from the 1980s.
# 2. **Steps at the boundaries**: insulation shares should change *between* archetypes and stay roughly flat *within*
#    them. Measured as the share of the across-period variance (certificate-weighted) that the archetype grouping
#    explains, per element. Close to 100% = the bands capture the age effect; low = the real breaks fall elsewhere.
#
# SCE periods map onto the archetypes as: ≤1918, 1919–45, 1946–60 → masonry; 1961–70, 1971–80 → concrete frame;
# 1981–90, 1991–95, 1996–2000, 2001–05 → cavity wall; "após 2006", 2006–10, 2011–13, 2014–20, "após 2021" → post-2006.

# %%
ARCH = {**dict.fromkeys(["≤1918", "1919–1945", "1946–1960"], "1 masonry (≤1960)"),
        **dict.fromkeys(["1961–1970", "1971–1980"], "2 concrete frame (1961–80)"),
        **dict.fromkeys(["1981–1990", "1991–1995", "1996–2000", "2001–2005"], "3 cavity wall (1981–2005)"),
        **dict.fromkeys(["após 2006", "2006–2010", "2011–2013", "2014–2020", "após 2021"], "4 post-2006")}
det["archetype"] = det.period.map(ARCH)

sol = det.wall_solution.fillna("")
det["wall_build"] = np.select(
    [sol.str.contains("pedra|cantaria|taipa|adobe|tijolo maciço", regex=True), sol.str.startswith("Parede dupla"),
     sol.str.startswith("Parede simples ou duplas"), sol.str.startswith("Parede simples")],
    ["masonry (stone, earth, solid brick)", "double / cavity", "single or double (ambiguous)", "single, other"], default=None)
display(pd.crosstab(det.period, det.wall_build, normalize="index").reindex(PERIOD_ORDER).style.format("{:.0%}")
        .set_caption("Main wall construction by period (share of certificates with walls)"))

def archetype_r2(df, elem, bad):
    d = df.dropna(subset=[elem, "period"]).assign(b=lambda x: x[elem].isin(bad))
    pr = d.groupby("period").agg(rate=("b", "mean"), n=("b", "size"))
    pr["arch"] = pr.index.map(ARCH)
    pr["arch_rate"] = pr.groupby("arch").apply(lambda g: (g.rate * g.n).sum() / g.n.sum(), include_groups=False).reindex(pr.arch).values
    w = pr.n / pr.n.sum(); mu = (w * pr.rate).sum()
    return 1 - (w * (pr.rate - pr.arch_rate) ** 2).sum() / (w * (pr.rate - mu) ** 2).sum()

arch_tbl = det.groupby("archetype").apply(q1_shares, include_groups=False)
display(arch_tbl[["n", "wall_uninsulated_low", "wall_uninsulated_high", "glass_single", "roof_uninsulated"]]
        .style.format("{:.0%}").format("{:,.0f}", subset=["n"]))
arch_r2 = {k: archetype_r2(det, e, b) for e, b, k in [("glass", ["single"], "glass_single"), ("roof", ["uninsulated"], "roof_uninsulated"),
                                                      ("wall", ["uninsulated"], "wall_uninsulated_low"), ("wall", ["uninsulated", "ambiguous"], "wall_uninsulated_high")]}
pd.Series(arch_r2, name="across-period variance explained by the 4 archetypes").map("{:.0%}".format)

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
# construction band (parish rate, falling back to the município rate when the parish has fewer than 10 certificates
# in that band) × the parish's buildings in that band. **Caveat:** BGRI counts *buildings*, not dwellings, so a block of
# flats weighs the same as a house. Certificates "após 2021" are outside the census stock and drop out. "após 2006"
# is assigned to the 2001–2010 band, although part of it is later.

# %%
geo = bgri_parishes([RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"])
print(f"BGRI parishes {len(geo):,} · all in INE list: {set(geo.index) <= set(ine.code)} · INE not in BGRI: {len(set(ine.code) - set(geo.index))}")

def stock_weighted(df, elem, bad, min_band=10):
    d = df.dropna(subset=["code", elem, "band"]).assign(b=lambda x: x[elem].isin(bad), mun=lambda x: x.code.str[:4])
    pb = d.groupby(["code", "band"]).b.agg(["mean", "size"])
    mb = d.groupby(["mun", "band"]).b.mean()
    stock = geo[BANDS].stack().rename("bld"); stock.index.names = ["code", "band"]
    t = stock.to_frame().join(pb, how="left")
    t["mun"] = t.index.get_level_values(0).str[:4]
    t["rate"] = np.where(t["size"].fillna(0) >= min_band, t["mean"],
                         [mb.get((m, b), np.nan) for m, b in zip(t.mun, t.index.get_level_values(1))])
    t = t.dropna(subset=["rate"])
    return (t.rate * t.bld).groupby(level=0).sum() / t.bld.groupby(level=0).sum()

sw = pd.DataFrame({"glass_single_stock": stock_weighted(det, "glass", ["single"]),
                   "wall_uninsulated_low_stock": stock_weighted(det, "wall", ["uninsulated"]),
                   "roof_uninsulated_stock": stock_weighted(det, "roof", ["uninsulated"])})
par = par.join(sw)
cmp_ = par[par.show_glass.fillna(False)][["glass_single", "glass_single_stock"]].dropna()
print(f"single glazing: certificate share vs stock-weighted, Spearman {cmp_.corr('spearman').iloc[0,1]:.2f}; "
      f"median shift {(cmp_.glass_single_stock - cmp_.glass_single).median():+.1%}")
nat_stock = (sw.glass_single_stock * geo.N_EDIFICIOS_CLASSICOS).sum() / geo.N_EDIFICIOS_CLASSICOS[sw.glass_single_stock.notna()].sum()
print(f"national single glazing: certificates {nat['glass_single']:.0%} · stock-weighted (buildings) {nat_stock:.0%}")

# %% [markdown]
# ### Q2 findings (computed)

# %%
wb = pd.crosstab(det.period, det.wall_build, normalize="index")["double / cavity"]
pg = per.glass_single
print("\n".join([
    f"- Age explains most, not all: the parish's mix of construction periods explains {r2['glass_single']:.0%} of between-parish variation in "
    f"single glazing and {r2['roof_uninsulated']:.0%} for roofs. Within a single period, parishes vary "
    f"{pd.concat(wp, axis=1).xs('overdispersion', axis=1, level=1)[['glass_single','roof_uninsulated']].loc[['1919–1945','1946–1960','1961–1970','1971–1980','1981–1990','1991–1995','1996–2000','2001–2005']].min().min():.1f}–"
    f"{pd.concat(wp, axis=1).xs('overdispersion', axis=1, level=1)[['glass_single','roof_uninsulated']].loc[['1919–1945','1946–1960','1961–1970','1971–1980','1981–1990','1991–1995','1996–2000','2001–2005']].max().max():.1f}× "
    f"more than sampling noise would give.",
    f"- Old stock upgraded (pre-1961): {coh_nat['old_upgraded_glass']:.0%} multiple glazing, {coh_nat['old_upgraded_wall']:.0%} insulated walls, "
    f"{coh_nat['old_upgraded_roof']:.0%} insulated roofs.",
    f"- New stock still poor (post-1990): {coh_nat['new_poor_glass']:.0%} single glazing, {coh_nat['new_poor_wall']:.0%} uninsulated walls (explicit classes only), "
    f"{coh_nat['new_poor_roof']:.0%} uninsulated roofs.",
    f"- Archetypes: the four bands explain {arch_r2['glass_single']:.0%} of the across-period variation in single glazing and {arch_r2['roof_uninsulated']:.0%} for roofs "
    f"(walls: {arch_r2['wall_uninsulated_low']:.0%}, but the wall classes are defined by age, so that is circular).",
    f"- The 1981–2005 'cavity wall' band is not supported by SCE: double walls are {wb.loc['1981–1990']:.0%} (1981–90) to {wb.loc['2001–2005']:.0%} (2001–05) "
    f"of certificates and only become the majority in 2006–10 ({wb.loc['2006–2010']:.0%}). Single glazing also breaks inside the band: "
    f"{pg.loc['1991–1995']:.0%} in 1991–95, {pg.loc['1996–2000']:.0%} in 1996–2000, {pg.loc['2001–2005']:.0%} in 2001–05.",
    f"- Stock weighting (BGRI buildings) raises national single glazing from {nat.glass_single:.0%} (certificates) to {nat_stock:.0%}.",
]))

# %% [markdown]
# ## 5. Write the data contract
#
# - `parishes.topo.json`: 2013 parishes, EPSG:3763 (Madeira reprojected), simplified with mapshaper.
# - `parish_q1q2.csv`: one row per parish, every indicator with its `n_*` and `show_*`.
# - `figures/q1_distrito.csv` (with a Portugal row), `figures/q2_period.csv`, `figures/q2_archetype.csv`,
#   `figures/q2_within_period.csv`, `figures/q2_parish_period_glass.csv`: slices for specific figures.
# - `facts.json`: numbers quoted in text. `manifest.json`: data version.

# %%
for k in ["glass_single", "roof_uninsulated", "wall_uninsulated_low", "wall_uninsulated_high"]:
    par[f"{k}_expected"] = adj[k].exp; par[f"{k}_resid"] = adj[k].resid
for k, v in coh.items():
    par[k] = v.share.where(v.n >= MIN_N); par[f"n_{k}"] = v.n
par = par.join(geo[["N_INDIVIDUOS", "N_ALOJAMENTOS_FAMILIARES"]].rename(columns=str.lower))
par.index.name = "code"
out = par.drop(columns=["mun_name"]).reset_index()
ncols = [c for c in out if c.startswith("n_") or c == "n"]
num = out.select_dtypes("float").columns.difference(ncols)
out[num] = out[num].round(4)
for c in ncols:
    out[c] = out[c].fillna(0).astype(int)
for c in [c for c in out if c.startswith("show_")]:
    out[c] = out[c].fillna(False).astype(bool)

# checks before writing
assert out.code.is_unique and len(out) == len(ine)
shares = [c for c in num if not c.endswith("_resid") and not c.startswith("n_")]
assert ((out[shares] >= 0) & (out[shares] <= 1) | out[shares].isna()).all().all()
for e in ["wall", "glass", "roof", "any"]:
    assert not out.loc[out[f"show_{e}"], f"n_{e}"].lt(MIN_N).any()
out.to_csv(OUT / "parish_q1q2.csv", index=False)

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

facts = {
    "certificates": int(len(det)), "parishes": int(len(ine)), "parishes_matched_share": round(float(det.code.notna().mean()), 4),
    "wall_uninsulated_low": round(float(nat.wall_uninsulated_low), 4), "wall_uninsulated_high": round(float(nat.wall_uninsulated_high), 4),
    "glass_single": round(float(nat.glass_single), 4), "roof_uninsulated": round(float(nat.roof_uninsulated), 4),
    "glass_single_stock_weighted": round(float(nat_stock), 4),
    "any_weak_low": round(float(nat.any_weak_low), 4), "any_weak_high": round(float(nat.any_weak_high), 4),
    "cohorts_national": {k: round(float(v), 4) for k, v in coh_nat.items()},
    "archetype_r2": {k: round(float(v), 3) for k, v in arch_r2.items()},
    "coverage_wall": round(float(cov.wall), 4), "coverage_glass": round(float(cov.glass), 4), "coverage_roof": round(float(cov.roof), 4),
    "period_mix_r2": {k: round(float(v), 3) for k, v in r2.items()}, "min_n": MIN_N,
}
json.dump(facts, open(OUT / "facts.json", "w"), indent=1, ensure_ascii=False)
src = SCE / "Residenciais - Delhalhe.csv"
json.dump({"built": dt.datetime.now().isoformat(timespec="seconds"), "notebook": "notebooks/q1_q2_insulation.ipynb",
           "sce_detail_md5": hashlib.md5(src.read_bytes()).hexdigest(), "sce_release": "2026-02-10"},
          open(OUT / "manifest.json", "w"), indent=1)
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
fr = V.Frame("Quase metade das casas certificadas ainda tem vidro simples",
             "Parte dos certificados de cada freguesia cuja janela predominante tem vidro simples, entre os que têm janelas registadas.",
             SRC, body_h=V.map_height(G, 470), legend=V.ramp_legend())
V.choropleth(fr, G, par.glass_single, par.show_glass);

# %% [markdown]
# ### Q1-B · Small multiples: the three elements and the combined indicator
# **Answers** "is it the same places for every element?" and shows the "or" indicator next to its parts. **Works:** one
# scale, direct comparison. **Weak:** no insets, so cities disappear; maps are small (on mobile they would stack).

# %%
w = (760 - 3 * 16) / 4
fr = V.Frame("Paredes, janelas e coberturas desenham o mesmo mapa",
             "Parte dos certificados com cada elemento sem isolamento ou com vidro simples, por freguesia. Paredes: leitura mínima "
             "(a categoria ambígua conta como isolada). Combinado: pelo menos um dos três.",
             SRC, body_h=V.map_height(G, w) + 20, legend=V.ramp_legend())
for i, (col, show, lab) in enumerate([("wall_uninsulated_low", "show_wall", "Paredes"), ("glass_single", "show_glass", "Vidro simples"),
                                      ("roof_uninsulated", "show_roof", "Coberturas"), ("any_weak_low", "show_any", "Combinado")]):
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
fr = V.Frame("O interior sul e a Madeira lideram em todos os elementos",
             "Por distrito. Paredes: a barra vai da leitura mínima à máxima (categoria ambígua contada como isolada ou não isolada).",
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
             "Parte dos certificados com cada problema, por período de construção. Paredes: faixa entre a leitura mínima e a máxima.",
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
keep = [p for p in PERIOD_ORDER if p not in ("≤1918", "após 2006")]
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
# ### Q2-E · Do the archetype bands hold? Wall construction by period
# **Answers** the archetype test directly: does the 1981–2005 "cavity wall" band show cavity walls? **Works:** the
# mismatch is visible at once (double walls only take over from 2006–10). **Weak:** depends on SCE wall labels, which
# mix "single or double" in one class.

# %%
wbp = pd.crosstab(det.period, det.wall_build, normalize="index").reindex(PERIOD_ORDER).drop(index="após 2006")
cats = [("double / cavity", V.ELEMENT["wall"], "Parede dupla"), ("masonry (stone, earth, solid brick)", "#f47230", "Alvenaria (pedra, terra, tijolo maciço)"),
        ("single, other", "#b9b9b2", "Parede simples"), ("single or double (ambiguous)", "#dcdcd5", "Simples ou dupla (ambígua)")]
fr = V.Frame("A faixa «parede dupla, 1981–2005» não aparece nos certificados",
             "Parede predominante por período de construção, parte dos certificados com paredes registadas. "
             "Faixas de fundo: os quatro arquétipos do estudo.", SRC, body_h=300,
             legend=V.key_legend([("bar", c, l) for _, c, l in cats]))
ax = fr.ax(40, 20, 690, 250)
x = np.arange(len(wbp)); bottom = np.zeros(len(wbp))
for key, col, _ in cats:
    v = wbp[key].values; ax.bar(x, v, bottom=bottom, color=col, width=0.72, edgecolor=V.PAPER, linewidth=1); bottom += v
spans = [("Alvenaria", 0, 2), ("Betão armado", 3, 4), ("Parede dupla (?)", 5, 8), ("Pós-2006", 9, len(x) - 1)]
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
