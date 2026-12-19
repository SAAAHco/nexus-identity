"""Drawn figures of the supplementary material: flow charts, diagrams and plots.

Every figure is drawn from files of this repository: data/case (dataset of the demonstration), tool_runs (record of the
session) and results (analysis.json, analysis_extra.json). The files
are written to figures/supplementary as Figure_S<n>.jpg, numbered in the order of paperdata.SI_FIGURES, and they share the
visual system of figstyle.py with the figures of the article.

Usage: python -I si_plots.py [--preview <folder>] [key ...]
"""
import csv
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle as S  # noqa: E402
import paperdata as D  # noqa: E402
import schematics  # noqa: E402
from figstyle import Circle, Rectangle, plt  # noqa: E402
from figures import A, X, SC, LAB, ICON, label, swatch  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, PowerNorm  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

ROOT = os.path.dirname(HERE)
DS = json.load(io.open(os.path.join(ROOT, "data", "case", "us_case_dataset.json"), encoding="utf-8"))
WS = 165.0                                   # width of a figure of the supplementary material in millimeters
CROPS = ["Corn", "Soybeans", "Wheat", "Rice", "Sorghum"]
PREVIEW = [None]
AMBER = LinearSegmentedColormap.from_list("seq_amber", ["#FDF6E3", "#F9DFA0", "#F0B93A", "#C98A00", "#8A5A00", "#5C3B00"])
LINE = "#3A3A3A"
STEPS = [("BAU_to_S1", "BAU to S1", "outlook"), ("S1_to_S2", "S1 to S2", "efficiency"), ("S2_to_S3", "S2 to S3", "mix")]


# ------------------------------------------------------------------------------------------------ helpers
def out(fig, key, dpi=500):
    S.knock_all(fig)
    n = D.SI_FIGURES.index(key) + 1
    os.makedirs(S.FIG_SI, exist_ok=True)
    fig.savefig(os.path.join(S.FIG_SI, "Figure_S%d.jpg" % n), dpi=dpi, pil_kwargs={"quality": 92})
    if PREVIEW[0]:
        fig.savefig(os.path.join(PREVIEW[0], "s%02d_%s.png" % (n, key)), dpi=118)
    plt.close(fig)
    return "Figure_S%d.jpg" % n


def rows_mm(y, h, n):
    """Centers of n rows that fill the height h above y, from the top."""
    return [y + h * (n - i - 0.5) / n for i in range(n)]


def crop_labels(ax0, x, y, h, crops=CROPS, size=6.9):
    for yy, c in zip(rows_mm(y, h, len(crops)), crops):
        ax0.add_patch(Rectangle((x - 2.4, yy - 1.2), 2.4, 2.4, fc=S.CROP[c], ec="none"))
        ax0.text(x - 3.8, yy, c, fontsize=size, ha="right", va="center")


def hbars(fig, x, y, w, h, vals, colors, xlim, fmt_=None, ticks=None, size=6.5, height=0.62, grid=True):
    """Horizontal bars, one row per value from the top, with the value printed at the end of each bar."""
    ax = S.axes_mm(fig, x, y, w, h)
    ax.patch.set_alpha(0)
    n = len(vals)
    ys = [n - 1 - i for i in range(n)]
    ax.barh(ys, vals, color=colors, height=height, zorder=2)
    span = xlim[1] - xlim[0]
    if fmt_:
        for yy, v in zip(ys, vals):
            ax.text(v + (0.02 if v >= 0 else -0.02) * span, yy, fmt_(v), ha="left" if v >= 0 else "right", va="center", fontsize=size)
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.5, n - 0.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.axvline(0, color=S.INK, lw=0.6, zorder=3)
    if ticks is not None:
        ax.set_xticks(ticks)
    ax.tick_params(axis="x", labelsize=6.3)
    if grid:
        S.grid(ax, "x")
    return ax


def curve(ax, x0, y0, x1, y1, color="#9A9A9A", lw=0.9, z=1, alpha=1.0):
    """A connector with horizontal ends."""
    xm = 0.5 * (x0 + x1)
    ax.add_patch(PathPatch(Path([(x0, y0), (xm, y0), (xm, y1), (x1, y1)], [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]), fc="none",
                           ec=color, lw=lw, zorder=z, alpha=alpha, capstyle="butt"))


def header(ax0, x, y, text, kind=None, pill=None, size=7.0, unit=None):
    """A panel header: an optional resource mark or link pill, a name and an optional unit."""
    dx = 0.0
    if kind:
        S.disc(ax0, x + 2.1, y, 2.1, kind)
        dx = 5.6
    elif pill:
        S.pill(ax0, x + 3.6, y, 7.2, 4.4, pill[0], fc=S.CLASS.get(pill[1], S.NODE), size=6.4, style="italic")
        dx = 8.6
    ax0.text(x + dx, y, text, fontsize=size, fontweight="bold", ha="left", va="center")
    if unit:
        ax0.text(x + dx + 0.196 * size * len(text) + 1.4, y - 0.1, unit, fontsize=size - 0.9, color=S.INK2, ha="left", va="center")


def sankey(ax, columns, links, colors, xs, node_w=2.6, gap=2.2, y0=0.0, height=60.0, alpha=0.55, link_color="source"):
    # link_color: "source" or "target", or one of them for each pair of columns
    """Flow diagram in millimeters. columns: lists of node names; links: one dict {(a, b): value} per pair of columns.

    Returns {name: (x, bottom, top)} for the nodes, so that the caller can write the labels.
    """
    total = float(sum(links[0].values()))
    nmax = max(len(c) for c in columns)
    scale = (height - gap * (nmax - 1)) / total
    pos = {}
    for ci, col in enumerate(columns):
        size = {}
        for n in col:
            size[n] = sum(v for (a, b), v in links[ci].items() if a == n) if ci < len(links) else sum(v for (a, b), v in links[ci - 1].items() if b == n)
        # Every column fills the whole height: a column with fewer nodes has wider gaps. The upper and the lower edge of the diagram are
        # then level, and a label above or below a node of an inner column is clear of every flow.
        g = gap * (nmax - 1) / (len(col) - 1) if len(col) > 1 else 0.0
        used = sum(size.values()) * scale + g * (len(col) - 1)
        y = y0 + height - (height - used) / 2
        for n in col:
            pos[(ci, n)] = (xs[ci], y - size[n] * scale, y)
            y -= size[n] * scale + g
    for ci, lk in enumerate(links):
        mode = link_color if isinstance(link_color, str) else link_color[ci]
        out_ = {n: pos[(ci, n)][2] for n in columns[ci]}
        in_ = {n: pos[(ci + 1, n)][2] for n in columns[ci + 1]}
        for a in columns[ci]:
            for b in columns[ci + 1]:
                v = lk.get((a, b), 0.0) * scale
                if v <= 0:
                    continue
                S.ribbon(ax, xs[ci] + node_w, xs[ci + 1], out_[a] - v, out_[a], in_[b] - v, in_[b], colors[a if mode == "source" else b],
                         alpha=alpha)
                out_[a] -= v
                in_[b] -= v
    for (ci, n), (x, b, t) in pos.items():
        ax.add_patch(Rectangle((x, b), node_w, t - b, fc=colors[n], ec="none", zorder=3))
    return {n: v for (ci, n), v in pos.items()}, scale


def heat(ax0, x, y, cw, rh, rows, cols, value, vmax, fmt_=None, size=6.3, cmap=None, zero="#F3F3F3"):
    """A matrix of cells with printed values on the millimeter canvas; rows from the top. value(r, c) returns a number or None."""
    cmap = cmap or S.DIV
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            v = value(r, c)
            yy = y - (i + 1) * rh
            show = v is not None and abs(v) >= 0.005
            fc = cmap(0.5 + 0.5 * max(-1.0, min(1.0, v / vmax))) if show else zero
            ax0.add_patch(Rectangle((x + j * cw + 0.2, yy + 0.2), cw - 0.4, rh - 0.4, fc=fc, ec="none"))
            if show:
                ax0.text(x + (j + 0.5) * cw, yy + rh / 2, (fmt_ or (lambda t: S.signed(t, 1)))(v), fontsize=size, ha="center", va="center",
                         color="white" if abs(v) / vmax > 0.62 else S.INK)


def spread_labels(ax, marks, names, aw, ah, to_data, lines=(), size=5.8):
    """Names beside their marks on an axes of aw by ah millimeters, so that no name touches a mark, another name or a line.

    marks: (x, y, radius) of every mark in millimeters from the lower left corner of the axes; names: (index of the mark, text) in
    the order of their priority; lines: (height, clearance) in millimeters of the horizontal lines of the axes; to_data: millimeters
    to data coordinates. A name without a free place beside its mark is set farther away and tied to the mark with a thin line, and
    a name without any free place is left out.
    """
    hh = 0.36 * size * 0.3528 + 0.25
    angles = (0.0, 90.0, 180.0, 270.0, 45.0, 135.0, 315.0, 225.0, 22.5, 67.5, 112.5, 157.5, 337.5, 292.5, 202.5, 247.5)
    placed, ties = [], []
    for i, text in names:
        px, py, r = marks[i]
        hw = 0.35 * size * 0.3528 * len(text) + 0.3
        best = None
        for d in (0.5, 1.5, 2.7, 4.0, 5.5, 7.2, 9.0):
            for rank, ang in enumerate(angles):
                ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                reach = r + d + hw * abs(ux) + hh * abs(uy)
                cx, cy = px + ux * reach, py + uy * reach
                if not (hw + 0.4 <= cx <= aw - hw - 0.4 and hh + 0.9 <= cy <= ah - hh - 0.4):
                    continue
                if any(abs(cy - ly) < hh + clear for ly, clear in lines):
                    continue
                if any(max(abs(cx - qx) - hw, 0.0) ** 2 + max(abs(cy - qy) - hh, 0.0) ** 2 < (qr + 0.2) ** 2 for qx, qy, qr in marks):
                    continue
                if any(abs(cx - ox) < hw + ow + 0.3 and abs(cy - oy) < 2 * hh + 0.2 for ox, oy, ow in placed):
                    continue
                # a name without a tie has to read with its own mark: no other mark may lie as near to it, and a name set
                # diagonally, which is tied less firmly to its mark by the eye, needs a wider margin
                near = min([math.hypot(max(abs(cx - qx) - hw, 0.0), max(abs(cy - qy) - hh, 0.0)) - qr
                            for k, (qx, qy, qr) in enumerate(marks) if k != i] or [99.0])
                if d <= 1.0 and near < (d - 0.15 if rank < 4 else d + 0.8):
                    continue
                tie = [(px + ux * (r + 0.2 + (d - 0.45) * k / 14.0), py + uy * (r + 0.2 + (d - 0.45) * k / 14.0)) for k in range(15)] if d > 1.0 else []
                if any(abs(sx - ox) < ow + 0.2 and abs(sy - oy) < hh + 0.2 for sx, sy in tie for ox, oy, ow in placed):
                    continue
                if any(abs(sx - cx) < hw + 0.2 and abs(sy - cy) < hh + 0.2 for t in ties for sx, sy in t):
                    continue
                crossed = sum(1 for k, (qx, qy, qr) in enumerate(marks) if k != i and any(math.hypot(sx - qx, sy - qy) < qr for sx, sy in tie))
                # a tied name is better kept away from the other marks as well, so that it is not read with one of them
                cost = d + 0.03 * rank + 2.5 * crossed + (1.5 * max(0.0, 1.5 - near) if tie else 0.0)
                if best is None or cost < best[0]:
                    best = (cost, cx, cy, tie)
        if best is None:
            continue
        _, cx, cy, tie = best
        ax.text(*to_data(cx, cy), text, fontsize=size, ha="center", va="center", zorder=6)
        if tie:
            (xa, ya), (xb, yb) = to_data(*tie[0]), to_data(*tie[-1])
            ax.plot([xa, xb], [ya, yb], color=S.INK2, lw=0.45, solid_capstyle="butt", zorder=5)
            ties.append(tie)
        placed.append((cx, cy, hw))


def lever_rows(ax0, x, y, rh, levers, classes, size=6.7):
    """Names of the levers at the left of a matrix, with a strip in the color of their class."""
    for i, k in enumerate(levers):
        yy = y - (i + 0.5) * rh
        ax0.add_patch(Rectangle((x, yy - rh / 2 + 0.25), 1.4, rh - 0.5, fc=classes[k], ec="none"))
        ax0.text(x + 3.0, yy, k, fontsize=size, ha="left", va="center")


# ------------------------------------------------------------------------------------------------ S1: dataset
def data_flow():
    """From the official sources to the links of the identity and to the entries of the tool."""
    W, H = WS, 125.0
    fig, ax0 = S.canvas(W, H)
    src = [("Agricultural Baseline Database", "balances of the five crops and population,\n2023/24 and 2035/36", ["N", "u", "s", "l"]),
           ("2022 Census of Agriculture", "irrigated share of the harvested area;\nshares of the tillage systems", ["w", "a"]),
           ("Field to Market (2021)", "carbon of machinery operation by tillage\nsystem, after West and Marland (2002)", ["a"]),
           ("Agricultural Chemical Use Program", "fertilizer rates and share of the area treated", ["r"]),
           ("FoodData Central", "dietary energy and edible share of the crops", ["k"]),
           ("2023 Irrigation and Water Management Survey", "water applied by crop and by source;\npumping expenses by type of energy", ["w", "m", "e", "S", "f"]),
           ("State Energy Data System", "energy prices of the industrial sector by state", ["e", "f"]),
           ("Konikow (2013)", "rate of groundwater depletion", ["S"]),
           ("Electric Power Annual", "electricity generation by source, 2023", ["c"]),
           ("Annual Energy Outlook 2026", "electricity generation by source, 2035", ["c"])]
    links = [("N", "N", "demand", "Population"), ("u", "u", "demand", "Use per person"), ("s", "s", "demand", "Sourcing"),
             ("l", "\u2113", "efficiency", "Land per ton"), ("w", "w", "efficiency", "Water per hectare"),
             ("a", "a", "efficiency", "Field energy per hectare"), ("r", "r", "efficiency", "Nutrient rates"),
             ("k", "k", "fixed", "Dietary energy per ton"), ("m", "m", "mix", "Source shares"),
             ("e", "e", "efficiency", "Energy per cubic meter"), ("S", "S", "node", "Available supply"),
             ("f", "f", "mix", "Carrier shares"), ("c", "c", "mix", "Carbon per unit of energy")]
    dest = [("Identity", "not an entry of the tool", ["N"]),
            ("Region data", "fifteen crop records:\nproduction, export, import\nand yield; irrigation water\nrequirement; field energy;\nfertilizer rates; nutrition",
             ["u", "s", "l", "w", "a", "r", "k"]),
            ("Food tab", "water sources of irrigation", ["m"]),
            ("Water tab", "energy per cubic meter by\nsource; available groundwater", ["e", "S"]),
            ("Energy tab", "fuel mix of the energy for\nwater; generation mix", ["f", "c"])]
    col = dict(S.CLASS, node=S.NODE)
    top, pitch, extra = H - 11.0, 8.0, 2.0
    ylink, y = {}, top
    for title, sub, keys in dest:
        for k in keys:
            ylink[k] = y
            y -= pitch
        y -= extra
    bottom = y + extra + pitch
    for x, t in ((2.0, "Official source"), (75.0, "Link of the identity"), (131.0, "Entry of the tool")):
        ax0.text(x, H - 3.6, t, fontsize=7.4, fontweight="bold", ha="left", va="center")
    ax0.plot([2.0, W - 2.0], [H - 6.6, H - 6.6], color=S.GRID, lw=0.7)
    # sources
    heights = [11.0 if "\n" in sub else 8.6 for title, sub, keys in src]
    space = ((top + 3.0) - (bottom - 3.0) - sum(heights)) / (len(src) - 1)
    ysrc, yt = [], top + 3.0
    for hh in heights:
        ysrc.append(yt - hh / 2)
        yt -= hh + space
    for (title, sub, keys), yc, hh in zip(src, ysrc, heights):
        S.card(ax0, 2.0, yc - hh / 2, 57.0, hh, fc="white", ec="#C4C4C4", lw=0.6, r=1.2)
        ax0.text(4.0, yc + hh / 2 - 2.5, title, fontsize=6.4, fontweight="bold", ha="left", va="center")
        ax0.text(4.0, yc + hh / 2 - 4.5, sub, fontsize=5.8, color=S.INK2, ha="left", va="top", linespacing=1.18)
        for i, k in enumerate(keys):
            off = (i - (len(keys) - 1) / 2.0) * 1.5
            curve(ax0, 59.0, yc - off, 74.6, ylink[k], color=col[[c for a, b, c, d in links if a == k][0]], lw=0.9, alpha=0.9)
    # links
    for key, sym, cls, name in links:
        yy = ylink[key]
        S.card(ax0, 74.6, yy - 3.0, 42.4, 6.0, fc=S.PAPER, ec="none", r=3.0)
        S.pill(ax0, 80.0, yy, 7.6, 4.4, sym, fc=col[cls], size=6.4, style="italic")
        ax0.text(85.6, yy, name, fontsize=6.5, ha="left", va="center")
        ax0.plot([117.0, 128.2], [yy, yy], color=LINE, lw=0.9, solid_capstyle="butt")
        S.head(ax0, 129.6, yy, "r", size=1.5, color=LINE)
    # entries
    for title, sub, keys in dest:
        yt, yb = ylink[keys[0]] + 3.0, ylink[keys[-1]] - 3.0
        S.card(ax0, 130.0, yb, 33.0, yt - yb, fc="white", ec="#BDBDBD", lw=0.7, r=1.2)
        if len(keys) == 1:
            ax0.text(132.0, (yt + yb) / 2 + 1.1, title, fontsize=6.5, fontweight="bold", ha="left", va="center")
            ax0.text(132.0, (yt + yb) / 2 - 1.3, sub, fontsize=5.7, color=S.INK2, ha="left", va="center")
        else:
            ax0.text(132.0, yt - 2.6, title, fontsize=6.5, fontweight="bold", ha="left", va="center")
            ax0.text(132.0, yt - 4.6, sub, fontsize=5.7, color=S.INK2, ha="left", va="top", linespacing=1.2)
    return out(fig, "data_flow")


def outlook_links():
    """The outlook of 2035/36 expressed as changes of the links of each crop."""
    W, H = WS, 57.0
    fig, ax0 = S.canvas(W, H)
    O = X["outlook_links"]["crops"]
    y, h = 10.0, 36.0
    crop_labels(ax0, 22.0, y, h)
    panels = [("use_per_person_pct", "Use per person", ("u", "demand"), None, S.DEMAND, (-25, 150), [0, 50, 100]),
              ("sourcing_pct", "Sourcing", ("s", "demand"), None, S.DEMAND, (-62, 18), [-50, -25, 0]),
              ("land_per_ton_pct", "Land per ton", ("\u2113", "efficiency"), None, S.EFFIC, (-33, 6), [-30, -20, -10, 0]),
              ("production_pct", "Production", None, "crop", "#5C5C5C", (-13, 33), [-10, 0, 10, 20, 30])]
    for j, (key, title, pill, kind, color, xlim, ticks) in enumerate(panels):
        x = 26.0 + j * 35.0
        header(ax0, x, y + h + 5.0, title, kind=kind, pill=pill)
        hbars(fig, x, y, 30.0, h, [O[c][key] for c in CROPS], color, xlim, lambda v: S.signed(v, 1), ticks)
    ax0.text(26.0 + 1.5 * 35.0 + 15.0, 3.0, "Change from 2023/24 to 2035/36 (%)", fontsize=7.0, ha="center", va="center")
    S.pill(ax0, 6.6, 3.0, 7.2, 4.4, "N", fc=S.DEMAND, size=6.4, style="italic")
    ax0.text(11.6, 3.0, "Population %s%%" % S.signed(X["outlook_links"]["population_pct"], 1), fontsize=6.6, ha="left", va="center")
    return out(fig, "outlook_links")


def irrigation_inputs():
    """Derivation of the irrigation water per harvested hectare and of the groundwater share."""
    W, H = WS, 62.0
    fig, ax0 = S.canvas(W, H)
    y, h = 10.0, 36.0
    low = {c.lower(): c for c in CROPS}
    d = {low[k]: v for k, v in DS["crops"].items()}
    crop_labels(ax0, 22.0, y, h)
    share = [100 * d[c]["irrigated_share_2022_census"] for c in CROPS]
    depth = [d[c]["applied_depth_m3_per_irrigated_ha"] for c in CROPS]
    water = [d[c]["water_m3_per_harvested_ha"] for c in CROPS]
    gws = [100 * d[c]["survey_gw_share_volume"] for c in CROPS]
    gray = "#6B6B6B"
    specs = [("Irrigated share", "% of harvested area", share, gray, (0, 128), [0, 50, 100], lambda v: "%.1f" % v, None),
             ("Water applied", "m\u00b3 per irrigated ha", depth, gray, (0, 10400), [0, 4000, 8000], lambda v: "{:,.0f}".format(v), None),
             ("Water per hectare", "m\u00b3 per harvested ha", water, S.EFFIC, (0, 10400), [0, 4000, 8000], lambda v: "{:,.0f}".format(v),
              ("w", "efficiency")),
             ("Groundwater share", "% of water applied", gws, S.MIX, (0, 128), [0, 50, 100], lambda v: "%.1f" % v, ("m", "mix"))]
    for j, (title, unit, vals, color, xlim, ticks, f, pill) in enumerate(specs):
        x = 26.0 + j * 35.0
        header(ax0, x, y + h + 7.2, title, pill=pill)
        ax0.text(x + (8.6 if pill else 0.0), y + h + 3.4, unit, fontsize=6.1, color=S.INK2, ha="left", va="center")
        ax = hbars(fig, x, y, 30.0, h, vals, color, xlim, None if j == 3 else f, ticks)
        if j == 3:
            for i, v in enumerate(vals):
                ax.text(104.0, 4 - i, f(v), fontsize=6.5, ha="left", va="center")
            m = 100 * DS["irrigation"]["basket_gw_share_account"]
            ax.plot([m, m], [-0.5, 4.5], color=S.INK, lw=1.0, ls=(0, (4, 2.4)), zorder=4)
            ax0.text(x + 30.0 * m / 128.0, 2.8, "all five crops, %.1f" % m, fontsize=6.0, color=S.INK2, ha="center", va="center", style="italic")
    for xo, sign in ((26.0 + 32.5, "\u00d7"), (26.0 + 35.0 + 32.5, "=")):
        ax0.text(xo, y + h / 2, sign, fontsize=10, color=S.INK2, ha="center", va="center")
    return out(fig, "irrigation_inputs")


ABBR = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO", "Connecticut": "CT",
        "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
        "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI",
        "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH",
        "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
        "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
        "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI",
        "Wyoming": "WY"}
# a tile for each state, arranged by its approximate position: (column, row from the top)
TILE = {"AK": (0, 0), "ME": (11, 0), "WI": (6, 1), "VT": (10, 1), "NH": (11, 1),
        "WA": (1, 2), "ID": (2, 2), "MT": (3, 2), "ND": (4, 2), "MN": (5, 2), "IL": (6, 2), "MI": (7, 2), "NY": (9, 2), "MA": (10, 2),
        "OR": (1, 3), "NV": (2, 3), "WY": (3, 3), "SD": (4, 3), "IA": (5, 3), "IN": (6, 3), "OH": (7, 3), "PA": (8, 3), "NJ": (9, 3),
        "CT": (10, 3), "RI": (11, 3),
        "CA": (1, 4), "UT": (2, 4), "CO": (3, 4), "NE": (4, 4), "MO": (5, 4), "KY": (6, 4), "WV": (7, 4), "VA": (8, 4), "MD": (9, 4),
        "DE": (10, 4),
        "AZ": (2, 5), "NM": (3, 5), "KS": (4, 5), "AR": (5, 5), "TN": (6, 5), "NC": (7, 5), "SC": (8, 5),
        "OK": (4, 6), "LA": (5, 6), "MS": (6, 6), "AL": (7, 6), "GA": (8, 6),
        "HI": (0, 7), "TX": (4, 7), "FL": (9, 7)}


def state_table():
    rows = list(csv.DictReader(io.open(os.path.join(ROOT, "data", "case", "us_state_pumping.csv"), encoding="utf-8")))
    t = {}
    for r in rows:
        if r["state"] in ABBR:
            t[ABBR[r["state"]]] = {k: (float(v) if v not in ("", None) else float("nan")) for k, v in r.items() if k != "state"}
    return t


def state_maps():
    """Irrigation water of the five crops by state, and energy of pumping per cubic meter against the volume pumped."""
    W, H = WS, 138.0
    fig, ax0 = S.canvas(W, H)
    T = state_table()
    tile = 6.3
    specs = [("a", "Groundwater applied to the five crops", "basket_groundwater_m3", 3.0, S.SEQ, 7.2, [0, 1, 3, 7]),
             ("b", "Surface water applied to the five crops", "basket_surface_water_m3", 86.0, S.SEQ, 2.4, [0, 1, 2])]
    ytop = H - 9.0
    for letter, title, key, x0, cmap, vmax, cticks in specs:
        label(ax0, x0, H - 3.4, letter, title, size=7.8)
        norm = PowerNorm(0.5, vmin=0, vmax=vmax)
        for ab, (cx, cy) in TILE.items():
            v = T[ab][key] / 1e9
            fc = cmap(float(norm(v))) if v > 0.0005 else "#EFEFEF"
            ax0.add_patch(Rectangle((x0 + cx * tile + 0.25, ytop - (cy + 1) * tile + 0.25), tile - 0.5, tile - 0.5, fc=fc, ec="none"))
            ax0.text(x0 + (cx + 0.5) * tile, ytop - (cy + 0.5) * tile, ab, fontsize=5.2, ha="center", va="center",
                     color="white" if norm(v) > 0.55 else S.INK2 if v <= 0.0005 else S.INK)
        cax = S.axes_mm(fig, x0 + 1.5 * tile, ytop - 8 * tile + 2.2, 2.3 * tile, 1.8)
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal")
        cb.set_ticks(cticks)
        cb.set_ticklabels(["%g" % t for t in cticks])
        cb.ax.tick_params(labelsize=5.6, length=1.6, width=0.4, pad=1.2)
        cb.ax.minorticks_off()
        cb.outline.set_linewidth(0.3)
        ax0.text(x0 + 1.5 * tile, ytop - 8 * tile + 6.4, "km\u00b3 per year", fontsize=5.9, color=S.INK2, ha="left", va="center")
    # energy per cubic meter against the volume pumped
    scat = [("c", "Energy of well pumping per cubic meter", "groundwater_applied_m3", "groundwater_kJ_per_m3", 3.0, "basket_groundwater_m3",
             DS["irrigation"]["e_gw_kj_m3"], S.SOURCE["groundwater"]),
            ("d", "Energy of surface pumping per cubic meter", "surface_water_applied_m3", "surface_water_kJ_per_m3", 86.0, "basket_surface_water_m3",
             DS["irrigation"]["e_sw_kj_m3"], S.SOURCE["surface"])]
    for letter, title, kx, ky, x0, kw, mean, color in scat:
        label(ax0, x0, 69.0, letter, title, size=7.8)
        # the axis of the energy starts a little below zero, so that the circle of a state with a value near zero is drawn whole
        aw, ah, xlo, xhi, ylo, yhi = 62.0, 46.0, 2e-4, 40.0, -0.6, 12.0
        ax = S.axes_mm(fig, x0 + 11.0, 16.0, aw, ah)
        ax.patch.set_alpha(0)
        pts = [(T[a][kx] / 1e9, T[a][ky] / 1e3, T[a][kw] / 1e9, a) for a in T if T[a][kx] > 0 and T[a][ky] == T[a][ky]]
        wmax = max(p[2] for p in pts)
        ax.axhline(mean / 1e3, color=S.INK, lw=1.0, ls=(0, (4, 2.4)), zorder=1)
        for vx, vy, vw, a in sorted(pts, key=lambda p: -p[2]):
            ms = 2.2 + 9.5 * math.sqrt(vw / wmax)
            ax.plot(vx, min(vy, 11.5), ls="none", marker="o", ms=ms, mfc=color if vw > 0.0005 else "white", mec="white" if vw > 0.0005 else S.AXIS,
                    mew=0.5, alpha=0.9, zorder=2)
        # names of the eight states with the largest volumes, set clear of every circle, of each other and of the lines of the panel
        lx = math.log10(xhi) - math.log10(xlo)
        ranked = sorted(pts, key=lambda p: -p[2])
        marks = [(aw * (math.log10(vx) - math.log10(xlo)) / lx, ah * (min(vy, 11.5) - ylo) / (yhi - ylo),
                  (2.2 + 9.5 * math.sqrt(vw / wmax) + 0.5) * 0.3528 / 2) for vx, vy, vw, a in ranked]
        spread_labels(ax, marks, [(k, p[3]) for k, p in enumerate(ranked[:8])], aw, ah,
                      lambda mx, my: (10 ** (math.log10(xlo) + mx / aw * lx), ylo + my * (yhi - ylo) / ah),
                      lines=[(ah * (v - ylo) / (yhi - ylo), 0.45) for v in (0.0, 3.0, 6.0, 9.0)] + [(ah * (mean / 1e3 - ylo) / (yhi - ylo), 0.9)])
        ax.keep_labels = True
        ax.set_xscale("log")
        ax.set_xlim(xlo, xhi)
        ax.set_ylim(ylo, yhi)
        ax.set_yticks([0, 3, 6, 9, 12])
        ax.set_yticklabels(["0", "3", "6", "9", "\u226512"])
        ax.set_xticks([1e-3, 1e-2, 1e-1, 1, 10])
        ax.set_xticklabels(["0.001", "0.01", "0.1", "1", "10"])
        ax.minorticks_off()
        S.grid(ax, "y")
        ax.set_xlabel("Water pumped from the source in the state (km\u00b3 per year)", fontsize=6.6)
        ax.set_ylabel("MJ per m\u00b3", fontsize=6.6)
        ax0.text(x0 + 6.4, 65.2, "dashed line: all five crops, %.2f MJ per m\u00b3" % (mean / 1e3), fontsize=6.2, color=S.INK2, ha="left", va="center",
                 style="italic")
    ax0.text(W / 2, 2.6, "Area of a circle: volume applied to the five crops in the state. Open circles: states without the five crops under irrigation.",
             fontsize=6.0, color=S.INK2, ha="center", va="center", style="italic")
    for x0 in (3.0, 86.0):
        ax0.plot([x0, x0 + 76.0], [73.6, 73.6], color=S.GRID, lw=0.6)
    return out(fig, "state_maps")


def pumping_energy():
    """Energy for water in business as usual by source and carrier, intensities of pumping and carbon of the carriers."""
    W, H = WS, 76.0
    fig, ax0 = S.canvas(W, H)
    P = X["paths"]["BAU"]
    E = P["pumping_energy_by_source_carrier"]
    label(ax0, 3.0, H - 3.4, "a", "Energy for water in BAU by source and carrier", size=7.8)
    src = {"groundwater": "Groundwater", "surface": "Surface water"}
    car = {"electricity": "Electricity", "gas": "Natural gas", "oil": "Oil"}
    colors = {"Groundwater": S.SOURCE["groundwater"], "Surface water": S.SOURCE["surface"], "Electricity": S.CARRIER["electricity"],
              "Natural gas": S.CARRIER["gas"], "Oil": S.CARRIER["oil"]}
    lk = {(src[s], car[c]): E[s][c] / 1e6 for s in src for c in car}
    pos, _ = sankey(ax0, [list(src.values()), list(car.values())], [lk], colors, [22.0, 52.0], y0=8.0, height=54.0)
    tot = sum(lk.values())
    for n, (x, b, t) in pos.items():
        v = (t - b) / (54.0 - 2.2 * 2) * tot
        if n in src.values():
            ax0.text(x - 1.2, (b + t) / 2, "%s\n%.1f PJ" % (n, v), fontsize=6.5, ha="right", va="center", linespacing=1.2)
        else:
            ax0.text(x + 3.8, (b + t) / 2, "%s\n%.1f PJ" % (n, v), fontsize=6.5, ha="left", va="center", linespacing=1.2)
    # intensities
    label(ax0, 78.0, H - 3.4, "b", "Energy per cubic meter", size=7.8)
    ir = DS["irrigation"]
    alt = ir["sensitivity_commercial_electricity_price"]
    ax = S.axes_mm(fig, 100.0, 46.0, 60.0, 17.0)
    ax.patch.set_alpha(0)
    rows = [("Groundwater", ir["e_gw_kj_m3"], alt["e_gw_kj_m3"], ir["national"]["e_gw_kj_m3"], S.SOURCE["groundwater"]),
            ("Surface water", ir["e_sw_kj_m3"], alt["e_sw_kj_m3"], ir["national"]["e_sw_kj_m3"], S.SOURCE["surface"])]
    for i, (name, v, va_, vn, color) in enumerate(rows):
        yy = 1 - i
        ax.plot([min(v, va_, vn) / 1e3, max(v, va_, vn) / 1e3], [yy, yy], color="#CFCFCF", lw=2.2, solid_capstyle="round", zorder=1)
        ax.plot(vn / 1e3, yy, ls="none", marker="D", ms=4.0, mfc="white", mec=S.INK, mew=0.9, zorder=3)
        ax.plot(va_ / 1e3, yy, ls="none", marker="o", ms=5.0, mfc="white", mec=color, mew=1.3, zorder=3)
        ax.plot(v / 1e3, yy, ls="none", marker="o", ms=5.8, mfc=color, mec="white", mew=0.6, zorder=4)
        ax.text(v / 1e3, yy + 0.33, "%.2f" % (v / 1e3), fontsize=6.3, ha="center", va="bottom", fontweight="bold")
        ax0.text(98.0, 46.0 + 17.0 * (yy + 0.5) / 2.0, name, fontsize=6.7, ha="right", va="center")
    ax.set_xlim(0, 3.0)
    ax.set_ylim(-0.5, 1.75)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    S.grid(ax, "x")
    ax.set_xlabel("MJ per m\u00b3", fontsize=6.6)
    ax.tick_params(axis="x", labelsize=6.3)
    for i, (mk, fc, ec, txt) in enumerate((("o", "#5C5C5C", "white", "five crops, entered"), ("o", "white", "#5C5C5C", "five crops, commercial price"),
                                             ("D", "white", S.INK, "all irrigation"))):
        xx = 80.0 + (0, 27.5, 61.0)[i]
        ax0.plot([xx], [36.0], ls="none", marker=mk, ms=4.6, mfc=fc, mec=ec, mew=1.0)
        ax0.text(xx + 2.2, 36.0, txt, fontsize=6.2, ha="left", va="center")
    # carbon of the carriers
    label(ax0, 78.0, 30.0, "c", "Carbon per unit of pumping energy", size=7.8)
    ax = S.axes_mm(fig, 100.0, 12.5, 60.0, 13.5)
    ax.patch.set_alpha(0)
    for i, (k, name) in enumerate(car.items()):
        yy = 2 - i
        f0, f3 = [1e3 * sum(X["paths"][lab]["pumping_carbon_by_source_carrier"][s][k] for s in src) /
                  sum(X["paths"][lab]["pumping_energy_by_source_carrier"][s][k] for s in src) for lab in ("BAU", "S3")]
        ax.plot([f3, f0], [yy, yy], color="#CFCFCF", lw=2.2, solid_capstyle="round", zorder=1)
        ax.plot(f0, yy, ls="none", marker="o", ms=5.4, mfc="white", mec=colors[name], mew=1.4, zorder=3)
        ax.plot(f3, yy, ls="none", marker="o", ms=5.4, mfc=colors[name], mec="white", mew=0.6, zorder=4)
        ax.text(max(f0, f3) + 5.0, yy, "%.1f" % f0 if abs(f0 - f3) < 0.05 else "%.1f to %.1f" % (f0, f3), fontsize=6.3, ha="left", va="center")
        ax0.text(98.0, 12.5 + 13.5 * (yy + 0.5) / 3.0, name, fontsize=6.7, ha="right", va="center")
    ax.set_xlim(0, 140)
    ax.set_ylim(-0.5, 2.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    S.grid(ax, "x")
    ax.set_xlabel("kg CO$_2$ per GJ", fontsize=6.6)
    ax.tick_params(axis="x", labelsize=6.3)
    for xx, fc, ec, txt in ((80.0, "white", "#5C5C5C", "generation mix of 2023 (BAU)"), (119.0, "#5C5C5C", "white", "generation mix of 2035 (S3)")):
        ax0.plot([xx], [2.6], ls="none", marker="o", ms=4.6, mfc=fc, mec=ec, mew=1.0)
        ax0.text(xx + 2.2, 2.6, txt, fontsize=6.2, ha="left", va="center")
    return out(fig, "pumping_energy")


def crop_coefficients():
    """Coefficients of the five crops: fertilizer rates, energy of field operations, dietary energy and yield."""
    W, H = WS, 62.0
    fig, ax0 = S.canvas(W, H)
    y, h = 10.0, 36.0
    low = {c.lower(): c for c in CROPS}
    d = {low[k]: v for k, v in DS["crops"].items()}
    crop_labels(ax0, 22.0, y, h)
    # fertilizer rates, stacked
    x = 26.0
    header(ax0, x, y + h + 7.2, "Nutrient rates", pill=("r", "efficiency"))
    ax0.text(x + 8.6, y + h + 3.4, "kg per ha", fontsize=6.1, color=S.INK2, ha="left", va="center")
    ax = S.axes_mm(fig, x, y, 29.0, h)
    ax.patch.set_alpha(0)
    for i, c in enumerate(CROPS):
        left = 0.0
        for nk, col in (("N", S.NUTRIENT["N"]), ("P2O5", S.NUTRIENT["P"]), ("K2O", S.NUTRIENT["K"])):
            v = d[c]["fertilizer"]["kg_ha"][nk]
            ax.barh(4 - i, v, left=left, height=0.62, color=col, edgecolor="white", linewidth=0.7, zorder=2)
            left += v
        ax.text(left + 6, 4 - i, "%.0f" % left, fontsize=6.5, ha="left", va="center")
    ax.set_xlim(0, 330)
    ax.set_ylim(-0.5, 4.5)
    ax.set_yticks([])
    ax.set_xticks([0, 100, 200, 300])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.3)
    S.grid(ax, "x")
    for xo, nk, t in ((0.0, "N", "N"), (8.0, "P", "P$_2$O$_5$"), (19.6, "K", "K$_2$O")):
        swatch(ax0, x + xo, 3.0, S.NUTRIENT[nk], t, size=6.2, w=2.4, h=1.8)
    specs = [("Field energy", "GJ per ha", ("a", "efficiency"), [d[c]["farm_energy"]["kj_ha"] / 1e6 for c in CROPS], S.EFFIC, (0, 3.6), [0, 1, 2, 3],
              lambda v: "%.2f" % v),
             ("Dietary energy", "Gcal per t", ("k", "fixed"), [d[c]["nutrition"]["energy"] * d[c]["nutrition"]["edible"] / 1e4 for c in CROPS],
              S.CONST, (0, 5.6), [0, 2, 4], lambda v: "%.2f" % v)]
    for j, (title, unit, pill, vals, color, xlim, ticks, f) in enumerate(specs):
        x = 26.0 + (j + 1) * 34.0
        header(ax0, x, y + h + 7.2, title, pill=pill)
        ax0.text(x + 8.6, y + h + 3.4, unit, fontsize=6.1, color=S.INK2, ha="left", va="center")
        hbars(fig, x, y, 29.0, h, vals, color, xlim, f, ticks)
    # yield, 2023/24 and 2035/36
    x = 26.0 + 3 * 34.0
    header(ax0, x, y + h + 7.2, "Yield", kind="crop")
    ax0.text(x + 5.6, y + h + 3.4, "t per ha", fontsize=6.1, color=S.INK2, ha="left", va="center")
    ax = S.axes_mm(fig, x, y, 29.0, h)
    ax.patch.set_alpha(0)
    for i, c in enumerate(CROPS):
        y0_, y1_ = d[c]["balance_2023"]["yield_t_ha"], d[c]["balance_2035"]["yield_t_ha"]
        ax.plot([y0_, y1_], [4 - i, 4 - i], color="#CFCFCF", lw=2.2, solid_capstyle="round", zorder=1)
        ax.plot(y0_, 4 - i, ls="none", marker="o", ms=5.2, mfc="white", mec=S.EFFIC, mew=1.3, zorder=3)
        ax.plot(y1_, 4 - i, ls="none", marker="o", ms=5.2, mfc=S.EFFIC, mec="white", mew=0.6, zorder=4)
        ax.text(max(y0_, y1_) + 1.0, 4 - i, "%.2f to %.2f" % (y0_, y1_), fontsize=6.3, ha="left", va="center")
    ax.set_xlim(0, 22)
    ax.set_ylim(-0.5, 4.5)
    ax.set_yticks([])
    ax.set_xticks([0, 5, 10])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.3)
    S.grid(ax, "x")
    ax0.plot([x + 1.0], [3.0], ls="none", marker="o", ms=4.6, mfc="white", mec=S.EFFIC, mew=1.2)
    ax0.text(x + 3.0, 3.0, "2023/24", fontsize=6.2, ha="left", va="center")
    ax0.plot([x + 15.0], [3.0], ls="none", marker="o", ms=4.6, mfc=S.EFFIC, mec="white", mew=0.6)
    ax0.text(x + 17.0, 3.0, "2035/36", fontsize=6.2, ha="left", va="center")
    return out(fig, "crop_coefficients")


def generation_mix():
    """Generation mix of electricity in 2023 and 2035 and the resulting factors of electricity."""
    W, H = WS, 57.0
    fig, ax0 = S.canvas(W, H)
    label(ax0, 3.0, H - 3.4, "a", "Electricity generation by source", size=7.8)
    G = DS["generation_percent"]
    order = [("coal", "Coal"), ("gas", "Natural gas"), ("nuclear", "Nuclear"), ("hydro", "Hydropower"), ("wind", "Wind"), ("solar", "Solar"),
             ("other", "Other")]
    ax = S.axes_mm(fig, 16.0, 18.0, 84.0, 28.0)
    ax.patch.set_alpha(0)
    for i, yr in enumerate(("2023", "2035")):
        g = dict(G[yr])
        g["other"] = g.get("oil", 0) + g.get("bio", 0) + g.get("geothermal", 0)
        left = 0.0
        for k, name in order:
            v = g[k]
            ax.barh(1 - i, v, left=left, height=0.56, color=S.GENERATION[k], edgecolor="white", linewidth=0.9, zorder=2)
            if v >= 4.0:
                ax.text(left + v / 2, 1 - i, "%.0f" % v, fontsize=6.4, ha="center", va="center",
                        color="white" if k in ("coal", "gas", "hydro") else S.INK)
            left += v
        ax0.text(14.0, 18.0 + 28.0 * (1 - i + 0.5) / 2.0, yr, fontsize=7.2, fontweight="bold", ha="right", va="center")
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.5, 1.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of generation (%)", fontsize=6.8)
    ax.tick_params(axis="x", labelsize=6.4)
    xx = 16.0
    for k, name in order:
        swatch(ax0, xx, 3.6, S.GENERATION[k], name, size=6.3, w=2.4, h=1.9)
        xx += 4.6 + 1.08 * len(name) + 2.6
    # factors of electricity
    label(ax0, 106.0, H - 3.4, "b", "Factors of electricity, per MWh", size=7.8)
    gm = A["prediction"]["generation_mix"]
    rows = [("carbon", "Carbon", "kg CO$_2$", 1e3 * gm["carbon_t_per_mwh_2023"], 1e3 * gm["carbon_t_per_mwh_2035"], "%.0f"),
            ("water", "Water", "m\u00b3", gm["water_m3_per_mwh_2023"], gm["water_m3_per_mwh_2035"], "%.2f"),
            ("land", "Land", "m\u00b2", gm["land_m2_per_mwh_2023"], gm["land_m2_per_mwh_2035"], "%.2f")]
    ax = S.axes_mm(fig, 136.0, 18.0, 23.0, 28.0)
    ax.patch.set_alpha(0)
    for i, (kind, name, unit, v0, v1, f) in enumerate(rows):
        yy = 2 - i
        ch = 100 * (v1 / v0 - 1)
        ax.barh(yy, ch, height=0.5, color=S.MIX, zorder=2)
        ax.text(ch + (2.5 if ch > 0 else -2.5), yy, "%s%%" % S.signed(ch, 1), fontsize=6.5, ha="left" if ch > 0 else "right", va="center",
                fontweight="bold")
        ym = 18.0 + 28.0 * (yy + 0.5) / 3.0
        S.disc(ax0, 109.0, ym, 2.1, kind)
        ax0.text(112.4, ym + 1.4, name, fontsize=6.8, ha="left", va="center")
        ax0.text(112.4, ym - 1.5, (f + " to " + f + " %s") % (v0, v1, unit), fontsize=5.7, color=S.INK2, ha="left", va="center")
    ax.axvline(0, color=S.INK, lw=0.6, zorder=3)
    ax.set_xlim(-75, 50)
    ax.set_ylim(-0.5, 2.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([-50, 0])
    ax.set_xlabel("Change, 2023 to 2035 (%)", fontsize=6.8)
    ax.tick_params(axis="x", labelsize=6.4)
    return out(fig, "generation_mix")


# ------------------------------------------------------------------------------------------------ S2: identity
def path_tree():
    """Inventory of the paths of each total: one dot for each path of a crop."""
    W, H = WS, 86.0
    fig, ax0 = S.canvas(W, H)
    rows = [("land", "Land", (1, 6, 0, 0)), ("water", "Water", (1, 6, 0, 0)), ("groundwater", "Groundwater", (1, 0, 0, 0)),
            ("energy", "Energy", (0, 6, 1, 0)), ("carbon", "Carbon", (0, 6, 1, 3)), ("food", "Dietary energy", (1, 0, 0, 0))]
    cols = [(42.0, "Cropland, irrigation\nor harvest"), (66.0, "Energy for water\n2 sources \u00d7 3 carriers"), (89.0, "Field\noperations"),
            (105.0, "Fertilizer\n3 nutrients")]
    CX = (121.0, 135.0, 151.5)
    ytop, rh = H - 20.0, 10.6
    for x, t in cols:
        ax0.text(x, H - 9.0, t, fontsize=6.6, fontweight="bold", ha="center", va="center", linespacing=1.2)
    for x, t in zip(CX, ("Paths of\na crop", "Paths of\nfive crops", "Paths for 80%\nof the BAU total")):
        ax0.text(x, H - 9.0, t, fontsize=6.6, fontweight="bold", ha="center", va="center", linespacing=1.2)
    ax0.plot([3.0, W - 3.0], [H - 15.0, H - 15.0], color=S.GRID, lw=0.7)
    st = X["intensity"]["structure"]["BAU"]["share_of_dietary_energy"]
    k80, acc = 0, 0.0
    for v in sorted(st.values(), reverse=True):
        acc += v
        k80 += 1
        if acc >= 0.8:
            break
    R = 1.25
    for i, (key, name, (n0, n1, n2, n3)) in enumerate(rows):
        yy = ytop - i * rh
        if i % 2 == 0:
            ax0.add_patch(Rectangle((3.0, yy - rh / 2), W - 6.0, rh, fc=S.PAPER, ec="none", zorder=0))
        S.disc(ax0, 7.2, yy, 2.4, ICON[key])
        ax0.text(11.4, yy, name, fontsize=7.0, fontweight="bold", ha="left", va="center")
        if n0:
            ax0.add_patch(Circle((cols[0][0], yy), R, fc=S.NODE, ec="none"))
        if n1:
            zero = key == "land"                      # only electricity has a land factor in the energy account
            for a in range(2):
                for b in range(3):
                    hollow = zero and b > 0
                    ax0.add_patch(Circle((cols[1][0] - 3.4 + b * 3.4, yy + 1.7 - a * 3.4), R, fc="white" if hollow else S.BRANCH["pumping"],
                                         ec=S.BRANCH["pumping"], lw=0.7))
        if n2:
            ax0.add_patch(Circle((cols[2][0], yy), R, fc=S.BRANCH["field operations"], ec="none"))
        if n3:
            for b, nk in enumerate("NPK"):
                ax0.add_patch(Circle((cols[3][0] - 3.4 + b * 3.4, yy), R, fc=S.NUTRIENT[nk], ec="none"))
        n = n0 + n1 + n2 + n3
        ax0.text(CX[0], yy, "%d" % n, fontsize=7.4, ha="center", va="center")
        ax0.text(CX[1], yy, "%d" % (5 * n), fontsize=7.4, fontweight="bold", ha="center", va="center")
        p80 = X["paths"]["BAU"][key]["paths_for_share"]["80"] if key != "food" else k80
        ax0.text(CX[2], yy, "%d" % p80, fontsize=7.4, ha="center", va="center")
    yb = ytop - 5 * rh - rh / 2 - 4.6
    ax0.text(cols[1][0] - 3.4, yb + 0.2, "columns: electricity, natural gas, oil; rows: groundwater, surface water", fontsize=6.0, color=S.INK2,
             ha="left", va="center", style="italic")
    ax0.add_patch(Circle((5.0, yb + 0.2), R, fc="white", ec=S.BRANCH["pumping"], lw=0.7))
    ax0.text(7.6, yb + 0.2, "path with a factor of zero", fontsize=6.0, color=S.INK2, ha="left", va="center", style="italic")
    return out(fig, "path_tree")


def worked_example():
    """The chain of the identity with the numbers of corn in business as usual, one path per branch."""
    W, H = 190.0, 86.0
    fig, ax = S.canvas(W, H)
    c = A["crops_bau"]["Corn"]
    dc = DS["crops"]["corn"]
    N = SC["BAU"]["population"]
    gw = X["paths"]["BAU"]["water_by_crop_source"]["Corn"]["groundwater"]
    m = gw / c["irrigation_m3"]
    e = D.INP["BAU"]["e_kj_m3"]
    e_gw = float(e["groundwater"] if isinstance(e, dict) else e[0]) / 1e3
    f_el = float(D.INP["BAU"]["fuel_mix"]["electricity"]) / 100.0
    PE, PC = X["paths"]["BAU"]["pumping_energy_by_source_carrier"], X["paths"]["BAU"]["pumping_carbon_by_source_carrier"]
    c_el = 1e3 * PC["groundwater"]["electricity"] / PE["groundwater"]["electricity"]
    e1 = gw * e_gw / 1e3                                   # GJ
    c1 = e1 * f_el * c_el / 1e3                            # t
    a = dc["farm_energy"]["kj_ha"] / 1e6
    e2 = c["land_ha"] * a
    cb = X["paths"]["BAU"]["carbon"]["crop_by_branch"]["Corn"]
    ca = 1e3 * cb["field operations"] / e2
    rN = dc["fertilizer"]["kg_ha"]["N"]
    cn = 1e3 * cb["fertilizer N"] / (c["land_ha"] * rN)
    k = c["dietary_energy_gcal"] / c["production_t"]
    ex = {"links": {"N": ("%.1f million" % (N / 1e6), "people"), "u": ("%.3f" % (c["use_t"] / N), "t per person"),
                    "s": ("%.3f" % (c["production_t"] / c["use_t"]), "t per t"), "l": ("%.4f" % (c["land_ha"] / c["production_t"]), "ha per t"),
                    "w": ("%.1f" % (c["irrigation_m3"] / c["land_ha"]), "m\u00b3 per ha"), "m": ("%.3f" % m, "groundwater"),
                    "e": ("%.3f" % e_gw, "MJ per m\u00b3"), "f": ("%.3f" % f_el, "electricity"), "c": ("%.1f" % c_el, "kg CO$_2$ per GJ"),
                    "a": ("%.3f" % a, "GJ per ha"), "ca": ("%.1f" % ca, "kg CO$_2$ per GJ"), "r": ("%.1f" % rN, "kg N per ha"),
                    "cn": ("%.2f" % cn, "kg CO$_2$ per kg N"), "k": ("%.2f" % k, "Gcal per t")},
          "stations": {"P": "%.1f Mt" % (c["production_t"] / 1e6), "L": "%.2f Mha" % (c["land_ha"] / 1e6), "W": "%.2f km\u00b3" % (c["irrigation_m3"] / 1e9),
                       "G": "%.2f km\u00b3" % (gw / 1e9), "E1": "%.2f PJ" % (e1 / 1e6), "C1": "%.2f Mt" % (c1 / 1e6), "E2": "%.2f PJ" % (e2 / 1e6),
                       "C2": "%.2f Mt" % (cb["field operations"] / 1e6), "C3": "%.2f Mt" % (cb["fertilizer N"] / 1e6),
                       "K": "%s million Gcal" % "{:,.0f}".format(c["dietary_energy_gcal"] / 1e6)},
          "lines": {1: "pumping: groundwater, electricity", 2: "field operations", 3: "fertilizer: nitrogen"}}
    schematics.identity_map(ax, -22.0, example=ex, guide=False)
    return out(fig, "worked_example")


# ------------------------------------------------------------------------------------------------ S3: session
def session_flow():
    """Flow of the session: tabs of the tool, settings of the four scenarios, and use of the record."""
    W, H = WS, 106.0
    fig, ax0 = S.canvas(W, H)
    label(ax0, 3.0, H - 3.4, "a", "One session of the tool", size=7.8)
    tabs = [("Region data", "fifteen crop records:\nfive crops in 2023/24,\nin 2035/36, and in\n2035/36 with the\nefficiency levers"),
            ("Food tab", "five records for each\nscenario; water sources\nof irrigation"),
            ("Water tab", "demand linked to the\nFood tab; energy per\ncubic meter; available\ngroundwater"),
            ("Energy tab", "energy for water as\ndemand with its fuel\nmix; generation mix"),
            ("Report page", "totals of the four\nscenarios")]
    cw, gap, yb, ch = 28.2, 4.6, H - 37.0, 27.0
    for i, (t, sub) in enumerate(tabs):
        x = 3.0 + i * (cw + gap)
        S.card(ax0, x, yb, cw, ch, fc="white", ec="#BDBDBD", lw=0.7, r=1.4)
        ax0.add_patch(Rectangle((x + 2.0, yb + ch - 8.0), cw - 4.0, 0.5, fc=S.NODE, ec="none"))
        ax0.text(x + 2.0, yb + ch - 4.4, t, fontsize=7.0, fontweight="bold", ha="left", va="center")
        ax0.text(x + 2.0, yb + ch - 10.6, sub, fontsize=6.1, color=S.INK2, ha="left", va="top", linespacing=1.22)
        if i < len(tabs) - 1:
            ax0.plot([x + cw + 0.8, x + cw + gap - 1.9], [yb + ch / 2, yb + ch / 2], color=LINE, lw=1.3, solid_capstyle="butt")
            S.head(ax0, x + cw + gap - 0.6, yb + ch / 2, "r", size=1.8, color=LINE)
    # settings of the scenarios
    label(ax0, 3.0, 61.6, "b", "Settings that distinguish the four scenarios", size=7.8)
    m0, m3 = 100 * SC["S2"]["chain"]["groundwater_share"], 100 * SC["S3"]["chain"]["groundwater_share"]
    rows = [("Crop records", ["2023/24", "2035/36", "2035/36 with\nefficiency levers", "2035/36 with\nefficiency levers"], [None, "outlook", "efficiency", None]),
            ("Groundwater share of\nirrigation water", ["%.1f%%" % m0] * 3 + ["%.1f%%" % m3], [None, None, None, "mix"]),
            ("Generation mix", ["2023", "2023", "2023", "2035"], [None, None, None, "mix"])]
    x0, cw2, rh = 46.0, 28.6, 8.6
    for j, lab in enumerate(LAB):
        ax0.text(x0 + (j + 0.5) * cw2, 55.4, lab, fontsize=7.2, fontweight="bold", ha="center", va="center")
    for i, (name, vals, tint) in enumerate(rows):
        yy = 51.6 - (i + 1) * rh
        ax0.text(x0 - 2.4, yy + rh / 2, name, fontsize=6.6, ha="right", va="center", linespacing=1.15)
        for j, (v, t) in enumerate(zip(vals, tint)):
            ax0.add_patch(Rectangle((x0 + j * cw2 + 0.3, yy + 0.3), cw2 - 0.6, rh - 0.6, fc=S.TINT[t] if t else "#F6F6F6", ec="none"))
            ax0.text(x0 + (j + 0.5) * cw2, yy + rh / 2, v, fontsize=6.4, ha="center", va="center", linespacing=1.12,
                     fontweight="bold" if t else "normal")
    # after the session
    label(ax0, 3.0, 19.6, "c", "Use of the record", size=7.8)
    steps = ["State of the session\nsaved after the last entry", "Record of the entries and\nof the reported quantities",
             "Recalculation of the\n196 reported quantities", "Nexus identity and\nits four instruments"]
    cw3 = 36.0
    for i, t in enumerate(steps):
        x = 3.0 + i * (cw3 + 5.0)
        dark = i == 3
        S.card(ax0, x, 3.0, cw3, 11.6, fc=S.NODE if dark else S.PAPER, ec="none", r=1.4)
        ax0.text(x + cw3 / 2, 8.8, t, fontsize=6.4, ha="center", va="center", linespacing=1.2, color="white" if dark else S.INK,
                 fontweight="bold" if dark else "normal")
        if i < 3:
            ax0.plot([x + cw3 + 0.8, x + cw3 + 2.9], [8.8, 8.8], color=LINE, lw=1.3, solid_capstyle="butt")
            S.head(ax0, x + cw3 + 4.3, 8.8, "r", size=1.8, color=LINE)
    return out(fig, "session_flow")


# ------------------------------------------------------------------------------------------------ S4: verification
def verification_plot():
    """Recalculated against reported quantities, size of their differences, and the two methods of attribution."""
    import nexus_model as M
    import verify_run as V
    W, H = WS, 70.0
    fig, ax0 = S.canvas(W, H)
    d = json.load(io.open(os.path.join(V.REC, V.CASE + "_entries.json"), encoding="utf-8"))
    res = json.load(io.open(os.path.join(V.OUT, V.CASE + ".json"), encoding="utf-8"))
    pairs = []
    for sid in V.IDS:
        inp = V.recorded_inputs(d, sid)
        acc = M.account(inp["crops"], inp["water_mix"], inp["e_kj_m3"], inp["availability"], inp["fuel_mix"], inp["gen_mix"])
        for key, mine, theirs in V.compare(acc, res["scenarios"][sid]):
            pairs.append((float(mine), float(theirs or 0.0)))
    rel = [0.0 if max(abs(a), abs(b)) < 1e-9 else abs(a - b) / max(abs(a), abs(b)) for a, b in pairs]
    label(ax0, 3.0, H - 3.4, "a", "Quantities of the session", size=7.8)
    ax = S.axes_mm(fig, 16.0, 13.0, 44.0, 44.0)
    ax.patch.set_alpha(0)
    pos = [(a, b) for a, b in pairs if a > 0 and b > 0]
    ax.plot([0.3, 1e12], [0.3, 1e12], color=S.AXIS, lw=0.7, zorder=1)
    ax.plot([b for a, b in pos], [a for a, b in pos], ls="none", marker="o", ms=3.6, mfc=S.EFFIC, mec="white", mew=0.4, alpha=0.85, zorder=2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.3, 1e12)
    ax.set_ylim(0.3, 1e12)
    ax.set_xticks([1, 1e3, 1e6, 1e9, 1e12])
    ax.set_yticks([1, 1e3, 1e6, 1e9, 1e12])
    ax.minorticks_off()
    ax.set_xlabel("Reported by the tool", fontsize=6.8)
    ax.set_ylabel("Recalculated from the entries", fontsize=6.8)
    ax.tick_params(labelsize=6.3)
    ax.text(0.05, 0.93, "%d quantities, of which %d\nare zero in both" % (len(pairs), len(pairs) - len(pos)), transform=ax.transAxes, fontsize=6.2,
            color=S.INK2, ha="left", va="top", linespacing=1.2)
    # size of the differences
    label(ax0, 66.0, H - 3.4, "b", "Relative differences", size=7.8)
    classes = [("identical", lambda r: r == 0.0), ("below 10$^{-15}$", lambda r: 0.0 < r < 1e-15), ("10$^{-15}$ or above", lambda r: r >= 1e-15)]
    counts = [sum(1 for r in rel if f(r)) for _, f in classes]
    ax = S.axes_mm(fig, 88.0, 22.0, 20.0, 26.0)
    ax.patch.set_alpha(0)
    ax.barh([2, 1, 0], counts, color="#5C5C5C", height=0.6, zorder=2)
    for yy, n in zip([2, 1, 0], counts):
        ax.text(n + 4, yy, "%d" % n, fontsize=6.6, ha="left", va="center")
        ax0.text(86.4, 22.0 + 26.0 * (yy + 0.5) / 3.0, classes[2 - yy][0], fontsize=6.4, ha="right", va="center")
    ax.set_xlim(0, max(counts) * 1.32)
    ax.set_ylim(-0.5, 2.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Number of quantities", fontsize=6.8)
    ax.tick_params(axis="x", labelsize=6.3)
    # two methods of attribution
    label(ax0, 114.0, H - 3.4, "c", "Two methods of attribution", size=7.8)
    ax = S.axes_mm(fig, 126.0, 13.0, 36.0, 44.0)
    ax.patch.set_alpha(0)
    xs, ys = [], []
    for step in A["attribution"]:
        for key, _ in S.AGG:
            b = A["attribution"][step][key]
            for lv in S.LEVERS:
                xs.append(b["lmdi_pct"][lv])
                ys.append(b["shapley_pct"][lv])
    ax.plot([-26, 12], [-26, 12], color=S.AXIS, lw=0.7, zorder=1)
    ax.plot(xs, ys, ls="none", marker="o", ms=3.4, mfc=S.NODE, mec="white", mew=0.4, alpha=0.8, zorder=2)
    ax.set_xlim(-26, 12)
    ax.set_ylim(-26, 12)
    ax.set_xticks([-20, -10, 0, 10])
    ax.set_yticks([-20, -10, 0, 10])
    S.grid(ax, "both")
    ax.set_xlabel("LMDI (% of the starting value)", fontsize=6.8)
    ax.set_ylabel("Shapley value (%)", fontsize=6.8)
    ax.tick_params(labelsize=6.3)
    worst = max(abs(a - b) for a, b in zip(xs, ys))
    ax.text(0.05, 0.93, "%d contributions;\nlargest difference\n%.2f points" % (len(xs), worst), transform=ax.transAxes, fontsize=6.2, color=S.INK2,
            ha="left", va="top", linespacing=1.2)
    return out(fig, "verification_plot")


# ------------------------------------------------------------------------------------------------ S5: results
UNIT = {"land": (1e6, "Mha", "%.2f"), "water": (1e9, "km\u00b3", "%.2f"), "groundwater": (1e9, "km\u00b3", "%.2f"), "energy": (1e6, "PJ", "%.1f"),
        "carbon": (1e6, "Mt CO$_2$", "%.2f")}
CCOL = {"demand": S.DEMAND, "structure": S.DEMAND, "efficiency": S.EFFIC, "mix": S.MIX}
STEP_NAME = {"outlook": "outlook to 2035/36", "efficiency": "efficiency levers", "mix": "mix levers"}
QUIET = "#5C5C5C"


def row_axes(fig, x, y, w, h, n, xlim, ticks=None, grid=True, log=False):
    """Axes for marks in n rows, without a vertical axis."""
    ax = S.axes_mm(fig, x, y, w, h)
    ax.patch.set_alpha(0)
    if log:
        ax.set_xscale("log")
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.5, n - 0.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    if ticks is not None:
        ax.set_xticks(ticks)
        ax.set_xticklabels([("%g" % t).replace("-", S.MINUS) for t in ticks])
    if log:
        ax.minorticks_off()
    ax.tick_params(axis="x", labelsize=6.3)
    if grid:
        S.grid(ax, "x")
    return ax


def flows_bau():
    """Flows of irrigation water and of energy in business as usual."""
    W, H = WS, 84.0
    fig, ax0 = S.canvas(W, H)
    P = X["paths"]["BAU"]
    colors = dict(S.CROP)
    colors.update({"Groundwater": S.SOURCE["groundwater"], "Surface water": S.SOURCE["surface"], "Field operations": S.BRANCH["field operations"],
                   "Pumping": S.BRANCH["pumping"], "Diesel": QUIET, "Electricity": S.CARRIER["electricity"], "Natural gas": S.CARRIER["gas"],
                   "Oil": S.CARRIER["oil"]})
    hh, yb = 62.0, 7.0

    def side(pos, sc, names, unit, f, left, size=6.4):
        for n in names:
            x, b, t = pos[n]
            txt = (f + " %s") % ((t - b) / sc, unit)
            s = "%s\n%s" % (n, txt) if (t - b >= 4.8 or not left) else "%s  %s" % (n, txt)
            ax0.text(x - 1.2 if left else x + 3.8, (b + t) / 2, s, fontsize=size, ha="right" if left else "left", va="center", linespacing=1.2)

    label(ax0, 3.0, H - 3.4, "a", "Irrigation water in BAU by crop and source", size=7.8)
    wl = {(c, n): P["water_by_crop_source"][c][k] / 1e9 for c in CROPS for k, n in (("groundwater", "Groundwater"), ("surface", "Surface water"))}
    pos, sc = sankey(ax0, [CROPS, ["Groundwater", "Surface water"]], [wl], colors, [22.0, 56.0], y0=yb, height=hh)
    side(pos, sc, CROPS, "km\u00b3", "%.2f", True)
    side(pos, sc, ["Groundwater", "Surface water"], "km\u00b3", "%.2f", False)
    label(ax0, 84.0, H - 3.4, "b", "Energy in BAU by crop, branch and carrier", size=7.8)
    el = {(c, n): P["energy"]["crop_by_branch"][c][k] / 1e6 for c in CROPS
          for k, n in (("field operations", "Field operations"), ("pumping", "Pumping"))}
    E = P["pumping_energy_by_source_carrier"]
    cl = {("Field operations", "Diesel"): sum(el[(c, "Field operations")] for c in CROPS)}
    for k, n in (("electricity", "Electricity"), ("gas", "Natural gas"), ("oil", "Oil")):
        cl[("Pumping", n)] = (E["groundwater"][k] + E["surface"][k]) / 1e6
    pos, sc = sankey(ax0, [CROPS, ["Field operations", "Pumping"], ["Diesel", "Electricity", "Natural gas", "Oil"]], [el, cl], colors,
                     [101.0, 123.0, 145.0], y0=yb, height=hh)
    side(pos, sc, CROPS, "PJ", "%.1f", True)
    side(pos, sc, ["Diesel", "Electricity", "Natural gas", "Oil"], "PJ", "%.1f", False, size=6.2)
    x, b, t = pos["Field operations"]
    ax0.text(x + 1.3, t + 1.3, "Field operations %.1f PJ" % ((t - b) / sc), fontsize=6.4, ha="center", va="bottom")
    x, b, t = pos["Pumping"]
    ax0.text(x + 1.3, b - 1.3, "Pumping %.1f PJ" % ((t - b) / sc), fontsize=6.4, ha="center", va="top")
    return out(fig, "flows_bau")


def totals_by_crop():
    """The five totals of the four scenarios by crop."""
    W, H = WS, 60.0
    fig, ax0 = S.canvas(W, H)
    y, h = 16.0, 28.0
    for yy, lab in zip(rows_mm(y, h, 4), LAB):
        ax0.text(11.0, yy, lab, fontsize=6.9, fontweight="bold", ha="right", va="center")
    for j, (key, name) in enumerate(S.AGG):
        x = 13.0 + j * 30.6
        div, unit, f = UNIT[key]
        header(ax0, x, y + h + 7.4, name, kind=ICON[key])
        ax0.text(x + 5.6, y + h + 3.6, unit, fontsize=6.1, color=S.INK2, ha="left", va="center")
        tot = [sum(X["crops"][lab][c][key] for c in CROPS) / div for lab in LAB]
        top = max(tot) * 1.34
        ax = row_axes(fig, x, y, 26.0, h, 4, (0, top))
        ax.xaxis.set_major_locator(MaxNLocator(3))
        for i, lab in enumerate(LAB):
            left = 0.0
            for c in CROPS:
                v = X["crops"][lab][c][key] / div
                ax.barh(3 - i, v, left=left, height=0.62, color=S.CROP[c], edgecolor="white", linewidth=0.6, zorder=2)
                left += v
            ax.text(left + 0.025 * top, 3 - i, f % left, fontsize=6.4, ha="left", va="center")
    xx = 13.0
    for c in CROPS:
        swatch(ax0, xx, 4.0, S.CROP[c], c, size=6.5, w=2.6, h=2.0)
        xx += 6.0 + 1.12 * len(c) + 3.0
    return out(fig, "totals_by_crop")


def step_matrix(ax0, top, levers, cls_of, get, net, vmax, note):
    """Contributions by step: levers in rows, grouped by class; the five totals in columns for each of the three steps."""
    x0, cw, rh, bg = 42.0, 7.5, 6.0, 4.0
    xb = [x0 + b * (5 * cw + bg) for b in range(3)]
    for b, (step, title, tint) in enumerate(STEPS):
        S.card(ax0, xb[b], top - 6.0, 5 * cw, 6.0, fc=S.TINT[tint], ec="none", r=1.2)
        ax0.text(xb[b] + 2.5 * cw, top - 3.0, "%s: %s" % (title, STEP_NAME[tint]), fontsize=6.6, fontweight="bold", ha="center", va="center")
        for j, (key, name) in enumerate(S.AGG):
            S.disc(ax0, xb[b] + (j + 0.5) * cw, top - 10.6, 2.1, ICON[key])
    y, prev = top - 14.6, None
    for lv in levers:
        c = cls_of[lv]
        if prev is not None and c != prev:
            y -= 1.4
        prev = c
        ax0.add_patch(Rectangle((3.0, y - rh + 0.25), 1.4, rh - 0.5, fc=CCOL[c], ec="none"))
        ax0.text(6.0, y - rh / 2, lv, fontsize=6.7, ha="left", va="center")
        for b, (step, title, tint) in enumerate(STEPS):
            for j, (key, name) in enumerate(S.AGG):
                v = get(step, key, lv)
                show = abs(v) >= 0.05
                fc = S.DIV(0.5 + 0.5 * max(-1.0, min(1.0, v / vmax))) if show else "#F3F3F3"
                ax0.add_patch(Rectangle((xb[b] + j * cw + 0.2, y - rh + 0.2), cw - 0.4, rh - 0.4, fc=fc, ec="none"))
                if show:
                    ax0.text(xb[b] + (j + 0.5) * cw, y - rh / 2, S.signed(v, 1), fontsize=6.0, ha="center", va="center",
                             color="white" if abs(v) / vmax > 0.62 else S.INK)
        y -= rh
    y -= 1.8
    ax0.plot([3.0, xb[2] + 5 * cw], [y + 0.9, y + 0.9], color=S.INK, lw=0.6)
    ax0.text(6.0, y - rh / 2, "Change of the total", fontsize=6.7, fontweight="bold", ha="left", va="center")
    for b, (step, title, tint) in enumerate(STEPS):
        for j, (key, name) in enumerate(S.AGG):
            ax0.text(xb[b] + (j + 0.5) * cw, y - rh / 2, S.signed(net(step, key), 1), fontsize=6.1, fontweight="bold", ha="center", va="center")
    y -= rh + 3.6
    swatch(ax0, 3.0, y, S.DIV(0.14), "decrease", size=6.2, w=2.6, h=2.0)
    swatch(ax0, 21.0, y, S.DIV(0.86), "increase", size=6.2, w=2.6, h=2.0)
    ax0.text(42.0, y, note, fontsize=6.2, color=S.INK2, ha="left", va="center", style="italic")


def stepwise_attribution():
    """Attribution of the change of each total in each of the three steps."""
    W, H = WS, 86.0
    fig, ax0 = S.canvas(W, H)
    T = A["attribution"]
    step_matrix(ax0, H - 3.0, S.LEVERS, S.LEVER_CLASS, lambda s, k, lv: T[s][k]["lmdi_pct"][lv], lambda s, k: T[s][k]["change_pct"], 15.0,
                "Contributions in percent of the total at the start of the step (logarithmic mean Divisia index).")
    return out(fig, "stepwise_attribution")


def intensity_steps():
    """Attribution of the change of each resource intensity of dietary energy in each of the three steps."""
    W, H = WS, 72.6
    fig, ax0 = S.canvas(W, H)
    T = X["intensity"]["steps"]
    cls = {"Composition of the harvest": "structure", "Land per ton": "efficiency", "Water per hectare": "efficiency", "Nitrogen rate": "efficiency",
           "Water source mix": "mix", "Generation mix": "mix"}
    step_matrix(ax0, H - 3.0, X["intensity"]["levers"], cls, lambda s, k, lv: T[s][k]["lmdi_pct"][lv], lambda s, k: T[s][k]["change_pct"], 15.0,
                "Contributions in percent of the intensity at the start of the step (logarithmic mean Divisia index).")
    return out(fig, "intensity_steps")


def crop_lever():
    """Attribution of the change of groundwater and of carbon from BAU to S3 by crop and lever."""
    W, H = WS, 84.0
    fig, ax0 = S.canvas(W, H)
    B = A["attribution_by_crop"]
    cw, rh, vmax, sep = 9.6, 6.0, 7.0, 1.6
    cols = CROPS + ["All crops"]
    xs = {"groundwater": 37.0, "carbon": 100.0}
    ytop = H - 19.0

    def col_x(x0, j):
        """Left edge of column j; the column of the sums stands apart from the columns of the crops."""
        return x0 + j * cw + (sep if j == len(cols) - 1 else 0.0)

    for letter, key, title in (("a", "groundwater", "Groundwater"), ("b", "carbon", "Carbon")):
        x0 = xs[key]
        S.disc(ax0, x0 + 2.3, H - 4.2, 2.3, ICON[key])
        ax0.text(x0 + 6.2, H - 4.2, "(%s)" % letter, fontsize=7.8, fontweight="bold", ha="left", va="center")
        ax0.text(x0 + 12.4, H - 4.2, "%s, BAU to S3" % title, fontsize=7.8, ha="left", va="center")
        for j, c in enumerate(cols):
            xc = col_x(x0, j) + 0.5 * cw
            if c in S.CROP:
                ax0.add_patch(Rectangle((xc - 1.2, H - 12.4), 2.4, 2.4, fc=S.CROP[c], ec="none"))
            ax0.text(xc, H - 15.6, c, fontsize=6.0, ha="center", va="center", fontweight="normal" if c in S.CROP else "bold")
        y, prev = ytop, None
        for lv in S.LEVERS:
            c_ = S.LEVER_CLASS[lv]
            if prev is not None and c_ != prev:
                y -= 1.4
            prev = c_
            if key == "groundwater":
                ax0.add_patch(Rectangle((3.0, y - rh + 0.25), 1.4, rh - 0.5, fc=CCOL[c_], ec="none"))
                ax0.text(6.0, y - rh / 2, lv, fontsize=6.7, ha="left", va="center")
            for j, c in enumerate(cols):
                v = B[key][c][lv] if c in S.CROP else sum(B[key][k][lv] for k in CROPS)
                show = abs(v) >= 0.05
                if c in S.CROP:
                    fc = S.DIV(0.5 + 0.5 * max(-1.0, min(1.0, v / vmax))) if show else "#F3F3F3"
                    tc = "white" if abs(v) / vmax > 0.62 else S.INK
                else:
                    fc, tc = "white", S.INK
                ax0.add_patch(Rectangle((col_x(x0, j) + 0.2, y - rh + 0.2), cw - 0.4, rh - 0.4, fc=fc, ec="none"))
                if show:
                    ax0.text(col_x(x0, j) + 0.5 * cw, y - rh / 2, S.signed(v, 1), fontsize=6.0, ha="center", va="center", color=tc,
                             fontweight="normal" if c in S.CROP else "bold")
            y -= rh
        y -= 1.8
        ax0.plot([3.0 if key == "groundwater" else x0, x0 + len(cols) * cw + sep], [y + 0.9, y + 0.9], color=S.INK, lw=0.6)
        if key == "groundwater":
            ax0.text(6.0, y - rh / 2, "All levers", fontsize=6.7, fontweight="bold", ha="left", va="center")
        for j, c in enumerate(cols):
            v = sum(B[key][c][lv] for lv in S.LEVERS) if c in S.CROP else sum(B[key][k][lv] for k in CROPS for lv in S.LEVERS)
            ax0.text(col_x(x0, j) + 0.5 * cw, y - rh / 2, S.signed(v, 1), fontsize=6.1, fontweight="bold", ha="center", va="center")
    yl = y - rh - 3.6
    swatch(ax0, 3.0, yl, S.DIV(0.14), "decrease", size=6.2, w=2.6, h=2.0)
    swatch(ax0, 21.0, yl, S.DIV(0.86), "increase", size=6.2, w=2.6, h=2.0)
    ax0.text(37.0, yl, "Contributions in percent of the BAU total (logarithmic mean Divisia index).", fontsize=6.2, color=S.INK2, ha="left", va="center",
             style="italic")
    return out(fig, "crop_lever")


def path_label(key):
    crop, branch = key[0], key[1]
    if branch == "field operations":
        return "%s, field operations" % crop
    if branch == "fertilizer":
        return "%s, %s fertilizer" % (crop, {"N": "nitrogen", "P": "phosphate", "K": "potash"}[key[2]])
    if branch == "pumping":
        return "%s, %s pumping, %s" % (crop, {"groundwater": "groundwater", "surface": "surface water"}[key[2]],
                                       {"electricity": "electricity", "gas": "natural gas", "oil": "oil"}[key[3]])
    return ", ".join(key)


def path_color(key):
    if key[1] == "fertilizer":
        return S.NUTRIENT[key[2]]
    return S.BRANCH[key[1]]


def path_spectrum():
    """Concentration of each total of business as usual in its largest paths."""
    W, H = WS, 102.0
    fig, ax0 = S.canvas(W, H)
    label(ax0, 3.0, H - 3.4, "a", "Share of the BAU total carried by the largest paths", size=7.8)
    y, h = 61.0, 25.0
    for j, (key, name) in enumerate(S.AGG):
        x = 14.0 + j * 30.6
        header(ax0, x, y + h + 4.6, name, kind=ICON[key])
        r = X["paths"]["BAU"][key]["ranked"]
        cum, acc = [0.0], 0.0
        for p in r:
            acc += 100 * p["share"]
            cum.append(acc)
        n80 = X["paths"]["BAU"][key]["paths_for_share"]["80"]
        ax = S.axes_mm(fig, x, y, 25.0, h)
        ax.patch.set_alpha(0)
        ax.fill_between(range(len(cum)), cum, color="#E4E3DF", lw=0, zorder=1)
        ax.plot(range(len(cum)), cum, color=S.NODE, lw=1.2, zorder=3)
        ax.axhline(80, color=S.INK, lw=0.7, ls=(0, (4, 2.4)), zorder=2)
        ax.plot([n80], [cum[n80]], ls="none", marker="o", ms=4.6, mfc=S.NODE, mec="white", mew=0.6, zorder=4)
        # the note stands either wholly on the shaded area or wholly beside it, never across its edge
        tx, edge = n80 + 4.5, len(cum) - 1
        if tx - 1.0 < edge < tx + 22.0:
            tx = edge + 2.0
        ax.text(tx, 73, "%d paths\nreach 80%%" % n80, fontsize=6.2, ha="left", va="top", linespacing=1.15)
        ax.keep_labels = True
        ax.set_xlim(0, 50)
        ax.set_ylim(0, 104)
        ax.set_xticks([0, 25, 50])
        ax.set_yticks([0, 50, 100])
        if j:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel("Share of the total (%)", fontsize=6.6)
        ax.tick_params(labelsize=6.3)
        S.grid(ax, "y")
    ax0.text(14.0 + 2 * 30.6 + 12.5, 52.8, "Number of paths, in decreasing order of size", fontsize=6.8, ha="center", va="center")
    for letter, key, x0, title in (("b", "energy", 3.0, "Ten largest paths of energy (% of the BAU total)"),
                                   ("c", "carbon", 85.0, "Ten largest paths of carbon (% of the BAU total)")):
        label(ax0, x0, 44.6, letter, title, size=7.8)
        r = X["paths"]["BAU"][key]["ranked"][:10]
        ax = S.axes_mm(fig, x0 + 47.0, 8.0, 24.0, 32.0)
        ax.axis("off")
        for i, p in enumerate(r):
            v = 100 * p["share"]
            ax.barh(9 - i, v, color=path_color(p["key"]), height=0.64, zorder=2)
            ax.text(v + 1.2, 9 - i, "%.1f" % v, fontsize=6.3, ha="left", va="center")
            ax0.text(x0 + 45.6, 8.0 + 32.0 * (9 - i + 0.5) / 10.0, path_label(p["key"]), fontsize=6.2, ha="right", va="center")
        ax.set_xlim(0, 46)
        ax.set_ylim(-0.5, 9.5)
        ax0.plot([x0 + 47.0, x0 + 47.0], [8.0, 40.0], color=S.INK, lw=0.6)
    xx = 3.0
    for color, t in ((S.BRANCH["field operations"], "field operations"), (S.BRANCH["pumping"], "pumping"), (S.NUTRIENT["N"], "nitrogen fertilizer"),
                     (S.NUTRIENT["P"], "phosphate fertilizer"), (S.NUTRIENT["K"], "potash fertilizer")):
        swatch(ax0, xx, 3.2, color, t, size=6.3, w=2.6, h=2.0)
        xx += 5.2 + 1.06 * len(t) + 3.0
    return out(fig, "path_spectrum")


def exchange_rates():
    """What one unit of a link carries through the identity in business as usual and in S3."""
    W, H = WS, 56.0
    fig, ax0 = S.canvas(W, H)
    E0, E3 = A["exchange"]["BAU"], A["exchange"]["S3"]
    cards = [("One cubic meter of irrigation water", "per_m3_irrigation", 54.6, True,
              [("groundwater", "Groundwater", "m\u00b3", "groundwater_m3", "%.3f"), ("energy", "Pumping energy", "MJ", "energy_mj", "%.2f"),
               ("carbon", "Carbon of pumping", "kg CO$_2$", "carbon_kg", "%.3f"), ("water", "Water for energy", "liters", "water_for_energy_l", "%.2f")]),
             ("One harvested hectare", "per_hectare", 54.6, True,
              [("water", "Irrigation water", "m\u00b3", "water_m3", "%.0f"), ("groundwater", "Groundwater", "m\u00b3", "groundwater_m3", "%.0f"),
               ("energy", "Direct energy", "GJ", "energy_gj", "%.2f"), ("carbon", "Carbon", "t CO$_2$", "carbon_t", "%.3f"),
               ("food", "Dietary energy", "Gcal", "dietary_energy_gcal", "%.1f")]),
             ("One kilogram of nitrogen", "per_kg_nitrogen", 44.8, False,
              [("carbon", "Carbon of production", "kg CO$_2$", "carbon_kg", "%.2f"), ("energy", "Embodied energy", "MJ", "embodied_energy_mj", "%.1f")])]
    x, top, rh = 3.0, H - 3.0, 7.4
    for title, key, cw, both, rows in cards:
        ch = 12.6 + rh * len(rows)
        S.card(ax0, x, top - ch, cw, ch, fc=S.PAPER, ec="none", r=1.6)
        ax0.text(x + 3.0, top - 4.2, title, fontsize=6.9, fontweight="bold", ha="left", va="center")
        if both:
            for xo, t in ((35.6, "BAU"), (43.8, "S3"), (cw - 2.0, "change")):
                ax0.text(x + xo, top - 9.0, t, fontsize=5.8, color=S.INK2, ha="right", va="center")
        else:
            ax0.text(x + cw - 2.4, top - 9.0, "all scenarios", fontsize=5.8, color=S.INK2, ha="right", va="center")
        for i, (kind, name, unit, k, f) in enumerate(rows):
            yy = top - 14.6 - i * rh
            S.disc(ax0, x + 5.0, yy, 2.2, kind)
            ax0.text(x + 8.8, yy + 1.3, name, fontsize=6.3, ha="left", va="center")
            ax0.text(x + 8.8, yy - 1.4, unit, fontsize=5.6, color=S.INK2, ha="left", va="center")
            v0, v3 = E0[key][k], E3[key][k]
            if both:
                ax0.text(x + 35.6, yy, f % v0, fontsize=6.3, color=S.INK2, ha="right", va="center")
                ax0.text(x + 43.8, yy, f % v3, fontsize=6.3, fontweight="bold", ha="right", va="center")
                ax0.text(x + cw - 2.0, yy, "%s%%" % S.signed(100 * (v3 / v0 - 1), 0), fontsize=5.9, color=S.INK2, ha="right", va="center")
            else:
                ax0.text(x + cw - 2.4, yy, f % v0, fontsize=6.3, fontweight="bold", ha="right", va="center")
        x += cw + 2.5
    return out(fig, "exchange_rates")


def headroom_options():
    """Headroom of groundwater in the four scenarios and the changes of single links that would close the gap."""
    W, H = WS, 54.0
    fig, ax0 = S.canvas(W, H)
    Hd = A["headroom"]
    y, h = 12.0, 26.0
    for yy, lab in zip(rows_mm(y, h, 4), LAB):
        ax0.text(11.0, yy, lab, fontsize=6.9, fontweight="bold", ha="right", va="center")
    specs = [("Headroom", "supply per unit of withdrawal", [Hd[l]["headroom"] for l in LAB], (0, 1.34), [0, 0.5, 1.0], lambda v: "%.3f" % v),
             ("Gap", "km\u00b3 per year", [Hd[l]["gap_m3"] / 1e9 for l in LAB], (0, 17.0), [0, 5, 10], lambda v: "%.2f" % v),
             ("Reduction of one link", "% that closes the gap", [Hd[l]["single_link_reduction_pct"] for l in LAB], (0, 62), [0, 20, 40],
              lambda v: "%.1f" % v)]
    for j, (title, unit, vals, xlim, ticks, f) in enumerate(specs):
        x = 14.0 + j * 38.0
        ax0.text(x, y + h + 7.4, title, fontsize=7.0, fontweight="bold", ha="left", va="center")
        ax0.text(x, y + h + 3.6, unit, fontsize=6.1, color=S.INK2, ha="left", va="center")
        ax = hbars(fig, x, y, 31.0, h, vals, QUIET, xlim, None if j == 0 else f, ticks)
        if j == 0:
            for i, v in enumerate(vals):
                ax.text(v - 0.04, 3 - i, f(v), fontsize=6.5, fontweight="bold", color="white", ha="right", va="center", zorder=5)
            ax.plot([1.0, 1.0], [-0.5, 3.5], color=S.INK, lw=1.0, ls=(0, (4, 2.4)), zorder=4)
    x = 14.0 + 3 * 38.0
    ax0.text(x, y + h + 7.4, "Groundwater share", fontsize=7.0, fontweight="bold", ha="left", va="center")
    ax0.text(x, y + h + 3.6, "% of irrigation water", fontsize=6.1, color=S.INK2, ha="left", va="center")
    ax = row_axes(fig, x, y, 34.0, h, 4, (28, 98), [40, 60, 80])
    for i, l in enumerate(LAB):
        a, b = Hd[l]["groundwater_share_pct"], Hd[l]["groundwater_share_that_closes_pct"]
        ax.plot([b, a], [3 - i, 3 - i], color="#CFCFCF", lw=2.2, solid_capstyle="round", zorder=1)
        ax.plot(b, 3 - i, ls="none", marker="o", ms=5.2, mfc="white", mec=S.MIX, mew=1.3, zorder=3)
        ax.plot(a, 3 - i, ls="none", marker="o", ms=5.2, mfc=S.MIX, mec="white", mew=0.6, zorder=4)
        ax.text(b - 3.4, 3 - i, "%.1f" % b, fontsize=6.3, ha="right", va="center")
        ax.text(a + 3.4, 3 - i, "%.1f" % a, fontsize=6.3, ha="left", va="center")
    ax0.plot([x + 1.0], [3.0], ls="none", marker="o", ms=4.6, mfc=S.MIX, mec="white", mew=0.6)
    ax0.text(x + 3.0, 3.0, "entered", fontsize=6.2, ha="left", va="center")
    ax0.plot([x + 14.0], [3.0], ls="none", marker="o", ms=4.6, mfc="white", mec=S.MIX, mew=1.2)
    ax0.text(x + 16.0, 3.0, "closes the gap", fontsize=6.2, ha="left", va="center")
    ax0.plot([14.0, 18.0], [3.0, 3.0], color=S.INK, lw=1.0, ls=(0, (4, 2.4)))
    ax0.text(19.4, 3.0, "withdrawal equal to supply", fontsize=6.2, ha="left", va="center")
    return out(fig, "headroom_options")


def crop_intensity():
    """Resource intensity of dietary energy by crop in business as usual and in S3."""
    W, H = WS, 64.0
    fig, ax0 = S.canvas(W, H)
    I = X["intensity"]
    y, h = 12.0, 36.0
    rows = CROPS + ["All five crops"]
    for yy, c in zip(rows_mm(y, h, 6), rows):
        ax0.add_patch(Rectangle((22.6, yy - 1.2), 2.4, 2.4, fc=S.CROP.get(c, S.NODE), ec="none"))
        ax0.text(21.2, yy, c, fontsize=6.8, ha="right", va="center", fontweight="normal" if c in S.CROP else "bold")
    units = {"land": "m\u00b2 per Gcal", "water": "m\u00b3 per Gcal", "groundwater": "m\u00b3 per Gcal", "energy": "MJ per Gcal",
             "carbon": "kg CO$_2$ per Gcal"}
    ticks = {"land": [200, 400, 800], "water": [10, 100], "groundwater": [10, 100], "energy": [100, 500], "carbon": [20, 50, 100]}
    pw = 23.6
    for j, (key, name) in enumerate(S.AGG):
        x = 28.0 + j * 27.6
        header(ax0, x, y + h + 7.4, name, kind=ICON[key])
        ax0.text(x + 5.6, y + h + 3.6, units[key], fontsize=6.0, color=S.INK2, ha="left", va="center")
        v0 = [I["crops"]["BAU"][c][key] for c in CROPS] + [I["steps"]["BAU_to_S3"][key]["intensity_0"]]
        v1 = [I["crops"]["S3"][c][key] for c in CROPS] + [I["steps"]["BAU_to_S3"][key]["intensity_1"]]
        lo, hi = min(v0 + v1), max(v0 + v1)
        span = math.log10(hi / lo) * pw / (pw - 11.0)
        ax = row_axes(fig, x, y, pw, h, 6, (lo / 10 ** (span * 2.0 / pw), hi * 10 ** (span * 9.0 / pw)),
                      [t for t in ticks[key] if lo / 1.15 <= t <= hi * 1.15], log=True)
        for i, c in enumerate(rows):
            col = S.CROP.get(c, S.NODE)
            ax.plot([v1[i], v0[i]], [5 - i, 5 - i], color="#CFCFCF", lw=2.2, solid_capstyle="round", zorder=1)
            ax.plot(v0[i], 5 - i, ls="none", marker="o", ms=5.0, mfc="white", mec=col, mew=1.3, zorder=3)
            ax.plot(v1[i], 5 - i, ls="none", marker="o", ms=5.0, mfc=col, mec="white", mew=0.6, zorder=4)
            ax.annotate("%s%%" % S.signed(100 * (v1[i] / v0[i] - 1), 1), (max(v0[i], v1[i]), 5 - i), xytext=(5.0, 0), textcoords="offset points",
                        fontsize=6.0, ha="left", va="center")
    ax0.plot([28.0 + 1.0], [3.0], ls="none", marker="o", ms=4.6, mfc="white", mec=QUIET, mew=1.2)
    ax0.text(31.0, 3.0, "BAU", fontsize=6.2, ha="left", va="center")
    ax0.plot([39.0], [3.0], ls="none", marker="o", ms=4.6, mfc=QUIET, mec="white", mew=0.6)
    ax0.text(41.0, 3.0, "S3, with the change in percent; logarithmic axes", fontsize=6.2, ha="left", va="center")
    return out(fig, "crop_intensity")


def mix_shift_plot():
    """Response of the quantities of the mix links to the step from S2 to S3."""
    W, H = WS, 62.0
    fig, ax0 = S.canvas(W, H)
    P, Q = A["mix_shift_pct"], A["mix_shift"]
    m2, m3 = 100 * SC["S2"]["chain"]["groundwater_share"], 100 * SC["S3"]["chain"]["groundwater_share"]
    S.pill(ax0, 6.6, H - 4.4, 7.2, 4.4, "m", fc=S.MIX, size=6.4, style="italic")
    ax0.text(11.6, H - 4.4, "groundwater share of irrigation water %.1f%% to %.1f%%" % (m2, m3), fontsize=6.8, ha="left", va="center")
    S.pill(ax0, 86.6, H - 4.4, 7.2, 4.4, "c", fc=S.MIX, size=6.4, style="italic")
    ax0.text(91.6, H - 4.4, "generation mix of 2023 to the generation mix of 2035", fontsize=6.8, ha="left", va="center")
    ax0.plot([3.0, W - 3.0], [H - 8.6, H - 8.6], color=S.GRID, lw=0.7)
    rows = [("groundwater", "Groundwater withdrawal", "groundwater_m3", 1e9, "km\u00b3", 2),
            ("water", "Surface water withdrawal", "surface_water_m3", 1e9, "km\u00b3", 2),
            ("energy", "Energy for water", "energy_for_water_gj", 1e6, "PJ", 2), ("carbon", "Carbon of pumping", "carbon_pumping_t", 1e6, "Mt CO$_2$", 2),
            ("water", "Water for energy", "water_for_energy_m3", 1e6, "million m\u00b3", 2), ("land", "Land for energy", "land_energy_ha", 1.0, "ha", 0)]
    y, h = 10.0, 37.0
    ax = row_axes(fig, 52.0, y, 72.0, h, 6, (-48, 62), [-40, -20, 0, 20, 40])
    ax.axvline(0, color=S.INK, lw=0.6, zorder=3)
    for i, (kind, name, key, div, unit, d) in enumerate(rows):
        yy = 5 - i
        v = P[key]
        ax.barh(yy, v, height=0.56, color=S.MIX, zorder=2)
        ax.text(v + (1.4 if v > 0 else -1.4), yy, "%s%%" % S.signed(v, 1), fontsize=6.6, fontweight="bold", ha="left" if v > 0 else "right", va="center")
        ym = y + h * (yy + 0.5) / 6.0
        S.disc(ax0, 6.0, ym, 2.3, kind)
        ax0.text(10.2, ym, name, fontsize=6.9, ha="left", va="center")
        ax0.text(W - 3.0, ym, "%s %s" % (S.signed(Q[key] / div, d), unit), fontsize=6.6, ha="right", va="center")
    ax0.text(52.0 + 36.0, 2.8, "Change from S2 to S3 (%)", fontsize=6.8, ha="center", va="center")
    ax0.text(W - 3.0, y + h + 2.4, "absolute change", fontsize=6.0, color=S.INK2, ha="right", va="center")
    return out(fig, "mix_shift_plot")


def alternatives():
    """Response of the totals of business as usual to documented alternative coefficients."""
    W, H = WS, 66.0
    fig, ax0 = S.canvas(W, H)
    alt = {a["key"]: a for a in X["alternatives"]}

    def rng(a):
        return "%.2f to %.2f in place of %.2f kg per kg" % (a["range_kg_per_kg"][0], a["range_kg_per_kg"][1], a["used_kg_per_kg"])

    rows = [("pumping_prices", "Electricity price of pumping", "commercial in place of industrial prices"),
            ("survey_volumes", "Irrigation volumes", "survey volumes by crop in place of the account"),
            ("factor_N", "Carbon factor of nitrogen", rng(alt["factor_N"])), ("factor_P", "Carbon factor of phosphate", rng(alt["factor_P"])),
            ("factor_K", "Carbon factor of potash", rng(alt["factor_K"])),
            ("diesel_factor", "Carbon factor of diesel", "10.16 in place of 10.46 kg per gallon")]
    y, h, pw = 10.0, 45.0, 23.5
    for yy, (key, name, sub) in zip(rows_mm(y, h, 6), rows):
        ax0.text(3.0, yy + 1.4, name, fontsize=6.7, fontweight="bold", ha="left", va="center")
        ax0.text(3.0, yy - 1.5, sub, fontsize=5.9, color=S.INK2, ha="left", va="center")
    for j, tk in enumerate(("water", "groundwater", "energy", "carbon")):
        x = 62.0 + j * (pw + 2.6)
        header(ax0, x, y + h + 5.0, dict(S.AGG)[tk], kind=ICON[tk])
        ax = row_axes(fig, x, y, pw, h, 6, (-25, 25), [-20, 0, 20])
        ax.axvline(0, color=S.INK, lw=0.6, zorder=2)
        for i, (key, name, sub) in enumerate(rows):
            yy = 5 - i
            a = alt[key]
            lo = a["low"][tk]
            hi = a["high"][tk] if a.get("high") else None
            if hi is None:
                if abs(lo) < 0.005:
                    continue
                ax.plot(lo, yy, ls="none", marker="o", ms=5.0, mfc=S.NODE, mec="white", mew=0.6, zorder=4)
                ax.text(lo - 2.6, yy, S.signed(lo, 2), fontsize=6.2, ha="right", va="center")
            elif abs(lo) < 0.005 and abs(hi) < 0.005:
                continue
            else:
                ax.plot([lo, hi], [yy, yy], color=S.NODE, lw=3.0, solid_capstyle="butt", zorder=4)
                if (hi - lo) * pw / 50.0 > 13.0:
                    ax.text(lo, yy + 0.26, S.signed(lo, 2), fontsize=6.2, ha="left", va="bottom")
                    ax.text(hi, yy + 0.26, S.signed(hi, 2), fontsize=6.2, ha="right", va="bottom")
                elif hi <= 0:
                    ax.text(lo - 1.2, yy, "%s to\n%s" % (S.signed(lo, 2), S.signed(hi, 2)), fontsize=6.2, ha="right", va="center", linespacing=1.1)
                elif lo >= 0:
                    ax.text(hi + 1.2, yy, "%s to\n%s" % (S.signed(lo, 2), S.signed(hi, 2)), fontsize=6.2, ha="left", va="center", linespacing=1.1)
                else:
                    ax.text(lo - 1.2, yy, S.signed(lo, 2), fontsize=6.2, ha="right", va="center")
                    ax.text(hi + 1.2, yy, S.signed(hi, 2), fontsize=6.2, ha="left", va="center")
    ax0.text(62.0 + 2 * (pw + 2.6) - 1.3, 2.8, "Response of the BAU total (%)", fontsize=6.8, ha="center", va="center")
    return out(fig, "alternatives")


FIGS = {"data_flow": data_flow, "outlook_links": outlook_links, "irrigation_inputs": irrigation_inputs, "state_maps": state_maps,
        "pumping_energy": pumping_energy, "crop_coefficients": crop_coefficients, "generation_mix": generation_mix, "path_tree": path_tree,
        "worked_example": worked_example, "session_flow": session_flow, "verification_plot": verification_plot, "flows_bau": flows_bau,
        "totals_by_crop": totals_by_crop, "stepwise_attribution": stepwise_attribution, "crop_lever": crop_lever, "path_spectrum": path_spectrum,
        "exchange_rates": exchange_rates, "headroom_options": headroom_options, "crop_intensity": crop_intensity,
        "intensity_steps": intensity_steps, "mix_shift_plot": mix_shift_plot, "alternatives": alternatives}


def main(argv):
    if "--preview" in argv:
        i = argv.index("--preview")
        PREVIEW[0] = argv[i + 1]
        os.makedirs(PREVIEW[0], exist_ok=True)
        argv = argv[:i] + argv[i + 2:]
    for key in (argv or [k for k in D.SI_DRAWN if k in FIGS]):
        print("%-22s %s" % (key, FIGS[key]()))
    for old in os.listdir(S.FIG_SI):
        if old.startswith("Figure_S") and old.endswith(".jpg") and int(old[8:-4]) > len(D.SI_FIGURES):
            os.remove(os.path.join(S.FIG_SI, old))


if __name__ == "__main__":
    main(sys.argv[1:])
