"""Link-preview images (1200 × 628) for the site, one per language: the 'at least one weak element' map
(adjusted estimate, with Madeira) beside the site name, the home title, the answer and a one-line legend. Run after the notebooks (scripts/build_data.sh)."""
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
facts = json.loads((ROOT / "site/static/data/facts.json").read_text())
geo = gpd.read_file(ROOT / "data/interim/parishes.geojson").set_index("code")
mad = geo.index.str[:2].isin(["31", "32"])
# Madeira without the Selvagens (uninhabited, far south), as on the site's map
_m = geo[mad].explode(index_parts=False)
_m = _m[_m.geometry.bounds.maxy > _m.total_bounds[3] - 150000].dissolve(level=0)
geo = pd.concat([geo[~mad], _m.set_crs(geo.crs, allow_override=True)])
mad = geo.index.str[:2].isin(["31", "32"])
val = pd.read_csv(ROOT / "site/static/data/parish_q1q2.csv", dtype={"code": str}).set_index("code")
v = val.any_weak_low_eb.where(val.show_any_weak_low_eb)
colour = v.map(lambda x: HATCH if pd.isna(x) else RAMP[sum(x >= b for b in BREAKS)]).reindex(geo.index).fillna(HATCH)
PCT = {"pt": lambda x: f"{x:.0%}", "en": lambda x: f"{x:.0%}"}


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) > width and cur: lines.append(cur); cur = w
        else: cur = f"{cur} {w}".strip()
    return "\n".join(lines + [cur])


out = ROOT / "site/static/social"
out.mkdir(exist_ok=True)
for lang, m in msgs.items():
    fig = plt.figure(figsize=(12, 6.28), dpi=100, facecolor=PAPER)
    ax = fig.add_axes([0.64, 0.04, 0.34, 0.92]); ax.set_axis_off()
    geo[~mad].plot(ax=ax, color=colour.reindex(geo.index)[~mad], edgecolor="none")
    ins = fig.add_axes([0.6, 0.05, 0.1, 0.14])                       # Madeira, framed, as on the site
    geo[mad].plot(ax=ins, color=colour.reindex(geo.index)[mad], edgecolor="none")
    ins.set_xticks([]); ins.set_yticks([]); ins.set_xlabel(""); ins.set_ylabel(""); ins.set_facecolor(PAPER)
    x0, y0, x1, y1 = geo[mad].total_bounds; pad = 0.08 * max(x1 - x0, y1 - y0)
    ins.set_xlim(x0 - pad, x1 + pad); ins.set_ylim(y0 - pad, y1 + pad); ins.set_aspect("equal", adjustable="datalim")
    for sp in ins.spines.values(): sp.set_color(INK2); sp.set_linewidth(0.6)
    fig.text(0.05, 0.88, m["site.name"], fontproperties=SERIF, fontsize=36, color=INK, va="top")
    fig.text(0.05, 0.765, m["site.tagline"], fontproperties=SANS, fontsize=18, color=INK2, va="top")
    fig.text(0.05, 0.64, wrap(m["home.title"], 30), fontproperties=SERIF, fontsize=26, color=INK, va="top", linespacing=1.2)
    answer = m["social.answer"].replace("{any_weak_low}", PCT[lang](facts["any_weak_low"]))
    fig.text(0.05, 0.36, wrap(answer, 46), fontproperties=SANS, fontsize=17, color=INK, va="top", linespacing=1.35)
    for i, c in enumerate(RAMP):                                        # one-line legend
        fig.patches.append(plt.Rectangle((0.05 + i * 0.035, 0.075), 0.033, 0.025, transform=fig.transFigure, color=c))
    fig.text(0.05 + 5 * 0.035 + 0.012, 0.0875, wrap(m["social.legend"], 30), fontproperties=SANS, fontsize=13, color=INK2, va="center")
    fig.savefig(out / f"{lang}.png", dpi=100, facecolor=PAPER)
    plt.close(fig)
    print("wrote", out / f"{lang}.png")
