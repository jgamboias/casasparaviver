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
# # Q6 and Q7: the people
#
# **Q6.** Who can pay to fix it? Parish mean income against insulation quality, and the places that break the pattern
# (wealthy parishes with poor housing, poor parishes with good housing). The study's starting hypothesis is that
# *whether a home gets fixed* follows income, so the test has two parts: income against the **level** of weak elements,
# and income against **upgrades of old homes** (pre-1961 homes with an improved element), which is what "being fixed"
# means.
# **Q7.** Who is exposed? Are overcrowded households and people over 65 concentrated where homes are worst insulated
# (cold) or most at risk of overheating (heat)?
#
# Inputs: INE 0012748 (mean gross declared income per taxpayer, 2021 and 2024), INE 0011500 (households by occupancy
# level, Censos 2021), INE 0011624 (residents by rooms per occupant), BGRI 2021 (residents by age, area), and the parish
# indicators already in the contract (`parish_q1q2.csv`, `parish_q3q5.csv`).
#
# **Caveat for everything below: these are parish-level co-locations (ecological), not proof that the same people live
# in the poor homes.** Mean income is per taxpayer, not per household; the median is withheld for 75% of parishes.
# Parishes are not independent (neighbours resemble each other), so national correlations are shown next to
# within-distrito ones and with a spatial-autocorrelation check (§4).
#
# Diagnostic plots here are for checking only; the published figures are built in the site, not here.

# %%
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from pipeline.parishes import ine_values
from pipeline.census import attributes
from pipeline.stats import rho, ols, bootstrap, cluster_bootstrap, log_sensitivity
from pipeline.contract import BUILD_ID, NOW, require_same_build, update_manifest, written

RAW = ROOT / "data/raw"
OUT = ROOT / "site/static/data"; (OUT / "figures").mkdir(parents=True, exist_ok=True)
MIN_N = 30
pd.set_option("display.width", 160, "display.max_columns", 30)
plt.rcParams.update({"figure.dpi": 90, "axes.spines.top": False, "axes.spines.right": False})

require_same_build(OUT, ["facts.json", "facts_q3q5.json", "facts_classes.json"])
q1 = pd.read_csv(OUT / "parish_q1q2.csv", dtype={"code": str, "mun_code": str}).set_index("code")
q35 = pd.read_csv(OUT / "parish_q3q5.csv", dtype={"code": str, "mun_code": str}).set_index("code")
f35 = json.loads((OUT / "facts_q3q5.json").read_text())
mun_name = ine_values(RAW / "ine/ind_0012748.json").query("level == 'mun'").drop_duplicates("code").set_index("code").geodsg
print(f"{len(q1):,} parishes in the contract")

# %% [markdown]
# ## 1. The people layers
#
# - **Income**: mean gross declared income per taxpayer (€), 2021 (the census year) and 2024 (latest).
# - **Overcrowding**: share of households (classic dwellings, usual residence) in an overcrowded dwelling, i.e. one,
#   two, or three or more rooms short, by INE's occupancy index. Selected by label, not code.
# - **Under one room per person**: share of residents in dwellings with fewer than 1 room per occupant (0011624), a
#   second reading of crowding.
# - **Over 65**: share of residents aged 65 or more (BGRI 2021).

# %%
inc = {}
for y, f in [("2021", "ind_0012748_2021.json"), ("2024", "ind_0012748.json")]:
    d = ine_values(RAW / "ine" / f)
    inc[f"income_{y}"] = d[d.level == "parish"].set_index("code").value
    inc[f"mun_{y}"] = d[d.level == "mun"].drop_duplicates("code").set_index("code").value
    inc[f"pt_{y}"] = float(d.loc[d.geodsg.eq("Portugal"), "value"].iloc[0])
income = pd.DataFrame({k: v for k, v in inc.items() if k.startswith("income")})

oc = ine_values(RAW / "ine/ind_0011500.json"); oc = oc[oc.level == "parish"]
lab = oc.drop_duplicates("dim_3").set_index("dim_3").dim_3_t
over_codes = [k for k, v in lab.items() if v.startswith("Alojamento sobrelotado")]
print("overcrowded levels:", [lab[k] for k in over_codes])
ocw = oc.pivot_table(index="code", columns="dim_3", values="value", aggfunc="sum")
crowd = pd.DataFrame({"households": ocw["T"], "overcrowded": ocw[over_codes].sum(axis=1)})
crowd["overcrowded_share"] = crowd.overcrowded / crowd.households

rp = ine_values(RAW / "ine/ind_0011624.json"); rp = rp[rp.level == "parish"]
rlab = rp.drop_duplicates("dim_3").set_index("dim_3").dim_3_t
under1 = [k for k, v in rlab.items() if v.startswith("Menos de 0.5") or v.startswith("0.5 a menos de 1 ")]
print("under one room per person:", [rlab[k] for k in under1])
rpw = rp.pivot_table(index="code", columns="dim_3", values="value", aggfunc="sum")
crowd["under1_room_share"] = rpw[under1].sum(axis=1) / rpw["T"]

age = attributes([RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"],
                 ["N_INDIVIDUOS", "N_INDIVIDUOS_65_OU_MAIS", "Shape_Area"])
age["over65_share"] = age.N_INDIVIDUOS_65_OU_MAIS / age.N_INDIVIDUOS
age["density_log"] = np.log10(age.N_INDIVIDUOS / (age.Shape_Area / 1e6))
assert np.isfinite(age.density_log).all(), "a parish has no area (BGRI field names differ between files?)"

ppl = q1[["name", "mun_code"]].join(income).join(crowd).join(age)

# "Interior" for the map titles: the eight inland distritos (Bragança, Vila Real, Viseu, Guarda, Castelo Branco,
# Portalegre, Évora, Beja), by INE distrito code. A coarse split, used only to check a "more inland" sentence.
INTERIOR = {"02", "04", "05", "07", "09", "12", "17", "18"}
inl = age.index.str[:2].isin(INTERIOR)
over65_interior = age.N_INDIVIDUOS_65_OU_MAIS[inl].sum() / age.N_INDIVIDUOS[inl].sum()
over65_rest = age.N_INDIVIDUOS_65_OU_MAIS[~inl].sum() / age.N_INDIVIDUOS[~inl].sum()
assert over65_interior > over65_rest, "over-65 share is not higher inland"
print(f"over 65: inland distritos {over65_interior:.1%}, rest {over65_rest:.1%}")

# Eurostat ilc_mdes01: share of people unable to keep their home adequately warm (context line on the home page)
es = json.loads((RAW / "eurostat/ilc_mdes01.json").read_text())
_t = {v: k for k, v in es["dimension"]["time"]["category"]["index"].items()}
_g = es["dimension"]["geo"]["category"]["index"]
_nt = len(_t)
cold = {g: {int(_t[int(i) % _nt]): v for i, v in es["value"].items() if int(i) // _nt == gi} for g, gi in _g.items()}
cold_year = max(set(cold["PT"]) & set(cold["EU27_2020"]))
# Portugal's rank among the 27 member states in that year (1 = highest share unable to keep warm)
EU27 = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "EL", "ES", "FI", "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT",
        "NL", "PL", "PT", "RO", "SE", "SI", "SK"]
cold_members = {g: cold[g][cold_year] for g in EU27 if g in cold and cold_year in cold[g]}
cold_rank = 1 + sum(v > cold_members["PT"] for v in cold_members.values())
print("unable to keep home warm, %:", {g: cold[g][cold_year] for g in ["PT", "EU27_2020"]}, cold_year,
      f"PT rank {cold_rank} of {len(cold_members)} member states")
print("missing:", ppl[["income_2021", "income_2024", "overcrowded_share", "under1_room_share", "over65_share"]].isna().sum().to_dict())
nat = {"overcrowded": crowd.overcrowded.sum() / crowd.households.sum(), "over65": age.N_INDIVIDUOS_65_OU_MAIS.sum() / age.N_INDIVIDUOS.sum(),
       "under1_room": (rpw[under1].sum(axis=1).sum() / rpw["T"].sum()), "income_2021": inc["pt_2021"], "income_2024": inc["pt_2024"]}
print({k: round(float(v), 4) for k, v in nat.items()})
ppl.describe().T[["mean", "25%", "50%", "75%", "min", "max"]].style.format("{:,.3f}")

# %% [markdown]
# ## 2. Q6: who can pay to fix it?
#
# ### 2a. Levels of weak elements against income
# Spearman rank correlation between parish income and each insulation indicator, over parishes shown for that
# indicator (at least `MIN_N` certificates), nationally and **within distrito** (ranks taken inside each distrito, then
# correlated: removes the north/south and coast/interior contrasts). Negative = richer parishes have fewer weak elements.

# %%
IND = {"glass_single": "show_glass", "glass_single_stock": "show_glass", "glass_single_resid": "show_glass",
       "wall_uninsulated_low": "show_wall", "wall_uninsulated_high": "show_wall", "wall_ambiguous": "show_wall",
       "roof_uninsulated": "show_roof", "any_weak_high": "show_any", "heat_risk": "show_heat_risk"}
all_ = q1.join(q35[["heat_risk", "heat_risk_eb", "show_heat_risk", "i23_wall_high", "i23_wall_high_eb", "show_i23", "show_i23_wall_high_eb"]]).join(ppl.drop(columns=["name", "mun_code"]))
all_["dist"] = all_.index.str[:2]

def within_rho(df, a, b):
    r = df.groupby("dist")[[a, b]].rank(pct=True)
    return rho(r[a], r[b])

rows = {}
for ind, show in IND.items():
    s = all_[all_[show].eq(True)]
    rows[ind] = {"parishes": len(s), "vs income 2021": rho(s[ind], s.income_2021), "vs income 2024": rho(s[ind], s.income_2024),
                 "within distrito": within_rho(s, ind, "income_2021")}
levels = pd.DataFrame(rows).T
# 95% intervals for the quoted correlations, resampling whole municípios (neighbouring parishes are not independent)
for ind in ["glass_single", "roof_uninsulated", "wall_uninsulated_high"]:
    s = all_[all_[IND[ind]].eq(True)]
    levels.loc[ind, ["ci low", "ci high"]] = cluster_bootstrap(s, s.mun_code, lambda d: rho(d[ind], d.income_2021), reps=500)
levels.style.format({"parishes": "{:,.0f}"} | {c: "{:+.2f}" for c in ["vs income 2021", "vs income 2024", "within distrito", "ci low", "ci high"]}, na_rep="")

# %% [markdown]
# The explicitly-uninsulated wall share (`wall_uninsulated_low`) needs care: richer parishes have more certificates with
# the default wall type (`wall_ambiguous` above), which lowers their explicitly-uninsulated share by construction. The
# wall indicator is `wall_uninsulated_high` (not credited with insulation).
#
# ### 2b. Upgrades of old homes against income
# `old_upgraded_*` (from q1_q2 §4d): among pre-1961 certificates, the share with multiple glazing, explicitly insulated
# walls or an insulated roof. Pre-1961 homes were built without insulation, so these measure **retrofits**.
# `new_poor_*`: post-1990 certificates still single-glazed or uninsulated. Parishes with at least `MIN_N` certificates in
# the cohort. Caveat (q1_q2 §4d): only about half of pre-1961 certificates record windows, so these shares are upper
# bounds, and they are certificate shares, not stock shares.

# %%
UPG = ["old_upgraded_glass", "old_upgraded_wall", "old_upgraded_roof", "new_poor_glass", "new_poor_wall", "new_poor_roof"]
up = {}
for k in UPG:
    s = all_[all_[f"n_{k}"] >= MIN_N]
    up[k] = {"parishes": len(s), "vs income 2021": rho(s[k], s.income_2021), "within distrito": within_rho(s, k, "income_2021")}
# (the model below has 95% intervals from a município block bootstrap, so spatially dependent parishes move together)
up = pd.DataFrame(up).T
for k in ["old_upgraded_glass", "old_upgraded_wall", "old_upgraded_roof"]:
    s = all_[all_[f"n_{k}"] >= MIN_N]
    up.loc[k, ["ci low", "ci high"]] = cluster_bootstrap(s, s.mun_code, lambda d: rho(d[k], d.income_2021), reps=500)
display(up.style.format({"parishes": "{:,.0f}", "vs income 2021": "{:+.2f}", "within distrito": "{:+.2f}", "ci low": "{:+.2f}", "ci high": "{:+.2f}"}, na_rep=""))

# Weighted least squares with distrito fixed effects and density: how many points of upgrade per 10% more income?
# Weights: certificates in the cohort, capped at their 95th percentile, so a few large urban parishes (Lisboa holds a
# third of the uncapped weight) can't set the slope alone. The uncapped, √n, unweighted and without-Lisboa fits are
# kept as sensitivity rows, and the range across them is what to quote.
def upgrade_model(df, k, cluster="dist", weight="capped"):
    s = df[df[f"n_{k}"] >= MIN_N].dropna(subset=[k, "income_2021", "density_log"])
    assert np.isfinite(s.density_log).all()
    X = pd.get_dummies(s.dist, prefix="d", drop_first=True, dtype=float)
    X.insert(0, "const", 1.0); X["log_income"] = np.log(s.income_2021); X["density_log"] = s.density_log
    n = s[f"n_{k}"].astype(float)
    w = {"capped": n.clip(upper=n.quantile(0.95)), "n": n, "sqrt": np.sqrt(n), "none": None}[weight]
    return s, X, ols(s[k], X, w=w, cluster=s[cluster])

model = {}
for k in ["old_upgraded_glass", "old_upgraded_wall", "old_upgraded_roof"]:
    s, X, fit = upgrade_model(all_.assign(mun=all_.mun_code), k)
    b_ = fit.loc["log_income"]
    se_mun = upgrade_model(all_.assign(mun=all_.mun_code), k, cluster="mun")[2].loc["log_income", "se_cluster"]
    # município block bootstrap: parishes of a município move together (Moran's I of these residuals is high, §4)
    boot = cluster_bootstrap(s, s.mun_code, lambda d: upgrade_model(d, k)[2].loc["log_income", "coef"], reps=500)
    model[k] = {"parishes": len(s), "coef log income": b_.coef, "se (cluster distrito)": b_.se_cluster, "se (cluster município)": se_mun,
                "points per +10% income": b_.coef * np.log(1.1) * 100,
                "bootstrap 95% low": boot[0] * np.log(1.1) * 100, "bootstrap 95% high": boot[1] * np.log(1.1) * 100,   # município blocks
                "coef density": fit.loc["density_log", "coef"]}
model = pd.DataFrame(model).T
display(model.style.format("{:.3f}").format("{:,.0f}", subset=["parishes"]))

# Leverage: the same slope (points per +10% income) under other weights, without the município holding the most
# weight, and the bootstrap median
LISBOA = "1106"
pp10 = lambda fit: fit.loc["log_income", "coef"] * np.log(1.1) * 100
spec = {}
for k in ["old_upgraded_glass", "old_upgraded_roof"]:
    s_, _, _ = upgrade_model(all_, k)
    wn = s_[f"n_{k}"] / s_[f"n_{k}"].sum()
    top_mun = wn.groupby(s_.mun_code).sum().idxmax()
    groups = [g for _, g in s_.groupby("mun_code")]
    rng = np.random.default_rng(20261130)
    boot_all = [pp10(upgrade_model(pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))]), k)[2]) for _ in range(200)]
    spec[k] = {"capped at P95 (default)": pp10(upgrade_model(all_, k)[2]), "weighted by n": pp10(upgrade_model(all_, k, weight="n")[2]),
               "weighted by √n": pp10(upgrade_model(all_, k, weight="sqrt")[2]), "unweighted": pp10(upgrade_model(all_, k, weight="none")[2]),
               "without Lisboa (default weights)": pp10(upgrade_model(all_[all_.mun_code != LISBOA], k)[2]),
               "bootstrap median (município blocks)": float(np.median(boot_all)),
               f"largest município's share of the n weight ({top_mun})": wn.groupby(s_.mun_code).sum().max()}
spec = pd.DataFrame(spec)
SPEC_ROWS = ["capped at P95 (default)", "weighted by n", "weighted by √n", "unweighted", "without Lisboa (default weights)"]
spec.round(3)

# %% [markdown]
# ### 2c. Income deciles
# Parishes ranked by 2021 income and cut into ten groups of equal **residents** (not equal parishes); a parish goes to
# the decile that contains its population **midpoint**, and income ties are broken by parish code. For each decile: the
# levels of weak elements and the upgrade shares, pooled over its certificates (so they are the decile's own share,
# not a mean of parish shares). Upgrade shares are pooled from the unmasked cohort counts (`k_old_upgraded_*`,
# `n_old_upgraded_*`) of every parish in the decile, so small rural parishes count.

# %%
def pooled(df, ind, n):
    d = df.dropna(subset=[ind])
    return (d[ind] * d[n]).sum() / d[n].sum() if d[n].sum() else np.nan

def by_resident_groups(df, k):
    d = df.dropna(subset=["income_2021", "N_INDIVIDUOS"]).rename_axis("code").reset_index().sort_values(["income_2021", "code"]).set_index("code")
    mid = (d.N_INDIVIDUOS.cumsum() - d.N_INDIVIDUOS / 2) / d.N_INDIVIDUOS.sum()
    return np.minimum((mid * k).astype(int), k - 1) + 1, d

dec_id, dd = by_resident_groups(all_, 10)
dd["decile"] = dec_id
# upgrade shares pooled from the unmasked counts of every parish (k_* / n_*), not only parishes with ≥ MIN_N
pool_k = lambda g, k: g[f"k_{k}"].sum() / g[f"n_{k}"].sum() if g[f"n_{k}"].sum() else np.nan
dec = dd.groupby("decile").apply(lambda g: pd.Series({
    "parishes": len(g), "residents": g.N_INDIVIDUOS.sum(), "income_min": g.income_2021.min(), "income_max": g.income_2021.max(),
    "glass_single": pooled(g, "glass_single", "n_glass"), "roof_uninsulated": pooled(g, "roof_uninsulated", "n_roof"),
    "wall_uninsulated_low": pooled(g, "wall_uninsulated_low", "n_wall"), "wall_uninsulated_high": pooled(g, "wall_uninsulated_high", "n_wall"),
    "any_weak_high": pooled(g, "any_weak_high", "n_any"),
    "old_upgraded_glass": pool_k(g, "old_upgraded_glass"), "n_old_upgraded_glass": g.n_old_upgraded_glass.sum(),
    "old_upgraded_roof": pool_k(g, "old_upgraded_roof"), "n_old_upgraded_roof": g.n_old_upgraded_roof.sum(),
    "old_upgraded_wall": pool_k(g, "old_upgraded_wall"), "n_old_upgraded_wall": g.n_old_upgraded_wall.sum(),
    "certificates": g.n.sum()}), include_groups=False)
assert abs(dec.n_old_upgraded_glass.sum() - all_.dropna(subset=["income_2021", "N_INDIVIDUOS"]).n_old_upgraded_glass.sum()) < 1
dec.style.format("{:.0%}").format("{:,.0f}", subset=["parishes", "residents", "income_min", "income_max", "certificates",
                                                     "n_old_upgraded_glass", "n_old_upgraded_roof", "n_old_upgraded_wall"])

# %% [markdown]
# ### 2d. Bivariate classes: income × single glazing, with confidence
# Terciles of parishes (shown for glazing) on 2021 income and on single glazing. A parish is counted in a glazing tercile
# **with confidence** only when the 95% interval of its (shrunk) single-glazing share lies wholly inside that tercile
# (income has no sampling error). The corners are the exceptions Q6 asks for: **wealthy parishes with poor housing**
# and **poor parishes with good housing**.

# %%
b = all_[all_.show_glass.eq(True)].dropna(subset=["income_2021"]).copy()
b["inc_t"] = pd.qcut(b.income_2021, 3, labels=False)           # 0 low … 2 high
b["def_t"] = pd.qcut(b.glass_single, 3, labels=False)          # 0 low … 2 high deficit
INC_CUTS = b.income_2021.quantile([1 / 3, 2 / 3]).round(0).tolist(); DEF_CUTS = b.glass_single.quantile([1 / 3, 2 / 3]).round(4).tolist()
print(f"income tercile cuts (€): {INC_CUTS} · single-glazing tercile cuts: {[f'{x:.0%}' for x in DEF_CUTS]}")
b["def_sure"] = np.select([b.glass_single_hi < DEF_CUTS[0], (b.glass_single_lo >= DEF_CUTS[0]) & (b.glass_single_hi < DEF_CUTS[1]),
                           b.glass_single_lo >= DEF_CUTS[1]], [0, 1, 2], default=-1)
cells = b.groupby(["inc_t", "def_t"]).agg(parishes=("income_2021", "size"), residents=("N_INDIVIDUOS", "sum")).unstack()
sure = b[b.def_sure.ge(0)].groupby(["inc_t", "def_sure"]).size().unstack().reindex(index=[0, 1, 2], columns=[0, 1, 2]).fillna(0).astype(int)
names = dict(index={0: "income low", 1: "mid", 2: "high"}, columns={0: "glazing good", 1: "mid", 2: "poor"})
display(cells["parishes"].rename(**names).style.set_caption("parishes (point estimates)"))
display(sure.rename(**names).style.set_caption("parishes whose glazing tercile is certain at 95%"))
b["mun"] = b.mun_code.map(mun_name)
cols = ["name", "mun", "income_2021", "glass_single", "glass_single_lo", "glass_single_hi", "n_glass", "glass_single_expected"]
fmt = {"glass_single": "{:.0%}", "glass_single_lo": "{:.0%}", "glass_single_hi": "{:.0%}", "glass_single_expected": "{:.0%}", "income_2021": "{:,.0f}"}
display(b[(b.inc_t == 2) & (b.def_sure == 2)].sort_values("income_2021", ascending=False)[cols].head(12).style.format(fmt).set_caption("wealthy, poor glazing (certain)"))
display(b[(b.inc_t == 0) & (b.def_sure == 0)].sort_values("income_2021")[cols].head(12).style.format(fmt).set_caption("poor, good glazing (certain)"))

# %% [markdown]
# ### 2e. The Embarriados cut, with uncertainty
# Residents grouped by income quartile (quartiles of residents, midpoint assignment). "High single glazing" is defined
# on residents too: the **resident-weighted top third** of shrunk parish values (`glass_single_eb`), so both sides of
# the cut are about people. Bootstrap 95% intervals resample whole municípios (1,000 draws, fixed seed), keeping the cut and the
# quartile membership fixed, so they show sampling variation in who sits above the cut, not in the cut itself. The
# "differ beyond sampling noise" check is a conservative overlap test and is not used in any site text.

# %%
q_id, q = by_resident_groups(all_[all_.show_glass_single_eb.eq(True)], 4)
q["quartile"] = q_id
srt = q.sort_values("glass_single_eb")
HIGH_CUT = float(srt.glass_single_eb[(srt.N_INDIVIDUOS.cumsum() / srt.N_INDIVIDUOS.sum()) >= 2 / 3].iloc[0])
def quart_shares(d):
    hi = d.glass_single_eb >= HIGH_CUT
    return np.array([d.N_INDIVIDUOS[hi & d.quartile.eq(k)].sum() / d.N_INDIVIDUOS[d.quartile.eq(k)].sum() for k in [1, 2, 3, 4]])
quart = pd.DataFrame({"residents": q.groupby("quartile").N_INDIVIDUOS.sum(), "in high single-glazing parish": quart_shares(q)})
ci = cluster_bootstrap(q, q.mun_code, quart_shares, reps=1000)
quart["low"], quart["high"] = ci[0], ci[1]
print(f"high single glazing = shrunk share ≥ {HIGH_CUT:.1%} (resident-weighted top third)")
quart.style.format("{:.0%}").format("{:,.0f}", subset=["residents"])

# %% [markdown]
# ### Q6 findings (computed)

# %%
ov = lambda a, c: not (a[1] < c[0] or c[1] < a[0])
qq = quart[["low", "high"]].values
quart_note = ("the four intervals overlap, so no quartile stands out" if all(ov(qq[i], qq[j]) for i in range(4) for j in range(i + 1, 4))
              else "some quartiles differ beyond sampling noise")
mg = model.loc["old_upgraded_glass"]; mr = model.loc["old_upgraded_roof"]
print("\n".join([
    f"- Levels of weak elements barely follow income. Spearman with 2021 income: single glazing {levels.loc['glass_single', 'vs income 2021']:+.2f} "
    f"(within distrito {levels.loc['glass_single', 'within distrito']:+.2f}), roofs {levels.loc['roof_uninsulated', 'vs income 2021']:+.2f}, "
    f"walls not credited with insulation {levels.loc['wall_uninsulated_high', 'vs income 2021']:+.2f} (explicitly uninsulated only "
    f"{levels.loc['wall_uninsulated_low', 'vs income 2021']:+.2f}, partly an artefact: default-type walls {levels.loc['wall_ambiguous', 'vs income 2021']:+.2f}). "
    "Building age decides most of the level.",
    f"- Upgrades of old homes do follow income: pre-1961 certificates with multiple glazing {up.loc['old_upgraded_glass', 'vs income 2021']:+.2f} "
    f"(within distrito {up.loc['old_upgraded_glass', 'within distrito']:+.2f}), insulated walls {up.loc['old_upgraded_wall', 'vs income 2021']:+.2f}, "
    f"insulated roofs {up.loc['old_upgraded_roof', 'vs income 2021']:+.2f}.",
    f"- Holding density and distrito fixed, 10% more income goes with {spec.loc[SPEC_ROWS, 'old_upgraded_glass'].min():.1f} to "
    f"{spec.loc[SPEC_ROWS, 'old_upgraded_glass'].max():.1f} more points of upgraded windows in old homes across weightings (default "
    f"{mg['points per +10% income']:.1f}, 95% {mg['bootstrap 95% low']:.1f} to {mg['bootstrap 95% high']:.1f}) and "
    f"{spec.loc[SPEC_ROWS, 'old_upgraded_roof'].min():.1f} to {spec.loc[SPEC_ROWS, 'old_upgraded_roof'].max():.1f} for roofs. The sign is robust; "
    "the size depends on how much the large urban parishes weigh.",
    f"- By income decile, old-home window upgrades stay between {dec.old_upgraded_glass.loc[1:8].min():.0%} and {dec.old_upgraded_glass.loc[1:8].max():.0%} "
    f"in the eight poorest tenths, then {dec.old_upgraded_glass.loc[9]:.0%} and {dec.old_upgraded_glass.loc[10]:.0%} in the two richest; roofs {dec.old_upgraded_roof.iloc[0]:.0%} to {dec.old_upgraded_roof.iloc[-1]:.0%} (highest in decile {int(dec.old_upgraded_roof.idxmax())}, "
    f"{dec.old_upgraded_roof.max():.0%}). Single glazing levels stay between "
    f"{dec.glass_single.min():.0%} and {dec.glass_single.max():.0%}.",
    "- Residents in a high single-glazing parish, by income quartile (lowest → highest): "
    + ", ".join(f"{v:.0%} ({l:.0%}–{h:.0%})" for v, l, h in quart[["in high single-glazing parish", "low", "high"]].values) + f"; {quart_note}.",
    f"- With 95% confidence on glazing, {int(sure.loc[2, 2])} wealthy parishes have poor glazing and {int(sure.loc[0, 0])} poor parishes have good glazing.",
    f"- Heat risk against income is weak and depends on the flag's threshold (Spearman {f35['heat_income_rho_min']:+.2f} to {f35['heat_income_rho_max']:+.2f}, q3_q5 §3c).",
    "- Caveat: ecological, mean income per taxpayer, and the upgrade shares rest on the old certificates that record each element.",
    "- Caveat: certificates are also required for energy-renovation financing programmes and tax benefits (DL 101-D/2020, art. 18(1)(f)–(g)). "
    "Part of the upgrades seen may be subsidised renovations, which need cash up front and paperwork, rather than private ones.",
]))

# %% [markdown]
# ## 3. Q7: who is exposed?
#
# ### 3a. Correlations
# Spearman between each people layer and the cold indicators (single glazing, any weak element, I2/I3 walls) and the
# heat indicator (Q4), over parishes shown for that indicator. Also the over-65 share against the glazing *expected
# from building age* and against the age-adjusted residual: is the link with older residents about old buildings?

# %%
PEOPLE = ["overcrowded_share", "under1_room_share", "over65_share", "income_2021"]
TARGET = {"glass_single": "show_glass", "any_weak_high": "show_any", "i23_wall_high": "show_i23", "heat_risk": "show_heat_risk",
          "glass_single_expected": "show_glass", "glass_single_resid": "show_glass"}
corr = pd.DataFrame({t: {p: rho(all_[all_[sh].eq(True)][p], all_[all_[sh].eq(True)][t]) for p in PEOPLE} for t, sh in TARGET.items()})
corr_within = pd.DataFrame({t: {p: within_rho(all_[all_[sh].eq(True)], p, t) for p in PEOPLE} for t, sh in TARGET.items()})
display(corr.style.format("{:+.2f}").set_caption("national"))
corr_within.style.format("{:+.2f}").set_caption("within distrito")

# %% [markdown]
# ### 3b. Over- or under-represented in the worst parishes?
# For each indicator, the **worst fifth** of shown parishes, ranked on the **shrunk** value where one exists (so small
# parishes don't fill the top). Of everyone in shown parishes, what share of residents, of people over 65 and of
# overcrowded households live in that worst fifth? If people over 65 were spread like everyone else, their share would
# equal the residents' share; the ratio says how far off it is. 95% intervals on the ratios from a município block
# bootstrap.

# %%
RANK_ON = {"glass_single": "glass_single_eb", "any_weak_high": "any_weak_high_eb", "i23_wall_high": "i23_wall_high_eb", "heat_risk": "heat_risk_eb"}
def rep_stats(s, col):
    worst = s[col] >= s[col].quantile(0.8)
    tot = s[["N_INDIVIDUOS", "N_INDIVIDUOS_65_OU_MAIS", "overcrowded", "households"]].sum()
    w = s.loc[worst, ["N_INDIVIDUOS", "N_INDIVIDUOS_65_OU_MAIS", "overcrowded", "households"]].sum()
    sh = w / tot
    return np.array([sh.N_INDIVIDUOS, sh.N_INDIVIDUOS_65_OU_MAIS, sh.overcrowded, sh.N_INDIVIDUOS_65_OU_MAIS / sh.N_INDIVIDUOS,
                     sh.overcrowded / sh.households, w.N_INDIVIDUOS_65_OU_MAIS, w.overcrowded, worst.sum()])

rep = {}
for t in ["glass_single", "any_weak_high", "i23_wall_high", "heat_risk"]:
    s = all_[all_[TARGET[t]].eq(True)].dropna(subset=["N_INDIVIDUOS", "overcrowded", RANK_ON[t]])
    v = rep_stats(s, RANK_ON[t]); ci = cluster_bootstrap(s, s.mun_code, lambda d: rep_stats(d, RANK_ON[t])[3:5], reps=500)
    rep[t] = {"parishes": int(v[7]), "residents": v[0], "over 65": v[1], "overcrowded households": v[2], "ratio over 65": v[3],
              "ratio over 65 low": ci[0][0], "ratio over 65 high": ci[1][0], "ratio overcrowded": v[4],
              "ratio overcrowded low": ci[0][1], "ratio overcrowded high": ci[1][1], "people over 65": int(v[5]), "overcrowded households n": int(v[6])}
rep = pd.DataFrame(rep).T
rep.style.format("{:.0%}").format("{:.2f}", subset=[c for c in rep if c.startswith("ratio")]).format("{:,.0f}", subset=["parishes", "people over 65", "overcrowded households n"])

# %% [markdown]
# ### 3c. Bivariate terciles
# The two pairings the atlas plans: **over 65 × heat risk** and **overcrowding × single glazing**. Share of people over
# 65 (or of overcrowded households) in each cell.

# %%
def bivar(x, y, show, weight):
    s = all_[all_[show].eq(True)].dropna(subset=[x, y, weight]).copy()
    s["xt"] = pd.qcut(s[x], 3, labels=False); s["yt"] = pd.qcut(s[y], 3, labels=False)
    t = s.groupby(["xt", "yt"])[weight].sum().unstack() / s[weight].sum()
    return s, t

s65, t65 = bivar("over65_share", "heat_risk", "show_heat_risk", "N_INDIVIDUOS_65_OU_MAIS")
display(t65.rename(index={0: "65+ low", 1: "mid", 2: "high"}, columns={0: "heat risk low", 1: "mid", 2: "high"})
        .style.format("{:.0%}").set_caption("share of people over 65 (parishes shown for heat risk)"))
soc, toc = bivar("overcrowded_share", "glass_single", "show_glass", "overcrowded")
display(toc.rename(index={0: "overcrowding low", 1: "mid", 2: "high"}, columns={0: "single glazing low", 1: "mid", 2: "high"})
        .style.format("{:.0%}").set_caption("share of overcrowded households (parishes shown for glazing)"))

# %% [markdown]
# ### 3d. Renters or owners? (area level)
#
# Tenants can't insulate a home they don't own. Are rented homes worse? **The reason for a certificate (sale or
# rental) is not recorded**, neither in the certificate file nor in the monthly statistics, so this can't be answered
# home by home. What can be answered: **are parishes with more rented homes worse?** An ecological association.
#
# - **Rented share** = habitual residences rented / habitual residences (BGRI 2021, `N_RHABITUAL_ARRENDADOS` /
#   `N_ALOJAMENTOS_FAM_CLASS_RHABITUAL`).
# - **Correlation**: weighted Spearman (`wrho`) of the rented share with the shrunk shares (`*_eb`), over parishes shown
#   on the maps (≥ 15 certificates), weighted by certificates; 95% intervals from a município block bootstrap.
# - **Adjusted slope**: weighted least squares of the shrunk share on the rented share with controls for building age
#   (shares of the parish's buildings before 1946, 1946–80, 1981–2000; 2001 on is the base), density (log) and income
#   (log 2021), weights = certificates capped at their 95th percentile, standard errors clustered by município. Rented
#   homes sit in old city centres, so without the age and density controls the result would mostly be about age and
#   cities.
# - **Fifths**: parishes ranked by rented share and cut into five groups with the same number of homes lived in; each
#   group's weak-element shares pooled over its certificates (for the chart).
# - **Bivariate classes**: rented share × single glazing terciles (`bivar_rent_glass`, 0–8), as for income × glazing.

# %%
from pipeline.census import BANDS
BGRI = [RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"]
ten = attributes(BGRI, ["N_RHABITUAL_ARRENDADOS", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL", *BANDS])
ten["rented_share"] = ten.N_RHABITUAL_ARRENDADOS / ten.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.where(ten.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL > 0)
_bt = ten[BANDS].sum(axis=1).where(lambda x: x > 0)
for c, lab in zip(BANDS[:3], ["bld_pre1946", "bld_1946_80", "bld_1981_2000"]):
    ten[lab] = ten[c] / _bt
all_ = all_.join(ten[["rented_share", "N_RHABITUAL_ARRENDADOS", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL", "bld_pre1946", "bld_1946_80", "bld_1981_2000"]])
rented_pt = float(ten.N_RHABITUAL_ARRENDADOS.sum() / ten.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.sum())
print(f"rented: {rented_pt:.1%} of homes lived in")

from pipeline.stats import wrho
RENT_T = {"glass_single": "n_glass", "any_weak_high": "n_any", "wall_uninsulated_high": "n_wall", "roof_uninsulated": "n_roof"}
CTRL = ["bld_pre1946", "bld_1946_80", "bld_1981_2000", "density_log"]

def rent_frame(df, k):
    return df[df[f"show_{k}_eb"].eq(True)].dropna(subset=[f"{k}_eb", "rented_share", "income_2021", *CTRL])

def rent_fit(s, k, controls=True):
    X = pd.DataFrame({"const": 1.0, "rented_share": s.rented_share}, index=s.index)
    if controls:
        X = X.join(s[CTRL]); X["log_income"] = np.log(s.income_2021)
    n = s[RENT_T[k]].astype(float)
    return ols(s[f"{k}_eb"], X, w=n.clip(upper=n.quantile(0.95)), cluster=s.mun_code)

rent_rows = {}
for k, n in RENT_T.items():
    s = rent_frame(all_, k)
    r_ = wrho(s.rented_share, s[f"{k}_eb"], s[n])
    ci = cluster_bootstrap(s, s.mun_code, lambda d: wrho(d.rented_share, d[f"{k}_eb"], d[n]), reps=500)
    f0, f1 = rent_fit(s, k, controls=False).loc["rented_share"], rent_fit(s, k).loc["rented_share"]
    rent_rows[k] = {"parishes": len(s), "weighted Spearman": r_, "rho low": ci[0], "rho high": ci[1],
                    "pp per +10 points rented, unadjusted": f0.coef * 10, "pp per +10 points rented, adjusted": f1.coef * 10,
                    "adjusted low": (f1.coef - 1.96 * f1.se_cluster) * 10, "adjusted high": (f1.coef + 1.96 * f1.se_cluster) * 10}
rent_tbl = pd.DataFrame(rent_rows).T
display(rent_tbl.style.format("{:+.2f}").format("{:,.0f}", subset=["parishes"]))

# fifths of homes lived in, by rented share
d5 = all_.dropna(subset=["rented_share", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL"]).rename_axis("code").reset_index().sort_values(["rented_share", "code"]).set_index("code")
mid5 = (d5.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.cumsum() - d5.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL / 2) / d5.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.sum()
d5["fifth"] = np.minimum((mid5 * 5).astype(int), 4) + 1
rent_fifths = d5.groupby("fifth").apply(lambda g: pd.Series({
    "parishes": len(g), "rented_min": g.rented_share.min(), "rented_max": g.rented_share.max(),
    "rented_share": g.N_RHABITUAL_ARRENDADOS.sum() / g.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.sum(),
    "glass_single": pooled(g, "glass_single", "n_glass"), "any_weak_high": pooled(g, "any_weak_high", "n_any"),
    "wall_uninsulated_high": pooled(g, "wall_uninsulated_high", "n_wall"), "roof_uninsulated": pooled(g, "roof_uninsulated", "n_roof"),
    "glass_single_expected": pooled(g, "glass_single_expected", "n_glass")}), include_groups=False)
display(rent_fifths.style.format("{:.0%}").format("{:,.0f}", subset=["parishes"]))
srent, trent = bivar("rented_share", "glass_single", "show_glass", "N_RHABITUAL_ARRENDADOS")
# %% [markdown]
# ### 3e. Rents and prices (area level)
#
# Do E and F homes rent or sell for less? No source links a certificate to a rent or a price, so this can't be answered
# home by home. What can be answered: **do municípios with worse certificates have lower rents or prices per m²,
# once location is accounted for?**
#
# - **Rents**: INE 0012600, median rent per m² of new lease contracts of family dwellings, 2024 (the latest year), by
#   município; INE withholds the value where there are too few contracts.
# - **Prices**: INE 0012255, median value per m² of existing family dwellings sold, 2024, by município.
# - **E/F share**: the share of certificates for existing homes in class E or F since July 2021 (`municipio_classes.csv`,
#   `poor`, from the SCE monthly statistics). The certificate file has no class, so there is no parish version.
# - **Model**, one row per município with a value: log rent (or price) per m² on the E/F share, the share of homes lived
#   in with a weak element (from q1_q2 §4g), log income per taxpayer 2024, density (log), building age mix, and NUTS III
#   fixed effects (so municípios are compared with their neighbours); standard errors clustered by NUTS III. Reported
#   as the % difference in rent for +10 points of E/F share, with a 95% interval.

# %%
def ine_rows(path):
    d = json.loads(Path(path).read_text())[0]
    df = pd.DataFrame([r for v in d["Dados"].values() for r in v])
    df["value"] = pd.to_numeric(df.valor, errors="coerce")
    return df

rent = ine_rows(RAW / "ine/ind_0012600_2024.json")
mun_r = rent[rent.geocod.str.len() == 7].assign(mun_code=lambda x: x.geocod.str[3:], nuts3=lambda x: x.geocod.str[:3]).set_index("mun_code")
NUTS3 = mun_r.nuts3                                     # município → NUTS III (2024), from INE's own geography codes
assert set(q1.mun_code) <= set(NUTS3.index), "municípios without a NUTS III code"
NUTS_NAME = rent.drop_duplicates("geocod").set_index("geocod").geodsg
price_files = sorted((RAW / "ine").glob("ind_0012255_2024_*.json"))
price_all = pd.concat({f.stem.split("_")[-1]: ine_rows(f) for f in price_files}, names=["cat"]).reset_index(level=0)
print("price categories:", price_all.drop_duplicates("cat")[["cat"] + [c for c in price_all if c.startswith("dim_3")]].to_dict("records"))
PRICE_CAT = "H12"                                      # existing dwellings (H1 all, H11 new)
price = price_all[(price_all.cat == PRICE_CAT) & (price_all.geocod.str.len() == 7)].assign(mun_code=lambda x: x.geocod.str[3:]).set_index("mun_code")

cls = pd.read_csv(OUT / "municipio_classes.csv", dtype={"mun_code": str}).set_index("mun_code")
m1 = pd.read_csv(OUT / "municipio_q1q2.csv", dtype={"mun_code": str}).set_index("mun_code")
mun_ctrl = all_.groupby("mun_code").agg(res=("N_INDIVIDUOS", "sum"), area=("Shape_Area", "sum"))
_bm = ten.groupby(ten.index.str[:4])[BANDS].sum()
mkt = pd.DataFrame({"name": mun_name.reindex(NUTS3.index), "nuts3": NUTS3, "rent_m2": mun_r.value, "price_m2": price.value.reindex(NUTS3.index),
                    "poor": cls.poor, "certificates": cls.certificates, "weak_homes": m1.homes_any_weak_high / m1.homes_rh,
                    "income_2024": inc["mun_2024"], "density_log": np.log10(mun_ctrl.res / (mun_ctrl.area / 1e6))}).reindex(NUTS3.index)
for c, lab in zip(BANDS[:3], ["bld_pre1946", "bld_1946_80", "bld_1981_2000"]):
    mkt[lab] = (_bm[c] / _bm.sum(axis=1)).reindex(mkt.index)
mkt = mkt[mkt.index.isin(q1.mun_code)]
withheld = {"rent": float(mkt.rent_m2.isna().mean()), "price": float(mkt.price_m2.isna().mean())}
print(f"municípios {len(mkt)}; rent withheld {withheld['rent']:.0%}, price withheld {withheld['price']:.0%}")

def market_fit(df, y, fe=True):
    s = df.dropna(subset=[y, "poor", "weak_homes", "income_2024", "density_log", "bld_pre1946"])
    X = pd.DataFrame({"const": 1.0, "poor": s.poor, "weak_homes": s.weak_homes, "log_income": np.log(s.income_2024),
                      "density_log": s.density_log, "bld_pre1946": s.bld_pre1946, "bld_1946_80": s.bld_1946_80, "bld_1981_2000": s.bld_1981_2000}, index=s.index)
    if fe:
        X = X.join(pd.get_dummies(s.nuts3, prefix="n3", drop_first=True, dtype=float))
    return s, ols(np.log(s[y]), X, cluster=s.nuts3)

mk = {}
for y in ["rent_m2", "price_m2"]:
    s, f = market_fit(mkt, y)
    b_ = f.loc["poor"]; pct10 = lambda b: np.exp(0.1 * b) - 1
    mk[y] = {"municípios": len(s), "Spearman E/F share": rho(s.poor, s[y]), "% per +10 points E/F, NUTS III FE": pct10(b_.coef),
             "low": pct10(b_.coef - 1.96 * b_.se_cluster), "high": pct10(b_.coef + 1.96 * b_.se_cluster),
             "% per +10 points E/F, no FE": pct10(market_fit(mkt, y, fe=False)[1].loc["poor", "coef"]), "R²": f.attrs["r2"]}
mk = pd.DataFrame(mk).T
display(mk.style.format("{:+.1%}").format("{:,.0f}", subset=["municípios"]).format("{:+.2f}", subset=["Spearman E/F share", "R²"]))

# %% [markdown]
# ### 3f. Winter and heat deaths (area level)
#
# Do the areas with the worst homes have more deaths in winter, or in a heatwave? Deaths are not recorded by home.
# INE publishes deaths by **month** only down to NUTS III, and by date only down to NUTS II; there is no monthly series by
# município. So this section works with the **25 NUTS III regions** of the mainland and Madeira (the Azores have no
# certificates), using INE 0012100: deaths by week, place of residence and age group, from week 1 of 2021.
#
# - **Deaths of people aged 65 or more**, the age most affected by cold and heat. Comparing each region with itself
#   over the year takes care of its age structure.
# - **Excess winter deaths (EWM)**, the ONS definition: deaths in December–March ÷ the mean of the four months before
#   (August–November) and after (April–July) − 1. Weeks are placed in the month of their Thursday, and counts are taken
#   per week, because a four-month period can hold 17 or 18 weeks. Pooled over the five winters 2021/22 to 2025/26;
#   95% interval from the spread between winters (t with 4 degrees of freedom on the log scale).
# - **Heat**: deaths in ISO weeks 28–29 of 2022 (11–24 July, the July 2022 heatwave) against the same weeks of every
#   other year with both weeks in the data (2021 and 2023 to 2026); 95% interval from Poisson noise and the spread of
#   those years.
# - **Association**: across the 25 regions, Spearman of EWM with the share of homes lived in with a weak element and with
#   the E/F share, and a least-squares fit with income per taxpayer (log, 2021) and the share of certificates in the
#   colder winter zones (I2, I3) as controls, HC1 standard errors. 25 regions is few: intervals are wide.

# %%
WK = RAW / "ine/deaths_weekly"
meta_w = json.loads((RAW / "ine/meta_0012100.json").read_text())[0]
week_mon = {v[0]["cat_id"]: pd.Timestamp(v[0]["categ_ord"]) for c in meta_w["Dimensoes"]["Categoria_Dim"] for k, v in c.items() if k.startswith("Dim_Num1_")}
AGE65 = ["13", "14", "15", "16", "17", "18"]
wrows = []
for f in sorted(WK.glob("*.json")):
    d = ine_rows(f)
    d = d[(d.geocod.str.len() == 3) & d.dim_4.isin(AGE65)]
    g = d.groupby("geocod").value.sum()
    wrows.append(pd.DataFrame({"nuts3": g.index, "deaths65": g.values, "monday": week_mon[f.stem]}))
wk = pd.concat(wrows, ignore_index=True)
assert len(wk.monday.unique()) == len(week_mon), f"weeks missing: {len(week_mon) - wk.monday.nunique()}"
REG = sorted(set(NUTS3[NUTS3.index.isin(q1.mun_code)]))
wk = wk[wk.nuts3.isin(REG)]
thu = wk.monday + pd.Timedelta(days=3)
wk["month"], wk["year"] = thu.dt.month, thu.dt.year
wk["iso_year"], wk["iso_week"] = thu.dt.isocalendar().year.values, thu.dt.isocalendar().week.values
print(f"weekly deaths 65+: {wk.monday.min():%Y-%m-%d} to {wk.monday.max():%Y-%m-%d}, {len(REG)} regions, {wk.deaths65.sum():,.0f} deaths")

def ewm_by_winter(w):
    """One row per winter starting in December of year y: deaths and weeks in Aug–Nov y, Dec y–Mar y+1, Apr–Jul y+1."""
    out = []
    for y in range(wk.year.min(), wk.year.max()):
        part = {"before": (w.year == y) & w.month.between(8, 11), "winter": ((w.year == y) & (w.month == 12)) | ((w.year == y + 1) & w.month.between(1, 3)),
                "after": (w.year == y + 1) & w.month.between(4, 7)}
        r = {p: (w.loc[m, "deaths65"].sum(), w.loc[m, "monday"].nunique()) for p, m in part.items()}
        if min(n for _, n in r.values()) >= 16:                       # every four-month period complete
            rate_w = r["winter"][0] / r["winter"][1]
            rate_o = (r["before"][0] + r["after"][0]) / (r["before"][1] + r["after"][1])
            out.append({"winter": f"{y}/{str(y + 1)[2:]}", "deaths_winter": r["winter"][0], "weeks_winter": r["winter"][1],
                        "deaths_other": r["before"][0] + r["after"][0], "weeks_other": r["before"][1] + r["after"][1], "ewm": rate_w / rate_o - 1})
    return pd.DataFrame(out)

T4 = 2.776                                                            # t quantile, 4 degrees of freedom
def ewm_pooled(w):
    e = ewm_by_winter(w)
    pooled_ = (e.deaths_winter.sum() / e.weeks_winter.sum()) / (e.deaths_other.sum() / e.weeks_other.sum()) - 1
    lr = np.log1p(e["ewm"]); se = lr.std(ddof=1) / np.sqrt(len(e))
    return {"ewm": pooled_, "ewm_lo": np.expm1(np.log1p(pooled_) - T4 * se), "ewm_hi": np.expm1(np.log1p(pooled_) + T4 * se),
            "winters": len(e), "deaths_65_winter": int(e.deaths_winter.sum())}

HEAT_WEEKS = [28, 29]
def heat_excess(w):
    hw = w[w.iso_week.isin(HEAT_WEEKS)]
    full = hw.groupby("iso_year").iso_week.nunique().eq(len(HEAT_WEEKS))     # years with both weeks published
    h = hw.groupby("iso_year").deaths65.sum()[full]
    base = h.drop(2022)
    obs, b = h.get(2022, np.nan), base.mean()
    se = np.sqrt(1 / obs + base.var(ddof=1) / len(base) / b ** 2)
    return {"heat_excess": obs / b - 1, "heat_lo": np.exp(np.log(obs / b) - 1.96 * se) - 1, "heat_hi": np.exp(np.log(obs / b) + 1.96 * se) - 1,
            "heat_deaths_2022": int(obs), "heat_baseline": float(b)}

reg = pd.DataFrame({r: {**ewm_pooled(wk[wk.nuts3 == r]), **heat_excess(wk[wk.nuts3 == r])} for r in REG}).T
nat_h = {**ewm_pooled(wk.groupby(["monday", "month", "year"], as_index=False).deaths65.sum()),
         **heat_excess(wk.groupby(["monday", "iso_year", "iso_week"], as_index=False).deaths65.sum())}
display(ewm_by_winter(wk.groupby(["monday", "month", "year"], as_index=False).deaths65.sum()).style.format({"ewm": "{:.1%}"}).set_caption("Portugal (mainland + Madeira), 65+"))

# region covariates: homes lived in with a weak element, E/F share, income, colder winter zones
mun_reg = NUTS3[NUTS3.index.isin(q1.mun_code)]
reg["name"] = pd.Series({r: NUTS_NAME.get(r, r) for r in REG})
reg["weak_homes"] = m1.homes_any_weak_high.groupby(mun_reg).sum() / m1.homes_rh.groupby(mun_reg).sum()
reg["poor"] = (cls.cls_E + cls.cls_F).groupby(mun_reg).sum() / cls.certificates.groupby(mun_reg).sum()
_p = all_.assign(reg=all_.mun_code.map(mun_reg))
reg["income_2021"] = (_p.income_2021 * _p.N_INDIVIDUOS).groupby(_p.reg).sum() / _p.N_INDIVIDUOS[_p.income_2021.notna()].groupby(_p.reg).sum()
_z = q35.assign(reg=q35.mun_code.map(mun_reg), n_=q1.n)
reg["cold_zone"] = (_z.share_i2i3 * _z.n_).groupby(_z.reg).sum() / _z.n_[_z.share_i2i3.notna()].groupby(_z.reg).sum()
reg["over65_share"] = _p.N_INDIVIDUOS_65_OU_MAIS.groupby(_p.reg).sum() / _p.N_INDIVIDUOS.groupby(_p.reg).sum()
reg = reg.apply(lambda s: s if s.name == "name" else pd.to_numeric(s))   # every column but the region name is numeric
display(reg.sort_values("ewm").style.format({c: "{:.1%}" for c in ["ewm", "ewm_lo", "ewm_hi", "heat_excess", "heat_lo", "heat_hi", "weak_homes", "poor", "cold_zone", "over65_share"]}))

rng_r = np.random.default_rng(20261209)
def rho_ci(a, b, reps=2000):
    idx = rng_r.integers(0, len(a), (reps, len(a)))
    return np.nanpercentile([rho(a.iloc[i].values, b.iloc[i].values) for i in idx], [2.5, 97.5])
health = {}
for x in ["weak_homes", "poor"]:
    for y in ["ewm", "heat_excess"]:
        X = pd.DataFrame({"const": 1.0, x: reg[x], "log_income": np.log(reg.income_2021), "cold_zone": reg.cold_zone})
        f = ols(reg[y], X).loc[x]
        ci = rho_ci(reg[x], reg[y])
        health[(x, y)] = {"Spearman": rho(reg[x], reg[y]), "rho low": ci[0], "rho high": ci[1],
                          "points per +10 points": f.coef * 10, "low": (f.coef - 1.96 * f.se_hc1) * 10, "high": (f.coef + 1.96 * f.se_hc1) * 10}
health = pd.DataFrame(health).T
health.style.format("{:+.2f}")

# %% [markdown]
# ### 3g. For the people page: who lives in each income tenth, deaths by period, the Eurostat series
#
# - **People by income tenth**: the same ten groups of equal residents as 2c. For each: the share of residents aged 65+,
#   the share of homes lived in that are rented (BGRI), the share of households in overcrowded homes (INE 0011500),
#   certificates per 100 residents (how well the certificates see each tenth), and single glazing in homes lived in
#   (the estimate of `parish_q1q2.csv`, summed over the parishes that have one; `homes_glass_cover` is the share of the
#   tenth's homes lived in that those parishes hold).
# - **Where people aged 65+ live**: the share of them in parishes where under a quarter of residents are 65+, and the
#   parishes where 40% or more are, with the share of people aged 65+ they hold.
# - **Deaths by period**: excess winter deaths by winter (national, 65+), deaths in weeks 28–29 by year, and deaths per
#   week in April–July by year (the period after each winter, part of the EWM baseline). The 2021/22 winter is compared
#   with an April–July 2022 that held a COVID-19 wave (Omicron BA.5, May–June) and the July heatwave.
# - **Eurostat ilc_mdes01**: people unable to keep their home adequately warm, Portugal and EU-27, every year published.

# %%
_d = all_.join(dd[["decile"]], how="inner")
people_dec = _d.groupby("decile").apply(lambda g: pd.Series({
    "parishes": len(g), "residents": g.N_INDIVIDUOS.sum(),
    "over65_share": g.N_INDIVIDUOS_65_OU_MAIS.sum() / g.N_INDIVIDUOS.sum(),
    "rented_share": g.N_RHABITUAL_ARRENDADOS.sum() / g.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.sum(),
    "overcrowded_share": g.overcrowded.sum() / g.households.sum(),
    "certs_per_100": 100 * g.n.sum() / g.N_INDIVIDUOS.sum(),
    "homes_glass_single": g.homes_glass_single.sum() / g.homes_rh[g.homes_glass_single.notna()].sum(),
    "homes_glass_cover": g.homes_rh[g.homes_glass_single.notna()].sum() / g.homes_rh.sum()}), include_groups=False)
people_dec = people_dec.join(dec[["glass_single", "old_upgraded_glass", "old_upgraded_roof"]])
assert people_dec.residents.sum() == dd.N_INDIVIDUOS.sum()
display(people_dec.style.format("{:.1%}").format("{:,.0f}", subset=["parishes", "residents"]).format("{:.1f}", subset=["certs_per_100"]))

_o = age.N_INDIVIDUOS_65_OU_MAIS / age.N_INDIVIDUOS
over65_in_young = age.N_INDIVIDUOS_65_OU_MAIS[_o < 0.25].sum() / age.N_INDIVIDUOS_65_OU_MAIS.sum()
old_parishes = int((_o >= 0.4).sum())
over65_in_old = age.N_INDIVIDUOS_65_OU_MAIS[_o >= 0.4].sum() / age.N_INDIVIDUOS_65_OU_MAIS.sum()
print(f"65+: {over65_in_young:.1%} live in parishes under 25% aged 65+; {old_parishes} parishes are ≥ 40% aged 65+ and hold {over65_in_old:.1%} of them")

_nat = wk.groupby(["monday", "month", "year", "iso_year", "iso_week"], as_index=False).deaths65.sum()
ewm_winters = ewm_by_winter(_nat).set_index("winter")
_hw = _nat[_nat.iso_week.isin(HEAT_WEEKS)]
heat_years = _hw.groupby("iso_year").agg(deaths65=("deaths65", "sum"), weeks=("iso_week", "nunique"))
heat_years = heat_years[heat_years.weeks == len(HEAT_WEEKS)].deaths65.rename_axis("year")
spring = _nat[_nat.month.between(4, 7)].groupby("year").agg(deaths=("deaths65", "sum"), weeks=("monday", "nunique"))
spring = (spring.deaths / spring.weeks)[spring.weeks >= 16].rename("deaths_per_week_apr_jul")
display(ewm_winters.style.format({"ewm": "{:.1%}"})); display(heat_years.to_frame()); display(spring.round(0).to_frame())

eurostat_cold = pd.DataFrame({"PT": pd.Series(cold["PT"]), "EU27": pd.Series(cold["EU27_2020"])}).dropna().sort_index() / 100
eurostat_cold = eurostat_cold.rename_axis("year")
eurostat_cold.tail()

# %% [markdown]
# ### Q7 findings (computed)

# %%
rg = rep.loc["glass_single"]
print("\n".join([
    f"- People over 65 are {nat['over65']:.0%} of residents; overcrowded households {nat['overcrowded']:.0%} of households "
    f"({nat['under1_room']:.0%} of residents have under one room each).",
    f"- Parishes with older housing have older residents: over-65 share vs single glazing Spearman {corr.loc['over65_share', 'glass_single']:+.2f}, "
    f"vs the glazing expected from building age {corr.loc['over65_share', 'glass_single_expected']:+.2f}, vs the age-adjusted residual "
    f"{corr.loc['over65_share', 'glass_single_resid']:+.2f}. The link runs mostly through old buildings.",
    f"- Across parishes, overcrowding runs against the cold indicators (vs single glazing {corr.loc['overcrowded_share', 'glass_single']:+.2f}, "
    f"vs I2/I3 walls {corr.loc['overcrowded_share', 'i23_wall_high']:+.2f}): it is urban, the poor envelopes are mostly rural. Counted in "
    f"households, the worst fifth for single glazing holds {rg['ratio overcrowded']:.2f}× its share of overcrowded households "
    f"(95% {rg['ratio overcrowded low']:.2f}–{rg['ratio overcrowded high']:.2f}).",
    f"- The worst fifth of parishes for single glazing (ranked on shrunk values) holds {rg['residents']:.0%} of residents and "
    f"{rg['over 65']:.0%} of people over 65 ({rg['people over 65']:,.0f} people; ratio {rg['ratio over 65']:.2f}, 95% {rg['ratio over 65 low']:.2f}–{rg['ratio over 65 high']:.2f}).",
    f"- For heat risk: {rep.loc['heat_risk', 'over 65']:.0%} of people over 65 against {rep.loc['heat_risk', 'residents']:.0%} of residents "
    f"(ratio {rep.loc['heat_risk', 'ratio over 65']:.2f}).",
]))

# %% [markdown]
# ## 4. Spatial check
#
# Neighbouring parishes resemble each other, so 2,000+ parishes are not 2,000+ independent observations. Moran's I
# (queen contiguity from the parish polygons, row-standardised weights, 999 seeded permutations) for the residuals of a
# rank regression of each quoted pair. A high I means the national correlation's apparent precision is overstated; the
# within-distrito correlations above are the more conservative reading.

# %%
G = gpd.read_file(ROOT / "data/interim/parishes.geojson").set_index("code")[["geometry"]]
Gb = G.buffer(50)   # close slivers left by simplification so neighbours touch
left, right = Gb.sindex.query(Gb.geometry if hasattr(Gb, "geometry") else Gb, predicate="intersects")
nb = pd.DataFrame({"i": G.index[left], "j": G.index[right]}).query("i != j")

def morans_i(v: pd.Series, perms=999, seed=1):
    v = v.dropna(); e = nb[nb.i.isin(v.index) & nb.j.isin(v.index)]
    idx = {c: k for k, c in enumerate(v.index)}
    ii, jj = e.i.map(idx).values, e.j.map(idx).values
    w = 1 / e.i.map(e.groupby("i").size()).values
    vals = v.values - v.mean(); S0 = w.sum(); n = len(v); zz = (vals ** 2).sum()
    stat = lambda p: n / S0 * (w * p[ii] * p[jj]).sum() / zz
    I = stat(vals)
    rng = np.random.default_rng(seed)
    sims = np.array([stat(rng.permutation(vals)) for _ in range(perms)])
    return I, (np.sum(sims >= I) + 1) / (perms + 1)

def rank_resid(df, y, x):
    s = df[[y, x]].dropna().rank(pct=True)
    fit = ols(s[y], pd.DataFrame({"const": 1.0, "x": s[x]}))
    return s[y] - (fit.coef["const"] + fit.coef["x"] * s[x])

spatial = {}
for (y, x, sh) in [("glass_single", "income_2021", "show_glass"), ("old_upgraded_glass", "income_2021", None),
                   ("glass_single", "over65_share", "show_glass"), ("glass_single", "overcrowded_share", "show_glass")]:
    d = all_[all_[sh].eq(True)] if sh else all_[all_[f"n_{y}"] >= MIN_N]
    I, p = morans_i(rank_resid(d, y, x))
    spatial[f"{y} ~ {x}"] = {"parishes": len(d), "Moran's I of residuals": I, "permutation p": p}
pd.DataFrame(spatial).T.style.format({"parishes": "{:,.0f}", "Moran's I of residuals": "{:.2f}", "permutation p": "{:.3f}"})

# %% [markdown]
# ## 5. Write the data contract
#
# - `parish_q6q7.csv`: one row per parish: income 2021 and 2024, overcrowding, under one room per person, over 65,
#   their counts, and the bivariate classes (income × single glazing; over 65 × heat risk).
# - `municipio_q6q7.csv`: município values (income from INE's own município series; shares pooled from all parishes).
# - `figures/q6_levels_income.csv`, `figures/q6_upgrades_income.csv`, `figures/q6_income_deciles.csv`,
#   `figures/q6_income_quartiles.csv`, `figures/q7_representation.csv`, `figures/q7_correlations.csv`,
#   `figures/q67_spatial.csv`; rows in `figures/sensitivity.csv`.
# - `facts_q6q7.json`.

# %%
par = ppl[["name", "mun_code", "income_2021", "income_2024", "households", "overcrowded", "overcrowded_share",
           "under1_room_share", "N_INDIVIDUOS", "N_INDIVIDUOS_65_OU_MAIS", "over65_share"]].rename(
    columns={"N_INDIVIDUOS": "residents", "N_INDIVIDUOS_65_OU_MAIS": "residents_65"})
par["bivar_income_glass"] = (b.inc_t * 3 + b.def_t).reindex(par.index)       # 0..8: income tercile × glazing tercile
par["bivar_income_glass_sure"] = b.def_sure.ge(0).reindex(par.index)          # glazing tercile certain at 95%
par["bivar_65_heat"] = (s65.xt * 3 + s65.yt).reindex(par.index)              # 0..8: 65+ tercile × heat tercile
par["rented_share"] = all_.rented_share.reindex(par.index)                      # rented / habitual residences (3d)
par["bivar_rent_glass"] = (srent.xt * 3 + srent.yt).reindex(par.index)       # 0..8: rented tercile × glazing tercile
par.index.name = "code"
out = par.reset_index()
for c in ["income_2021", "income_2024", "households", "overcrowded", "residents", "residents_65"]:
    out[c] = out[c].round(0).astype("Int64")
for c in ["bivar_income_glass", "bivar_65_heat", "bivar_rent_glass"]:
    out[c] = out[c].astype("Int64")
out["bivar_income_glass_sure"] = out.bivar_income_glass_sure.eq(True)
for c in ["overcrowded_share", "under1_room_share", "over65_share", "rented_share"]:
    out[c] = out[c].round(4)
assert out.code.is_unique and len(out) == len(q1)
assert out[["overcrowded_share", "under1_room_share", "over65_share"]].apply(lambda s: s.dropna().between(0, 1).all()).all()
out.to_csv(OUT / "parish_q6q7.csv", index=False)

mp = par.groupby("mun_code")[["households", "overcrowded", "residents", "residents_65"]].sum()
mun_out = pd.DataFrame({"income_2021": inc["mun_2021"].reindex(mp.index), "income_2024": inc["mun_2024"].reindex(mp.index),
                        "residents": mp.residents, "over65_share": mp.residents_65 / mp.residents,
                        "households": mp.households, "overcrowded_share": mp.overcrowded / mp.households})
assert mun_out.income_2021.notna().all(), "a município has no INE income value"
_mr = all_.groupby("mun_code")[["N_RHABITUAL_ARRENDADOS", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL"]].sum()
mun_out["rented_share"] = _mr.N_RHABITUAL_ARRENDADOS / _mr.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL
mun_out = mun_out.join(mkt[["nuts3", "rent_m2", "price_m2"]])          # INE 2024, blank where withheld (3e)
mun_out.round(4).rename_axis("mun_code").reset_index().to_csv(OUT / "municipio_q6q7.csv", index=False)

# winter and heat deaths (3f): one row per município, carrying its NUTS III region's values (the map draws municípios)
hl = reg[["name", "ewm", "ewm_lo", "ewm_hi", "winters", "deaths_65_winter", "heat_excess", "heat_lo", "heat_hi"]].rename(columns={"name": "nuts3_name"})
health_out = pd.DataFrame({"nuts3": mun_reg}).join(hl, on="nuts3").reindex(mun_out.index)
assert health_out["ewm"].notna().all(), "a município without a winter value"
health_out.round(4).rename_axis("mun_code").reset_index().to_csv(OUT / "municipio_health.csv", index=False)
reg.round(4).rename_axis("nuts3").to_csv(OUT / "figures/q7_health_nuts3.csv")
rent_fifths.round(4).to_csv(OUT / "figures/q6_rented_fifths.csv")
mkt.assign(nuts2=mkt.nuts3.str[:2].map(NUTS_NAME)).round(4).rename_axis("mun_code").to_csv(OUT / "figures/q6_market.csv")
levels.round(4).rename_axis("indicator").to_csv(OUT / "figures/q6_levels_income.csv")
pd.concat([up, model.drop(columns="parishes")], axis=1).round(4).rename_axis("indicator").to_csv(OUT / "figures/q6_upgrades_income.csv")
dec.round(4).to_csv(OUT / "figures/q6_income_deciles.csv")
quart.round(4).to_csv(OUT / "figures/q6_income_quartiles.csv")
rep.round(4).rename_axis("indicator").to_csv(OUT / "figures/q7_representation.csv")
people_dec.round(4).to_csv(OUT / "figures/q6_tenths_people.csv")
ewm_winters.round(4).to_csv(OUT / "figures/q7_ewm_winters.csv")
pd.DataFrame({"deaths65": heat_years}).join(spring.round(1)).to_csv(OUT / "figures/q7_heat_years.csv")
eurostat_cold.round(4).to_csv(OUT / "figures/q7_eurostat_cold.csv")
pd.concat({"national": corr, "within_distrito": corr_within}).round(3).rename_axis(["scope", "layer"]).to_csv(OUT / "figures/q7_correlations.csv")
pd.DataFrame(spatial).T.round(4).rename_axis("pair").to_csv(OUT / "figures/q67_spatial.csv")
log_sensitivity(OUT / "figures/sensitivity.csv", "q6_q7", [
    {"indicator": "income vs single glazing", "choice": "national Spearman", "value": "default", "metric": "spearman", "result": levels.loc["glass_single", "vs income 2021"], "rho_vs_default": np.nan},
    {"indicator": "income vs single glazing", "choice": "within-distrito Spearman", "value": "", "metric": "spearman", "result": levels.loc["glass_single", "within distrito"], "rho_vs_default": np.nan},
    {"indicator": "income vs old-home window upgrades", "choice": "national Spearman", "value": "", "metric": "spearman", "result": up.loc["old_upgraded_glass", "vs income 2021"], "rho_vs_default": np.nan},
    {"indicator": "income vs old-home window upgrades", "choice": "within-distrito Spearman", "value": "", "metric": "spearman", "result": up.loc["old_upgraded_glass", "within distrito"], "rho_vs_default": np.nan},
    {"indicator": "worst-fifth ranking (glazing)", "choice": "over-65 ratio, ranked on shrunk values", "value": "default", "metric": "ratio", "result": rep.loc["glass_single", "ratio over 65"], "rho_vs_default": np.nan},
] + [{"indicator": f"income slope, {k} (points per +10% income)", "choice": f"WLS weights: {c}", "value": "default" if c == SPEC_ROWS[0] else "",
      "metric": "slope", "result": spec.loc[c, k], "rho_vs_default": np.nan} for k in spec for c in SPEC_ROWS])

facts = {
    "built": NOW(), "build_id": BUILD_ID, "notebook": "notebooks/q6_q7_people.ipynb", "min_n": MIN_N,
    "income_pt_2021": int(round(nat["income_2021"])), "income_pt_2024": int(round(nat["income_2024"])),
    "income_tercile_cuts_2021": [int(x) for x in INC_CUTS], "glass_tercile_cuts": DEF_CUTS,
    "rho_glass_income": round(float(levels.loc["glass_single", "vs income 2021"]), 2),
    "rho_upgraded_glass_income": round(float(up.loc["old_upgraded_glass", "vs income 2021"]), 2),
    "rho_upgraded_wall_income": round(float(up.loc["old_upgraded_wall", "vs income 2021"]), 2),
    "rho_upgraded_roof_income": round(float(up.loc["old_upgraded_roof", "vs income 2021"]), 2),
    "rho_upgraded_glass_income_within": round(float(up.loc["old_upgraded_glass", "within distrito"]), 2),
    "upgraded_glass_pp_per_10pct_income": round(float(mg["points per +10% income"]), 1),
    "upgraded_glass_pp_per_10pct_income_lo": round(float(mg["bootstrap 95% low"]), 1), "upgraded_glass_pp_per_10pct_income_hi": round(float(mg["bootstrap 95% high"]), 1),
    "decile_upgraded_roof_max": round(float(dec.old_upgraded_roof.max()), 4), "decile_upgraded_roof_max_decile": int(dec.old_upgraded_roof.idxmax()),
    "ratio_over65_worst_glass": round(float(rg["ratio over 65"]), 2),
    "ratio_over65_worst_glass_lo": round(float(rg["ratio over 65 low"]), 2), "ratio_over65_worst_glass_hi": round(float(rg["ratio over 65 high"]), 2),
    "upgraded_glass_pp_per_10pct_income_spec_min": round(float(spec.loc[SPEC_ROWS, "old_upgraded_glass"].min()), 1),
    "upgraded_glass_pp_per_10pct_income_spec_max": round(float(spec.loc[SPEC_ROWS, "old_upgraded_glass"].max()), 1),
    "decile_upgraded_glass_d1_8_min": round(float(dec.old_upgraded_glass.loc[1:8].min()), 4),
    "decile_upgraded_glass_d1_8_max": round(float(dec.old_upgraded_glass.loc[1:8].max()), 4),
    "decile_upgraded_glass_d9": round(float(dec.old_upgraded_glass.loc[9]), 4),
    "decile_glass_poorest": round(float(dec.glass_single.iloc[0]), 4), "decile_glass_richest": round(float(dec.glass_single.iloc[-1]), 4),
    "decile_upgraded_glass_poorest": round(float(dec.old_upgraded_glass.iloc[0]), 4), "decile_upgraded_glass_richest": round(float(dec.old_upgraded_glass.iloc[-1]), 4),
    "decile_upgraded_roof_poorest": round(float(dec.old_upgraded_roof.iloc[0]), 4), "decile_upgraded_roof_richest": round(float(dec.old_upgraded_roof.iloc[-1]), 4),
    "quartile_high_glass": [round(float(v), 4) for v in quart["in high single-glazing parish"]],
    "wealthy_poor_housing_sure": int(sure.loc[2, 2]), "poor_good_housing_sure": int(sure.loc[0, 0]),
    "overcrowded_share": round(float(nat["overcrowded"]), 4), "over65_share": round(float(nat["over65"]), 4), "under1_room_share": round(float(nat["under1_room"]), 4),
    "rho_over65_glass": round(float(corr.loc["over65_share", "glass_single"]), 2),
    "rho_over65_glass_expected": round(float(corr.loc["over65_share", "glass_single_expected"]), 2),
    "over65_in_worst_glass": round(float(rg["over 65"]), 4), "residents_in_worst_glass": round(float(rg["residents"]), 4),
    "overcrowded_ratio_worst_glass": round(float(rg["ratio overcrowded"]), 2),
    "over65_in_worst_heat": round(float(rep.loc["heat_risk", "over 65"]), 4), "residents_in_worst_heat": round(float(rep.loc["heat_risk", "residents"]), 4),
    "over65_share_interior": round(float(over65_interior), 4), "over65_share_rest": round(float(over65_rest), 4),
    "eurostat_cold_pt": round(cold["PT"][cold_year] / 100, 4), "eurostat_cold_eu": round(cold["EU27_2020"][cold_year] / 100, 4),
    "eurostat_cold_year": int(cold_year), "eurostat_cold_rank": int(cold_rank), "eurostat_cold_countries": int(len(cold_members)),
    "income_median_parish_2021": int(round(float(ppl.income_2021.median()))),
    "eurostat_cold_first_year": int(eurostat_cold.index.min()),
    # where people aged 65+ live, and who lives in each income tenth (3g)
    "over65_in_young_parishes": round(float(over65_in_young), 4), "old_parishes": old_parishes, "over65_in_old_parishes": round(float(over65_in_old), 4),
    "tenth_parishes_poorest": int(people_dec.parishes.iloc[0]), "tenth_parishes_richest": int(people_dec.parishes.iloc[-1]),
    **{f"tenth_{k}_{e}": round(float(people_dec[k].iloc[i]), 4) for k in ["over65_share", "rented_share", "overcrowded_share", "homes_glass_single"]
       for e, i in [("poorest", 0), ("richest", -1)]},
    "tenth_over65_share_d6_10_min": round(float(people_dec.over65_share.loc[6:10].min()), 4),
    "tenth_over65_share_d6_10_max": round(float(people_dec.over65_share.loc[6:10].max()), 4),
    "tenth_overcrowded_max": round(float(people_dec.overcrowded_share.max()), 4), "tenth_overcrowded_max_decile": int(people_dec.overcrowded_share.idxmax()),
    "tenth_homes_glass_d1_8_min": round(float(people_dec.homes_glass_single.loc[1:8].min()), 4),
    "tenth_homes_glass_d1_8_max": round(float(people_dec.homes_glass_single.loc[1:8].max()), 4),
    "tenth_homes_glass_d9": round(float(people_dec.homes_glass_single.loc[9]), 4),
    "tenth_homes_glass_cover_poorest": round(float(people_dec.homes_glass_cover.iloc[0]), 4),
    "tenth_certs_per_100_poorest": round(float(people_dec.certs_per_100.iloc[0]), 1), "tenth_certs_per_100_richest": round(float(people_dec.certs_per_100.iloc[-1]), 1),
    # renters or owners (3d)
    "rented_share": round(rented_pt, 4),
    **{f"rho_rented_{k}{s_}": round(float(rent_tbl.loc[k, c]), 2) for k in ["glass_single", "any_weak_high"]
       for s_, c in [("", "weighted Spearman"), ("_lo", "rho low"), ("_hi", "rho high")]},
    **{f"rented_{k}_pp_per_10{s_}": round(float(rent_tbl.loc[k, c]), 1) for k in ["glass_single", "any_weak_high"]
       for s_, c in [("", "pp per +10 points rented, adjusted"), ("_lo", "adjusted low"), ("_hi", "adjusted high"), ("_raw", "pp per +10 points rented, unadjusted")]},
    "rented_fifth_low_max": round(float(rent_fifths.rented_max.iloc[0]), 4), "rented_fifth_high_min": round(float(rent_fifths.rented_min.iloc[-1]), 4),
    "rented_fifth_low_any_weak": round(float(rent_fifths.any_weak_high.iloc[0]), 4), "rented_fifth_high_any_weak": round(float(rent_fifths.any_weak_high.iloc[-1]), 4),
    "rented_fifth_low_glass": round(float(rent_fifths.glass_single.iloc[0]), 4), "rented_fifth_high_glass": round(float(rent_fifths.glass_single.iloc[-1]), 4),
    # rents and prices (3e)
    "market_year": 2024, "rent_withheld": round(withheld["rent"], 4), "price_withheld": round(withheld["price"], 4),
    "rent_municipios": int(mk.loc["rent_m2", "municípios"]), "price_municipios": int(mk.loc["price_m2", "municípios"]),
    **{f"{y[:-3]}_pct_per_10_poor{s_}": round(float(mk.loc[y, c]), 4) for y in ["rent_m2", "price_m2"]
       for s_, c in [("", "% per +10 points E/F, NUTS III FE"), ("_lo", "low"), ("_hi", "high"), ("_nofe", "% per +10 points E/F, no FE")]},
    "rho_rent_poor": round(float(mk.loc["rent_m2", "Spearman E/F share"]), 2), "rho_price_poor": round(float(mk.loc["price_m2", "Spearman E/F share"]), 2),
    # winter and heat deaths (3f)
    "health_regions": len(reg), "ewm_winters": int(nat_h["winters"]),
    "ewm_pt": round(float(nat_h["ewm"]), 4), "ewm_pt_lo": round(float(nat_h["ewm_lo"]), 4), "ewm_pt_hi": round(float(nat_h["ewm_hi"]), 4),
    "ewm_min": round(float(reg["ewm"].min()), 4), "ewm_max": round(float(reg["ewm"].max()), 4),
    "heat_deaths_2022": int(nat_h["heat_deaths_2022"]), "heat_first_year": int(heat_years.index.min()), "heat_last_year": int(heat_years.index.max()),
    "heat_base_min": int(heat_years.drop(2022).min()), "heat_base_max": int(heat_years.drop(2022).max()),
    "ewm_winter_min": round(float(ewm_winters["ewm"].min()), 4), "ewm_winter_max": round(float(ewm_winters["ewm"].max()), 4),
    "ewm_winter_first": round(float(ewm_winters["ewm"].iloc[0]), 4), "ewm_first_winter": ewm_winters.index[0],
    "ewm_regions_overlap": int(((reg.ewm_lo <= nat_h["ewm"]) & (reg.ewm_hi >= nat_h["ewm"])).sum()),
    "spring_2022_per_week": int(round(float(spring.loc[2022]))), "spring_other_min": int(round(float(spring.drop(2022).min()))),
    "spring_other_max": int(round(float(spring.drop(2022).max()))),
    "heat_pt": round(float(nat_h["heat_excess"]), 4), "heat_pt_lo": round(float(nat_h["heat_lo"]), 4), "heat_pt_hi": round(float(nat_h["heat_hi"]), 4),
    **{f"rho_{y}_{x}{s_}": round(float(health.loc[(x, y), c]), 2) for x in ["weak_homes", "poor"] for y in ["ewm", "heat_excess"]
       for s_, c in [("", "Spearman"), ("_lo", "rho low"), ("_hi", "rho high")]},
    **{f"{y}_pp_per_10_{x}{s_}": round(float(health.loc[(x, y), c]), 1) for x in ["weak_homes", "poor"] for y in ["ewm", "heat_excess"]
       for s_, c in [("", "points per +10 points"), ("_lo", "low"), ("_hi", "high")]},
}
json.dump(facts, open(OUT / "facts_q6q7.json", "w"), indent=1, ensure_ascii=False)
update_manifest(ROOT, OUT, "q6_q7_people",
                inputs=[ROOT / "data/interim/parishes.geojson"] + [RAW / "ine" / f for f in ["ind_0012748_2021.json", "ind_0012748.json", "ind_0011500.json", "ind_0011624.json"]] + [RAW / "eurostat/ilc_mdes01.json"]
                + [RAW / "ine/ind_0012600_2024.json", RAW / "ine/meta_0012100.json", OUT / "municipio_classes.csv", OUT / "municipio_q1q2.csv"]
                + sorted((RAW / "ine").glob("ind_0012255_2024_*.json")) + sorted((RAW / "ine/deaths_weekly").glob("*.json"))
                + [OUT / "parish_q1q2.csv", OUT / "parish_q3q5.csv"] + [RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"],
                outputs=[f for f in written(OUT) if f.name != "manifest.json"])
facts

# %% [markdown]
# ## 6. Figures: first look at how they would appear on the site

# %%
from importlib import reload
import pipeline.viz as V
reload(V)
SRC = "Fonte: ADENE, SCE (fev. 2026); INE, rendimento bruto declarado por sujeito passivo (2021); INE, Censos 2021."
# Bivariate 3×3: rows income high → low, columns deficit low → high
BIV = {(2, 0): "#e6e4dc", (2, 1): "#ddb596", (2, 2): "#d0854c", (1, 0): "#a0b9c9", (1, 1): "#988c91", (1, 2): "#8a605b",
       (0, 0): "#5a8fb5", (0, 1): "#566387", (0, 2): "#4a3a5c"}
BIV_LIST = [BIV[(i, d)] for i in range(3) for d in range(3)]   # index = income*3 + deficit

def bivar_legend(xlab, ylab, size=72):
    """3×3 key drawn in the frame's legend row (pass legend_h=size + 30)."""
    from matplotlib.patches import Rectangle
    def draw(fr, y):
        ax = fr.fig.add_axes([22 / fr.W, 1 - (y + size) / fr.H, size / fr.W, size / fr.H]); ax.set_axis_off()
        ax.set_xlim(0, 3); ax.set_ylim(0, 3)
        for (i, d), c in BIV.items():
            ax.add_patch(Rectangle((d, i), 0.94, 0.94, color=c, lw=0))
        fr.text(22, y + size + 14, xlab + " →", fontsize=V.SIZE["small"])
        fr.text(22 + size + 8, y + 10, "↑ " + ylab, fontsize=V.SIZE["small"])
    return draw

# %% [markdown]
# ### Q6-A · Upgrades of old homes by income decile
# **Answers** "does fixing follow income?" directly. **Works:** ten bars per element, residents-based deciles; the slope
# is the finding. **Weak:** rests on pre-1961 certificates that record the element (upper bounds).

# %%
fr = V.Frame("Nas freguesias mais ricas, mais casas antigas foram melhoradas",
             "Parte dos certificados de casas anteriores a 1961 com vidro duplo ou cobertura isolada, por décimo de residentes "
             "ordenados pelo rendimento médio da sua freguesia (2021).", SRC, body_h=240,
             legend=V.key_legend([("bar", V.ELEMENT["glass"], "Vidro duplo ou triplo"), ("bar", V.ELEMENT["roof"], "Cobertura isolada")]))
ax = fr.ax(40, 0, 690, 210); w = 0.38
for j, (col, el) in enumerate([("old_upgraded_glass", "glass"), ("old_upgraded_roof", "roof")]):
    ax.bar(dec.index + (j - 0.5) * w, dec[col], width=w - 0.04, color=V.ELEMENT[el])
ax.set_xticks(dec.index, ["1.º\nmais pobres"] + [f"{i}.º" for i in range(2, 10)] + ["10.º\nmais ricos"])
ax.set_ylim(0, 0.7); ax.set_yticks([0, .25, .5], ["0%", "25%", "50%"]); V.style_axis(ax)

# %% [markdown]
# ### Q6-B · Levels by income decile
# **Answers** "are poorer places worse insulated?" **Works:** the flat profile is the finding. **Weak:** hides geography.

# %%
fr = V.Frame("O vidro simples é quase igual em todos os escalões de rendimento",
             "Parte dos certificados com vidro simples, por décimo de residentes ordenados pelo rendimento médio da sua freguesia (2021).",
             SRC, body_h=240)
ax = fr.ax(40, 0, 690, 210)
ax.bar(dec.index, dec.glass_single, color=V.ELEMENT["glass"], width=0.7)
for x, v in zip(dec.index, dec.glass_single):
    ax.text(x, v + 0.015, V.pct(v), ha="center", fontproperties=V.F["sans"], fontsize=V.SIZE["small"], color=V.INK)
ax.set_xticks(dec.index, ["1.º\nmais pobres"] + [f"{i}.º" for i in range(2, 10)] + ["10.º\nmais ricos"])
ax.set_ylim(0, max(0.7, dec.glass_single.max() + 0.08)); ax.set_yticks([0, .25, .5], ["0%", "25%", "50%"]); V.style_axis(ax)

# %% [markdown]
# ### Q6-C · Bivariate map: income × single glazing
# **Answers** "who can pay?" on one map. **Works:** shows that the nine classes are spread everywhere. **Weak:** when
# the two variables barely correlate, a bivariate map is hard to read; needs the key and a tooltip naming both classes.

# %%
h = V.map_height(G, 470)
fr = V.Frame("Rendimento e vidro simples quase não andam juntos",
             "Freguesias por tercil de rendimento médio por sujeito passivo (2021) e tercil da parte de certificados com vidro simples. "
             "Tracejado: menos de 30 certificados com janelas.", SRC, body_h=h,
             legend=bivar_legend("Mais vidro simples", "Mais rendimento"), legend_h=104)
V.choropleth(fr, G, par.bivar_income_glass, par.bivar_income_glass.notna(), breaks=[i + 0.5 for i in range(8)], colors=BIV_LIST)

# %% [markdown]
# ### Q7-A · Who lives in the worst fifth?
# **Answers** "are older people concentrated where homes are worst?" as representation shares. **Works:** pairs of bars
# per indicator. **Weak:** the ratios are close to 1; ecological caveat must sit next to it.

# %%
show_ = ["glass_single", "any_weak_high", "i23_wall_high", "heat_risk"]
names_ = {"glass_single": "Vidro simples", "any_weak_high": "Algum elemento fraco", "i23_wall_high": "Paredes, zonas frias", "heat_risk": "Risco de calor"}
fr = V.Frame("Nas freguesias com piores casas, os mais velhos pesam um pouco mais do que a população",
             "Parte dos residentes, das pessoas com 65 ou mais anos e dos agregados sobrelotados que vive no quinto de freguesias "
             "com valores mais altos em cada indicador.", SRC, body_h=230,
             legend=V.key_legend([("bar", V.INK2, "Residentes"), ("bar", V.SUMMER[3], "65 ou mais anos"), ("bar", V.WINTER[3], "Agregados sobrelotados")]))
ax = fr.ax(40, 0, 690, 200); x = np.arange(len(show_)); w = 0.26
for j, (col, c) in enumerate([("residents", V.INK2), ("over 65", V.SUMMER[3]), ("overcrowded households", V.WINTER[3])]):
    v = rep.loc[show_, col].astype(float).values; ax.bar(x + (j - 1) * w, v, width=w - 0.03, color=c)
    for xi, vi in zip(x + (j - 1) * w, v):
        ax.text(xi, vi + 0.006, V.pct(vi), ha="center", fontproperties=V.F["sans"], fontsize=V.SIZE["small"], color=V.INK)
ax.set_xticks(x, [names_[k] for k in show_]); ax.set_yticks([]); V.style_axis(ax, ygrid=False)
