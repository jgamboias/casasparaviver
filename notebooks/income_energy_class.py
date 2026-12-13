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
# # Income and energy class: ways to show the relationship
#
# **Question.** Do municípios with higher income have certificates in better energy classes?
#
# **Exploratory notebook.** It writes nothing to `site/static/data/` and changes nothing on the site. It tests several
# ways to show the relationship so one can be chosen for the "Os rendimentos" page.
#
# **Inputs (all already in the repo or in `data/interim`):**
# - `municipio_classes.csv`: energy class of the certificates for existing homes, by município, from ADENE's monthly
#   statistics, Jul 2021 to Sep 2026 (the current calculation rules). 289 municípios (mainland and Madeira; the Azores
#   are not in the statistics).
# - `municipio_q6q7.csv`: mean gross declared income per taxpayer (INE 0012748), 2021 and 2024; residents; NUTS III.
# - `data/interim/certificates.parquet`: the valid certificates (Feb 2026 file), used only for the controls (age of the
#   certified homes, winter climate zone, share of flats). It is not the same set of certificates as the class
#   statistics (different period, and it has no class), so the controls describe each município's certified stock,
#   not the exact certificates behind the classes.
#
# **Limits, for everything below.**
# - **The level is the município.** The energy class is published by município only, not by parish and not per
#   certificate. 289 points; the parish-level income (used elsewhere on the page) cannot be used here.
# - **Ecological.** A link between a município's income and its class mix does not say richer households have better
#   classes; it says richer municípios do.
# - **Certificates are a selection.** They are issued at sale, rental or works. In richer, busier markets the homes
#   that change hands are different (newer, more flats), so part of any link is the mix of homes, not their condition.
#   §5 checks this with controls.
# - Income is the mean per taxpayer, 2021 (the year of the Census, as on the rest of the page); 2024 is checked too.

# %%
import sys
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from pipeline import viz as V
from pipeline.stats import rho, wrho, ols, cluster_bootstrap

DATA = ROOT / "site/static/data"
pd.set_option("display.width", 160, "display.max_columns", 30)

CLASSES = ["Ap", "A", "B", "Bm", "C", "D", "E", "F"]
LABEL = {"Ap": "A+", "A": "A", "B": "B", "Bm": "B-", "C": "C", "D": "D", "E": "E", "F": "F"}
# the site's class colours (site/src/lib/theme/tokens.css)
COLOR = {"Ap": "#0b7a3e", "A": "#2e9a47", "B": "#7db843", "Bm": "#c6d63a", "C": "#f4d02e", "D": "#f2a229", "E": "#e76a23", "F": "#d2232a"}
NUTS2 = {"11": "Norte", "19": "Centro", "1D": "Oeste e Vale do Tejo", "1A": "Grande Lisboa", "1B": "Península de Setúbal",
         "1C": "Alentejo", "15": "Algarve", "30": "Madeira"}
NUTS2_COLOR = {"Norte": "#257de0", "Centro": "#00b894", "Oeste e Vale do Tejo": "#9b6dd6", "Grande Lisboa": "#111111",
               "Península de Setúbal": "#6b6b6b", "Alentejo": "#f47230", "Algarve": "#d2232a", "Madeira": "#c6a000"}

# %% [markdown]
# ## 1. One table, one row per município

# %%
cls = pd.read_csv(DATA / "municipio_classes.csv", dtype={"mun_code": str}).set_index("mun_code")
q67 = pd.read_csv(DATA / "municipio_q6q7.csv", dtype={"mun_code": str, "nuts3": str}).set_index("mun_code")

certs = pd.read_parquet(ROOT / "data/interim/certificates.parquet", columns=["mun_code", "period", "zone_winter", "Tipo_Edificio"])
OLD = ["≤1918", "1919–1945", "1946–1960", "1961–1970", "1971–1980", "1981–1990"]   # before the first thermal rules (RCCTE 1990)
ctrl = certs.assign(old=certs.period.isin(OLD), cold=certs.zone_winter.isin(["I2", "I3"]), flat=certs.Tipo_Edificio.eq("Fração"),
                    new=certs.period.isin(["após 2021", "2014–2020"])) \
            .groupby("mun_code")[["old", "cold", "flat", "new"]].mean().add_suffix("_share")

m = cls.join(q67[["income_2021", "income_2024", "residents", "nuts3"]], how="inner").join(ctrl, how="left")
m["nuts2"] = m.nuts3.str[:2].map(NUTS2)
for c in CLASSES:
    m[f"p_{c}"] = m[f"cls_{c}"] / m.certificates
m["good"] = m[["cls_Ap", "cls_A", "cls_B", "cls_Bm"]].sum(axis=1) / m.certificates    # A+ to B- (the site's 'good')
m["log_income"] = np.log(m.income_2021)
print(f"{len(m)} municípios; {m.certificates.sum():,} certificates; income missing: {m.income_2021.isna().sum()}; "
      f"controls missing: {m.old_share.isna().sum()}")
assert np.allclose(m.good, cls.good.reindex(m.index), atol=1e-3), "'good' differs from the published column"
m[["name", "certificates", "income_2021", "poor", "good", "mean_class", "old_share", "cold_share", "flat_share", "nuts2"]] \
    .describe().round(3)

# %% [markdown]
# ## 2. The numbers first
# Spearman rank correlation of income with each class measure: unweighted (each município counts once) and weighted
# by certificates (large municípios count more). `mean_class`: A+ = 1 … F = 8, lower is better.

# %%
rows = []
for y in ["poor", "good", "mean_class"]:
    for inc in ["income_2021", "income_2024"]:
        rows.append({"measure": y, "income": inc, "rho": rho(m[inc], m[y]), "rho_weighted": wrho(m[inc], m[y], m.certificates)})
corr = pd.DataFrame(rows)
# 95% interval for the unweighted rho, resampling whole NUTS III regions (neighbouring municípios move together)
for i, r in corr.iterrows():
    lo, hi = cluster_bootstrap(m, "nuts3", lambda d, r=r: rho(d[r.income], d[r.measure]), reps=500)
    corr.loc[i, ["rho_lo", "rho_hi"]] = lo, hi
corr.round(3)

# %% [markdown]
# ## 3. Ways to show it
#
# Each figure below is one candidate. They are diagnostic drafts (labels in Portuguese, the site's class colours);
# the site would rebuild the chosen one in its own components.
#
# ### Option A — Scatter: income against the share of certificates in E or F
# One dot per município, area by certificates, colour by NUTS II region. The line is the certificate-weighted mean of
# each income decile. Shows the spread and the outliers (named), and is the most honest about how loose the link is.

# %%
def deciles(d, col="income_2021", q=10):
    return pd.qcut(d[col], q, labels=False) + 1

m["dec"] = deciles(m)
m["quint"] = deciles(m, q=5)

def wmean(d, y, w="certificates"):
    return np.average(d[y], weights=d[w])

line = m.groupby("dec").apply(lambda d: pd.Series({"x": np.average(d.income_2021, weights=d.certificates), "y": wmean(d, "poor")}))

fig, ax = plt.subplots(figsize=(9, 6))
for reg, d in m.groupby("nuts2"):
    ax.scatter(d.income_2021, d.poor, s=d.certificates / 60, color=NUTS2_COLOR[reg], alpha=0.55, lw=0.4, edgecolor="white", label=reg)
ax.plot(line.x, line.y, color="#111", lw=2, marker="o", ms=4, label="média por decil de rendimento")
named = pd.concat([m.nlargest(4, "income_2021"), m.nlargest(3, "poor"), m.nsmallest(3, "poor")]).drop_duplicates("name")
for _, r in named.iterrows():
    ax.annotate(r["name"], (r.income_2021, r.poor), xytext=(5, 3), textcoords="offset points", fontsize=7.5)
ax.set_xlabel("Rendimento bruto declarado médio por sujeito passivo, 2021 (€)")
ax.set_ylabel("Certificados nas classes E ou F")
ax.yaxis.set_major_formatter(lambda v, _: V.pct(v))
ax.set_title("A · Rendimento e certificados nas classes E ou F, por município", loc="left", fontsize=11, fontweight="bold")
leg = ax.legend(fontsize=7, frameon=False, ncol=2, loc="upper right")
for h in leg.legend_handles[:-1]:
    h.set_sizes([30])
plt.tight_layout(); plt.show()

# %% [markdown]
# ### Option B — Stacked bars: the class mix of each income group
# Municípios in five groups of equal number by income (quintiles); for each group, all its certificates pooled and
# split by class. Reads like the site's class chart, one bar per income group. Best for a general reader: "in the
# richest fifth of municípios, x% of certificates are E or F; in the poorest fifth, y%".

# %%
pool = m.groupby("quint")[[f"cls_{c}" for c in CLASSES]].sum()
mix = pool.div(pool.sum(axis=1), axis=0)
lab_q = {1: "1.º quinto\n(mais pobre)", 2: "2.º", 3: "3.º", 4: "4.º", 5: "5.º quinto\n(mais rico)"}

fig, ax = plt.subplots(figsize=(9, 4.2))
left = np.zeros(len(mix))
for c in CLASSES:
    v = mix[f"cls_{c}"].values
    ax.barh([lab_q[q] for q in mix.index], v, left=left, color=COLOR[c], edgecolor="white", lw=0.6)
    for y, (l, w) in enumerate(zip(left, v)):
        if w > 0.045:
            ax.text(l + w / 2, y, f"{LABEL[c]}\n{V.pct(w)}", ha="center", va="center", fontsize=7,
                    color="white" if c in ("Ap", "F") else "#111")
    left += v
ax.invert_yaxis(); ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(lambda v, _: V.pct(v))
ax.set_title("B · Classe energética dos certificados, por quinto de rendimento do município", loc="left", fontsize=11, fontweight="bold")
plt.tight_layout(); plt.show()
mix.rename(columns=lambda c: LABEL[c[4:]]).assign(**{"E+F": mix.cls_E + mix.cls_F, "A+ a B-": mix.cls_Ap + mix.cls_A + mix.cls_B + mix.cls_Bm}).round(3)

# %% [markdown]
# ### Option C — Two lines by income decile: E or F, and A+ to B-
# The two ends of the scale against income, with 95% intervals (resampling whole NUTS III regions). Shows whether
# income moves the bad end, the good end, or both; ten points are easier to read than 289.

# %%
def by_decile(d):
    g = d.groupby("dec")
    return np.r_[g.apply(lambda x: wmean(x, "poor")).values, g.apply(lambda x: wmean(x, "good")).values]

est = by_decile(m)
lo, hi = cluster_bootstrap(m, "nuts3", by_decile, reps=500)
dec = np.arange(1, 11)
fig, ax = plt.subplots(figsize=(8, 4.5))
for k, (name, col) in enumerate([("E ou F", COLOR["E"]), ("A+ a B-", COLOR["A"])]):
    s = slice(10 * k, 10 * k + 10)
    ax.fill_between(dec, lo[s], hi[s], color=col, alpha=0.18, lw=0)
    ax.plot(dec, est[s], color=col, lw=2, marker="o", label=name)
    ax.text(10.15, est[s][-1], name, color=col, va="center", fontsize=8.5, fontweight="bold")
ax.set_xticks(dec, ["1\nmais pobre"] + [str(i) for i in range(2, 10)] + ["10\nmais rico"])
ax.set_xlabel("Decil de rendimento do município (2021)")
ax.yaxis.set_major_formatter(lambda v, _: V.pct(v)); ax.set_ylim(0, None)
ax.set_title("C · Certificados nas classes mais fracas e mais fortes, por decil de rendimento", loc="left", fontsize=11, fontweight="bold")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### Option D — Difference from Portugal, by class and income group
# For each income group, how much more or less of each class it has than the country (percentage points). Diverging
# bars make the "richer groups have fewer E/F and more C/D" pattern (or its absence) visible at a glance, but need a
# reader who is at ease with percentage points.

# %%
nat = pool.sum() / pool.sum().sum()
diff = (mix - nat) * 100
fig, axes = plt.subplots(1, 5, figsize=(11, 3.6), sharey=True)
for ax, q in zip(axes, diff.index):
    v = diff.loc[q].values
    ax.barh([LABEL[c] for c in CLASSES], v, color=[COLOR[c] for c in CLASSES])
    ax.axvline(0, color="#111", lw=0.8); ax.set_title(lab_q[q].replace("\n", " "), fontsize=8.5)
    ax.set_xlim(-np.abs(diff.values).max() * 1.1, np.abs(diff.values).max() * 1.1)
axes[0].invert_yaxis()
fig.suptitle("D · Diferença face a Portugal na parte de cada classe (pontos percentuais), por quinto de rendimento", x=0.01, ha="left", fontsize=11, fontweight="bold")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### Option E — Slope chart: poorest fifth against richest fifth
# Each class is a line from its share in the poorest fifth to its share in the richest fifth. Compact and direct; loses
# the middle groups.

# %%
def spread(vals, gap=0.016):
    """Label positions: the values, pushed apart to at least `gap` (keeps the order)."""
    order = np.argsort(vals); pos = np.array(vals, float)
    for k in range(1, len(order)):
        pos[order[k]] = max(pos[order[k]], pos[order[k - 1]] + gap)
    return pos

fig, ax = plt.subplots(figsize=(5, 5.5))
a_all = [mix.loc[1, f"cls_{c}"] for c in CLASSES]; b_all = [mix.loc[5, f"cls_{c}"] for c in CLASSES]
ya, yb = spread(a_all), spread(b_all)
for k, c in enumerate(CLASSES):
    ax.plot([0, 1], [a_all[k], b_all[k]], color=COLOR[c], lw=2.5, marker="o")
    ax.text(-0.04, ya[k], f"{LABEL[c]} {V.pct(a_all[k])}", ha="right", va="center", fontsize=8)
    ax.text(1.04, yb[k], f"{V.pct(b_all[k])} {LABEL[c]}", ha="left", va="center", fontsize=8)
ax.set_xlim(-0.35, 1.35); ax.set_xticks([0, 1], ["Quinto mais pobre", "Quinto mais rico"]); ax.set_yticks([])
ax.set_title("E · Classe dos certificados: municípios mais pobres e mais ricos", loc="left", fontsize=11, fontweight="bold")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### Option F — Small multiples by region
# The scatter of option A split by NUTS II, each panel with its own rank correlation. Tests whether the national link
# is only a north–south (or coast–interior) difference: if the panels are flat, income is standing in for region.

# %%
regs = [r for r in NUTS2.values() if r in set(m.nuts2)]
fig, axes = plt.subplots(2, 4, figsize=(12, 5.8), sharey=True)
for ax, reg in zip(axes.flat, regs):
    d = m[m.nuts2 == reg]
    ax.scatter(m.income_2021, m.poor, s=6, color="#ddd", lw=0)
    ax.scatter(d.income_2021, d.poor, s=d.certificates / 80, color=NUTS2_COLOR[reg], alpha=0.7, lw=0.3, edgecolor="white")
    ax.set_title(f"{reg} · ρ = {rho(d.income_2021, d.poor):.2f} (n = {len(d)})", fontsize=8.5, loc="left")
    ax.yaxis.set_major_formatter(lambda v, _: V.pct(v)); ax.tick_params(labelsize=7)
for ax in axes.flat[len(regs):]:
    ax.axis("off")
fig.suptitle("F · Rendimento (2021, €) e certificados nas classes E ou F, por região", x=0.01, ha="left", fontsize=11, fontweight="bold")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### Option G — Bivariate map: income tercile × E/F tercile
# Each município coloured by two thirds-scales at once. Shows where the two go together (poor and many E/F; rich and
# few E/F) and where they don't. Bivariate keys are hard for a general reader; it works best as a second figure.

# %%
par = gpd.read_file(ROOT / "data/interim/parishes.geojson")
par["mun_code"] = par.code.str[:4]
mun = par.dissolve("mun_code").join(m[["income_2021", "poor"]], how="inner")
mun = mun[~mun.index.str.startswith("3")]            # mainland only in this draft (Madeira would need an inset)
t_inc = pd.qcut(mun.income_2021, 3, labels=False)    # 0 = poorest third
t_poor = pd.qcut(mun.poor, 3, labels=False)          # 0 = fewest E/F
# BIV[p][i]: p = E/F tercile (0 = fewest), i = income tercile (0 = poorest). The two corners where income and class
# agree are dark (poor with many E/F: purple; rich with few E/F: teal); where they disagree, grey.
BIV = [["#bdbdbd", "#b5d2cc", "#1f6b62"],
       ["#d9c3e0", "#e8e8e8", "#5f9d93"],
       ["#6f3f86", "#a77fb6", "#8a8a8a"]]
mun["c"] = [BIV[p][i] for p, i in zip(t_poor, t_inc)]
fig, ax = plt.subplots(figsize=(8, 9))
mun.plot(color=mun.c, ax=ax, edgecolor="white", lw=0.2); ax.set_axis_off()
lax = fig.add_axes([0.74, 0.12, 0.16, 0.13])
for p in range(3):
    for i in range(3):
        lax.add_patch(plt.Rectangle((i, p), 1, 1, color=BIV[p][i]))
lax.set_xlim(0, 3); lax.set_ylim(0, 3); lax.set_xticks([0.5, 2.5], ["mais pobre", "mais rico"], fontsize=7)
lax.set_yticks([0.5, 2.5], ["menos E/F", "mais E/F"], fontsize=7); lax.tick_params(length=0)
lax.set_xlabel("rendimento", fontsize=7)
for s in lax.spines.values(): s.set_visible(False)
ax.set_title("G · Rendimento e certificados E/F, terços, por município", loc="left", fontsize=11, fontweight="bold")
plt.show()
pd.crosstab(t_poor.rename("E/F tercile (0 = fewest)"), t_inc.rename("income tercile (0 = poorest)"))

# %% [markdown]
# ## 4. Is income standing in for something else?
# Weighted least squares of the E/F share on log income, then with the controls that also drive the class:
# the share of certified homes built before 1991 (before the first thermal rules), the share in the colder winter
# zones (I2, I3), the share of flats, and NUTS II regions. Standard errors clustered by NUTS III.
# The coefficient on log income is in share points per log unit: × 0.1 ≈ the change for 10% more income.

# %%
d = m.dropna(subset=["old_share", "cold_share", "flat_share", "nuts2"]).copy()
def fit(cols, fe=False):
    X = d[cols].assign(const=1.0)
    if fe:
        X = X.join(pd.get_dummies(d.nuts2, prefix="r", drop_first=True, dtype=float))
    r = ols(d.poor, X, w=d.certificates, cluster=d.nuts3)
    return {"log_income": r.loc["log_income", "coef"], "se_cluster": r.loc["log_income", "se_cluster"], "r2": r.attrs["r2"]}
models = pd.DataFrame({
    "income only": fit(["log_income"]),
    "+ age of stock": fit(["log_income", "old_share"]),
    "+ age, climate, flats": fit(["log_income", "old_share", "cold_share", "flat_share"]),
    "+ all, and NUTS II": fit(["log_income", "old_share", "cold_share", "flat_share"], fe=True),
}).T
models["effect_of_+10%_income_pp"] = models.log_income * np.log(1.1) * 100
models.round(4)

# %% [markdown]
# ### Option H — Partial plot: income against E/F once age, climate and flats are accounted for
# Both axes are what is left after the controls (residuals). If the cloud still slopes, income has a link of its own;
# if it is flat, the raw link was the mix of homes. A check for the method page rather than a reader's chart.

# %%
Xc = d[["old_share", "cold_share", "flat_share"]].assign(const=1.0).join(pd.get_dummies(d.nuts2, prefix="r", drop_first=True, dtype=float))
def resid(y):
    b = ols(y, Xc, w=d.certificates)["coef"].values
    return y - Xc.values @ b
ry, rx = resid(d.poor), resid(d.log_income)
b = np.average(rx * ry, weights=d.certificates) / np.average(rx * rx, weights=d.certificates)
fig, ax = plt.subplots(figsize=(7, 4.8))
ax.scatter(rx, ry, s=d.certificates / 60, color="#7094ba", alpha=0.5, lw=0.3, edgecolor="white")
xx = np.linspace(rx.min(), rx.max(), 2); ax.plot(xx, b * xx, color="#111", lw=1.5)
ax.axhline(0, color="#999", lw=0.6); ax.axvline(0, color="#999", lw=0.6)
ax.set_xlabel("Rendimento (log), para além do esperado pela idade, clima, apartamentos e região")
ax.set_ylabel("E ou F, para além do esperado")
ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:+.0f} p.p.")
ax.set_title(f"H · Relação parcial (inclinação {b:.3f} por unidade de log)", loc="left", fontsize=11, fontweight="bold")
plt.tight_layout(); plt.show()

# %% [markdown]
# ## 5. Summary of what the numbers say
# Printed from the results above, so it stays true if the data change.

# %%
r0 = corr.query("measure == 'poor' and income == 'income_2021'").iloc[0]
print(f"- Rank correlation, income 2021 × share E/F: {r0.rho:.2f} (95% {r0.rho_lo:.2f} to {r0.rho_hi:.2f}); "
      f"weighted by certificates {r0.rho_weighted:.2f}.")
print(f"- Poorest fifth of municípios: {V.pct(mix.loc[1, 'cls_E'] + mix.loc[1, 'cls_F'])} of certificates in E or F; "
      f"richest fifth: {V.pct(mix.loc[5, 'cls_E'] + mix.loc[5, 'cls_F'])}.")
print(f"- A+ to B-: poorest fifth {V.pct(mix.loc[1, ['cls_Ap', 'cls_A', 'cls_B', 'cls_Bm']].sum())}, richest fifth {V.pct(mix.loc[5, ['cls_Ap', 'cls_A', 'cls_B', 'cls_Bm']].sum())}.")
for k, r in models.iterrows():
    print(f"- {k}: +10% income → {r['effect_of_+10%_income_pp']:+.2f} p.p. E/F (cluster s.e. {r.se_cluster * np.log(1.1) * 100:.2f}); R² {r.r2:.2f}")
