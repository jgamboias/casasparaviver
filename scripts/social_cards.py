"""Link-preview images (1200 × 628) for the site, one per language: the 'at least one weak element' map
(adjusted estimate) beside the site name and the home title. Run after the notebooks (scripts/build_data.sh)."""
import json
from pathlib import Path
import geopandas as gpd, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "notebooks/fonts"
for f in FONTS.glob("*.ttf"):
    fm.fontManager.addfont(str(f))
SERIF = fm.FontProperties(fname=str(FONTS / "SourceSerif4-Semibold.ttf"))
SANS = fm.FontProperties(fname=str(FONTS / "Inter-Regular.ttf"))
PAPER, INK, INK2 = "#f5f5f0", "#1c1c1a", "#5f5f58"
RAMP, BREAKS, HATCH = ["#d8ebfb", "#a2bfda", "#7094ba", "#406b9b", "#10427b"], [0.2, 0.4, 0.6, 0.8], "#e2e2dc"

msgs = {l: json.loads((ROOT / f"site/src/lib/i18n/{l}.json").read_text()) for l in ("pt", "en")}
geo = gpd.read_file(ROOT / "data/interim/parishes.geojson").set_index("code")
geo = geo[~geo.index.str[:2].isin(["31", "32"])]                     # mainland only: the card is too small for the inset
val = pd.read_csv(ROOT / "site/static/data/parish_q1q2.csv", dtype={"code": str}).set_index("code")
v = val.any_weak_low_eb.where(val.show_any_weak_low_eb)
colour = v.map(lambda x: HATCH if pd.isna(x) else RAMP[sum(x >= b for b in BREAKS)])

out = ROOT / "site/static/social"
out.mkdir(exist_ok=True)
for lang, m in msgs.items():
    fig = plt.figure(figsize=(12, 6.28), dpi=100, facecolor=PAPER)
    ax = fig.add_axes([0.62, 0.04, 0.36, 0.92]); ax.set_axis_off()
    geo.plot(ax=ax, color=colour.reindex(geo.index).fillna(HATCH), edgecolor="none")
    fig.text(0.05, 0.86, m["site.name"], fontproperties=SERIF, fontsize=40, color=INK, va="top")
    fig.text(0.05, 0.70, m["site.tagline"], fontproperties=SANS, fontsize=20, color=INK2, va="top")
    words, lines, cur = m["home.title"].split(), [], ""
    for w in words:                                                    # wrap the title at ~26 characters
        if len(cur) + len(w) > 26 and cur: lines.append(cur); cur = w
        else: cur = f"{cur} {w}".strip()
    lines.append(cur)
    fig.text(0.05, 0.50, "\n".join(lines), fontproperties=SERIF, fontsize=30, color=INK, va="top", linespacing=1.2)
    fig.savefig(out / f"{lang}.png", dpi=100, facecolor=PAPER)
    plt.close(fig)
    print("wrote", out / f"{lang}.png")
