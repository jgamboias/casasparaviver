"""Notebook previews of site figures, drawn with the provisional identity (viz-plan.md, Design system).

Static matplotlib approximations: same frame, type, colours and conventions as the site will use, without
interaction. Every figure is a `Frame`: statement title, subtitle (measure + denominator), legend, plot, source.
"""
from pathlib import Path
import textwrap
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle

FONTS = Path(__file__).resolve().parent.parent / "notebooks/fonts"
for f in FONTS.glob("*.ttf"):
    fm.fontManager.addfont(str(f))
F = {k: fm.FontProperties(fname=str(FONTS / v)) for k, v in {
    "serif": "SourceSerif4-Semibold.ttf", "sans": "Inter-Regular.ttf",
    "sans_m": "Inter-Medium.ttf", "sans_b": "Inter-SemiBold.ttf"}.items()}

# ---- tokens (light) --------------------------------------------------------------------------------------------
PAPER, INK, INK2 = "#f5f5f0", "#1c1c1a", "#5f5f58"
GRID, AXIS, BORDER, DISTRICT = "#e3e3dc", "#c4c4bc", "#ffffff", "#8f8f88"
NODATA, HATCH = "#e2e2dc", "#b9b9b2"
WINTER = ["#d8ebfb", "#a2bfda", "#7094ba", "#406b9b", "#10427b"]
SUMMER = ["#ffe7cc", "#eebc92", "#db9061", "#c66335", "#af2f09"]
BREAKS = [0.2, 0.4, 0.6, 0.8]
DIVERGING = ["#1f6b62", "#5f9d93", "#b5d2cc", "#e6e5df", "#d9c3e0", "#a77fb6", "#6f3f86"]  # better ... worse
DBREAKS = [-0.25, -0.15, -0.05, 0.05, 0.15, 0.25]
ELEMENT = {"wall": "#257de0", "glass": "#00b894", "roof": "#f47230"}  # validated categorical slots 1, 3, 2

SIZE = {"title": 15, "sub": 10, "label": 8.5, "small": 7.5}  # pt
DPI = 110

plt.rcParams.update({
    "font.family": "Inter", "font.size": SIZE["label"], "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": AXIS, "axes.facecolor": PAPER,
    "figure.facecolor": PAPER, "savefig.facecolor": PAPER, "hatch.color": HATCH, "hatch.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "axes.grid": False,
})

def pct(v, d=0):
    """pt-PT percent: 44%, 12,5%."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "–"
    return f"{v * 100:.{d}f}%".replace(".", ",")

def classify(v, breaks, colors):
    return colors[int(np.searchsorted(breaks, v, side="right"))]

# ---- frame ---------------------------------------------------------------------------------------------------
class Frame:
    """Figure laid out top-down in pixels: title, subtitle, legend row, body, source."""

    def __init__(self, title, sub, source, body_h, width=760, legend=None, legend_h=26):
        self.W = width
        t_lines = textwrap.wrap(title, 62 * width // 760)  # Source Serif 15 pt: about 62 characters per 760 px
        s_lines = textwrap.wrap(sub, 100 * width // 760)
        self.pad = 16
        y = self.pad
        lh = lambda pt, spacing: pt * DPI / 72 * spacing  # line height in px
        # matplotlib's linespacing multiplies the font's own line height (ascent + descent), not the point size,
        # so the space a block takes is about 1.45× (serif) / 1.5× (Inter) the point size per line.
        heights = {"title": lh(SIZE["title"], 1.45) * len(t_lines) + 4, "sub": lh(SIZE["sub"], 1.5) * len(s_lines) + 12,
                   "legend": legend_h if legend else 0}
        self.top = y + heights["title"] + heights["sub"] + heights["legend"] + 16
        self.H = int(self.top + body_h + 34)
        self.fig = plt.figure(figsize=(self.W / DPI, self.H / DPI), dpi=DPI)
        px = lambda x, y: (x / self.W, 1 - y / self.H)
        self.fig.text(*px(0, y), "\n".join(t_lines), fontproperties=F["serif"], fontsize=SIZE["title"],
                      color=INK, va="top", linespacing=1.2)
        y += heights["title"]
        self.fig.text(*px(0, y), "\n".join(s_lines), fontproperties=F["sans"], fontsize=SIZE["sub"],
                      color=INK2, va="top", linespacing=1.3)
        y += heights["sub"]
        self.legend_y = y
        if legend:
            legend(self, y)
        self.fig.text(*px(0, self.H - 12), source, fontproperties=F["sans"], fontsize=SIZE["small"], color=INK2)

    def ax(self, x, y, w, h, **kw):
        """Axes at pixel box (x, y from top of body)."""
        return self.fig.add_axes([x / self.W, 1 - (self.top + y + h) / self.H, w / self.W, h / self.H], **kw)

    def text(self, x, y, s, **kw):
        kw.setdefault("fontproperties", F["sans"]); kw.setdefault("fontsize", SIZE["label"]); kw.setdefault("color", INK2)
        self.fig.text(x / self.W, 1 - y / self.H, s, **kw)

def ramp_legend(colors=WINTER, labels=None, hatch_label="Menos de 30 certificados", sw=42):
    labels = labels or [pct(b) for b in [0] + BREAKS] + ["100%"]
    def draw(fr, y):
        ax = fr.fig.add_axes([0, 1 - (y + 24) / fr.H, 1, 24 / fr.H]); ax.set_axis_off()
        ax.set_xlim(0, fr.W); ax.set_ylim(24, 0)
        for i, c in enumerate(colors):
            ax.add_patch(Rectangle((i * sw, 0), sw, 9, color=c, lw=0))
        for i, l in enumerate(labels):
            ax.text(i * sw, 21, l, fontproperties=F["sans"], fontsize=SIZE["small"], color=INK2, ha="left" if i == 0 else "center")
        if hatch_label:
            x0 = len(colors) * sw + 28
            ax.add_patch(Rectangle((x0, 0), 20, 9, facecolor=NODATA, hatch="//////", lw=0))
            ax.text(x0 + 26, 8.5, hatch_label, fontproperties=F["sans"], fontsize=SIZE["small"], color=INK2)
    return draw

def key_legend(items):
    """items: list of (kind, color, label); kind in {'dot', 'bar', 'line', 'band'}."""
    def draw(fr, y):
        ax = fr.fig.add_axes([0, 1 - (y + 20) / fr.H, 1, 20 / fr.H]); ax.set_axis_off()
        ax.set_xlim(0, fr.W); ax.set_ylim(20, 0)
        x = 0
        for kind, c, lab in items:
            if kind == "dot": ax.scatter([x + 5], [8], s=38, color=c, lw=0)
            elif kind == "bar": ax.add_patch(Rectangle((x, 6), 18, 4, color=c, lw=0))
            elif kind == "band": ax.add_patch(Rectangle((x, 2), 18, 12, color=c, alpha=0.25, lw=0))
            elif kind == "line": ax.plot([x, x + 18], [8, 8], color=c, lw=2)
            t = ax.text(x + (14 if kind == "dot" else 24), 12, lab, fontproperties=F["sans"], fontsize=SIZE["label"], color=INK2)
            x += (14 if kind == "dot" else 24) + 7.2 * len(lab) + 22
    return draw

def style_axis(ax, xgrid=False, ygrid=True):
    ax.set_facecolor(PAPER)
    ax.spines["bottom"].set_color(AXIS); ax.spines["bottom"].set_linewidth(0.8)
    ax.tick_params(labelsize=SIZE["label"], colors=INK2, pad=4)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(F["sans"]); lab.set_fontsize(SIZE["label"])
    if ygrid: ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    if xgrid: ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)

# ---- maps ----------------------------------------------------------------------------------------------------
LISBOA = ["1106", "1115", "1116", "1110"]
PORTO = ["1312", "1317", "1308", "1306"]

def _fills(gdf, values, show, breaks, colors):
    """dict code -> hex colour, or None when the parish is below the threshold / has no value."""
    vals, shows = values.to_dict(), show.to_dict()
    out = {}
    for code in gdf.index:
        v, ok = vals.get(code), shows.get(code)
        out[code] = classify(float(v), breaks, colors) if ok is True and v is not None and not pd.isna(v) else None
    return out

def _draw(ax, gdf, fills, borders, districts, lw=0.15):
    has = np.array([f is not None for f in fills])
    if (~has).any():
        gdf[~has].plot(ax=ax, facecolor=NODATA, hatch="//////", linewidth=0, edgecolor=HATCH)
    if has.any():
        gdf[has].plot(ax=ax, color=[f for f in fills if f is not None], linewidth=0)
    borders.plot(ax=ax, color=BORDER, linewidth=lw)
    if districts is not None:
        districts.plot(ax=ax, color=DISTRICT, linewidth=0.5)
    ax.set_axis_off(); ax.set_aspect("equal")

def _bbox(gdf, munis, pad=1500):
    x0, y0, x1, y1 = gdf[gdf.index.str[:4].isin(munis)].total_bounds
    return x0 - pad, y0 - pad, x1 + pad, y1 + pad

def _madeira_bbox(mad):
    parts = mad.geometry.explode(index_parts=False)
    cy = parts.centroid.y
    keep = parts[cy > cy.max() - 150_000]  # drop Selvagens (part of a Funchal parish)
    x0, y0, x1, y1 = keep.total_bounds
    return x0 - 3000, y0 - 3000, x1 + 3000, y1 + 3000

def choropleth(fr, gdf, values, show, x=0, y=0, w=None, insets=True, breaks=BREAKS, colors=WINTER, lw=0.15):
    """National map (mainland) + Lisboa, Porto, Madeira insets to the right. gdf indexed by parish code, EPSG:3763."""
    mad = gdf[gdf.index.str[:2].isin(["31", "32"])]; main = gdf.drop(mad.index)
    fills = _fills(gdf, values, show, breaks, colors)
    dist = main.dissolve(main.index.str[:2]).boundary
    bmain = main.boundary
    w = w or (470 if insets else fr.W)
    x0, y0, x1, y1 = main.total_bounds
    h = w * (y1 - y0) / (x1 - x0)
    ax = fr.ax(x, y, w, h); _draw(ax, main, [fills[c] for c in main.index], bmain, dist, lw)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    if not insets:
        return h
    iw = fr.W - w - 40; ih = (h - 3 * 24) / 3
    for i, (name, bb, sub) in enumerate([("Lisboa", _bbox(main, LISBOA), main), ("Porto", _bbox(main, PORTO), main),
                                         ("Madeira", _madeira_bbox(mad), mad)]):
        yy = y + i * (ih + 24) + 18
        fr.text(x + w + 40, fr.top + yy - 5, name, fontproperties=F["sans_m"], fontsize=SIZE["label"], color=INK2)
        bx0, by0, bx1, by1 = bb
        # keep inset aspect: expand the shorter side
        r = (bx1 - bx0) / (by1 - by0); target = iw / ih
        if r < target:
            cx = (bx0 + bx1) / 2; half = (by1 - by0) * target / 2; bx0, bx1 = cx - half, cx + half
        else:
            cy = (by0 + by1) / 2; half = (bx1 - bx0) / target / 2; by0, by1 = cy - half, cy + half
        ia = fr.ax(x + w + 40, yy, iw, ih)
        sel = sub.cx[bx0:bx1, by0:by1]
        _draw(ia, sel, [fills[c] for c in sel.index], sel.boundary, None, 0.4)
        ia.set_xlim(bx0, bx1); ia.set_ylim(by0, by1); ia.set_axis_on()
        ia.set_xticks([]); ia.set_yticks([]); ia.set_xlabel(""); ia.set_ylabel("")
        for s in ia.spines.values(): s.set_visible(True); s.set_color(AXIS); s.set_linewidth(0.8)
    return h

def map_height(gdf, w):
    main = gdf[~gdf.index.str[:2].isin(["31", "32"])]
    x0, y0, x1, y1 = main.total_bounds
    return w * (y1 - y0) / (x1 - x0)
