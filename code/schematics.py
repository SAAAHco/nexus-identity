"""Schematic drawings of the article: Figure 1 (the nexus identity as a map of lines and columns) and the graphical abstract.

Both are drawn on a canvas in millimeters with the pictograms, pills and routes of figstyle.py. The numbers shown in the
graphical abstract are read from results/analysis.json.

Usage: python -I schematics.py [Figure_1] [Graphical_Abstract]
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle as S  # noqa: E402
from figstyle import Circle, Rectangle, plt  # noqa: E402

ROOT = os.path.dirname(HERE)
A = json.load(io.open(os.path.join(ROOT, "results", "analysis.json"), encoding="utf-8"))
BLK = A["attribution"]["BAU_to_S3"]
GROUP = {"demand": ["Population", "Use per person", "Sourcing"], "efficiency": ["Land per ton", "Water per hectare", "Nitrogen rate"],
         "mix": ["Water source mix", "Generation mix"]}
LINE = "#3A3A3A"
CAPSULE = "#E9E8E4"


def by_class(key):
    b = BLK[key]["lmdi_pct"]
    return {c: sum(b[k] for k in GROUP[c]) for c in GROUP}


# ------------------------------------------------------------------------------------------------ Figure 1
def identity_map(ax, y0, example=None, guide=True):
    """One line per branch of the account, one column per resource. y0 is the lower edge of the drawing in millimeters.

    example: texts of a worked example, {"links": {key: text below the pill}, "stations": {key: quantity above the station},
    "lines": {1: text, 2: text, 3: text}}; without it the units of the links are shown.
    """
    X = [9.0 + 12.3 * i for i in range(15)]
    xN, xu, xs, xP, xl, xL, xw, xW, xm, xG, xe, xE, xf, xc, xC = X
    y1, y2, y3 = y0 + 76.0, y0 + 53.0, y0 + 32.0            # the three lines
    yh = y0 + 94.0                                          # resource marks
    r = 5.0
    ex = example or {}
    val, qty, lines = ex.get("links", {}), ex.get("stations", {}), ex.get("lines", {})

    def link(x, y, key, sym, cls, name, unit, side="above"):
        S.pill(ax, x, y, 9.6, 6.2, sym, fc=S.CLASS[cls], size=7.6, style="italic")
        number, below = val.get(key, (None, unit))
        if side == "above":
            ax.text(x, y + 4.5, name, ha="center", va="bottom", fontsize=6.3, linespacing=1.12)
            if number:
                ax.text(x, y - 4.4, number, ha="center", va="top", fontsize=6.3, fontweight="bold")
            ax.text(x, y - (7.1 if number else 4.5), below, ha="center", va="top", fontsize=5.7, color=S.INK2, linespacing=1.12)
        else:
            ax.text(x + 6.4, y + 0.3, name, ha="left", va="bottom", fontsize=6.3, linespacing=1.12)
            if number:
                ax.text(x + 6.4, y - 0.6, number, ha="left", va="top", fontsize=6.3, fontweight="bold")
            ax.text(x + 6.4 + (1.25 * len(number) + 1.0 if number else 0.0), y - 0.7, below, ha="left", va="top", fontsize=5.7, color=S.INK2)

    def station(x, y, key):
        ax.add_patch(Circle((x, y), 2.3, fc="white", ec=LINE, lw=1.3, zorder=5))
        if key in qty:
            ax.text(x, y + 5.6, qty[key], ha="center", va="center", fontsize=5.9, fontweight="bold", zorder=6)

    def capsule(x, ylow):
        S.card(ax, x - 6.0, ylow - 5.6, 12.0, yh + 6.0 - (ylow - 5.6), fc=CAPSULE, ec="none", r=6.0, z=0)

    def mark(x, kind, name, unit):
        S.disc(ax, x, yh, r, kind)
        ax.text(x, yh + 10.6, name, ha="center", va="center", fontsize=7.0, fontweight="bold")
        ax.text(x, yh + 7.6, unit, ha="center", va="center", fontsize=5.8, color=S.INK2)

    # columns of the resources
    for x, ylow in ((xP, y1), (xL, y1), (xW, y1), (xG, y1), (xE, y2), (xC, y3)):
        capsule(x, ylow)
    mark(xP, "crop", "Production", "t")
    mark(xL, "land", "Land", "ha")
    mark(xW, "water", "Water", "m\u00b3")
    mark(xG, "groundwater", "Groundwater", "m\u00b3")
    mark(xE, "energy", "Energy", "GJ")
    mark(xC, "carbon", "Carbon", "t CO$_2$")
    # lines
    ax.plot([xN, xC - 2.3], [y1, y1], color=LINE, lw=1.5, solid_capstyle="butt", zorder=2)
    S.route(ax, [(xL, y1 - 2.3), (xL, y3), (xC - 2.3, y3)], r=3.0, color=LINE, lw=1.5)
    S.route(ax, [(xL, y2 + 3.0), (xL, y2), (xC - 2.3, y2)], r=3.0, color=LINE, lw=1.5)
    for x, key in ((xP, "P"), (xL, "L"), (xW, "W"), (xG, "G"), (xE, "E1"), (xC, "C1")):
        station(x, y1, key)
        S.head(ax, x - 2.5, y1, "r", color=LINE)
    for x, key in ((xE, "E2"), (xC, "C2")):
        station(x, y2, key)
        S.head(ax, x - 2.5, y2, "r", color=LINE)
    station(xC, y3, "C3")
    S.head(ax, xC - 2.5, y3, "r", color=LINE)
    for x, y in ((xE, (y1 + y2) / 2 - (1.6 if qty else 0)), (xC, (y1 + y2) / 2 - (1.6 if qty else 0)), (xC, (y2 + y3) / 2 - (1.6 if qty else 0))):
        ax.text(x, y, "+", ha="center", va="center", fontsize=9, color=S.INK2)
    # links of the first line
    link(xN, y1, "N", "N", "demand", "Population", "people")
    link(xu, y1, "u", "u", "demand", "Use per\nperson", "t per person")
    link(xs, y1, "s", "s", "demand", "Sourcing", "t per t")
    link(xl, y1, "l", "\u2113", "efficiency", "Land\nper ton", "ha per t")
    link(xw, y1, "w", "w", "efficiency", "Water per\nhectare", "m\u00b3 per ha")
    link(xm, y1, "m", "m", "mix", "Source\nshare", "share")
    link(xe, y1, "e", "e", "efficiency", "Energy per\ncubic meter", "MJ per m\u00b3")
    link(xf, y1, "f", "f", "mix", "Carrier\nshare", "share")
    link(xc, y1, "c", "c", "mix", "Carbon per\nunit of energy", "kg CO$_2$ per GJ")
    # links of the second and third line
    link(xw, y2, "a", "a", "efficiency", "Field energy\nper hectare", "GJ per ha")
    link(xc, y2, "ca", "c$_a$", "fixed", "Carbon per\nunit of energy", "kg CO$_2$ per GJ")
    link(xw, y3, "r", "r", "efficiency", "Nutrient rate", "kg per ha")
    link(xc, y3, "cn", "c$_n$", "fixed", "Carbon per\nkilogram", "kg CO$_2$ per kg")
    if example:
        ax.text(xN - 4.8, y1 - 14.0, lines.get(1, ""), ha="left", va="center", fontsize=6.3, color=S.INK2, style="italic")
    else:
        ax.text(xL + 3.6, y1 - 10.6, "irrigation and pumping", ha="left", va="center", fontsize=6.3, color=S.INK2, style="italic")
    ax.text((xW + xe) / 2 + 1.0, y2 + 2.6, lines.get(2, "field operations"), ha="center", va="center", fontsize=6.3, color=S.INK2, style="italic")
    ax.text((xW + xe) / 2 + 1.0, y3 + 2.6, lines.get(3, "fertilizer: nitrogen, phosphate and potash"), ha="center", va="center", fontsize=6.3,
            color=S.INK2, style="italic")
    if not example:
        ax.text(xG, y1 - 7.0, "headroom\n" + r"$\mathit{h}$ = $\mathit{S}$ / $\mathit{G}$", ha="center", va="top", fontsize=6.0, color=S.INK2,
                linespacing=1.25)
    # dietary energy
    yk, yd = y1 - 15.5, y1 - 31.0
    ax.plot([xP, xP], [y1 - 2.3, yd + r], color=LINE, lw=1.5, solid_capstyle="butt", zorder=2)
    S.head(ax, xP, yd + r + 0.2, "d", color=LINE)
    link(xP, yk, "k", "k", "fixed", "Dietary energy\nper ton", "Gcal per t", side="right")
    S.disc(ax, xP, yd, r, "food")
    ax.text(xP, yd - 7.6, "Dietary energy", ha="center", va="center", fontsize=7.0, fontweight="bold")
    if "K" in qty:
        ax.text(xP, yd - 10.6, qty["K"], ha="center", va="center", fontsize=5.9, fontweight="bold")
    else:
        ax.text(xP, yd - 10.6, "Gcal", ha="center", va="center", fontsize=5.8, color=S.INK2)
    if not guide:
        return
    # reading guide and legend
    yg = y0 + 9.2
    ax.plot([3.0, 187.0], [y0 + 17.0, y0 + 17.0], color=S.GRID, lw=0.7)
    x = 4.0
    for cls, txt in (("demand", "demand link"), ("efficiency", "efficiency link"), ("mix", "mix link"), ("fixed", "fixed coefficient")):
        S.pill(ax, x + 3.4, yg, 6.8, 4.2, fc=S.CLASS[cls])
        ax.text(x + 8.2, yg, txt, ha="left", va="center", fontsize=6.6)
        x += {"demand": 30.0, "efficiency": 33.0, "mix": 25.0, "fixed": 0}[cls]
    x = 126.5
    ax.add_patch(Circle((x, yg), 2.0, fc="white", ec=LINE, lw=1.2, zorder=5))
    ax.text(x + 3.4, yg, "quantity of one path", ha="left", va="center", fontsize=6.6)
    S.card(ax, 159.0, yg - 2.3, 5.4, 4.6, fc=CAPSULE, ec="none", r=2.2)
    ax.text(166.0, yg, "total of a resource", ha="left", va="center", fontsize=6.6)
    ax.text(4.0, y0 + 2.6, "Along a line the links multiply; within a column the quantities of the paths add up to the total.", ha="left", va="center",
            fontsize=6.6, color=S.INK2, style="italic")


def mini(ax, kind, cx, cy):
    """Small pictograms of the four instruments."""
    if kind == "attribution":
        z0 = cy + 2.6
        for dx, a, b, col in ((-5.6, 0.0, 2.0, S.DEMAND), (-2.3, 2.0, -4.0, S.EFFIC), (1.0, -4.0, -6.4, S.MIX), (4.9, 0.0, -6.4, S.NODE)):
            ax.add_patch(Rectangle((cx + dx - 1.2, z0 + min(a, b)), 2.4, abs(a - b), fc=col, ec="none", zorder=3))
        ax.plot([cx - 8.2, cx + 7.6], [z0, z0], color=S.INK, lw=0.6, zorder=4)
    elif kind == "shares":
        vals = [[1, 1, 1, 0.02, 0.0], [1, 1, 1, 0.29, 0.71], [1, 1, 0.10, 0.22, 0.57]]
        for i, row in enumerate(vals):
            for j, v in enumerate(row):
                ax.add_patch(Rectangle((cx - 7.6 + j * 3.1, cy + 1.7 - i * 3.1), 2.7, 2.7, fc=S.SEQ(float(v)), ec="none", zorder=3))
    elif kind == "headroom":
        x0, x1 = cx - 9.5, cx + 9.5
        px = lambda h: x0 + (x1 - x0) * (h - 0.45) / 0.65  # noqa: E731
        S.pill(ax, cx, cy - 0.6, x1 - x0, 2.4, fc="#DADADA", z=2)
        ax.plot([px(0.559), px(0.791) - 1.5], [cy - 0.6, cy - 0.6], color=S.NODE, lw=1.6, solid_capstyle="butt", zorder=4)
        S.head(ax, px(0.791), cy - 0.6, "r", size=1.9, color=S.NODE, z=5)
        ax.add_patch(Circle((px(0.559), cy - 0.6), 1.0, fc=S.NODE, ec="none", zorder=5))
        ax.plot([px(1.0), px(1.0)], [cy - 2.9, cy + 1.7], color=S.MIX, lw=1.6, solid_capstyle="butt", zorder=5)
        ax.text(px(1.0), cy + 2.4, "supply", ha="center", va="bottom", fontsize=5.6, color=S.INK2)
    elif kind == "intensity":
        for dx, k in ((-4.6, "water"), (0.0, "energy"), (4.6, "carbon")):
            S.icon(ax, k, cx + dx, cy + 2.3, 1.75, color=S.NODE, bg="white")
        ax.plot([cx - 7.4, cx + 7.4], [cy - 0.5, cy - 0.5], color=S.INK, lw=0.8)
        S.icon(ax, "food", cx, cy - 3.2, 1.75, color=S.NODE, bg="white")


def instruments(ax):
    """Panel (b): the record of one session, the identity and the four instruments."""
    yc, hh = 17.6, 31.0
    y_lo = yc - hh / 2
    S.card(ax, 2.0, y_lo, 25.0, hh, fc="white", ec="#BDBDBD")
    S.icon(ax, "tool", 14.5, yc + 8.6, 4.0, color=S.NODE, bg="white")
    ax.text(14.5, yc - 1.0, "Record of\none session", ha="center", va="center", fontsize=6.9, fontweight="bold", linespacing=1.15)
    ax.text(14.5, yc - 9.6, "business as usual\nand three scenarios", ha="center", va="center", fontsize=5.9, color=S.INK2, linespacing=1.2)
    ax.plot([27.8, 30.2], [yc, yc], color=LINE, lw=1.4, solid_capstyle="butt")
    S.head(ax, 31.6, yc, "r", size=1.9, color=LINE)
    S.card(ax, 32.4, y_lo, 25.6, hh, fc=S.NODE, ec="none")
    ax.text(45.2, yc + 9.4, "Nexus identity", ha="center", va="center", fontsize=6.9, fontweight="bold", color="white")
    ax.text(45.2, yc + 0.4, r"$\mathit{V}=\sum_{\mathit{p}}\ \prod_{\mathit{x}\in\mathit{p}}\mathit{x}_{\mathit{p}}$", ha="center", va="center",
            fontsize=8.2, color="white")
    ax.text(45.2, yc - 9.6, "totals as sums of\nproducts of links", ha="center", va="center", fontsize=5.9, color="#D8D8D8", linespacing=1.2)
    ax.plot([58.8, 61.2], [yc, yc], color=LINE, lw=1.4, solid_capstyle="butt")
    S.head(ax, 62.6, yc, "r", size=1.9, color=LINE)
    items = [("attribution", "Attribution", "Which links produced\nthe difference between\ntwo scenarios?", "Fig. 3"),
             ("shares", "Flow shares and\nelasticities", "What does a change of\none link do to every total?", "Fig. 4"),
             ("headroom", "Headroom and\nnexus inequality", "How far is a resource\nfrom its supply, and what\npace closes the gap?", "Fig. 5a, b"),
             ("intensity", "Intensity of\ndietary energy", "What does a unit of\nnourishment require, and\nwhy does it change?", "Fig. 5c")]
    w = 30.2
    for i, (kind, title, question, where) in enumerate(items):
        x0 = 63.6 + i * (w + 1.6)
        S.card(ax, x0, y_lo, w, hh, fc="white", ec="#BDBDBD")
        mini(ax, kind, x0 + w / 2, yc + 8.4)
        two = "\n" in title
        ax.text(x0 + 2.2, yc + 1.6, title, ha="left", va="top", fontsize=6.7, fontweight="bold", linespacing=1.12)
        ax.text(x0 + 2.2, yc - (4.6 if two else 2.0), question, ha="left", va="top", fontsize=5.8, color=S.INK2, linespacing=1.2)
        ax.text(x0 + w - 1.8, y_lo + 1.9, where, ha="right", va="center", fontsize=5.6, color="#8A8A8A")


def figure_1():
    W, hb = 190.0, 40.0
    ha = 113.0
    fig, ax = S.canvas(W, ha + hb)
    identity_map(ax, hb)
    ax.text(3.0, hb + ha - 3.4, "(a)", fontsize=8.4, fontweight="bold", va="center")
    ax.text(9.4, hb + ha - 3.4, "The account as lines of links and columns of resources", fontsize=8.4, va="center")
    instruments(ax)
    ax.text(3.0, hb - 3.2, "(b)", fontsize=8.4, fontweight="bold", va="center")
    ax.text(9.4, hb - 3.2, "From the record of one session to four instruments", fontsize=8.4, va="center")
    S.save(fig, "Figure_1")


# ------------------------------------------------------------------------------------------------ graphical abstract
def graphical_abstract():
    """13 cm by 5.2 cm, the proportion of 1328 by 531 pixels. Saved as PDF, and as JPG and TIFF at 600 dpi (3071 by 1228 pixels).

    Upper band: the nexus identity as a chain of links. Lower band, left: the change of each total between 2023/24 and the
    scenario with all levers, attributed to the classes of links (Eq. 7). Lower band, right: the nexus inequality (Eq. 12) for
    the groundwater of the demonstration, the pace of the outlook against the pace that closes the gap by the target year.
    """
    W, H, YB = 130.0, 52.0, 24.2                              # canvas and upper edge of the lower band
    fig, ax = S.canvas(W, H)
    rend = fig.canvas.get_renderer()

    def line(x, yc, parts, gap=1.0, ha="left"):
        """Texts set one after the other on a common baseline; yc is the middle of the capitals. Returns the end of the line."""
        for txt, size, kw in parts:
            t = ax.text(x, yc - 0.126 * size, txt, fontsize=size, ha=ha, va="baseline", **kw)
            x += t.get_window_extent(rend).width / fig.dpi / S.MM + gap
        return x - gap

    ax.add_patch(Rectangle((0, 0), W, YB, fc=S.PAPER, ec="none", zorder=0))
    ax.text(3.0, 48.7, "The nexus identity turns one run of a scenario tool into a chain of levers", fontsize=7.9, fontweight="bold", ha="left",
            va="center")
    # upper band: the chain of links from people to carbon
    xs = [9.5 + 18.5 * i for i in range(7)]
    y, r = 34.2, 4.5
    kinds = ["people", "crop", "land", "water", "groundwater", "energy", "carbon"]
    names = ["People", "Crops", "Land", "Water", "Groundwater", "Energy", "Carbon"]
    links = [("use, trade", "demand"), ("yield", "efficiency"), ("irrigation", "efficiency"), ("source", "mix"), ("pumping", "efficiency"),
             ("power mix", "mix")]
    for i, (lab, cls) in enumerate(links):
        x0, x1 = xs[i] + r + 0.8, xs[i + 1] - r - 0.8
        ax.plot([x0, x1 - 2.0], [y, y], color=S.CLASS[cls], lw=2.6, solid_capstyle="butt", zorder=2)
        S.head(ax, x1, y, "r", size=2.5, color=S.CLASS[cls])
        ax.text((xs[i] + xs[i + 1]) / 2, y + 4.0, lab, fontsize=6.4, ha="center", va="baseline")
    yb = y + 10.4
    S.route(ax, [(xs[2], y + r + 0.5), (xs[2], yb), (xs[6], yb), (xs[6], y + r + 2.6)], r=2.2, color=S.EFFIC, lw=1.5)
    ax.plot([xs[5], xs[5]], [yb, y + r + 2.6], color=S.EFFIC, lw=1.5, solid_capstyle="butt", zorder=2)
    for x in (xs[5], xs[6]):
        S.head(ax, x, y + r + 0.6, "d", size=2.1, color=S.EFFIC)
    ax.text((xs[2] + xs[5]) / 2, yb, "field work, fertilizer", fontsize=6.4, ha="center", va="center", zorder=6,
            bbox=dict(fc="white", ec="none", pad=1.6))
    for x, kind, name in zip(xs, kinds, names):
        S.disc(ax, x, y, r, kind)
        line(x, y - r - 2.5, [(name, 6.7, {})], ha="center")
    # rows of the lower band: heading, explanation, first bar, second bar, large numbers, last line
    h1, h2, b1, b2, n1, n2 = YB - 2.9, YB - 5.7, YB - 9.9, YB - 13.5, 6.5, 2.9
    # lower band, left: what moved each total
    x = line(3.0, h1, [("What moved each total", 7.0, dict(fontweight="bold"))]) + 3.6
    for c in ("demand", "efficiency", "mix"):
        ax.add_patch(Rectangle((x, h1 - 1.0), 2.2, 2.0, fc=S.CLASS[c], ec="none"))
        x = line(x + 3.1, h1, [(c, 6.1, {})]) + 2.6
    line(3.0, h2, [("United States, 2023/24 to the 2035/36 scenario with levers", 6.1, dict(color=S.INK2))])
    k = 0.225
    ax.plot([3.0, 69.8], [b1, b1], color=S.INK, lw=0.6, zorder=4)
    for i, (key, name) in enumerate(S.AGG):
        x = 9.4 + 13.6 * i
        g = by_class(key)
        for dx, c in ((-3.1, "demand"), (0.0, "efficiency"), (3.1, "mix")):
            v = g[c] * k
            if abs(v) > 0.05:
                ax.add_patch(Rectangle((x + dx - 1.3, b1 + min(v, 0)), 2.6, abs(v), fc=S.CLASS[c], ec="none", zorder=3))
        line(x, n1, [("%s%%" % S.signed(BLK[key]["change_pct"], 0), 9.0, dict(fontweight="bold"))], ha="center")
        line(x, n2, [(name, 6.1, {})], ha="center")
    # lower band, right: the nexus inequality for groundwater
    P, Q = A["pace"], A["nexus_inequality"]
    bau = Q["scenarios"]["BAU"]
    rho, need = 100 * P["pace_per_year"], 100 * bau["required_pace_per_year"]
    season = lambda yr: "%d/%02d" % (yr, (yr + 1) % 100)  # noqa: E731
    xl, kx = 76.8, 11.0
    ax.plot([73.3, 73.3], [n2 - 0.1, h1 + 0.9], color="#D8D6D0", lw=0.7, solid_capstyle="butt", zorder=1)
    S.disc(ax, xl + 2.5, (h1 + h2) / 2, 2.5, "groundwater")
    line(xl + 6.3, h1, [("The nexus inequality sets the pace", 7.0, dict(fontweight="bold"))])
    line(xl + 6.3, h2, [("that closes the groundwater gap by %s" % season(Q["target_year"]), 6.1, dict(color=S.INK2))])
    for yy, v, col, note in ((b1, rho, S.SCEN["S1"], "in the outlook to %s" % season(bau["year"] + P["years"])), (b2, need, S.NODE, "required")):
        ax.add_patch(Rectangle((xl, yy - 1.15), v * kx, 2.3, fc=col, ec="none", zorder=3))
        line(xl + v * kx + 1.2, yy, [("%.2f%% per year" % v, 6.4, dict(fontweight="bold")), (note, 6.1, dict(color=S.INK2))])
    line(xl, n1, [("%.1f\u00d7" % bau["required_pace_over_pace_of_outlook"], 9.0, dict(fontweight="bold")),
                  ("the pace of the outlook,", 6.1, dict(color=S.INK2))], gap=1.3)
    line(xl, n2, [("which would close the gap only after %.0f years" % P["time_to_close_years"]["BAU"], 6.1, dict(color=S.INK2))])
    S.save(fig, "Graphical_Abstract")
    from PIL import Image
    im = Image.open(os.path.join(S.FIG, "Graphical_Abstract.jpg"))
    im.save(os.path.join(S.FIG, "Graphical_Abstract.tif"), dpi=(600, 600), compression="tiff_lzw")
    return im.size


FIGS = {"Figure_1": figure_1, "Graphical_Abstract": graphical_abstract}

if __name__ == "__main__":
    for name in (sys.argv[1:] or list(FIGS)):
        res = FIGS[name]()
        print("written", name, res if res else "")
