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
# # Q8 and Q9: how far to trust it, and whether it's improving
#
# **Q8.** How much of the stock does the data see? Certificates per dwelling by parish, and whether coverage itself
# follows the housing market or income. Certificates are issued for homes that are built, sold, rented or renovated (and
# voluntarily); the file holds the "valid" ones, which ADENE defines as not replaced.
# **Q9.** Are newly certified existing homes getting better? The class mix of certificates issued for existing (and
# renovated) homes, 2014 to 2026, nationally and by município. This is the **flow** of new certificates, not the stock,
# so it can't say whether Portugal is on track for the EU residential target.
#
# Inputs: the shared certificate table (`pipeline/certificates.py`), BGRI 2021 (dwellings, tenure, building age, area),
# INE 0012748 (income 2021), SCE monthly statistics (UTF-16, 2014-01 to 2026-09, município level).
#
# Diagnostic plots here are for checking only; the published figures are built in the site, not here.

# %%
import sys, json, glob
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from pipeline.certificates import load as load_certificates, sce_dir
from pipeline.census import attributes, BANDS
from pipeline.parishes import ine_values
from pipeline.stats import rho, ols, log_sensitivity
from pipeline.contract import BUILD_ID, NOW, SCE_RELEASE, require_same_build, update_manifest, written

RAW = ROOT / "data/raw"
OUT = ROOT / "site/static/data"; (OUT / "figures").mkdir(parents=True, exist_ok=True)
MIN_N = 30
pd.set_option("display.width", 160, "display.max_columns", 30)
plt.rcParams.update({"figure.dpi": 90, "axes.spines.top": False, "axes.spines.right": False})

require_same_build(OUT, ["facts.json"])
det = load_certificates(ROOT)
ref = pd.read_csv(OUT / "parish_q1q2.csv", dtype={"code": str, "mun_code": str}).set_index("code")
inc = ine_values(RAW / "ine/ind_0012748_2021.json")
mun_name = inc[inc.level == "mun"].drop_duplicates("code").set_index("code").geodsg
print(f"{len(det):,} certificates · {det.code.notna().sum():,} with a parish")

# %% [markdown]
# ## 1. Q8: coverage
#
# **Coverage = valid residential certificates matched to the parish ÷ family dwellings (BGRI 2021).** Certificates for
# homes built after the census ("após 2021") are **left out of the numerator**, because those homes are not in the 2021
# dwelling count; `coverage_all` keeps them. Two denominators: all family dwellings (including vacant and second homes)
# and dwellings of usual residence. Certificates that could not be matched to a parish (0.2% after the manual name
# table) are left out of parish values and kept in município and national ones. Certificates are counted, not dwellings:
# a whole-building certificate (Edifício) can cover several dwellings.

# %%
B = ["N_ALOJAMENTOS_FAMILIARES", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL", "N_ALOJAMENTOS_FAM_CLASS_VAGOS_OU_RESID_SECUNDARIA",
     "N_RHABITUAL_ARRENDADOS", "N_EDIFICIOS_CLASSICOS", "N_EDIFICIOS_CONSTR_2001_2010", "N_EDIFICIOS_CONSTR_2011_2021",
     "N_EDIFICIOS_CLASS_CONST_3_OU_MAIS_ALOJAMENTOS", "N_INDIVIDUOS", "Shape_Area", *BANDS]
bg = attributes([RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"], list(dict.fromkeys(B)))
det["post2021"] = det.period.eq("após 2021")
cert = det.dropna(subset=["code"]).groupby("code").agg(certificates_all=("id", "size"), post2021=("post2021", "sum"))
cert["certificates"] = cert.certificates_all - cert.post2021
cv = ref[["name", "mun_code"]].join(bg).join(cert)
cv[["certificates", "certificates_all"]] = cv[["certificates", "certificates_all"]].fillna(0)
cv["coverage"] = cv.certificates / cv.N_ALOJAMENTOS_FAMILIARES
cv["coverage_all"] = cv.certificates_all / cv.N_ALOJAMENTOS_FAMILIARES
cv["coverage_usual"] = cv.certificates / cv.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL
cv["show_coverage"] = cv.certificates_all > 0          # a structural zero (no matched certificate) is never shown as 0%
pre = ~det.post2021
nat_cov = pre.sum() / bg.N_ALOJAMENTOS_FAMILIARES.sum()
nat_cov_usual = pre.sum() / bg.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL.sum()
# "Interior" for the map titles: the eight inland distritos (Bragança, Vila Real, Viseu, Guarda, Castelo Branco,
# Portalegre, Évora, Beja), by INE distrito code. A coarse split, used only to check a "more inland" sentence.
INTERIOR = {"02", "04", "05", "07", "09", "12", "17", "18"}
inl = cv.index.str[:2].isin(INTERIOR)
cov_interior = cv.certificates[inl].sum() / cv.N_ALOJAMENTOS_FAMILIARES[inl].sum()
cov_rest = cv.certificates[~inl].sum() / cv.N_ALOJAMENTOS_FAMILIARES[~inl].sum()
assert cov_interior < cov_rest, "coverage is not lower inland"
print(f"coverage: inland distritos {cov_interior:.1%}, rest {cov_rest:.1%}")
print(f"national (all certificates, without post-2021 homes): {nat_cov:.1%} of family dwellings, {nat_cov_usual:.1%} of usual-residence dwellings")
print(f"post-2021 certificates: {det.post2021.mean():.1%} of all · parishes with no certificate: {(cv.certificates_all == 0).sum()} "
      f"(largest: {cv[cv.certificates_all == 0].N_ALOJAMENTOS_FAMILIARES.max():.0f} dwellings)")
print(f"parishes over 100% (usual residence): {(cv.coverage_usual > 1).sum()} · over 100% (all family dwellings): {(cv.coverage > 1).sum()}")
cv[["coverage", "coverage_all", "coverage_usual"]].describe(percentiles=[.1, .25, .5, .75, .9]).T.style.format("{:.3f}")

# %% [markdown]
# Coverage by distrito, and the parishes at the extremes.

# %%
DIST = {"01": "Aveiro", "02": "Beja", "03": "Braga", "04": "Bragança", "05": "Castelo Branco", "06": "Coimbra", "07": "Évora",
        "08": "Faro", "09": "Guarda", "10": "Leiria", "11": "Lisboa", "12": "Portalegre", "13": "Porto", "14": "Santarém",
        "15": "Setúbal", "16": "Viana do Castelo", "17": "Vila Real", "18": "Viseu", "31": "Madeira", "32": "Madeira"}
cv["distrito"] = cv.index.str[:2].map(DIST)
bd = cv.groupby("distrito")[["certificates", "N_ALOJAMENTOS_FAMILIARES", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL"]].sum()
bd["coverage"] = bd.certificates / bd.N_ALOJAMENTOS_FAMILIARES; bd["coverage_usual"] = bd.certificates / bd.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL
display(bd.sort_values("coverage", ascending=False)[["certificates", "coverage", "coverage_usual"]].style.format(
    {"certificates": "{:,.0f}", "coverage": "{:.0%}", "coverage_usual": "{:.0%}"}))
cv["mun"] = cv.mun_code.map(mun_name)
cols = ["name", "mun", "certificates", "N_ALOJAMENTOS_FAMILIARES", "coverage"]
display(cv[cv.N_ALOJAMENTOS_FAMILIARES >= 500].nlargest(10, "coverage")[cols].style.format({"coverage": "{:.0%}", "certificates": "{:,.0f}"}).set_caption("highest (≥500 dwellings)"))
display(cv[cv.N_ALOJAMENTOS_FAMILIARES >= 500].nsmallest(10, "coverage")[cols].style.format({"coverage": "{:.0%}", "certificates": "{:,.0f}"}).set_caption("lowest (≥500 dwellings)"))

# %% [markdown]
# ### 1b. What goes with coverage?
# Candidates, all from the 2021 census unless noted: mean income (2021), share of usual-residence dwellings that are
# rented (a stock share, not a flow of rentals), share of buildings built 2001–2021, share of buildings with 3 or more
# dwellings (flats), share of dwellings vacant or second homes, and population density (residents per km², log).
# There is no sales variable. First one by one (Spearman), then together: a linear model of log coverage on the
# standardised drivers, with heteroskedasticity-robust (HC1) and distrito-clustered standard errors, **weighted by
# dwellings and unweighted**, and with distrito fixed effects as a robustness row. Coefficients are the change in log
# coverage per standard deviation of the driver, holding the others fixed. Descriptive, not causal.

# %%
cv["income_2021"] = inc[inc.level == "parish"].set_index("code").value
cv["rented"] = cv.N_RHABITUAL_ARRENDADOS / cv.N_ALOJAMENTOS_FAM_CLASS_RHABITUAL
cv["new_buildings"] = (cv.N_EDIFICIOS_CONSTR_2001_2010 + cv.N_EDIFICIOS_CONSTR_2011_2021) / cv.N_EDIFICIOS_CLASSICOS
cv["flats"] = cv.N_EDIFICIOS_CLASS_CONST_3_OU_MAIS_ALOJAMENTOS / cv.N_EDIFICIOS_CLASSICOS
cv["vacant_second"] = cv.N_ALOJAMENTOS_FAM_CLASS_VAGOS_OU_RESID_SECUNDARIA / cv.N_ALOJAMENTOS_FAMILIARES
cv["density_log"] = np.log10(cv.N_INDIVIDUOS / (cv.Shape_Area / 1e6))
assert np.isfinite(cv.density_log).all(), "a parish has no area (BGRI field names differ between files?)"
DRIVERS = ["income_2021", "rented", "new_buildings", "flats", "vacant_second", "density_log"]
marg = pd.Series({d: rho(cv[d], cv.coverage) for d in DRIVERS}, name="rho")
display(marg.to_frame().style.format("{:+.2f}").set_caption("Spearman with coverage"))

m = cv.dropna(subset=DRIVERS + ["coverage"]).query("certificates > 0")
print(f"parishes in the model: {len(m):,} of {len(cv):,} (Madeira included: {m.index.str[:2].isin(['31', '32']).sum()} parishes)")
Z = (m[DRIVERS] - m[DRIVERS].mean()) / m[DRIVERS].std()
X = Z.copy(); X.insert(0, "const", 1.0)
XF = pd.concat([X, pd.get_dummies(m.distrito, prefix="d", drop_first=True, dtype=float)], axis=1)
y = np.log(m.coverage)
fits = {"weighted": ols(y, X, w=m.N_ALOJAMENTOS_FAMILIARES, cluster=m.distrito),
        "unweighted": ols(y, X, cluster=m.distrito),
        "weighted + distrito FE": ols(y, XF, w=m.N_ALOJAMENTOS_FAMILIARES, cluster=m.distrito)}
drv = pd.concat({k: f.loc[DRIVERS, ["coef", "se_hc1", "se_cluster"]] for k, f in fits.items()}, axis=1)
r2s = {k: f.attrs["r2"] for k, f in fits.items()}
print("R²:", {k: round(v, 2) for k, v in r2s.items()})
vif = pd.Series({d: 1 / (1 - ols(Z[d], pd.concat([pd.DataFrame({"const": 1.0}, index=Z.index), Z.drop(columns=d)], axis=1)).attrs["r2"]) for d in DRIVERS}, name="VIF")
display(vif.to_frame().style.format("{:.1f}"))
drv.style.format("{:+.3f}")

# %% [markdown]
# Drivers whose coefficient is clearly non-zero in **all three** specifications (|coef| > 1.96 × the larger of the
# two robust SEs, same sign):

# %%
def robust(spec):
    f = drv[spec]; se = f[["se_hc1", "se_cluster"]].max(axis=1)
    return f.coef.where(f.coef.abs() > 1.96 * se)
rob = pd.DataFrame({k: robust(k) for k in fits})
stable = [d for d in DRIVERS if rob.loc[d].notna().all() and len(set(np.sign(rob.loc[d]))) == 1]
print("robust drivers:", stable, {d: "+" if rob.loc[d].iloc[0] > 0 else "−" for d in stable})

# %% [markdown]
# ### 1c. Does coverage bias what the certificates show?
# A comparison of *different* parishes by coverage (rural, old, depopulated parishes have low coverage) can't say
# whether certified homes are better than uncertified ones in the same parish. Two within-parish checks instead:
# 1. **Period selection.** Compare each parish's certificates by construction band with the census building-age mix
#    (BGRI, 5 bands): dissimilarity index D = ½ Σ |certificate share − census share| (0 = same mix, 1 = disjoint), and
#    the share of certificates in the two newest bands minus the census share ("newer than the stock").
#    **Units:** certificates are mostly dwellings (69% are flats, Fração), the census bands count buildings (most have
#    1–2 dwellings), and newer bands hold more flats per building. So the comparison is repeated with **whole-building
#    certificates only** (Edifício, closer to the census unit), in parishes with at least 30 of them. BGRI 2021 has no
#    dwellings by building age, so a dwelling-to-dwelling comparison needs another INE table (not held).
# 2. **What that does to the indicator.** Single glazing on certificates against the stock-weighted value (q1_q2 §4f,
#    which re-weights to the census band mix): the difference is the period-selection bias in that parish.
#
# Both by coverage fifth (parishes shown for glazing).

# %%
bs_all = bg[BANDS].div(bg[BANDS].sum(axis=1), axis=0)
from pipeline.census import band_weights
BW = band_weights(det)     # "após 2006" split over the census bands pro rata (see pipeline/census.py)
def wbands(d):
    return BW.merge(d.drop(columns=["band"]), left_on="row", right_index=True)
def selection(d):
    cb = wbands(d.dropna(subset=["code"])).groupby(["code", "band"]).w.sum().unstack().reindex(columns=BANDS).fillna(0)
    cs = cb.div(cb.sum(axis=1), axis=0); b = bs_all.reindex(cs.index)
    return pd.DataFrame({"D": 0.5 * (cs - b).abs().sum(axis=1),
                         "newer_than_stock": cs[BANDS[-2:]].sum(axis=1) - b[BANDS[-2:]].sum(axis=1), "n_sel": cb.sum(axis=1)})
sel = selection(det)
sel_h = selection(det[det.Tipo_Edificio.eq("Edifício")])
sel_h = sel_h[sel_h.n_sel >= MIN_N].drop(columns="n_sel").add_suffix("_houses")
sel = sel.drop(columns="n_sel").join(sel_h)
nat_bands = (lambda t: t / t.sum())(wbands(det).groupby("band").w.sum().reindex(BANDS))
nat_bands_h = (lambda t: t / t.sum())(wbands(det[det.Tipo_Edificio.eq("Edifício")]).groupby("band").w.sum().reindex(BANDS))
nat_bgri = bg[BANDS].sum() / bg[BANDS].sum().sum()
print(f"two newest bands: all certificates {nat_bands[BANDS[-2:]].sum():.1%}, whole-building certificates {nat_bands_h[BANDS[-2:]].sum():.1%}, "
      f"census buildings {nat_bgri[BANDS[-2:]].sum():.1%}")
j = cv.join(sel).join(ref[["glass_single", "glass_single_stock", "show_glass"]])
j = j[j.show_glass.eq(True)].copy()
j["selection_bias_glass"] = j.glass_single - j.glass_single_stock
j["coverage_q"] = pd.qcut(j.coverage, 5, labels=["lowest", "2", "3", "4", "highest"])
covq = j.groupby("coverage_q", observed=True)[["coverage", "D", "D_houses", "newer_than_stock", "newer_than_stock_houses",
                                               "glass_single", "glass_single_stock", "selection_bias_glass"]].median()
covq.style.format("{:.0%}").format("{:.2f}", subset=["D", "D_houses"]).format("{:+.0%}", subset=["newer_than_stock", "newer_than_stock_houses", "selection_bias_glass"])

# %% [markdown]
# ### Q8 findings (computed)

# %%
lo_q, hi_q = covq.loc["lowest"], covq.loc["highest"]
print("\n".join([
    f"- Without homes built after the census, the {pre.sum():,} certificates equal {nat_cov:.0%} of family dwellings and {nat_cov_usual:.0%} of usual-residence dwellings.",
    f"- Parish coverage ranges widely: median {cv.coverage.median():.0%}, 10th percentile {cv.coverage.quantile(.1):.0%}, 90th {cv.coverage.quantile(.9):.0%}. "
    f"Distritos from {bd.coverage.min():.0%} ({bd.coverage.idxmin()}) to {bd.coverage.max():.0%} ({bd.coverage.idxmax()}).",
    "- One by one, coverage rises with " + ", ".join(f"{d} ({v:+.2f})" for d, v in marg.items() if v > 0.1)
    + "; it falls with " + ", ".join(f"{d} ({v:+.2f})" for d, v in marg.items() if v < -0.1) + ".",
    f"- Together, the six drivers account for {min(r2s['weighted'], r2s['unweighted']):.0%}–{max(r2s['weighted'], r2s['unweighted']):.0%} of the variation "
    f"in log coverage ({r2s['weighted + distrito FE']:.0%} once distrito is added). "
    f"Robust in all three specifications: {', '.join(stable) if stable else 'none'}.",
    f"- Certificates over-represent recent homes. Counting only whole-building certificates (closer to the census unit), the two newest "
    f"bands are {covq.newer_than_stock_houses.min() * 100:.0f}–{covq.newer_than_stock_houses.max() * 100:.0f} points over their census share in every "
    f"coverage fifth (D {covq.D_houses.min():.2f}–{covq.D_houses.max():.2f}, no rise with coverage). With all certificates the gap looks larger "
    f"({lo_q.newer_than_stock * 100:+.0f} to {hi_q.newer_than_stock * 100:+.0f} points) and grows with coverage, but that part is a unit effect: "
    "certificates count dwellings, the census bands count buildings, and urban parishes have more flats per building.",
    f"- Re-weighted to the census buildings by age, single glazing is {(covq.glass_single_stock - covq.glass_single).median() * 100:.0f} points above the "
    "certificate share in the median parish. Nationally, weighting by dwellings instead of buildings moves the stock value by under a point "
    "(q1_q2 §4f), so that gap is period selection, not the unit.",
    "- The file's \"valid\" means not replaced (Pressupostos.xlsx); it has no issue date per certificate.",
]))

# %% [markdown]
# ## 2. Q9: is the flow improving?
#
# ### 2a. The monthly statistics
# One row per month × município × document type × building type × class, with the number of certificates issued.
# Kept: **Habitação** (housing) and document type **Edifícios Existentes** (existing homes, the stock that changes hands).
# A second reading adds **Edifícios Concluídos Renovados** (completed renovations). Project documents and new buildings
# are left out. Classes scored A+ = 1 … F = 8 (lower is better). Concelho names are mapped to município codes through
# the certificate file.

# %%
st = pd.concat([pd.read_csv(f, encoding="utf-16", dtype=str) for f in sorted(glob.glob(str(RAW / "sce/estatisticas/*.csv")))])
st = st.rename(columns={"Mês de Emissão": "month", "Região": "region", "Concelho": "concelho", "Tipo de Doc / Contexto": "doc",
                        "Tipo de Edifício": "use", "Classe Energética": "cls", "Total de Certificados Emitidos": "n",
                        "Área Média Útil de Pavimento": "area", "Total de Emissões CO2": "co2"})
for c in ["n", "area", "co2"]:
    st[c] = pd.to_numeric(st[c], errors="coerce")
st["year"] = st.month.str[:4].astype(int)
CLS = ["A+", "A", "B", "B-", "C", "D", "E", "F"]; SCORE = {c: i + 1 for i, c in enumerate(CLS)}
st["score"] = st.cls.map(SCORE)
assert st.score.notna().all()
conc = det.groupby("Concelho").mun_code.first()
st["mun_code"] = st.concelho.map(conc)
print(f"rows {len(st):,} · months {st.month.min()} to {st.month.max()} · concelhos {st.concelho.nunique()} · unmatched {st.mun_code.isna().sum()}")
hab = st[st.use == "Habitação"]
display(hab.pivot_table(index="year", columns="doc", values="n", aggfunc="sum").style.format("{:,.0f}"))
# F14: certificates issued (stats) against those valid in the file. Residential, existing + completed new + completed
# renovated (not projects), in the 120 months before the file's release (SCE_RELEASE): the validity period of a
# residential certificate. The file's notes (Pressupostos.xlsx) define "valid" as not replaced (by a correction or a
# newer certificate); the file has no issue date per certificate.
ISSUED_DOCS = ["Edifícios Existentes", "Edifícios Concluídos Novos", "Edifícios Concluídos Renovados"]
_last = pd.Period(SCE_RELEASE, "M") - 1; _first = _last - 119
_iss = st[st.doc.isin(ISSUED_DOCS) & (st.month <= str(_last))].assign(window=lambda d: d.month >= str(_first))
issued_10y = int(_iss[(_iss.use == "Habitação") & _iss.window].n.sum())
issued_all = int(_iss[_iss.use == "Habitação"].n.sum())
# The same comparison for non-residential certificates, and per município: is the gap old certificates (issued before
# the window, which would make it grow with each município's early issuance) or the same excess everywhere?
_nr = pd.read_csv(sce_dir(ROOT) / "Não Residenciais - Detalhe.csv", dtype=str, usecols=["Concelho"])
issued_10y_nr = int(_iss[(_iss.use == "Serviços") & _iss.window].n.sum())
gap = (_iss[_iss.use == "Habitação"].assign(p=lambda d: np.where(d.window, "window", "early"))
       .pivot_table(index="concelho", columns="p", values="n", aggfunc="sum").fillna(0)
       .join(det.Concelho.value_counts().rename("file"), how="inner"))
gap["ratio"] = gap.file / gap.window
_rng = np.random.default_rng(20261209); _b = []
for _ in range(2000):
    _i = _rng.integers(0, len(gap), len(gap))
    _b.append(np.linalg.lstsq(gap.iloc[_i][["early", "window"]].values, gap.file.values[_i], rcond=None)[0])
gap_coef = pd.DataFrame(np.percentile(_b, [2.5, 50, 97.5], axis=0), index=["2.5%", "50%", "97.5%"],
                        columns=[f"per certificate issued before {_first}", f"per certificate issued {_first}–{_last}"])
display(gap_coef.round(3).style.set_caption("file count per município = a × issued before the window + b × issued in it (bootstrap)"))
print(f"issued {_first}–{_last}: {issued_10y:,}; issued 2014-01–{_last}: {issued_all:,}; valid in the file: {len(det):,} "
      f"({len(det) / issued_10y - 1:+.1%}). Non-residential: file {len(_nr):,}, issued {issued_10y_nr:,} ({len(_nr) / issued_10y_nr - 1:+.1%}). "
      f"Per município (file ÷ issued in the window): median {gap.ratio.median():.2f}, 10th–90th percentile "
      f"{gap.ratio.quantile(.1):.2f}–{gap.ratio.quantile(.9):.2f}; {(gap.ratio > 1).mean():.0%} above 1.")
LAST_FULL = int(hab.year.max()) - (0 if hab[hab.year == hab.year.max()].month.str[5:].astype(int).max() == 12 else 1)
print(f"last full year: {LAST_FULL}; {hab.year.max()} runs to {hab.month.max()}")

# %% [markdown]
# ### 2b. Breaks in the series
# Monthly mean score of existing homes. A step from one month to the next is more likely a change in the rules or the
# calculation method than in the homes. Every month whose change exceeds 5× the median absolute monthly change is
# listed as a candidate break; floor area and CO₂ per m² are shown beside it (if the homes changed, they would move).

# %%
ex = hab[hab.doc == "Edifícios Existentes"].copy()
exr = hab[hab.doc.isin(["Edifícios Existentes", "Edifícios Concluídos Renovados"])].copy()
mon = ex.groupby("month").apply(lambda g: pd.Series({"score": (g.n * g.score).sum() / g.n.sum(), "n": g.n.sum(),
                                                     "area": (g.area * g.n).sum() / g.n[g.area.notna()].sum(),
                                                     "co2_per_m2": g.co2[g.area.notna()].sum() / (g.area * g.n).sum() * 1000}), include_groups=False)
mon.index = pd.to_datetime(mon.index)
d = mon.score.diff()
thr = 5 * d.abs().median()
breaks = d[d.abs() > thr]
print(f"median |monthly change| {d.abs().median():.3f}; candidate breaks (|Δ| > {thr:.3f}):")
display(pd.DataFrame({"Δ score": breaks, "score before": mon.score.shift(1)[breaks.index], "score after": mon.score[breaks.index],
                      "floor area before": mon.area.shift(1)[breaks.index], "floor area after": mon.area[breaks.index],
                      "CO₂/m² before": mon.co2_per_m2.shift(1)[breaks.index], "CO₂/m² after": mon.co2_per_m2[breaks.index]}).round(3))
fig, ax = plt.subplots(figsize=(10, 2.6))
ax.plot(mon.index, mon.score, color="#406b9b", lw=1)
for b_ in breaks.index:
    ax.axvline(b_, color="k" if b_ in [pd.Timestamp("2016-01-01"), pd.Timestamp("2017-01-01")] else "grey", ls=":", lw=1)
ax.set_title("Diagnostic: monthly mean class score, existing homes (A+ = 1 … F = 8); dotted: candidate breaks", fontsize=9, loc="left"); plt.tight_layout()

# %% [markdown]
# **Three rule changes.** In the regulation the class comes from R_Nt = N_tc / N_t: the home's nominal primary energy
# over that of a *reference version of the same home* (Manual SCE, Eq. 162 and Tabela 108). Tightening the reference
# lowers N_t and worsens the class of an unchanged home; loosening it does the opposite.
# - **January 2016: confirmed by the regulation.** Portaria 349-B/2013, Tabela I.01, scheduled tighter reference
#   U-values from 31 December 2015 (walls in I1 0.50 → 0.40 W/m²·°C, roofs 0.40 → 0.35, windows 2.90 → 2.80). The class
#   worsens in that month, while floor area and CO₂ per m² stay flat.
# - **January 2017: probable, not confirmed.** The timing matches Portaria 319/2016 (15 December 2016), whose tables
#   are not held.
# - **July 2021: a known rule change, below the detection threshold.** The 2020 regime (DL 101-D/2020, Portaria
#   138-I/2021, Manual SCE) took effect on 1 July 2021 and set the reference U-values back to their 2013 starting
#   values (Manual SCE, Tabela 96: walls in I1 0.50); on its own, that improves the class of an unchanged home (the new
#   regime changed other parts of the calculation too). The monthly step is smaller than the threshold, so it is added
#   by date, not by detection.
#
# The series is split into segments at these dates. National trends are fitted on the monthly series from 2017 with a
# step at July 2021, and separately inside each of the last two segments; município trends use a step term.

# %%
METHOD_BREAKS = [pd.Timestamp("2016-01-01"), pd.Timestamp("2017-01-01"), pd.Timestamp("2021-07-01")]
assert all(b_ in breaks.index for b_ in METHOD_BREAKS[:2]), "a method break is no longer detected: revisit SEGMENTS"
CUR = "2021-07"                     # the current rules
SEG_START = 2017                    # first year after the 2017 change: start of the trend window
CUR_FIRST_YEAR = 2022               # first full year under the current rules
SEGMENTS = [("2014-01", "2015-12"), ("2016-01", "2016-12"), ("2017-01", "2021-06"), (CUR, hab.month.max())]
seg_of = lambda month: next(i for i, (a, b) in enumerate(SEGMENTS) if a <= month <= b)
step_2021 = mon.score["2021-07":"2021-09"].mean() - mon.score["2021-04":"2021-06"].mean()
print(f"July 2021: monthly change {d.loc['2021-07-01']:+.3f} (threshold {thr:.3f}); mean of July–September minus April–June {step_2021:+.3f}; "
      f"certificates in June 2021 {int(mon.n['2021-06-01']):,} against a median month of {int(mon.n['2019-01-01':'2021-05-01'].median()):,}")
others = [b_ for b_ in breaks.index if b_ not in METHOD_BREAKS]
for b_ in others:   # any other candidate: a level shift, or a dip that recovers?
    before = mon.score[b_ - pd.DateOffset(months=6): b_ - pd.DateOffset(months=3)].mean()
    after = mon.score[b_: b_ + pd.DateOffset(months=3)].mean()
    print(f"other candidate {b_:%Y-%m}: mean score 4–6 months before {before:.2f}, first 3 months after {after:.2f} "
          f"→ {'returns to the earlier level (a temporary dip, not a step)' if abs(after - before) < 0.1 else 'a level shift: investigate'}")

# %% [markdown]
# ### 2c. National class mix by year

# %%
def mix(df, by):
    t = df.pivot_table(index=by, columns="cls", values="n", aggfunc="sum").reindex(columns=CLS).fillna(0)
    out = t.div(t.sum(axis=1), axis=0)
    out["good A+–B-"] = out[["A+", "A", "B", "B-"]].sum(axis=1); out["poor E–F"] = out[["E", "F"]].sum(axis=1)
    out["mean score"] = (t * np.arange(1, 9)).sum(axis=1) / t.sum(axis=1); out["certificates"] = t.sum(axis=1)
    return out

nat_mix = mix(ex, "year")
nat_mix["segment"] = [str(seg_of(f"{y}-06")) if y != 2021 else "2–3" for y in nat_mix.index]   # 2021 straddles July 2021
display(nat_mix.style.format("{:.0%}", subset=[c for c in nat_mix if c not in ("segment", "mean score", "certificates")])
        .format("{:.2f}", subset=["mean score"]).format("{:,.0f}", subset=["certificates"]))
nat_mix_r = mix(exr, "year")
print("with completed renovations, mean score by year:", nat_mix_r["mean score"].round(2).to_dict())

# %% [markdown]
# **Composition.** Smaller homes tend to get worse classes, and the mean floor area of certified existing homes falls
# over the period. The national series is directly standardised to the 2017–last-full-year mix of floor-area bands
# (< 60, 60–90, 90–120, ≥ 120 m²) and region (mainland, Madeira). The file gives only a mean area per município ×
# month × class row, so the band uses the **município × month mean area across all classes** (a row-level band would
# condition on the class itself). It is a crude proxy for home size; years where a cell is empty are standardised over
# the cells present.

# %%
cellarea = ex[ex.area.notna()].groupby(["month", "mun_code"]).apply(lambda g: (g.area * g.n).sum() / g.n.sum(), include_groups=False).rename("area_cell")
ex2 = ex.join(cellarea, on=["month", "mun_code"])
ex2["area_band"] = pd.cut(ex2.area_cell, [0, 60, 90, 120, np.inf], labels=["<60", "60–90", "90–120", "≥120"])
cellw = ex2[ex2.year.between(SEG_START, LAST_FULL)].groupby(["area_band", "region"], observed=True).n.sum()
cellw = cellw / cellw.sum()
cell_score = ex2.groupby(["year", "area_band", "region"], observed=True).apply(lambda g: (g.n * g.score).sum() / g.n.sum(), include_groups=False)
cs_ = cell_score.unstack(["area_band", "region"]).reindex(columns=cellw.index)
std_series = cs_.mul(cellw, axis=1).sum(axis=1) / cs_.notna().mul(cellw, axis=1).sum(axis=1)   # over the cells present
nat_mix["mean score (standardised)"] = std_series
nat_mix["mean floor area"] = ex2.groupby("year").apply(lambda g: (g.area * g.n).sum() / g.n[g.area.notna()].sum(), include_groups=False)

T975 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 11: 2.20, 12: 2.18}

# Monthly series from 2017, raw and standardised to the same floor-area × region mix (monthly cells).
cell_m = ex2.groupby(["month", "area_band", "region"], observed=True).apply(lambda g: (g.n * g.score).sum() / g.n.sum(), include_groups=False)
cm_ = cell_m.unstack(["area_band", "region"]).reindex(columns=cellw.index)
mon["score_std"] = (cm_.mul(cellw, axis=1).sum(axis=1) / cm_.notna().mul(cellw, axis=1).sum(axis=1)).set_axis(pd.to_datetime(cm_.index)).reindex(mon.index)

def wls_hac(y, X, w, lag=12):
    """Weighted least squares (weights: certificates per month) with a Newey–West (Bartlett, `lag` months) covariance,
    because consecutive months are correlated. Returns coefficients and standard errors."""
    sw = np.sqrt(w / w.mean()); Xw = X * sw[:, None]; yw = y * sw
    beta = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    u = (Xw * (yw - Xw @ beta)[:, None])
    S = u.T @ u
    for L in range(1, lag + 1):
        G = u[L:].T @ u[:-L]; S += (1 - L / (lag + 1)) * (G + G.T)
    B = np.linalg.inv(Xw.T @ Xw)
    return beta, np.sqrt(np.diag(B @ S @ B))

def monthly_trends(col):
    m = mon.loc[mon.index >= f"{SEG_START}-01-01", [col, "n"]].dropna()
    t = ((m.index - pd.Timestamp(f"{SEG_START}-01-01")).days / 365.25).values
    step = (m.index >= pd.Timestamp(f"{CUR}-01")).astype(float)
    y, w = m[col].values, m.n.values.astype(float)
    one = np.ones_like(t)
    out = {}
    b, se = wls_hac(y, np.column_stack([one, t]), w); out["trend only"] = (b[1], se[1])
    b, se = wls_hac(y, np.column_stack([one, t, step]), w); out["trend with a step at 2021-07"] = (b[1], se[1]); out["step at 2021-07"] = (b[2], se[2])
    for lab, keep in [("2017-01 to 2021-06", step == 0), ("2021-07 on", step == 1)]:
        b, se = wls_hac(y[keep], np.column_stack([one[keep], t[keep]]), w[keep]); out[lab] = (b[1], se[1])
    return pd.DataFrame(out, index=["coef", "se"]).T.assign(lo=lambda x: x.coef - 1.96 * x.se, hi=lambda x: x.coef + 1.96 * x.se)

trend_raw = monthly_trends("score"); trend_std = monthly_trends("score_std")
display(pd.concat({"raw": trend_raw, "standardised (floor area, region)": trend_std}).style.format("{:+.4f}")
        .set_caption(f"national monthly mean class score, {SEG_START}-01 to {hab.month.max()}: slope in class points a year (step: points)"))
nat_slope_raw = (trend_raw.loc["trend with a step at 2021-07", "coef"], 1.96 * trend_raw.loc["trend with a step at 2021-07", "se"])
nat_slope_std = (trend_std.loc["trend with a step at 2021-07", "coef"], 1.96 * trend_std.loc["trend with a step at 2021-07", "se"])
SEG_Y = list(range(SEG_START, LAST_FULL + 1))
nat_mix[["mean score", "mean score (standardised)", "mean floor area", "segment"]].round(2)

# %% [markdown]
# ### 2d. By município, with uncertainty
# Per município, a weighted least-squares slope of the yearly mean score on year over **2017 to the last full year**
# (inside one segment). Each yearly mean has a sampling variance (the within-year variance of class scores ÷ n); the
# slope's SE is the larger of the sampling-based SE and the residual-based SE (which also captures extra year-to-year
# noise, e.g. batches of certificates), with a t quantile for the residual degrees of freedom. Kept: municípios with
# at least 30 existing-home certificates in every year. A município is **improving** or **worsening** only when its 95%
# interval excludes 0; the rest show **no clear trend**. Slopes are also shrunk toward the national slope (empirical
# Bayes, method of moments) for mapping.

# %%
# Trend periods: calendar years, with 2021 split at the July 2021 rule change.
PER_T = {**{str(y): y + 0.5 for y in range(2014, LAST_FULL + 1) if y != 2021}, "2021H1": 2021.25, "2021H2": 2021.75}
for _d in (ex, exr):
    _d["per"] = np.where(_d.year.eq(2021), np.where(_d.month.str[5:].astype(int) <= 6, "2021H1", "2021H2"), _d.year.astype(str))
SEG_P = [k for k in PER_T if SEG_START <= PER_T[k] < LAST_FULL + 1]

def mun_year(df, years, key="year"):
    g = df[df[key].isin(years)].dropna(subset=["mun_code"]).rename(columns={key: "_k"}).drop(columns=["year"] if key != "year" else [])
    g = g.rename(columns={"_k": "year"})
    def agg(x):
        n = x.n.sum(); mu = (x.n * x.score).sum() / n
        var = (x.n * (x.score - mu) ** 2).sum() / max(n - 1, 1)
        return pd.Series({"n": n, "score": mu, "var_mean": var / n, "poor": x.n[x.cls.isin(["E", "F"])].sum() / n})
    return g.groupby(["mun_code", "year"]).apply(agg, include_groups=False).reset_index()

def slopes(df, pers, min_year=30):
    """Per município: weighted fit of the period mean score on [1, time, step at July 2021]; the slope is the
    within-rules trend (the step absorbs the 2021 rule change)."""
    my = mun_year(df, pers, key="per")
    out = {}
    for m_, d in my.groupby("mun_code"):
        if len(d) < len(pers) or d.n.min() < min_year:
            continue
        tt = d.year.map(PER_T).values
        x = tt - tt.mean(); w = 1 / d.var_mean.values
        X = np.column_stack([np.ones_like(x), x, (tt > 2021.5).astype(float)])
        XtWX = X.T @ (X * w[:, None]); beta = np.linalg.solve(XtWX, X.T @ (w * d.score.values))
        se_samp = np.sqrt(np.linalg.inv(XtWX)[1, 1])
        resid = d.score.values - X @ beta; dfree = len(x) - 3
        s2 = (w * resid ** 2).sum() / dfree
        se = max(se_samp, se_samp * np.sqrt(s2))
        out[m_] = {"slope": beta[1], "slope_se_sampling": se_samp, "slope_se": se, "t975": T975.get(dfree, 1.96),
                   "step": beta[2], "poor_slope": np.linalg.lstsq(X * np.sqrt(w)[:, None], d.poor.values * np.sqrt(w), rcond=None)[0][1],
                   "first": d.score.iloc[0], "last": d.score.iloc[-1], "certificates": d.n.sum()}
    s = pd.DataFrame(out).T
    s["slope_lo"] = s.slope - s.t975 * s.slope_se; s["slope_hi"] = s.slope + s.t975 * s.slope_se
    s["trend_class"] = np.select([s.slope_hi < 0, s.slope_lo > 0], ["improving", "worsening"], default="no clear trend")
    b_nat = np.average(s.slope, weights=1 / s.slope_se ** 2)
    tau2 = max(np.var(s.slope, ddof=1) - np.mean(s.slope_se ** 2), 0)
    wgt = tau2 / (tau2 + s.slope_se ** 2)
    s["slope_eb"] = wgt * s.slope + (1 - wgt) * b_nat
    s.attrs.update(b_nat=b_nat, tau=np.sqrt(tau2))
    return s

sl = slopes(ex, SEG_P)
print(f"periods: {SEG_P}; median município step at July 2021 {sl.step.median():+.3f}")
sl["name"] = sl.index.map(mun_name)
counts = sl.trend_class.value_counts()
print(f"municípios kept ({SEG_START}–{LAST_FULL}): {len(sl)} of {st.mun_code.nunique()}")
print(counts.to_dict(), f"· expected by chance alone at 95% ≈ {0.05 * len(sl):.0f} (split between both sides)")
print(f"median SE of a slope: {sl.slope_se.median():.3f} (sampling-only {sl.slope_se_sampling.median():.3f}) · "
      f"between-município SD of true slopes (EB): {sl.attrs['tau']:.3f} · national slope {sl.attrs['b_nat']:+.3f}")
fmt = {"slope": "{:+.3f}", "slope_lo": "{:+.3f}", "slope_hi": "{:+.3f}", "slope_eb": "{:+.3f}", "poor_slope": "{:+.1%}", "certificates": "{:,.0f}"}
display(sl[sl.trend_class == "improving"].sort_values("slope")[["name", "slope", "slope_lo", "slope_hi", "slope_eb", "poor_slope", "certificates"]].head(10).style.format(fmt).set_caption("improving (95%)"))
display(sl[sl.trend_class == "worsening"].sort_values("slope", ascending=False)[["name", "slope", "slope_lo", "slope_hi", "slope_eb", "poor_slope", "certificates"]].head(10).style.format(fmt).set_caption("worsening (95%)"))

# %% [markdown]
# An ordinal (cumulative-logit) model of class counts with segment terms, município slopes and floor area would be the
# full version of this section; it needs statsmodels, which is not installed in this environment. The weighted slopes
# above with conservative SEs, plus the standardised national series, are the substitute.
#
# ### Q9 findings (computed)

# %%
s0, s1 = nat_mix.loc[SEG_START], nat_mix.loc[LAST_FULL]
br = breaks.loc[METHOD_BREAKS[:2]]   # the two detected breaks; July 2021 is added by date
print("\n".join([
    f"- The series has three rule changes: {br.index[0]:%m/%Y} ({br.iloc[0]:+.2f} class points in one month; tighter reference U-values, "
    f"Portaria 349-B/2013, Tabela I.01), {br.index[1]:%m/%Y} ({br.iloc[1]:+.2f}; probably Portaria 319/2016, tables not held) and 07/2021 "
    f"(the 2020 regime; {step_2021:+.2f} between the quarters either side, below the detection threshold). Floor area and CO₂ per m² stay flat "
    "across them. Years on different sides of a change can't be compared.",
    f"- Within {SEG_START}–{LAST_FULL}: existing homes certified in A+–B- go from {s0['good A+–B-']:.0%} to {s1['good A+–B-']:.0%}, in E–F from "
    f"{s0['poor E–F']:.0%} to {s1['poor E–F']:.0%}. With a step at July 2021, the mean score moves {nat_slope_raw[0]:+.3f} a year "
    f"(95% ± {nat_slope_raw[1]:.3f}; {nat_slope_std[0]:+.3f} after standardising floor area and region), and the step is "
    f"{trend_raw.loc['step at 2021-07', 'coef']:+.2f}. Under the current rules alone (from 07/2021): {trend_raw.loc['2021-07 on', 'coef']:+.3f} a year "
    f"(95% {trend_raw.loc['2021-07 on', 'lo']:+.3f} to {trend_raw.loc['2021-07 on', 'hi']:+.3f}).",
    f"- By município ({SEG_START}–{LAST_FULL}, with a step at July 2021), most trends can't be told apart from zero: {counts.get('no clear trend', 0)} of {len(sl)} show no clear trend, "
    f"{counts.get('improving', 0)} improve and {counts.get('worsening', 0)} worsen with 95% confidence (about {0.05 * len(sl):.0f} would by chance alone).",
    *[f"- Another large monthly change, {b_:%m/%Y} ({breaks[b_]:+.2f}), follows a temporary dip in the preceding months and is not a level shift."
      for b_ in others],
    "- This is the flow of homes that changed hands, not the stock: it can't say whether the stock meets the EU 2030 target.",
]))

# %% [markdown]
# ## 3. Write the data contract
#
# - `parish_q8.csv`: certificates (without and with post-2021 homes), dwellings, coverage ratios, `show_coverage` and the
#   driver variables per parish, plus the selection measures (D, newer-than-stock).
# - `municipio_q8.csv`: coverage per município from all its certificates.
# - `municipio_q9.csv`: per município, yearly mean score and E–F share (existing homes), slope with SE, interval,
#   trend class and shrunk slope for 2017–last full year.
# - `figures/q8_distrito.csv`, `figures/q8_drivers.csv`, `figures/q8_selection.csv`, `figures/q9_national.csv`,
#   `figures/q9_monthly.csv`, `figures/q9_breaks.csv`; rows in `figures/sensitivity.csv`.
# - `facts_q8q9.json`.

# %%
p8 = cv[["name", "mun_code", "certificates", "certificates_all", "N_ALOJAMENTOS_FAMILIARES", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL",
         "coverage", "coverage_all", "coverage_usual", "show_coverage", "income_2021", "rented", "new_buildings", "flats", "vacant_second",
         "density_log"]].rename(columns={"N_ALOJAMENTOS_FAMILIARES": "dwellings", "N_ALOJAMENTOS_FAM_CLASS_RHABITUAL": "dwellings_usual"}).join(sel)
p8.index.name = "code"
out = p8.reset_index()
for c in ["certificates", "certificates_all", "dwellings", "dwellings_usual", "income_2021"]:
    out[c] = out[c].round(0).astype("Int64")
num = ["coverage", "coverage_all", "coverage_usual", "rented", "new_buildings", "flats", "vacant_second", "density_log", "D", "newer_than_stock",
       "D_houses", "newer_than_stock_houses"]
assert np.isfinite(out.density_log).all()
out[num] = out[num].round(4)
assert out.code.is_unique and len(out) == len(ref) and out.dwellings.gt(0).all()
assert not out.loc[out.show_coverage, "coverage"].isna().any()
out.to_csv(OUT / "parish_q8.csv", index=False)

mdw = bg.N_ALOJAMENTOS_FAMILIARES.groupby(bg.index.str[:4]).sum()
mcert = det[~det.post2021].groupby("mun_code").size()
pd.DataFrame({"certificates": mcert, "dwellings": mdw, "coverage": (mcert / mdw).round(4)}).rename_axis("mun_code").reset_index().to_csv(OUT / "municipio_q8.csv", index=False)

my = mun_year(ex, list(range(2014, LAST_FULL + 1))).set_index(["mun_code", "year"])[["n", "score", "poor"]].unstack("year")
my.columns = [f"{a}_{y}" for a, y in my.columns]
m9 = pd.DataFrame(index=sorted(st.mun_code.dropna().unique())).join(my)
m9["name"] = m9.index.map(mun_name)
m9 = m9.join(sl[["slope", "slope_se", "slope_lo", "slope_hi", "trend_class", "slope_eb", "poor_slope"]])
# For the site's map: the trend class as a number (−1 improving, 0 no clear trend, +1 worsening), the certificates behind
# it, and the slope in class steps per decade (negative = better classes), with its 95% interval.
m9["trend"] = m9.trend_class.map({"improving": -1, "no clear trend": 0, "worsening": 1})
m9["n_trend"] = sl.certificates.reindex(m9.index)
for a, b in [("slope", "slope_decade"), ("slope_lo", "slope_decade_lo"), ("slope_hi", "slope_decade_hi")]:
    m9[b] = m9[a] * 10
m9.index.name = "mun_code"
m9.round(4).reset_index().to_csv(OUT / "municipio_q9.csv", index=False)

bd.round(4).to_csv(OUT / "figures/q8_distrito.csv")
drv.columns = [f"{a} · {b}" for a, b in drv.columns]
drv.assign(rho=marg).round(4).rename_axis("driver").to_csv(OUT / "figures/q8_drivers.csv")
covq.round(4).to_csv(OUT / "figures/q8_selection.csv")
nat_mix.round(4).to_csv(OUT / "figures/q9_national.csv")
mon.round(3).rename_axis("month").to_csv(OUT / "figures/q9_monthly.csv")
pd.DataFrame({"delta_score": breaks}).round(3).rename_axis("month").to_csv(OUT / "figures/q9_breaks.csv")
log_sensitivity(OUT / "figures/sensitivity.csv", "q8_q9", [
    {"indicator": "coverage", "choice": "numerator without post-2021 homes", "value": "default", "metric": "share", "result": nat_cov, "rho_vs_default": 1.0},
    {"indicator": "coverage", "choice": "numerator with post-2021 homes", "value": "", "metric": "share", "result": len(det) / bg.N_ALOJAMENTOS_FAMILIARES.sum(),
     "rho_vs_default": rho(cv.coverage, cv.coverage_all)},
    *[{"indicator": "coverage drivers", "choice": f"R², {k}", "value": "", "metric": "r2", "result": v, "rho_vs_default": np.nan} for k, v in r2s.items()],
    {"indicator": "Q9 national trend", "choice": f"monthly slope {SEG_START}–{hab.month.max()}, step at 2021-07", "value": "default", "metric": "slope", "result": nat_slope_raw[0], "rho_vs_default": np.nan},
    {"indicator": "Q9 national trend", "choice": "same, standardised for floor area and region", "value": "", "metric": "slope", "result": nat_slope_std[0], "rho_vs_default": np.nan},
    {"indicator": "Q9 national trend", "choice": "monthly slope, no step (previous)", "value": "", "metric": "slope", "result": trend_raw.loc["trend only", "coef"], "rho_vs_default": np.nan},
    {"indicator": "Q9 national trend", "choice": "monthly slope from 2021-07 only", "value": "", "metric": "slope", "result": trend_raw.loc["2021-07 on", "coef"], "rho_vs_default": np.nan},
    {"indicator": "Q9 national trend", "choice": "monthly slope 2017-01 to 2021-06 only", "value": "", "metric": "slope", "result": trend_raw.loc["2017-01 to 2021-06", "coef"], "rho_vs_default": np.nan},
    {"indicator": "coverage selection", "choice": "newer-than-stock, all certificates (median parish)", "value": "", "metric": "pp", "result": sel.newer_than_stock.median() * 100, "rho_vs_default": np.nan},
    {"indicator": "coverage selection", "choice": "newer-than-stock, whole-building certificates (median parish)", "value": "", "metric": "pp", "result": sel.newer_than_stock_houses.median() * 100, "rho_vs_default": np.nan},
])

facts = {
    "built": NOW(), "build_id": BUILD_ID, "notebook": "notebooks/q8_q9_coverage_flow.ipynb",
    "coverage": round(float(nat_cov), 4), "coverage_usual": round(float(nat_cov_usual), 4),
    "coverage_median_parish": round(float(cv.coverage.median()), 4),
    "coverage_interior": round(float(cov_interior), 4), "coverage_rest": round(float(cov_rest), 4),
    "coverage_r2_drivers_min": round(float(min(r2s["weighted"], r2s["unweighted"])), 2),
    "coverage_r2_drivers_max": round(float(max(r2s["weighted"], r2s["unweighted"])), 2),
    "coverage_r2_fe": round(float(r2s["weighted + distrito FE"]), 2),
    "coverage_robust_drivers": stable,
    "certificates_pre2021": int(pre.sum()),
    "coverage_D_median": round(float(sel.D.median()), 2),
    "coverage_newer_lowest": round(float(lo_q.newer_than_stock), 4), "coverage_newer_highest": round(float(hi_q.newer_than_stock), 4),
    # range of the per-coverage-fifth medians (the "whether coverage is high or low" claim); _national is the pooled gap
    "coverage_newer_houses_pp_min": round(float(covq.newer_than_stock_houses.min() * 100), 0),
    "coverage_newer_houses_pp_max": round(float(covq.newer_than_stock_houses.max() * 100), 0),
    "coverage_newer_houses_pp_national": round(float((nat_bands_h[BANDS[-2:]].sum() - nat_bgri[BANDS[-2:]].sum()) * 100), 0),
    "certificates_issued_10y": issued_10y, "certificates_issued_from": str(_first), "certificates_issued_to": str(_last),
    "certificates_valid_file": int(len(det)), "certificates_excess": round(len(det) / issued_10y - 1, 4),
    "certificates_excess_nonres": round(len(_nr) / issued_10y_nr - 1, 4),
    "certificates_excess_mun_p10": round(float(gap.ratio.quantile(.1) - 1), 4),
    "certificates_excess_mun_p90": round(float(gap.ratio.quantile(.9) - 1), 4),
    "q9_break_1": f"{br.index[0]:%Y-%m}", "q9_break_2": f"{br.index[1]:%Y-%m}", "q9_break_3": CUR,
    "q9_segment_start": SEG_START, "q9_last_full_year": LAST_FULL, "q9_current_rules_from": CUR, "q9_current_first_year": CUR_FIRST_YEAR,
    "q9_step_2021": round(float(trend_raw.loc["step at 2021-07", "coef"]), 3),
    "q9_slope_current": round(float(trend_raw.loc["2021-07 on", "coef"]), 4),
    "q9_slope_current_lo": round(float(trend_raw.loc["2021-07 on", "lo"]), 4), "q9_slope_current_hi": round(float(trend_raw.loc["2021-07 on", "hi"]), 4),
    "q9_slope_nostep": round(float(trend_raw.loc["trend only", "coef"]), 4),
    "q9_good_start": round(float(s0["good A+–B-"]), 4), "q9_good_last": round(float(s1["good A+–B-"]), 4),
    "q9_poor_start": round(float(s0["poor E–F"]), 4), "q9_poor_last": round(float(s1["poor E–F"]), 4),
    "q9_slope": round(float(nat_slope_raw[0]), 3), "q9_slope_std": round(float(nat_slope_std[0]), 3),
    "q9_mun_kept": int(len(sl)), "q9_mun_improving": int(counts.get("improving", 0)),
    "q9_mun_worsening": int(counts.get("worsening", 0)), "q9_mun_unclear": int(counts.get("no clear trend", 0)),
    "q9_mun_chance": int(round(0.05 * len(sl))),
}
json.dump(facts, open(OUT / "facts_q8q9.json", "w"), indent=1, ensure_ascii=False)
update_manifest(ROOT, OUT, "q8_q9_coverage_flow",
                inputs=[ROOT / "data/interim/parishes.geojson", sce_dir(ROOT) / "Não Residenciais - Detalhe.csv", *sorted(Path(p) for p in glob.glob(str(RAW / "sce/estatisticas/*.csv"))), RAW / "ine/ind_0012748_2021.json", OUT / "parish_q1q2.csv", *[RAW / "bgri_2021/BGRI21_CONT/BGRI21_CONT.gpkg", RAW / "bgri_2021/BGRI21_MAD/BGRI21_MAD.gpkg"]],
                outputs=[f for f in written(OUT) if f.name != "manifest.json"])
facts

# %% [markdown]
# ## 4. Figures: first look at how they would appear on the site

# %%
from importlib import reload
import pipeline.viz as V
reload(V)
SRC8 = "Fonte: ADENE, SCE, certificados energéticos válidos (fev. 2026); INE, Censos 2021 (BGRI)."
SRC9 = f"Fonte: ADENE, SCE, estatísticas mensais de certificados emitidos (2014 a {hab.month.max()})."
G = gpd.read_file(ROOT / "data/interim/parishes.geojson").set_index("code")[["geometry"]]
CB = [0.1, 0.2, 0.3, 0.4]

# %% [markdown]
# ### Q8-A · Coverage map
# **Answers** "where can the atlas see?" (the annex map). **Works:** its own scale; cities and the coast are visibly
# better covered; parishes with no matched certificate are hatched, not drawn as 0%. **Weak:** certificates, not homes.

# %%
fr = V.Frame("O atlas vê melhor as cidades e o litoral",
             "Certificados energéticos válidos por cada 100 alojamentos familiares (Censos 2021), por freguesia, sem as casas "
             "construídas depois dos Censos.", SRC8, body_h=V.map_height(G, 470),
             legend=V.ramp_legend(V.WINTER, ["0", "10", "20", "30", "40", "+"], hatch_label="Sem certificados associados"))
V.choropleth(fr, G, cv.coverage, cv.show_coverage, breaks=CB);

# %% [markdown]
# ### Q8-B · What goes with coverage
# **Answers** "does coverage follow the market or income?" **Works:** one dot per driver with its 95% interval, for the
# weighted and unweighted fits. **Weak:** standardised coefficients are abstract; the labels must be plain words.

# %%
lab = {"income_2021": "Rendimento médio", "rented": "Casas arrendadas", "new_buildings": "Edifícios de 2001–2021",
       "flats": "Edifícios com 3+ alojamentos", "vacant_second": "Vagos ou segunda habitação", "density_log": "Densidade populacional"}
fw, fu = fits["weighted"].loc[DRIVERS], fits["unweighted"].loc[DRIVERS]
order = fw.coef.sort_values().index
fr = V.Frame("A cobertura segue o mercado da habitação",
             "Efeito de cada característica da freguesia na cobertura, mantendo as outras fixas (logaritmo da cobertura, variáveis "
             "padronizadas). Barras: intervalo de 95% (erros agrupados por distrito).", SRC8, body_h=240,
             legend=V.key_legend([("dot", V.WINTER[4], "Ponderado pelos alojamentos"), ("dot", V.SUMMER[3], "Sem ponderação")]))
ax = fr.ax(200, 0, 520, 200)
ax.axvline(0, color=V.AXIS, lw=1)
for k, (f, c, off) in enumerate([(fw, V.WINTER[4], -0.15), (fu, V.SUMMER[3], 0.15)]):
    yy = np.arange(len(order)) + off; se = f.loc[order, "se_cluster"]
    ax.hlines(yy, f.loc[order, "coef"] - 1.96 * se, f.loc[order, "coef"] + 1.96 * se, color=c, lw=1.5)
    ax.scatter(f.loc[order, "coef"], yy, color=c, s=30, zorder=3)
ax.set_yticks(range(len(order)), [lab[k] for k in order]); ax.set_xlabel("menos cobertura ←   → mais cobertura")
V.style_axis(ax, xgrid=True, ygrid=False)

# %% [markdown]
# ### Q9-A · Class mix by year, existing homes
# **Answers** "are newly certified existing homes getting better?" nationally. **Works:** 100% stacked bars with both
# method breaks marked. **Weak:** a flow, not the stock.

# %%
CLS_COL = ["#10427b", "#406b9b", "#7094ba", "#a2bfda", "#e2e2dc", "#eebc92", "#db9061", "#af2f09"]
nm = nat_mix.loc[nat_mix.index <= hab.year.max()]
fr = V.Frame("Classes energéticas dos certificados de habitações existentes, por ano",
             f"Parte dos certificados emitidos para habitações existentes em cada ano, por classe energética. {hab.year.max()}: até {hab.month.max()[5:]}/{hab.year.max()}. "
             "Linhas: mudanças nas regras de cálculo (2016, 2017 e julho de 2021).",
             SRC9, body_h=260, legend=V.key_legend([("bar", c, l) for c, l in zip(CLS_COL, CLS)]))
ax = fr.ax(40, 0, 690, 230)
bottom = np.zeros(len(nm))
for c, col in zip(CLS, CLS_COL):
    ax.bar(nm.index, nm[c], bottom=bottom, color=col, width=0.75, edgecolor=V.PAPER, linewidth=0.8); bottom += nm[c].values
for b_ in METHOD_BREAKS:
    ax.axvline(b_.year - 0.5 + (b_.month - 1) / 12, color=V.INK, lw=0.8, ls=":")
ax.set_xticks(nm.index, [str(y) for y in nm.index]); ax.set_ylim(0, 1); ax.set_yticks([0, .5, 1], ["0%", "50%", "100%"])
V.style_axis(ax, ygrid=False)

# %% [markdown]
# ### Q9-B · Trend by município since 2017
# **Answers** "where is the flow improving?" **Works:** shrunk slopes, so noisy municípios are pulled to the national
# value; municípios without a clear trend are drawn in the neutral middle class. **Weak:** município level only.

# %%
mg = G.assign(m=G.index.str[:4], geometry=G.buffer(150)).dissolve("m")   # buffer closes slivers left by simplification
mg["geometry"] = mg.buffer(-150)
vals = sl.slope_eb.astype(float).where(sl.trend_class != "no clear trend", 0.0)
fr = V.Frame("Tendência da classe energética por município",
             f"Tendência da classe média dos certificados de habitações existentes, {SEG_START}–{LAST_FULL}, em pontos de classe por ano "
             "(A+ = 1 … F = 8), descontado o salto das regras de julho de 2021, estimada com aproximação à tendência nacional. Cinzento: sem tendência clara (intervalo de 95% inclui zero).",
             SRC9, body_h=V.map_height(G, 470),
             legend=V.ramp_legend(V.DIVERGING, ["", "−0,25", "−0,15", "−0,05", "+0,05", "+0,15", "+0,25", "/ano"],
                                  hatch_label="Menos de 30 certificados num ano"))
V.choropleth(fr, mg, vals, pd.Series(mg.index.isin(vals.index), index=mg.index), breaks=V.DBREAKS, colors=V.DIVERGING);
