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
# # Q3, Q4 and Q5: the climate, today and tomorrow
#
# **Q3.** Where do poor envelopes meet the coldest winters? Certified dwellings with uninsulated walls in winter zone I3
# (and I2, because I3 holds only 2.7% of certificates).
# **Q4.** Where will homes overheat? Uninsulated roofs and high summer solar exposure of the windows in the hotter
# summer zones (V2/V3; V3 alone for the strict version).
# **Q5.** How sensitive is the picture to warming? If every summer zone shifts one class hotter (V1→V2, V2→V3), which
# homes join the overheating-risk group? A what-if on today's zones, not a climate projection. As set up here it reduces
# to a count of the risky envelopes already in zone V2 (section 4 shows why).
#
# Inputs: the shared certificate table (`pipeline/certificates.py`: SCE residential certificates, Feb 2026 release, with
# parish code, zones, envelope flags and window areas by orientation), `parish_q1q2.csv` for names and the INE parish
# list, INE 0012748 (income, only to test the flags' sensitivity). Outputs go to `site/static/data/` (the data contract).
#
# Diagnostic plots here are for checking only; the published figures are built in the site, not here.

# %%
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from pipeline.certificates import load as load_certificates, sce_dir
from pipeline.census import PERIOD_ORDER as SCE_PERIOD_ORDER
from pipeline.parishes import ine_values
from pipeline.stats import eb_shares, fallback_group, rho, log_sensitivity, wilson
from pipeline.contract import BUILD_ID, NOW, require_same_build, update_manifest, written

RAW = ROOT / "data/raw"
OUT = ROOT / "site/static/data"; (OUT / "figures").mkdir(parents=True, exist_ok=True)
MIN_N = 30          # minimum certificates in the denominator before a raw parish value is shown (as in Q1)
MIN_N_EB = 15       # display floor for shrunk values
pd.set_option("display.width", 160, "display.max_columns", 30)
plt.rcParams.update({"figure.dpi": 90, "axes.spines.top": False, "axes.spines.right": False})

require_same_build(OUT, ["facts.json"])
det = load_certificates(ROOT)
det["period"] = det.period.replace({"≤1918": "≤1945", "1919–1945": "≤1945"})   # as in q1_q2: ≤1918 is too thin
PERIOD_ORDER = ["≤1945"] + [p for p in SCE_PERIOD_ORDER if p not in ("≤1918", "1919–1945")]
ref = pd.read_csv(OUT / "parish_q1q2.csv", dtype={"code": str, "mun_code": str}).set_index("code")
mun_name = det.groupby("mun_code").Concelho.first().str.title()
income = ine_values(RAW / "ine/ind_0012748_2021.json").query("level == 'parish'").set_index("code").value
print(f"{len(det):,} certificates · {det.code.notna().mean():.1%} with a parish · {len(ref):,} parishes")

def sdiv(a, b):
    return a / b if b else np.nan

def checked_eb(k, n, label):
    """eb_shares with the same checks as q1_q2: prior strength below 1,000 and, for every parish with at least MIN_N_EB
    certificates, an interval not far narrower than Wilson (no exclusions: a share that can't be non-zero somewhere is
    handled by the estimator, see §3c, not by leaving it out of the check)."""
    e = eb_shares(k, n, ref.mun_code, fallback_group(ref.index.to_series()))
    assert (e.prior_m.dropna() < 1000).all(), f"{label}: prior strength at the floor"
    s_ = n >= MIN_N_EB
    lo_w, hi_w = wilson(k[s_], n[s_])
    narrow = ((e.hi - e.lo)[s_] < 0.25 * (hi_w - lo_w))
    print(f"{label}: pooled ICC {e.attrs['rho']:.3f} (95% {e.attrs['rho_boot'][0]:.3f}–{e.attrs['rho_boot'][1]:.3f}); "
          f"intervals far narrower than Wilson: {narrow.sum()} of {s_.sum():,}")
    assert narrow.mean() < 0.01, f"{label}: intervals far narrower than Wilson"
    return e

# %% [markdown]
# ## 1. The climate zones
#
# Every certificate carries the winter zone (I1 mild → I3 cold) and summer zone (V1 mild → V3 hot) of its location, set
# by the regulation from município and altitude. Zones are not uniform inside a parish (altitude), so a parish can hold
# certificates in two zones.

# %%
zt = pd.concat({"winter": det.zone_winter.value_counts(), "summer": det.zone_summer.value_counts()}).rename("certificates").to_frame()
zt["share"] = zt.certificates / len(det)
display(zt.style.format({"certificates": "{:,}", "share": "{:.1%}"}))
pd.crosstab(det.zone_winter, det.zone_summer, margins=True).style.format("{:,}")

# %% [markdown]
# Per parish: the share of its certificates in each zone, and the dominant zone. "Mixed" parishes (dominant zone under
# 80% of certificates) show where altitude splits a parish.

# %%
pz = det.dropna(subset=["code"])
zw = pd.crosstab(pz.code, pz.zone_winter, normalize="index").reindex(columns=["I1", "I2", "I3"], fill_value=0)
zs = pd.crosstab(pz.code, pz.zone_summer, normalize="index").reindex(columns=["V1", "V2", "V3"], fill_value=0)
zones = pd.DataFrame({"zone_winter": zw.idxmax(axis=1), "zone_winter_share": zw.max(axis=1),
                      "zone_summer": zs.idxmax(axis=1), "zone_summer_share": zs.max(axis=1),
                      "share_i3": zw.I3, "share_i2i3": zw.I2 + zw.I3, "share_v3": zs.V3, "share_v1": zs.V1})
print(f"parishes with certificates: {len(zones):,}")
print(f"mixed winter zone (dominant < 80%): {(zones.zone_winter_share < .8).sum():,} · mixed summer zone: {(zones.zone_summer_share < .8).sum():,}")
pd.concat({"winter": zones.zone_winter.value_counts(), "summer": zones.zone_summer.value_counts()}).rename("parishes (dominant zone)").to_frame()

# %% [markdown]
# ## 2. Q3: poor envelopes in the coldest winters
#
# ### 2a. Does insulation follow the climate?
# If the stock had adapted to its climate, the coldest zone would have the best envelopes. Same element shares as Q1,
# split by winter zone. Walls: not credited with insulation (`wall_uninsulated_high`, the certificate's reading) and,
# beside it, recorded explicitly as uninsulated (`wall_uninsulated_low`).
#
# What the data can and can't show: the regulation's zone requirements are *levels* of insulation (U-values for new
# and renovated buildings, tighter in I2 and I3), and before 1991 there were no requirements at all. A label that says
# only "insulated or not" can't see thicker insulation in the cold zones. The question it can answer is whether walls
# are *as often uninsulated* in the cold zones, which matters most for homes built before or under the first
# regulation, where insulation, if any, was added by owners.
#
# Two corrections make the comparison fair:
# - **Madeira is left out of the zone comparison.** Its certificates are all I1 and its certifiers rarely use the
#   default wall type, which changes the I1 explicit wall reading (q1_q2 §3).
# - **Age standardisation.** The interior (I2/I3) has older stock, so each zone's rates per construction period are
#   re-weighted to the national (mainland) period mix (direct standardisation). The standardised figures are the ones to
#   quote; the crude ones are kept beside them.

# %%
def shares(df):
    w, g, r = df.wall, df.glass, df.roof
    return pd.Series({
        "n": len(df),
        "wall_uninsulated_low": sdiv((w == "uninsulated").sum(), w.notna().sum()),
        "wall_uninsulated_high": sdiv(w.isin(["uninsulated", "ambiguous"]).sum(), w.notna().sum()),
        "glass_single": sdiv((g == "single").sum(), g.notna().sum()),
        "roof_uninsulated": sdiv((r == "uninsulated").sum(), r.notna().sum()),
    })

ml = det[~det.madeira]
by_winter = ml.groupby("zone_winter").apply(shares, include_groups=False)
by_winter.loc["Mainland"] = shares(ml)
by_winter.loc["Madeira (all I1)"] = shares(det[det.madeira])

FLAG = {"wall_uninsulated_low": ("wall", ["uninsulated"]), "wall_uninsulated_high": ("wall", ["uninsulated", "ambiguous"]),
        "glass_single": ("glass", ["single"]), "roof_uninsulated": ("roof", ["uninsulated"])}
def standardised(df, zonecol, zones_):
    out = {}
    for col, (elem, bad) in FLAG.items():
        x = df[df[elem].notna()].assign(b=lambda d: d[elem].isin(bad))
        wgt = x.period.value_counts(normalize=True)
        out[col] = {z: (x[x[zonecol] == z].groupby("period").b.mean().reindex(wgt.index) * wgt).sum()
                       / wgt[x[x[zonecol] == z].groupby("period").b.mean().reindex(wgt.index).notna()].sum() for z in zones_}
    return pd.DataFrame(out)

by_winter_std = standardised(ml, "zone_winter", ["I1", "I2", "I3"])
by_winter_std.index = [f"{z} (age-standardised)" for z in by_winter_std.index]
i23 = ml.assign(zone_winter=ml.zone_winter.replace({"I2": "I2+I3", "I3": "I2+I3"}))
i23_std = standardised(i23, "zone_winter", ["I1", "I2+I3"])
display(pd.concat([by_winter, by_winter_std]).style.format("{:.1%}").format("{:,.0f}", subset=["n"], na_rep=""))
display(i23_std.style.format("{:.1%}").set_caption("I1 against the two cold zones together, age-standardised (mainland)"))

# Within the regulation's age groups, where the question means something: before 1991 (no thermal rules) and 1991–2005
# (RCCTE 1990). Each group is age-standardised inside itself, as above.
REG_GROUPS = {"before 1991": ["≤1945", "1946–1960", "1961–1970", "1971–1980", "1981–1990"],
              "1991–2005": ["1991–1995", "1996–2000", "2001–2005"]}
reg_cmp = pd.concat({g: standardised(i23[i23.period.isin(ps)], "zone_winter", ["I1", "I2+I3"]) for g, ps in REG_GROUPS.items()})
reg_cmp

# %% [markdown]
# The same comparison within each construction period, I3 against I1 (mainland).

# %%
cell = ml.groupby(["period", "zone_winter"]).apply(
    lambda d: sdiv((d.wall == "uninsulated").sum(), d.wall.notna().sum()), include_groups=False).unstack().reindex(PERIOD_ORDER)
cell.columns = [f"walls uninsulated (low) {c}" for c in cell.columns]
cg = ml.groupby(["period", "zone_winter"]).apply(
    lambda d: sdiv((d.glass == "single").sum(), d.glass.notna().sum()), include_groups=False).unstack().reindex(PERIOD_ORDER)
cg.columns = [f"single glazing {c}" for c in cg.columns]
cnt = ml.groupby(["period", "zone_winter"]).size().unstack().reindex(PERIOD_ORDER)["I3"].rename("I3 certificates")
pd.concat([cell, cg, cnt], axis=1).style.format("{:.0%}").format("{:,.0f}", subset=["I3 certificates"])

# %% [markdown]
# ### 2b. Per parish
#
# For each parish, among its certificates **in zone I3**: how many have walls without insulation in the certificate (and recorded explicitly as uninsulated), and
# what share that is. The same for the two colder zones together (**I2 + I3**). Counts are certificates, not dwellings.
# `show_*` needs at least `MIN_N` certificates with walls in that zone. Parishes that have certificates but none in the
# cold zones are **not applicable** (`na_*`), which is different from "too few": the zone doesn't occur there.
# The I2 + I3 share is also shrunk toward the município (`i23_wall_high_eb`, with a 95% interval), as in Q1.

# %%
def cold(df, zones_, prefix):
    d = df[df.zone_winter.isin(zones_) & df.wall.notna()].dropna(subset=["code"])
    g = d.groupby("code").agg(
        n=("wall", "size"),
        hits_low=("wall", lambda s: (s == "uninsulated").sum()),
        hits_high=("wall", lambda s: s.isin(["uninsulated", "ambiguous"]).sum()),
        glass_n=("glass", lambda s: s.notna().sum()),
        glass_single=("glass", lambda s: (s == "single").sum()))
    out = pd.DataFrame({f"n_{prefix}": g.n, f"{prefix}_wall_count_low": g.hits_low, f"{prefix}_wall_count_high": g.hits_high,
                        f"{prefix}_wall_low": g.hits_low / g.n, f"{prefix}_wall_high": g.hits_high / g.n,
                        f"{prefix}_glass_single": (g.glass_single / g.glass_n).where(g.glass_n >= MIN_N)})
    return out

q3 = cold(det, ["I3"], "i3").join(cold(det, ["I2", "I3"], "i23"), how="outer").reindex(ref.index)
for p in ["i3", "i23"]:
    q3[f"n_{p}"] = q3[f"n_{p}"].fillna(0)
    q3[f"show_{p}"] = q3[f"n_{p}"] >= MIN_N
    q3[f"na_{p}"] = q3[f"n_{p}"].eq(0) & ref.n.gt(0)
e = checked_eb(q3.i23_wall_count_high.fillna(0), q3.n_i23, "i23_wall_high")
q3["i23_wall_high_eb"], q3["i23_wall_high_lo"], q3["i23_wall_high_hi"] = e.eb, e.lo, e.hi
q3["show_i23_wall_high_eb"] = q3.n_i23 >= MIN_N_EB
nat_i3 = shares(det[det.zone_winter == "I3"]); nat_i23 = shares(ml[ml.zone_winter.isin(["I2", "I3"])])
print(f"parishes with any I3 certificate: {q3.n_i3.gt(0).sum():,} · with ≥{MIN_N} (shown): {q3.show_i3.sum():,}")
print(f"parishes with any I2/I3 certificate: {q3.n_i23.gt(0).sum():,} · shown: {q3.show_i23.sum():,} · not applicable (no cold-zone certificates): {q3.na_i23.sum():,}")
print(f"I3 certificates with uninsulated walls: {int(q3.i3_wall_count_low.sum()):,} (low) to {int(q3.i3_wall_count_high.sum()):,} (high)")

# %% [markdown]
# Where are most of them? Parishes ranked by the **count** of I3 certificates with walls without insulation in the certificate
# (in I3 the default type is mostly post-1960 rendered walls with no documented insulation). Counts are
# certificates, not dwellings.

# %%
top = q3[q3.show_i3].join(ref[["name"]]).assign(mun=lambda d: d.index.str[:4].map(mun_name))
cols = ["name", "mun", "n_i3", "i3_wall_count_low", "i3_wall_count_high", "i3_wall_low", "i3_wall_high", "i3_glass_single"]
top.sort_values("i3_wall_count_high", ascending=False)[cols].head(15).style.format(
    {"i3_wall_low": "{:.0%}", "i3_wall_high": "{:.0%}", "i3_glass_single": "{:.0%}"})

# %% [markdown]
# Concentration: how few parishes hold most of the I3 problem?

# %%
c = q3.i3_wall_count_high.dropna().sort_values(ascending=False)
cum = c.cumsum() / c.sum()
print(f"half of I3 certificates with walls without insulation in the certificate sit in {(cum < .5).sum() + 1} parishes; 80% in {(cum < .8).sum() + 1}")
by_dist = det[det.zone_winter == "I3"].groupby("Distrito").apply(shares, include_groups=False).sort_values("n", ascending=False)
by_dist.style.format("{:.0%}").format("{:,.0f}", subset=["n"])

# %% [markdown]
# ### Q3 findings (computed)

# %%
S = by_winter_std; S23 = i23_std
print("\n".join([
    f"- Zone I3 holds {zt.loc[('winter', 'I3'), 'share']:.1%} of certificates ({int(zt.loc[('winter', 'I3'), 'certificates']):,}); "
    f"I2 + I3 {zt.loc[('winter', 'I2'), 'share'] + zt.loc[('winter', 'I3'), 'share']:.0%}.",
    f"- Taking building age into account (mainland, age-standardised), walls are as often uninsulated in the cold zones: not credited with "
    f"insulation {S23.loc['I2+I3', 'wall_uninsulated_high']:.0%} in I2 + I3 against {S23.loc['I1', 'wall_uninsulated_high']:.0%} in I1 "
    f"(explicitly uninsulated {S23.loc['I2+I3', 'wall_uninsulated_low']:.0%} against {S23.loc['I1', 'wall_uninsulated_low']:.0%}); single glazing "
    f"{S23.loc['I2+I3', 'glass_single']:.0%} against {S23.loc['I1', 'glass_single']:.0%}. Homes built before 1991: walls "
    f"{reg_cmp.loc[('before 1991', 'I2+I3'), 'wall_uninsulated_high']:.0%} against {reg_cmp.loc[('before 1991', 'I1'), 'wall_uninsulated_high']:.0%}; "
    f"1991–2005: {reg_cmp.loc[('1991–2005', 'I2+I3'), 'wall_uninsulated_high']:.0%} against {reg_cmp.loc[('1991–2005', 'I1'), 'wall_uninsulated_high']:.0%}. "
    "The labels can't show how much insulation there is.",
    f"- {int(q3.i3_wall_count_low.sum()):,}–{int(q3.i3_wall_count_high.sum()):,} I3 certificates (not dwellings) have uninsulated walls; "
    f"half of them are in {(cum < .5).sum() + 1} parishes.",
    f"- Only {q3.show_i3.sum():,} parishes have at least {MIN_N} I3 certificates with walls; I2 + I3 gives {q3.show_i23.sum():,}. "
    f"{q3.na_i23.sum():,} parishes have no cold-zone certificates at all (not applicable).",
]))

# %% [markdown]
# ## 3. Q4: where will homes overheat?
#
# ### 3a. Defining "high summer solar exposure"
# The certificate gives glazed area by orientation (m²) but no floor area, so "high" is set from the distribution.
#
# **The measure follows the regulation.** The solar energy a window receives in the cooling season depends on its
# orientation: the regulation tabulates it per NUTS III, June to September (Despacho 15793-F/2013, Tabela 05; the same
# values in Manual SCE, Tabela 10). On the mainland, horizontal glazing (skylights) receives 785–865 kWh/m², east,
# south-east, south-west and west 475–515, south only 405–425 (the high summer sun strikes a south façade at a steep
# angle) and north 220–225. So each certificate gets a **summer solar exposure** (`solar_summer`, kWh) = Σ over
# orientations of glazed area × the tabulated energy for its NUTS III (`pipeline/certificates.py`). An earlier version
# summed only south, south-west and west glass ("the afternoon sun"); it left out east, south-east and skylights and
# gave south the most weight, the reverse of the regulation. It is kept as a check. No shading and no glass type
# (solar factor): the file has neither in a usable form, so this is exposure, not gains.
#
# Two further points:
# - **Unoriented rows.** Some window rows of a certificate have no orientation. `solar_summer_scaled` scales the
#   oriented exposure up to the certificate's total glazed area.
# - **Unit size.** Houses (Edifício) have more glazing than flats (Fração), so an absolute threshold mostly flags
#   houses. The threshold is therefore the **median within building type**.
#
# Default: `solar_summer_scaled` at or above the median of its building type. The S/SW/W variants and the national-median
# variant are kept as sensitivity rows, and the whole range across variants is quoted wherever heat and income appear
# together.

# %%
o = det.has_orientation.eq(True)
sws = det.glass_sw_scaled.where(o)
sol = det.solar_summer_scaled.where(o)
MED_SOL = sol.groupby(det.Tipo_Edificio).median()
print("median summer solar exposure (kWh, June–September) by building type:", MED_SOL.round(0).to_dict())
MED_TYPE = sws.groupby(det.Tipo_Edificio).median()
MED_RAW, MED_SCALED, T67 = float(det.glass_sw.where(o).median()), float(sws.median()), float(sws.quantile(2 / 3))
share_sw = (det.glass_sw / det.glass_area_oriented).where(o & det.glass_area_oriented.gt(0))
partial = o & (det.glass_area_oriented < 0.99 * det.glass_area)
print(f"certificates with oriented windows: {o.sum():,} ({o.mean():.0%}); {partial[o].mean():.1%} of them have some unoriented rows")
print("median S+SW+W area (scaled) by building type:", MED_TYPE.round(2).to_dict(), f"· national {MED_SCALED:.2f} m² (raw {MED_RAW:.2f})")
fig, ax = plt.subplots(figsize=(7, 2.4))
for t, c in [("Edifício", "#c66335"), ("Fração", "#7094ba")]:
    ax.hist(sws[det.Tipo_Edificio.eq(t)].clip(upper=30).dropna(), bins=60, alpha=0.6, color=c, label=t)
ax.legend(fontsize=8); ax.set_title("Diagnostic: S+SW+W glazed area per certificate, scaled (m², capped at 30)", fontsize=9, loc="left"); plt.tight_layout()

# %% [markdown]
# ### 3b. The risk flag
# A certificate is **at risk of overheating** when its main roof is uninsulated **and** its windows' summer solar
# exposure is high, and it is in summer zone V2 or V3. **Strict**: V3 only. The denominator is certificates with both a roof and oriented
# windows recorded (the flag can't be computed otherwise), in any summer zone, so V1 certificates count as not at risk.

# %%
base = det.roof.notna() & o
roof_bad = det.roof.eq("uninsulated")
large = {"solar exposure, type median (default)": sol >= det.Tipo_Edificio.map(MED_SOL),
         "solar exposure, national median": sol >= float(sol.median()),
         "solar exposure, top tercile by type": sol >= det.Tipo_Edificio.map(sol.groupby(det.Tipo_Edificio).quantile(2 / 3)),
         "S/SW/W area, type median (previous default)": sws >= det.Tipo_Edificio.map(MED_TYPE),
         "S/SW/W area, national median": sws >= MED_SCALED,
         "S/SW/W area, national median raw": det.glass_sw >= MED_RAW,
         "S/SW/W area, top tercile": sws >= T67,
         "half of glazing faces S/SW/W": share_sw >= 0.5}
DEFAULT = "solar exposure, type median (default)"
hot = det.zone_summer.isin(["V2", "V3"]); v3 = det.zone_summer.eq("V3"); v2 = det.zone_summer.eq("V2")
det["heat_base"] = base
det["heat_risk"] = base & roof_bad & large[DEFAULT] & hot
det["heat_risk_strict"] = base & roof_bad & large[DEFAULT] & v3
det["heat_v2_exposed"] = base & roof_bad & large[DEFAULT] & v2
print(f"base (roof + oriented windows): {base.sum():,} certificates, {base.mean():.0%} of all")
print(f"overlap of roof rows with oriented windows: {sdiv(base.sum(), det.roof.notna().sum()):.0%} of certificates with a roof")
print("share passing the default 'large' threshold, by type:", det[base].groupby("Tipo_Edificio").apply(lambda d: large[DEFAULT][d.index].mean(), include_groups=False).round(3).to_dict())

# %% [markdown]
# Who is in the base? Roofs are recorded mostly for houses and top-floor flats, so the flag speaks for that part of the
# stock only.

# %%
pd.DataFrame({"all certificates": det.Tipo_Edificio.value_counts(normalize=True),
              "heat base": det.loc[base, "Tipo_Edificio"].value_counts(normalize=True),
              "at risk": det.loc[det.heat_risk, "Tipo_Edificio"].value_counts(normalize=True)}).style.format("{:.0%}")

# %% [markdown]
# Roof insulation by summer zone and period: are hot-zone roofs better insulated? (Like Q3, a test of adaptation.)

# %%
rz = det[det.roof.notna()].groupby(["period", "zone_summer"]).roof.apply(lambda s: (s == "uninsulated").mean()).unstack().reindex(PERIOD_ORDER)
rz.loc["all periods"] = det[det.roof.notna()].groupby("zone_summer").roof.apply(lambda s: (s == "uninsulated").mean())
rz_std = standardised(det[det.roof.notna()], "zone_summer", ["V1", "V2", "V3"])["roof_uninsulated"]
print("uninsulated roofs, age-standardised:", rz_std.map("{:.0%}".format).to_dict())
rz.style.format("{:.0%}")

# %% [markdown]
# ### 3c. Per parish, and how fragile the flag is
#
# Per parish, the share is shrunk in two parts: the share of the base in the zones the indicator counts (V2+V3, V3
# or V2) is taken as observed, because the zone is set by location and altitude; only the at-risk share among the
# in-zone base certificates is shrunk toward the município. So no parish gets a value above what its zone mix allows,
# and parishes whose assessable homes are all in V1 are not applicable (`na_heat_risk`).
#
# The flag is a conjunction of two ingredients that run in opposite directions across parishes: old rural stock has
# uninsulated roofs and small windows, recent stock has more (and more exposed) glazing and insulated roofs. Their correlation across
# parishes is printed below. A conjunction of anti-correlated ingredients picks parishes "in the middle" and is
# sensitive to the threshold, so every variant is compared (national level, rank correlation with the default, and
# rank correlation with income).

# %%
def heat(df, risk_col, prefix):
    d = df[df.heat_base].dropna(subset=["code"])
    g = d.groupby("code")[risk_col].agg(["size", "sum"])
    return pd.DataFrame({f"n_{prefix}": g["size"], f"{prefix}_count": g["sum"], prefix: g["sum"] / g["size"]})

q4 = heat(det, "heat_risk", "heat_risk").join(heat(det, "heat_risk_strict", "heat_risk_strict").drop(columns="n_heat_risk_strict"))
q4 = q4.join(heat(det, "heat_v2_exposed", "heat_v2_exposed").drop(columns="n_heat_v2_exposed")).reindex(ref.index)
q4["n_heat_risk"] = q4.n_heat_risk.fillna(0)
q4["show_heat_risk"] = q4.n_heat_risk >= MIN_N
# Each share has a hard cap: a certificate can count only if it is in the zones the indicator needs, and the zone is
# set by location and altitude, not by chance. So the share is split into (in-zone share of the base) × (at-risk share
# among in-zone base certificates). Only the second, conditional part is shrunk toward the município (its prior mean is
# the município's own conditional rate); the zone share is taken as observed. Estimate and both interval ends then stay
# within [0, zone share], and a parish with no base certificate in the zones gets exactly 0 (not applicable).
ZONES = {"heat_risk": ["V2", "V3"], "heat_risk_strict": ["V3"], "heat_v2_exposed": ["V2"]}
zb = det[det.heat_base].dropna(subset=["code"]).groupby(["code", "zone_summer"]).size().unstack().reindex(ref.index).fillna(0)
n_zone = {k: zb.reindex(columns=z, fill_value=0).sum(axis=1) for k, z in ZONES.items()}
nb = q4.n_heat_risk
try:
    old_q4 = pd.read_csv(OUT / "parish_q3q5.csv", dtype={"code": str}).set_index("code")   # previous build, for comparison only
except FileNotFoundError:
    old_q4 = None
for k, z in ZONES.items():
    nz = n_zone[k]; frac = (nz / nb).where(nb > 0)
    e = checked_eb(q4[f"{k}_count"].fillna(0), nz, f"{k} | among base certificates in {'+'.join(z)}")
    # with 1–2 in-zone certificates and a small prior mean the posterior is so skewed that its mean can sit outside the
    # 95% interval; the interval is widened to contain the estimate (conservative), as the site shows both
    e["lo"], e["hi"] = np.minimum(e.lo, e.eb), np.maximum(e.hi, e.eb)
    for c in ["eb", "lo", "hi"]:
        q4[f"{k}_{c}"] = (e[c] * frac).where(nz > 0, 0.0).where(nb > 0)
    q4[f"n_zone_{k}"] = nz
    assert (q4[f"{k}_hi"] <= frac + 1e-9)[nb > 0].all(), f"{k}: interval above the zone cap"
    assert (q4[f"{k}_lo"] <= q4[f"{k}_eb"] + 1e-9)[nb > 0].all()
    pooled = (q4[f"{k}_eb"] * nb).sum() / q4[f"{k}_count"].sum()
    assert abs(pooled - 1) < 0.01, f"{k}: pooled check Σn·eb / Σk = {pooled:.3f}"
    msg = f"   pooled check Σn·eb / Σk {pooled:.3f}"
    if old_q4 is not None and f"{k}_eb" in old_q4:
        big = nb[nb >= 100].index
        msg += f" · Spearman with the previous build (n ≥ 100) {rho(q4.loc[big, f'{k}_eb'], old_q4[f'{k}_eb'].reindex(big)):.3f}"
    print(msg)
q4["na_heat_risk"] = n_zone["heat_risk"].eq(0) & nb.gt(0)          # every assessable home is in V1
q4["na_heat_v3"] = n_zone["heat_risk_strict"].eq(0) & nb.gt(0)
q4["na_heat_v2"] = n_zone["heat_v2_exposed"].eq(0) & nb.gt(0)
q4["show_heat_risk_eb"] = nb >= MIN_N_EB
print(f"shown parishes (≥{MIN_N_EB}) with every assessable home in V1 (not applicable): {(q4.na_heat_risk & q4.show_heat_risk_eb).sum()}:",
      ", ".join(ref.name.reindex(q4.index[q4.na_heat_risk & q4.show_heat_risk_eb])[:8]), "…")

b_ = det[base].dropna(subset=["code"])
ingred = pd.DataFrame({"roof_uninsulated": b_.groupby("code").roof.apply(lambda s: s.eq("uninsulated").mean()),
                       "large_glazing": large[DEFAULT][b_.index].groupby(b_.code).mean(),
                       "n": b_.groupby("code").size()})
ingred = ingred[ingred.n >= MIN_N]
print(f"Spearman across parishes, share uninsulated roof vs share high solar exposure: {rho(ingred.roof_uninsulated, ingred.large_glazing):+.2f}")
print(f"each ingredient vs income: roof {rho(ingred.roof_uninsulated, income):+.2f}, large glazing {rho(ingred.large_glazing, income):+.2f}")

shown = q4.index[q4.show_heat_risk]
variants = {}
for k, v in large.items():
    flag = base & roof_bad & v & hot
    par_ = det.assign(f=flag)[base].dropna(subset=["code"]).groupby("code").f.mean().reindex(shown)
    variants[k] = {"at risk (V2/V3)": flag.sum() / base.sum(), "at risk strict (V3)": (base & roof_bad & v & v3).sum() / base.sum(),
                   "certificates (V2/V3)": int(flag.sum()), "parish_values": par_}
default_vals = variants[DEFAULT]["parish_values"]
sens = pd.DataFrame({k: {**{c: v[c] for c in ["at risk (V2/V3)", "at risk strict (V3)", "certificates (V2/V3)"]},
                         "rho_vs_default": rho(v["parish_values"], default_vals), "rho_vs_income": rho(v["parish_values"], income)}
                     for k, v in variants.items()}).T
sens.style.format({"at risk (V2/V3)": "{:.1%}", "at risk strict (V3)": "{:.1%}", "certificates (V2/V3)": "{:,}", "rho_vs_default": "{:.2f}", "rho_vs_income": "{:+.2f}"})

# %% [markdown]
# Parishes with the highest risk, ranked on the shrunk value and limited to parishes with at least 100 certificates in
# the base.

# %%
nat_heat = det.loc[base, "heat_risk"].mean(); nat_heat_strict = det.loc[base, "heat_risk_strict"].mean()
top = q4[q4.n_heat_risk >= 100].join(ref[["name"]]).assign(mun=lambda d: d.index.str[:4].map(mun_name))
top.sort_values("heat_risk_eb", ascending=False)[["name", "mun", "n_heat_risk", "heat_risk", "heat_risk_eb", "heat_risk_lo", "heat_risk_hi"]].head(15).style.format(
    {c: "{:.0%}" for c in ["heat_risk", "heat_risk_eb", "heat_risk_lo", "heat_risk_hi"]} | {"n_heat_risk": "{:,.0f}"})

# %% [markdown]
# ### Q4 findings (computed)

# %%
print("\n".join([
    f"- The flag can be computed for {base.sum():,} certificates ({base.mean():.0%} of all): those with a roof and oriented windows, mostly houses and top floors.",
    f"- Of those, {nat_heat:.0%} are at risk (uninsulated roof + summer solar exposure of the windows at or above the median of their building type, in V2/V3); "
    f"{nat_heat_strict:.0%} in V3 alone.",
    f"- The flag is fragile: its two ingredients are anti-correlated across parishes (Spearman {rho(ingred.roof_uninsulated, ingred.large_glazing):+.2f}). "
    f"Threshold choices move the national level between {sens['at risk (V2/V3)'].min():.0%} and {sens['at risk (V2/V3)'].max():.0%} "
    f"and the parish ranking (Spearman with the default {sens.rho_vs_default.min():.2f}–{sens.drop(index=DEFAULT).rho_vs_default.max():.2f}).",
    f"- Its link with income is weak and threshold-dependent (Spearman {sens.rho_vs_income.min():+.2f} to {sens.rho_vs_income.max():+.2f}); "
    f"neither ingredient alone tracks income (roof {rho(ingred.roof_uninsulated, income):+.2f}, glazing {rho(ingred.large_glazing, income):+.2f}).",
    f"- Hot-zone roofs are not better insulated: age-standardised, uninsulated {rz_std['V3']:.0%} in V3 against {rz_std['V2']:.0%} in V2.",
    f"- Parishes shown (≥{MIN_N} certificates in the base): {q4.show_heat_risk.sum():,}.",
]))

# %% [markdown]
# ## 4. Q5: one class hotter
#
# Every certificate's summer zone moves one class up: V1→V2, V2→V3; V3 stays V3 (there is no V4 in the regulation).
# The envelope doesn't change. Under the strict definition ("in V3"), being in V3 after the shift is the same as being
# in V2 or V3 today, so **the shifted strict flag is, certificate by certificate, today's V2/V3 flag**. The what-if adds
# no new information beyond one count: the risky envelopes that sit in V2 today (`heat_v2_exposed`), which would join
# the hottest-zone group if V2 summers became V3 summers. Under the V2/V3 definition only V1 certificates (under 1% of
# certificates) can enter. Both are shown honestly as that, not as a projection.
#
# **Size of the exercise.** The summer zones are bands of the mean outdoor temperature of the cooling season, θext,v
# (Manual SCE, Tabela 8; Despacho 15793-F/2013, Tabela 03): V1 ≤ 20 °C, V2 from 20 to 22 °C, V3 above 22 °C. V2 is a
# 2 °C band, so moving V2 homes into V3 is a warming of about +2 °C or less, depending on where in the band they sit.
#
# A non-trivial warming scenario would shift θext,v by +1 °C or +2 °C and score how far above each threshold a place
# sits. The reference temperature per NUTS III and its altitude slope are in the regulation (Tabela 05, now held), but
# the altitude of each home is not in the certificate file, so the place's θext,v can't be rebuilt.

# %%
shift = {"V1": "V2", "V2": "V3", "V3": "V3"}
det["zone_summer_shifted"] = det.zone_summer.map(shift)
fl = base & roof_bad & large[DEFAULT]
det["heat_risk_shifted"] = fl & det.zone_summer_shifted.isin(["V2", "V3"])
det["heat_risk_strict_shifted"] = fl & det.zone_summer_shifted.eq("V3")
assert (det.heat_risk_strict_shifted == det.heat_risk).all(), "the identity no longer holds; revisit the Q5 framing"

def transition(today, then):
    b = det[base]
    return pd.Series({"stays out": int((~b[today] & ~b[then]).sum()), "already at risk": int((b[today] & b[then]).sum()),
                      "enters": int((~b[today] & b[then]).sum()), "leaves": int((b[today] & ~b[then]).sum())})

trans = pd.DataFrame({"V2/V3 definition (enter from V1)": transition("heat_risk", "heat_risk_shifted"),
                      "strict V3 definition (enter from V2)": transition("heat_risk_strict", "heat_risk_strict_shifted")})
assert (trans.loc["leaves"] == 0).all()
display(trans.style.format("{:,}"))
v2_count = int(det.heat_v2_exposed.sum()); v2_share = det.loc[base, "heat_v2_exposed"].mean()
print(f"risky envelopes in V2 today (heat_v2_exposed): {v2_count:,} = {v2_share:.1%} of the base")

# %% [markdown]
# Where are the V2 risky envelopes? Shown parishes with the most, ranked on the shrunk share (≥100 certificates).

# %%
top = q4[q4.n_heat_risk >= 100].join(ref[["name"]]).assign(mun=lambda d: d.index.str[:4].map(mun_name))
top.sort_values("heat_v2_exposed_eb", ascending=False)[["name", "mun", "n_heat_risk", "heat_v2_exposed_count", "heat_v2_exposed", "heat_v2_exposed_eb"]].head(15).style.format(
    {"heat_v2_exposed": "{:.0%}", "heat_v2_exposed_eb": "{:.0%}"})

# %% [markdown]
# ### Q5 findings (computed)

# %%
a_ = trans["V2/V3 definition (enter from V1)"]
print("\n".join([
    f"- {v2_count:,} certificates in zone V2 ({v2_share:.0%} of the base) already combine an uninsulated roof with high summer solar exposure of the windows. "
    f"If V2 summers became V3 summers, they would join the {int(det.heat_risk_strict.sum()):,} at risk in V3 today.",
    "- That is the whole content of the one-class shift under the strict definition: the shifted flag equals today's V2/V3 flag.",
    f"- Under the V2/V3 definition only {a_['enters']:,} certificates enter (all from V1).",
    "- V2 is a 2 °C band (20–22 °C mean summer temperature), so the shift is a warming of about 2 °C at most for V2 homes.",
    "- V3 has no class above it, so the hottest places can't get worse in this framing. A real warming scenario needs each home's altitude "
    "(not in the certificate file) to rebuild its summer temperature from the regulation's table.",
]))

# %% [markdown]
# ## 5. Write the data contract
#
# - `parish_q3q5.csv`: one row per parish (all 2,936): zones, Q3, Q4 and Q5 indicators with their `n_*`, `show_*`,
#   `na_*` and shrunk values (`*_eb`, `*_lo`, `*_hi`, `show_*_eb`).
# - `municipio_q3q5.csv`: município values from all certificates of the município.
# - `figures/q3_winter_zone.csv` (crude and age-standardised), `figures/q4_sensitivity.csv`,
#   `figures/q4_roof_zone_period.csv`, `figures/q5_transition.csv`; rows in `figures/sensitivity.csv`.
# - `facts_q3q5.json`: numbers quoted in text.

# %%
par = ref[["name", "mun_code"]].join(zones).join(q3).join(q4)
par.index.name = "code"
out = par.reset_index()
ncols = [c for c in out if c.startswith("n_") or c.endswith("_count") or c.endswith("_count_low") or c.endswith("_count_high")]
for c in ncols:
    out[c] = out[c].fillna(0).astype(int)
for c in [c for c in out if c.startswith("show_") or c.startswith("na_")]:
    out[c] = out[c].eq(True)
num = out.select_dtypes("float").columns
out[num] = out[num].round(4)

assert out.code.is_unique and len(out) == len(ref)
assert ((out[num] >= 0) & (out[num] <= 1) | out[num].isna()).all().all()
for p, n in [("i3", "n_i3"), ("i23", "n_i23"), ("heat_risk", "n_heat_risk")]:
    assert not out.loc[out[f"show_{p}"], n].lt(MIN_N).any()
assert not (out.na_i23 & out.show_i23).any()
print(f"parishes with no certificate of the heat base in V2: {out.na_heat_v2.sum():,}; in V3: {out.na_heat_v3.sum():,}")
out.to_csv(OUT / "parish_q3q5.csv", index=False)

# município values from all certificates of the município (matched to a parish or not)
md = det.assign(i23=det.zone_winter.isin(["I2", "I3"]) & det.wall.notna(),
                i23_bad=det.zone_winter.isin(["I2", "I3"]) & det.wall.isin(["uninsulated", "ambiguous"]))
mg = md.groupby("mun_code")
mun_out = pd.DataFrame({"n_i23": mg.i23.sum(), "i23_wall_high": mg.i23_bad.sum() / mg.i23.sum(),
                        "n_heat_risk": mg.heat_base.sum(), "heat_risk": mg.heat_risk.sum() / mg.heat_base.sum(),
                        "heat_risk_strict": mg.heat_risk_strict.sum() / mg.heat_base.sum(),
                        "heat_v2_exposed": mg.heat_v2_exposed.sum() / mg.heat_base.sum()})
mun_out.round(4).rename_axis("mun_code").reset_index().to_csv(OUT / "municipio_q3q5.csv", index=False)

pd.concat([by_winter, by_winter_std, i23_std.rename(index=lambda z: f"{z} (age-standardised)")]).round(4).rename_axis("zone").to_csv(OUT / "figures/q3_winter_zone.csv")
sens.round(4).rename_axis("threshold").to_csv(OUT / "figures/q4_sensitivity.csv")
rz.round(4).rename_axis("period").to_csv(OUT / "figures/q4_roof_zone_period.csv")
trans.rename_axis("group").to_csv(OUT / "figures/q5_transition.csv")
log_sensitivity(OUT / "figures/sensitivity.csv", "q3_q5",
                [{"indicator": "overheating risk", "choice": f"high glazing exposure: {k}", "value": "default" if k == DEFAULT else "",
                  "metric": "share", "result": r["at risk (V2/V3)"], "rho_vs_default": r.rho_vs_default} for k, r in sens.iterrows()]
                + [{"indicator": "cold-zone walls (I2+I3)", "choice": f"comparison: {lab}", "value": "",
                    "metric": "share", "result": v, "rho_vs_default": np.nan}
                   for lab, v in [("crude I2+I3, not credited with insulation", nat_i23.wall_uninsulated_high),
                                  ("age-standardised I2+I3, not credited with insulation", i23_std.loc["I2+I3", "wall_uninsulated_high"])]])

facts = {
    "built": NOW(), "build_id": BUILD_ID, "notebook": "notebooks/q3_q5_climate.ipynb", "min_n": MIN_N, "min_n_eb": MIN_N_EB,
    "zone_share": {k: round(float(v), 4) for k, v in (zt.share.droplevel(0)).items()},
    "i3_certificates": int((det.zone_winter == "I3").sum()),
    "i3_wall_uninsulated_low": round(float(nat_i3.wall_uninsulated_low), 4), "i3_wall_uninsulated_high": round(float(nat_i3.wall_uninsulated_high), 4),
    "i23_wall_uninsulated_low": round(float(nat_i23.wall_uninsulated_low), 4), "i23_wall_uninsulated_high": round(float(nat_i23.wall_uninsulated_high), 4),
    "i23_std_low": round(float(i23_std.loc["I2+I3", "wall_uninsulated_low"]), 4), "i23_std_high": round(float(i23_std.loc["I2+I3", "wall_uninsulated_high"]), 4),
    "i1_std_low": round(float(i23_std.loc["I1", "wall_uninsulated_low"]), 4), "i1_std_high": round(float(i23_std.loc["I1", "wall_uninsulated_high"]), 4),
    "i3_wall_count_low": int(q3.i3_wall_count_low.sum()), "i3_wall_count_high": int(q3.i3_wall_count_high.sum()),
    "i3_half_parishes": int((cum < .5).sum() + 1),
    "heat_solar_kwh_edificio": int(round(float(MED_SOL["Edifício"]), -1)), "heat_solar_kwh_fracao": int(round(float(MED_SOL["Fração"]), -1)),
    "heat_large_sw_m2_edificio": round(float(MED_TYPE["Edifício"]), 1), "heat_large_sw_m2_fracao": round(float(MED_TYPE["Fração"]), 1),
    "heat_risk_previous_rule": round(float(sens.loc["S/SW/W area, type median (previous default)", "at risk (V2/V3)"]), 4),
    "heat_rho_previous_rule": round(float(sens.loc["S/SW/W area, type median (previous default)", "rho_vs_default"]), 2),
    # Q3 within the regulation's age groups (mainland, standardised inside each group): not credited with insulation
    **{f"q3_{g.replace(' ', '').replace('–', '_')}_{z.replace('+', '')}": round(float(reg_cmp.loc[(g, z), "wall_uninsulated_high"]), 4)
       for g in REG_GROUPS for z in ["I1", "I2+I3"]},
    "heat_base": int(base.sum()), "heat_base_share": round(float(base.mean()), 4),
    "heat_risk": round(float(nat_heat), 4), "heat_risk_strict": round(float(nat_heat_strict), 4),
    "heat_risk_count": int(det.heat_risk.sum()), "heat_risk_strict_count": int(det.heat_risk_strict.sum()),
    "heat_v2_exposed_count": v2_count, "heat_v2_exposed_share": round(float(v2_share), 4),
    "heat_v1_enter": int(a_["enters"]),
    "heat_ingredients_rho": round(float(rho(ingred.roof_uninsulated, ingred.large_glazing)), 2),
    "heat_income_rho_min": round(float(sens.rho_vs_income.min()), 2), "heat_income_rho_max": round(float(sens.rho_vs_income.max()), 2),
    # the national share across the tested "large glazing" rules (the readers' sentence on how much the rule matters)
    "heat_risk_variant_min": round(float(sens["at risk (V2/V3)"].min()), 4), "heat_risk_variant_max": round(float(sens["at risk (V2/V3)"].max()), 4),
}
json.dump(facts, open(OUT / "facts_q3q5.json", "w"), indent=1, ensure_ascii=False)
SCE = sce_dir(ROOT)
update_manifest(ROOT, OUT, "q3_q5_climate",
                inputs=[ROOT / "data/interim/parishes.geojson", SCE / "Residenciais - Delhalhe.csv", SCE / "Residenciais - Envidraçados.csv", OUT / "parish_q1q2.csv", RAW / "ine/ind_0012748_2021.json"],
                outputs=[f for f in written(OUT) if f.name != "manifest.json"])
facts

# %% [markdown]
# ## 6. Figures: first look at how they would appear on the site
#
# Static previews with the provisional identity (`pipeline/viz.py`), Portuguese, desktop width (760 px), no
# interaction. Each figure has a short note on what it answers and where it falls short.

# %%
from importlib import reload
import pipeline.viz as V
reload(V)
SRC = "Fonte: ADENE, SCE, certificados energéticos válidos (fev. 2026); INE, freguesias 2013."
G = gpd.read_file(ROOT / "data/interim/parishes.geojson").set_index("code")[["geometry"]]
ZW = ["#d8ebfb", "#7094ba", "#10427b"]; ZS = ["#ffe7cc", "#db9061", "#af2f09"]

def zone_legend(colors, labels):
    return V.key_legend([("bar", c, l) for c, l in zip(colors, labels)] + [("bar", V.NODATA, "Sem certificados")])

# %% [markdown]
# ### Q3/Q4-Z · The two zone maps
# **Answers** "what climate do they face?", the chapter's starting point. **Works:** the familiar north-interior cold and
# south-interior heat, at parish level. **Weak:** a parish takes its dominant zone; altitude splits some parishes.

# %%
h = V.map_height(G, 360)
fr = V.Frame("Inverno frio no interior norte, verão quente no interior sul",
             "Zona climática predominante dos certificados de cada freguesia. Esquerda: inverno (I1 a I3). Direita: verão (V1 a V3).",
             SRC, body_h=h + 20, legend=zone_legend(ZW + ZS, ["I1", "I2", "I3", "V1", "V2", "V3"]))
zcode = lambda s, z: s.map({z[0]: 0, z[1]: 1, z[2]: 2})
for i, (col, z, cols, lab) in enumerate([("zone_winter", ["I1", "I2", "I3"], ZW, "Inverno"), ("zone_summer", ["V1", "V2", "V3"], ZS, "Verão")]):
    x = i * 390
    fr.text(x, fr.top + 12, lab, fontproperties=V.F["sans_m"], fontsize=V.SIZE["label"], color=V.INK)
    v = zcode(par[col], z)
    V.choropleth(fr, G, v, v.notna(), x=x, y=20, w=360, insets=False, breaks=[0.5, 1.5], colors=cols, lw=0.05)

# %% [markdown]
# ### Q3-A · Uninsulated walls in the cold zones (I2 + I3), by parish
# **Answers** Q3 as a map. **Works:** shrunk values, so small parishes don't produce extremes; "not applicable"
# parishes (no cold-zone certificates) are left blank, not hatched. **Weak:** most of the coast and the south is blank by
# design; the subtitle has to say so.

# %%
fr = V.Frame("Paredes sem isolamento no certificado nas zonas de inverno mais frio (I2 e I3), por freguesia",
             "Parte dos certificados nas zonas I2 e I3 cuja parede predominante não tem isolamento no certificado (inclui o "
             "tipo de parede por defeito), estimada com aproximação ao município. No site, as freguesias sem certificados nessas zonas ficam em branco.",
             SRC, body_h=V.map_height(G, 470), legend=V.ramp_legend())
V.choropleth(fr, G, par.i23_wall_high_eb.where(~par.na_i23.eq(True)), par.show_i23_wall_high_eb.eq(True));

# %% [markdown]
# ### Q3-B · Element shares by winter zone, age-standardised
# **Answers** "has the stock adapted to the cold?" **Works:** three groups of bars, with age taken out; the cold-zone
# bars are not shorter. **Weak:** national (mainland) only.

# %%
bw = by_winter_std.copy(); bw.index = ["I1", "I2", "I3"]
items = [("wall_uninsulated_high", "wall", "Paredes sem isolamento (máx.)"), ("glass_single", "glass", "Vidro simples"),
         ("roof_uninsulated", "roof", "Coberturas sem isolamento")]
fr = V.Frame("Onde o inverno é mais frio, as casas não estão mais protegidas",
             "Parte dos certificados com cada elemento fraco, por zona climática de inverno, com a idade das casas descontada "
             "(padronização para a mistura nacional de períodos). Continente.", SRC, body_h=230,
             legend=V.key_legend([("bar", V.ELEMENT[e], l) for _, e, l in items]))
ax = fr.ax(40, 0, 690, 200)
x = np.arange(3); w = 0.26
for j, (col, e, _) in enumerate(items):
    ax.bar(x + (j - 1) * w, bw[col], width=w - 0.03, color=V.ELEMENT[e])
    for xi, v in zip(x + (j - 1) * w, bw[col]):
        ax.text(xi, v + 0.02, V.pct(v), ha="center", fontproperties=V.F["sans"], fontsize=V.SIZE["small"], color=V.INK)
ax.set_xticks(x, [f"{z} ({V.pct(zt.loc[('winter', z), 'share'], 1)} dos certificados)" for z in ["I1", "I2", "I3"]])
ax.set_ylim(0, 1); ax.set_yticks([0, .5, 1], ["0%", "50%", "100%"]); V.style_axis(ax)

# %% [markdown]
# ### Q4-A · Overheating risk by parish
# **Answers** "where will homes overheat?" **Works:** same frame as Q1-A in the summer palette, shrunk values. **Weak:**
# only certificates with a roof and oriented windows count (22%), so it speaks for houses and top floors; the flag is
# threshold-sensitive (3c).

# %%
fr = V.Frame("Coberturas sem isolamento e muito vidro a sul e poente: o risco de sobreaquecimento",
             "Parte dos certificados com cobertura sem isolamento e vidro a sul, sudoeste ou poente acima da mediana do seu tipo "
             "(moradia ou fração), nas zonas de verão V2 e V3, entre os que têm cobertura e janelas orientadas registadas.",
             SRC, body_h=V.map_height(G, 470), legend=V.ramp_legend(V.SUMMER))
V.choropleth(fr, G, par.heat_risk_eb, par.show_heat_risk_eb.eq(True), colors=V.SUMMER);

# %% [markdown]
# ### Q4-B · Uninsulated roofs by period and summer zone
# **Answers** "are roofs in hot places better?" with the age effect visible. **Works:** lines for V2 and V3 run together.
# **Weak:** V1 is too thin to show reliably in most periods (left out).

# %%
rr = rz.drop(index=["após 2006", "all periods"])
fr = V.Frame("Nas zonas mais quentes, as coberturas não estão mais isoladas",
             "Parte dos certificados com cobertura cuja cobertura predominante não tem isolamento, por período de construção e zona de verão.",
             SRC, body_h=280, legend=V.key_legend([("line", V.SUMMER[2], "V2"), ("line", V.SUMMER[4], "V3")]))
ax = fr.ax(40, 0, 690, 250); x = np.arange(len(rr))
for z, c in [("V2", V.SUMMER[2]), ("V3", V.SUMMER[4])]:
    ax.plot(x, rr[z], color=c, lw=2, marker="o", ms=3.5)
short = lambda p: {"após 2021": "2021+"}.get(p, p.replace("–19", "–").replace("–20", "–") if p[:2] in ("19", "20") else p)
ax.set_xticks(x, [short(p) for p in rr.index]); ax.set_ylim(0, 1); ax.set_xlim(-0.4, len(x) - 0.6)
ax.set_yticks([0, .25, .5, .75, 1], [V.pct(v) for v in [0, .25, .5, .75, 1]]); V.style_axis(ax)

# %% [markdown]
# ### Q5-A · The V2 homes that would join the hottest-zone group
# **Answers** "what would a hotter summer zone add?" stated as what it is: today's V2 risky envelopes next to today's V3
# ones. **Works:** two counts, no implied projection. **Weak:** certificates, not dwellings; V3 can't worsen.

# %%
now, add = int(det.heat_risk_strict.sum()), v2_count
fr = V.Frame("Na zona V2 há mais casas com este risco do que na V3" if add > now else "Na zona V2 há menos casas com este risco do que na V3",
             "Certificados com cobertura sem isolamento e muito vidro a sul e poente. Se os verões da V2 passassem a ser como os da V3, "
             "estas casas juntar-se-iam ao grupo de risco da zona mais quente. Cenário sobre as zonas de hoje, não uma projeção.",
             SRC, body_h=120)
ax = fr.ax(140, 0, 560, 100)
ax.barh([1], [now], color=V.SUMMER[4], height=0.5); ax.barh([0], [add], color=V.SUMMER[2], height=0.5)
ax.set_yticks([1, 0], ["Hoje na V3", "Hoje na V2"]); ax.set_xticks([])
for y, v in [(1, now), (0, add)]:
    ax.text(v + max(now, add) * 0.01, y, f"{v:,}".replace(",", " "), va="center", fontproperties=V.F["sans_m"], fontsize=V.SIZE["label"], color=V.INK)
ax.set_xlim(0, max(now, add) * 1.15); V.style_axis(ax, ygrid=False); ax.spines["bottom"].set_visible(False)

# %% [markdown]
# ### Q5-B · Where the V2 risky envelopes are
# **Answers** "which parishes would a hotter V2 affect?" **Works:** the V2 belt (coast and centre) lights up; V3
# parishes are near zero by definition. **Weak:** share of a 22% base.

# %%
fr = V.Frame("Coberturas expostas na zona V2: sobretudo no litoral e no centro",
             "Parte dos certificados na zona de verão V2 com cobertura sem isolamento e muito vidro a sul e poente, entre os que têm "
             "cobertura e janelas orientadas registadas; estimada com aproximação ao município.",
             SRC, body_h=V.map_height(G, 470), legend=V.ramp_legend(V.SUMMER, ["0", "5", "10", "20", "30", "%"]))
V.choropleth(fr, G, par.heat_v2_exposed_eb, par.show_heat_risk_eb.eq(True), breaks=[0.05, 0.1, 0.2, 0.3], colors=V.SUMMER);
