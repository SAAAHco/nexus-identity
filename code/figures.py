"""Figures of the article and the graphical abstract, drawn from results/analysis.json and results/analysis_extra.json.

Each figure is saved in figures/ as a vector file (PDF, fonts embedded) and as a 600 dpi JPG. All figures share the
visual system of figstyle.py: a canvas in millimeters, pictograms for the resources, and three colors that are reserved
for the classes of links (demand, efficiency, mix).

    Figure_1  the nexus identity as lines of links and columns of resources (schematics.py)
    Figure_2  scenarios of the session: totals relative to business as usual, and their composition
    Figure_3  attribution of the differences between business as usual and scenario S3
    Figure_4  flow shares: paths of the carbon total, elasticities, and prediction of the results of the tool
    Figure_5  groundwater headroom in the plane of its two factors, budget with its pace and the nexus inequality, and
              attribution of the intensity changes
    Graphical_Abstract  13 cm by 5 cm (schematics.py)

Usage: python -I figures.py [name ...]
"""
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle as S  # noqa: E402
import schematics  # noqa: E402
from figstyle import Rectangle, plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

ROOT = os.path.dirname(HERE)
A = json.load(io.open(os.path.join(ROOT, "results", "analysis.json"), encoding="utf-8"))
X = json.load(io.open(os.path.join(ROOT, "results", "analysis_extra.json"), encoding="utf-8"))
IDS = ["scenario1", "scenario2", "scenario3", "scenario4"]
LAB = S.LAB
SC = {lab: A["scenarios"][sid] for sid, lab in zip(IDS, LAB)}
BLK = A["attribution"]["BAU_to_S3"]
GROUP = {"demand": ["Population", "Use per person", "Sourcing"], "efficiency": ["Land per ton", "Water per hectare", "Nitrogen rate"],
         "mix": ["Water source mix", "Generation mix"]}
ICON = {"land": "land", "water": "water", "groundwater": "groundwater", "energy": "energy", "carbon": "carbon", "food": "food"}


def label(ax0, x, y, letter, title, size=8.4):
    """Panel label on the millimeter canvas."""
    ax0.text(x, y, "(%s)" % letter, fontsize=size, fontweight="bold", ha="left", va="center")
    ax0.text(x + 6.4, y, title, fontsize=size, ha="left", va="center")


def clean(ax, grid="y"):
    ax.patch.set_alpha(0)
    if grid:
        S.grid(ax, grid)


def swatch(ax0, x, y, color, text, size=6.8, w=2.8, h=2.0):
    ax0.add_patch(Rectangle((x, y - h / 2), w, h, fc=color, ec="none"))
    ax0.text(x + w + 1.2, y, text, fontsize=size, ha="left", va="center")


# ------------------------------------------------------------------------------------------------ Figure 2
def figure_2():
    W, H = 190.0, 143.0
    fig, ax0 = S.canvas(W, H)
    label(ax0, 3.0, H - 3.4, "a", "Totals of the four scenarios relative to business as usual (BAU)")
    bx, by, bw, bh = 14.0, 70.0, 136.0, 48.0
    xlim, ylim = (-0.25, 3.25), (66.0, 114.0)
    xm = lambda v: bx + bw * (v - xlim[0]) / (xlim[1] - xlim[0])  # noqa: E731
    ym = lambda v: by + bh * (v - ylim[0]) / (ylim[1] - ylim[0])  # noqa: E731
    pop = 100 * (SC["S1"]["population"] / SC["BAU"]["population"] - 1)
    m0, m3 = 100 * SC["S2"]["chain"]["groundwater_share"], 100 * SC["S3"]["chain"]["groundwater_share"]
    bands = [("outlook", "Outlook to 2035/36", "population %s%%; use, trade and\nyields of the baseline projections" % S.signed(pop)),
             ("efficiency", "Efficiency levers", "water per hectare %s15%%;\nnitrogen rate %s10%%" % (S.MINUS, S.MINUS)),
             ("mix", "Mix levers", "groundwater share %.1f%% to %.1f%%;\ngeneration mix of 2035" % (m0, m3))]
    for k, (cls, title, text) in enumerate(bands):
        ax0.add_patch(Rectangle((xm(k) + 0.45, by), xm(k + 1) - xm(k) - 0.9, bh + 16.5, fc=S.TINT[cls], ec="none", zorder=0))
        ax0.text(xm(k) + 2.6, by + bh + 12.6, title, fontsize=7.0, fontweight="bold", ha="left", va="center")
        ax0.text(xm(k) + 2.6, by + bh + 6.9, text, fontsize=6.2, color=S.INK2, ha="left", va="center", linespacing=1.22)
    ax = S.axes_mm(fig, bx, by, bw, bh)
    ax.patch.set_alpha(0)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    for v in (70, 80, 90, 110):
        ax.plot([0, 3], [v, v], color="white", lw=0.9, zorder=1)
    ax.plot([-0.25, 3.0], [100, 100], color=S.INK2, lw=0.7, zorder=1)
    series = [("food", "Dietary energy", "dietary_energy_kcal"), ("land", "Land", "land_ha"), ("energy", "Energy", "energy_gj"),
              ("carbon", "Carbon", "carbon_t"), ("water", "Water", "water_m3"), ("groundwater", "Groundwater", "groundwater_m3")]
    for kind, name, key in series:
        idx = [100 * SC[lab][key] / SC["BAU"][key] for lab in LAB]
        ax.plot(range(4), idx, color=S.INK, lw=1.35, zorder=3, solid_joinstyle="round")
        ax.plot(range(1, 4), idx[1:], ls="none", marker="o", ms=4.0, mfc="white", mec=S.INK, mew=1.1, zorder=4)
        S.disc(ax0, xm(3) + 6.0, ym(idx[-1]), 1.75, kind)
        ax0.text(xm(3) + 9.2, ym(idx[-1]), name, fontsize=6.8, ha="left", va="center")
        ax0.text(xm(3) + 28.4, ym(idx[-1]), "%s%%" % S.signed(idx[-1] - 100), fontsize=6.8, fontweight="bold", ha="left", va="center")
    ax.plot(0, 100, ls="none", marker="o", ms=4.6, mfc=S.INK, mec=S.INK, zorder=5)
    ax.set_xticks(range(4))
    ax.set_xticklabels(LAB, fontsize=7.4, fontweight="bold")
    ax.tick_params(axis="x", length=0, pad=3)
    ax.set_yticks([70, 80, 90, 100, 110])
    ax.set_ylabel("Index (BAU = 100)", fontsize=7.2)
    ax.spines["bottom"].set_visible(False)
    for k, t in enumerate(("2023/24", "2035/36", "2035/36", "2035/36")):
        ax0.text(xm(k), by - 7.0, t, fontsize=6.2, color=S.INK2, ha="center", va="center")

    label(ax0, 3.0, 56.6, "b", "Composition of the totals of water, energy and carbon")
    sup = SC["BAU"]["groundwater_available_m3"] / 1e9
    comps = [("water", "Water", "km\u00b3 per year", [("groundwater", lambda r: r["groundwater_m3"] / 1e9, S.SOURCE["groundwater"]),
                                                       ("surface water", lambda r: (r["water_m3"] - r["groundwater_m3"]) / 1e9, S.SOURCE["surface"])]),
             ("energy", "Energy", "PJ per year", [("pumping", lambda r: r["energy_for_water_gj"] / 1e6, S.BRANCH["pumping"]),
                                                  ("field operations", lambda r: r["field_energy_gj"] / 1e6, S.BRANCH["field operations"])]),
             ("carbon", "Carbon", "Mt CO$_2$ per year", [("pumping", lambda r: r["carbon_pumping_t"] / 1e6, S.BRANCH["pumping"]),
                                                          ("field operations", lambda r: r["carbon_field_t"] / 1e6, S.BRANCH["field operations"]),
                                                          ("fertilizer", lambda r: r["carbon_fertilizer_t"] / 1e6, S.BRANCH["fertilizer"])])]
    for j, (kind, name, unit, parts) in enumerate(comps):
        x0 = 12.0 + j * 59.0
        S.disc(ax0, x0 + 2.3, 49.4, 2.3, kind)
        ax0.text(x0 + 6.0, 49.4, name, fontsize=7.4, fontweight="bold", ha="left", va="center")
        ax0.text(x0 + 6.0 + 1.42 * len(name) + 1.6, 49.3, unit, fontsize=6.3, color=S.INK2, ha="left", va="center")
        ax = S.axes_mm(fig, x0, 8.5, 35.0, 35.5)
        clean(ax)
        tops = []
        for i, lab in enumerate(LAB):
            bottom = 0.0
            for pname, f, col in parts:
                v = f(SC[lab])
                ax.bar(i, v, bottom=bottom, width=0.64, color=col, edgecolor="white", linewidth=0.9, zorder=2)
                if lab == "S3":
                    yy = bottom + v / 2
                    if kind == "water" and pname == "groundwater":
                        yy = 0.36 * v
                    ax.text(3.70, yy, pname, fontsize=6.4, ha="left", va="center", clip_on=False)
                bottom += v
            tops.append(bottom)
        top = max(tops)
        for i, v in enumerate(tops):
            ax.text(i, v + 0.02 * top, S.fmt(v, 1), ha="center", va="bottom", fontsize=6.5)
        ax.set_ylim(0, top * 1.13)
        ax.set_xlim(-0.58, 3.58)
        ax.set_xticks(range(4))
        ax.set_xticklabels(LAB, fontsize=6.8)
        ax.tick_params(axis="x", length=0)
        ax.yaxis.set_major_locator(MaxNLocator(5))
        if kind == "water":
            ax.plot([-0.58, 3.58], [sup, sup], color=S.INK, lw=1.1, ls=(0, (4, 2.4)), zorder=3)
            ax.text(3.70, sup + 0.012 * top, "supply free of\ndepletion, %.1f" % sup, fontsize=6.2, color=S.INK2, ha="left", va="bottom", clip_on=False,
                    style="italic", linespacing=1.15)
    S.save(fig, "Figure_2")


# ------------------------------------------------------------------------------------------------ Figure 3
def figure_3():
    W, H = 190.0, 128.0
    fig, ax0 = S.canvas(W, H)
    left, cw, gap = 41.0, 27.4, 2.4
    ya, ha_ = 80.0, 30.0
    yb, hb_ = 18.0, 47.0
    label(ax0, 3.0, H - 3.4, "a", "Change from BAU to S3, built up from the three classes of links")
    label(ax0, 3.0, 71.6, "b", "Contributions of the eight levers by two methods of attribution")
    order = S.LEVERS
    ypos = {k: len(order) - 1 - i for i, k in enumerate(order)}
    for j, (key, title) in enumerate(S.AGG):
        x0 = left + j * (cw + gap)
        S.disc(ax0, x0 + 2.5, ya + ha_ + 5.4, 2.5, ICON[key])
        ax0.text(x0 + 6.4, ya + ha_ + 5.4, title, fontsize=7.6, fontweight="bold", ha="left", va="center")
        b = BLK[key]
        g = {c: sum(b["lmdi_pct"][k] for k in GROUP[c]) for c in GROUP}
        ax = S.axes_mm(fig, x0, ya, cw, ha_)
        clean(ax)
        level = 0.0
        for i, c in enumerate(("demand", "efficiency", "mix")):
            new = level + g[c]
            ax.bar(i, g[c], bottom=level, width=0.64, color=S.CLASS[c], zorder=2)
            # the connector runs through the place of a class without a contribution, so that it reaches the net change unbroken
            ax.plot([i + 0.32 if abs(g[c]) >= 0.05 else i - 0.32, i + 1 - 0.32], [new, new], color=S.AXIS, lw=0.6, zorder=1)
            if abs(g[c]) >= 0.05:
                up = g[c] > 0
                ax.text(i, new + (0.9 if up else -1.0), S.signed(g[c]), ha="center", va="bottom" if up else "top", fontsize=6.4)
            level = new
        ax.bar(3, level, width=0.64, color=S.NODE, zorder=2)
        ax.text(3, level - 1.0, S.signed(level), ha="center", va="top", fontsize=6.6, fontweight="bold")
        ax.axhline(0, color=S.INK, lw=0.6, zorder=3)
        ax.set_ylim(-34.5, 14.5)
        ax.set_xlim(-0.62, 3.62)
        ax.set_xticks([])
        ax.set_yticks([-30, -20, -10, 0, 10])
        ax.spines["bottom"].set_visible(False)
        if j:
            ax.set_yticklabels([])
            ax.tick_params(axis="y", length=0)
        else:
            ax.set_ylabel("Change (% of BAU)", fontsize=7.0)
        ax = S.axes_mm(fig, x0, yb, cw, hb_)
        ax.patch.set_alpha(0)
        for cls, lo, hi in (("demand", 4.5, 7.5), ("efficiency", 1.5, 4.5), ("mix", -0.5, 1.5)):
            ax.axhspan(lo + 0.04, hi - 0.04, color=S.TINT[cls], lw=0, zorder=0)
        for v in (-15, -10, -5, 5):
            ax.plot([v, v], [-0.5, 7.5], color="white", lw=0.8, zorder=1)
        ax.barh([ypos[k] for k in order], [b["lmdi_pct"][k] for k in order], color=[S.CLASS[S.LEVER_CLASS[k]] for k in order], height=0.60, zorder=2)
        ax.plot([b["shapley_pct"][k] for k in order], [ypos[k] for k in order], ls="none", marker="o", ms=3.5, mfc="white", mec=S.INK, mew=0.8,
                zorder=3)
        ax.axvline(0, color=S.INK, lw=0.6, zorder=2)
        ax.set_xlim(-16.8, 8.6)
        ax.set_ylim(-0.5, 7.5)
        ax.set_xticks([-15, -10, -5, 0, 5])
        ax.tick_params(axis="x", labelsize=6.5)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
    ymm = lambda v: yb + hb_ * (v + 0.5) / 8.0  # noqa: E731
    for k in order:
        ax0.text(left - 2.2, ymm(ypos[k]), k, fontsize=7.0, ha="right", va="center")
    for cls, lo, hi, name in (("demand", 4.5, 7.5, "Demand"), ("efficiency", 1.5, 4.5, "Efficiency"), ("mix", -0.5, 1.5, "Mix")):
        ax0.add_patch(Rectangle((3.4, ymm(lo) + 0.3), 1.5, ymm(hi) - ymm(lo) - 0.6, fc=S.CLASS[cls], ec="none"))
        ax0.text(7.6, (ymm(lo) + ymm(hi)) / 2, name, fontsize=6.6, color=S.INK2, ha="center", va="center", rotation=90)
    xc = left + (5 * cw + 4 * gap) / 2
    ax0.text(xc, 9.6, "Contribution to the change from BAU to S3 (% of the BAU value)", fontsize=7.0, ha="center", va="center")
    x = 41.0
    for col, txt, dx in ((S.DEMAND, "demand links", 28.0), (S.EFFIC, "efficiency links", 31.0), (S.MIX, "mix links", 22.0), (S.NODE, "net change", 26.0)):
        swatch(ax0, x, 3.2, col, txt)
        x += dx
    ax0.plot([x + 1.2], [3.2], ls="none", marker="o", ms=3.8, mfc="white", mec=S.INK, mew=0.8)
    ax0.text(x + 3.6, 3.2, "Shapley value (bars: LMDI)", fontsize=6.8, ha="left", va="center")
    S.save(fig, "Figure_3")


# ------------------------------------------------------------------------------------------------ Figure 4
def figure_4():
    W, H = 190.0, 140.0
    fig, ax0 = S.canvas(W, H)
    # (a) paths of the carbon total
    label(ax0, 3.0, H - 3.4, "a", "Paths of the carbon total in BAU")
    ax = S.axes_mm(fig, 3.0, 60.0, 101.0, 66.0)
    S.bare(ax)
    ax.patch.set_alpha(0)
    m = X["paths"]["BAU"]["carbon"]["crop_by_branch"]
    name = {"fertilizer N": "Nitrogen", "fertilizer P": "Phosphate", "fertilizer K": "Potash", "field operations": "Field operations",
            "pumping": "Pumping"}
    left = sorted(m, key=lambda c: -sum(m[c].values()))
    right = ["fertilizer N", "fertilizer P", "fertilizer K", "field operations", "pumping"]
    val = {(c, name[r]): m[c].get(r, 0.0) for c in left for r in right}
    rcol = {"Nitrogen": S.NUTRIENT["N"], "Phosphate": S.NUTRIENT["P"], "Potash": S.NUTRIENT["K"], "Field operations": S.BRANCH["field operations"],
            "Pumping": S.BRANCH["pumping"]}
    pos, _, rsum = S.flows(ax, left, [name[r] for r in right], val, S.CROP, node_w=0.045, gap=0.034, size=6.8, right_color=rcol,
                           left_label=lambda n, s: "%s  %.1f%%" % (n, 100 * s), right_label=lambda n, s: "%s  %.1f%%" % (n, 100 * s), alpha=0.55)
    ax.set_xlim(-0.55, 1.855)
    top = ax.get_ylim()[1]
    ax.text(0.0, top + 0.022, "Crop", fontsize=6.6, color=S.INK2, ha="left", va="bottom")
    ax.text(1.0, top + 0.022, "Origin of the emission", fontsize=6.6, color=S.INK2, ha="right", va="bottom")
    nt, kb, xb = pos["right"]["Nitrogen"][1], pos["right"]["Potash"][0], 1.535
    ax.plot([xb - 0.014, xb, xb, xb - 0.014], [nt, nt, kb, kb], color=S.INK2, lw=0.7, solid_capstyle="butt", solid_joinstyle="miter")
    ax.text(xb + 0.022, (nt + kb) / 2, "fertilizer\n%.1f%%" % (100 * (rsum["Nitrogen"] + rsum["Phosphate"] + rsum["Potash"])), fontsize=6.8, ha="left",
            va="center", linespacing=1.2)

    # (b) elasticities, one column per total
    label(ax0, 108.0, H - 3.4, "b", "Elasticity of each total to each link in BAU")
    el = A["elasticity"]["BAU"]
    nshare = el["carbon_branch_share"]["fertilizer N"]
    rows = [("population", "Population", "demand"), ("use per person", "Use per\nperson", "demand"), ("sourcing", "Sourcing", "demand"),
            ("land per ton", "Land per ton", "efficiency"), ("water per hectare", "Water per\nhectare", "efficiency"),
            ("energy per cubic meter", "Energy per\ncubic meter", "efficiency"), ("field energy per hectare", "Field energy\nper hectare", "efficiency"),
            ("nitrogen", "Nitrogen rate", "efficiency"), ("carbon per unit of energy", "Carbon per\nunit of energy", "mix")]
    cx0, cw, rh, ytop = 130.0, 11.4, 6.3, 121.0
    y = ytop
    prev = None
    for rk, rname, cls in rows:
        if prev and cls != prev:
            y -= 1.3
        prev = cls
        ax0.add_patch(Rectangle((109.4, y - rh + 0.25), 1.4, rh - 0.5, fc=S.CLASS[cls], ec="none"))
        ax0.text(cx0 - 1.6, y - rh / 2, rname, fontsize=6.5, ha="right", va="center", linespacing=1.08)
        for j, (key, _) in enumerate(S.AGG):
            v = (nshare if key == "carbon" else 0.0) if rk == "nitrogen" else el[key].get(rk, 0.0)
            ax0.add_patch(Rectangle((cx0 + j * cw + 0.25, y - rh + 0.25), cw - 0.5, rh - 0.5, fc=S.SEQ(float(v)) if v > 0 else "#F3F3F3", ec="none"))
            if v > 0:
                ax0.text(cx0 + (j + 0.5) * cw, y - rh / 2, "%.2f" % v if v >= 0.005 else "<0.01", fontsize=7.0, ha="center", va="center",
                         color="white" if v > 0.5 else S.INK)
        y -= rh
    for j, (key, title) in enumerate(S.AGG):
        S.disc(ax0, cx0 + (j + 0.5) * cw, ytop + 3.4, 2.1, ICON[key])
        ax0.text(cx0 + (j + 0.5) * cw, ytop + 8.1, title, fontsize=6.3, ha="center", va="center")
    ax0.text(109.4, y - 2.8, "Each value is the share of the total that passes through the link.", fontsize=6.2, color=S.INK2, ha="left", va="center",
             style="italic")

    # (c) prediction against the results of the tool
    label(ax0, 3.0, 52.4, "c", "Changes of the totals predicted from the flow shares and returned by the tool")
    p1, p2 = A["prediction"]["S1_to_S2"], A["prediction"]["S2_to_S3_source_mix"]
    m0, m3 = 100 * SC["S2"]["chain"]["groundwater_share"], 100 * SC["S3"]["chain"]["groundwater_share"]
    groups = [("efficiency", "S1 to S2: water per hectare %s15%%, nitrogen rate %s10%%" % (S.MINUS, S.MINUS), 26.0,
               [(t, p1[k]["predicted_pct"], p1[k]["tool_pct"]) for k, t in S.AGG[1:]]),
              ("mix", "S2 to S3: groundwater share %.1f%% to %.1f%%" % (m0, m3), 123.0,
               [("Groundwater", p2["groundwater_predicted_pct"], p2["groundwater_tool_pct"]),
                ("Energy for water", p2["energy_for_water_predicted_pct"], p2["energy_for_water_tool_pct"]),
                ("Energy", p2["energy_predicted_pct"], p2["energy_tool_pct"])])]
    pitch, ytop_c, wax = 6.5, 39.5, 46.0
    for cls, title, x0, items in groups:
        n = len(items)
        hax = pitch * n
        cx = S.axes_mm(fig, x0, ytop_c - hax, wax, hax)
        cx.patch.set_alpha(0)
        cx.axhspan(-0.5, n - 0.5, color=S.TINT[cls], lw=0, zorder=0)
        for i, (nm, pred, tool) in enumerate(items):
            yy = n - 1 - i
            cx.plot([pred, 0], [yy, yy], color="white", lw=2.6, zorder=1, solid_capstyle="butt")
            cx.plot(pred, yy, ls="none", marker="o", ms=7.4, mfc="white", mec=S.CLASS[cls], mew=1.5, zorder=2)
            cx.plot(tool, yy, ls="none", marker="o", ms=2.8, mfc=S.INK, mec=S.INK, zorder=3)
            ym = ytop_c - pitch * (i + 0.5)
            ax0.text(x0 - 2.0, ym, nm, fontsize=6.9, ha="right", va="center")
            ax0.text(x0 + wax + 9.6, ym, S.fmt(pred, 2), fontsize=6.8, ha="right", va="center")
            ax0.text(x0 + wax + 20.6, ym, S.fmt(tool, 2), fontsize=6.8, ha="right", va="center")
        cx.set_xlim(-17.0, 0.0)
        cx.set_ylim(-0.5, n - 0.5)
        cx.set_xticks([-15, -10, -5, 0])
        cx.set_yticks([])
        cx.spines["left"].set_visible(False)
        cx.spines["right"].set_visible(True)
        cx.spines["right"].set_color(S.INK)
        cx.set_xlabel("Change of the total (%)", fontsize=7.0)
        ax0.text(x0, ytop_c + 6.3, title, fontsize=6.9, fontweight="bold", ha="left", va="center")
        ax0.text(x0 + wax + 9.6, ytop_c + 2.0, "predicted", fontsize=6.2, color=S.INK2, ha="right", va="center")
        ax0.text(x0 + wax + 20.6, ytop_c + 2.0, "returned", fontsize=6.2, color=S.INK2, ha="right", va="center")
    ax0.plot([124.6], [8.4], ls="none", marker="o", ms=7.0, mfc="white", mec=S.INK2, mew=1.4)
    ax0.text(127.6, 8.4, "predicted from the flow shares before the change", fontsize=6.7, ha="left", va="center")
    ax0.plot([124.6], [4.2], ls="none", marker="o", ms=2.8, mfc=S.INK, mec=S.INK)
    ax0.text(127.6, 4.2, "returned by the tool in the same session", fontsize=6.7, ha="left", va="center")
    S.save(fig, "Figure_4")


# ------------------------------------------------------------------------------------------------ Figure 5
def figure_5():
    W, H = 190.0, 138.0
    fig, ax0 = S.canvas(W, H)
    L = X["lever_space"]
    sup = L["supply_m3"] / 1e9
    label(ax0, 3.0, H - 3.4, "a", "Groundwater headroom in the plane of its two factors")
    ax_, ay_, aw_, ah_ = 17.0, 14.0, 80.0, 112.0
    ax = S.axes_mm(fig, ax_, ay_, aw_, ah_)
    ax.set_xscale("log")
    ax.set_yscale("log")
    x0, x1, y0, y1 = 19.0, 39.5, 46.0, 88.0
    ang = -math.degrees(math.atan((ah_ / math.log(y1 / y0)) / (aw_ / math.log(x1 / x0))))
    xs = [x0 * (x1 / x0) ** (i / 200.0) for i in range(201)]
    ax.fill_between(xs, [y0] * len(xs), [min(y1, max(y0, 100 * sup / x)) for x in xs], color=S.TINT["mix"], lw=0, zorder=0)
    where = {0.6: 37.0, 0.7: 37.0, 0.8: 36.4, 0.9: 33.2}
    for h in (0.6, 0.7, 0.8, 0.9, 1.0):
        ax.plot(xs, [100 * sup / (h * x) for x in xs], color=S.INK if h == 1.0 else S.AXIS, lw=1.6 if h == 1.0 else 0.6, zorder=1)
        if h < 1.0:
            xl = where[h]
            ax.text(xl * 1.004, 100 * sup / (h * xl) * 1.006, r"$\mathit{h}$ = %.1f" % h, fontsize=6.5, color=S.INK2, rotation=ang, ha="center",
                    va="bottom", rotation_mode="anchor")
    ax.text(20.0, 100 * sup / 20.0 * 1.012, r"$\mathit{h}$ = 1", fontsize=7.0, fontweight="bold", ha="left", va="bottom", rotation=ang,
            rotation_mode="anchor")
    ax.text(19.5, 47.3, "withdrawal within the\ndepletion-free supply", fontsize=6.6, color=S.INK2, ha="left", va="bottom", linespacing=1.25)
    P = {lab: (L["points"][lab]["irrigation_m3"] / 1e9, 100 * L["points"][lab]["groundwater_share"]) for lab in LAB}
    for a, b, col in (("BAU", "S1", "#555555"), ("S1", "S2", S.EFFIC), ("S2", "S3", S.MIX)):
        ax.annotate("", xy=P[b], xytext=P[a], arrowprops=dict(arrowstyle="-|>", lw=1.8, color=col, shrinkA=3.6, shrinkB=3.6, mutation_scale=9), zorder=3)
    for lab in LAB:
        ax.plot(*P[lab], ls="none", marker="o", ms=6.8, mfc=S.NODE if lab != "BAU" else "white", mec=S.NODE, mew=1.2, zorder=4)
    # Offsets of the labels in millimeters from their anchor, chosen so that no line of equal headroom crosses a label: on the
    # logarithmic axes a line of equal headroom moves 0.63 mm to the left for every millimeter upward.
    kx, ky = aw_ / math.log(x1 / x0), ah_ / math.log(y1 / y0)
    at = lambda p, dx, dy: (p[0] * math.exp(dx / kx), p[1] * math.exp(dy / ky))  # noqa: E731
    off = {"BAU": (2.4, 0.0, "left", "center"), "S1": (-1.5, 4.1, "left", "bottom"), "S2": (-1.5, 4.1, "left", "bottom"),
           "S3": (2.4, 0.0, "left", "center")}
    for lab in LAB:
        dx, dy, ha, va = off[lab]
        ax.text(*at(P[lab], dx, dy), lab + "\n" + r"$\mathit{h}$ = %.2f" % L["points"][lab]["headroom"], fontsize=6.9, ha=ha, va=va,
                fontweight="bold", linespacing=1.2)
    wx, my = L["from_S3"]["irrigation_m3_that_closes"] / 1e9, 100 * L["from_S3"]["groundwater_share_that_closes"]
    for tgt in ((wx, P["S3"][1]), (P["S3"][0], my)):
        ax.annotate("", xy=tgt, xytext=P["S3"], arrowprops=dict(arrowstyle="-|>", lw=1.0, color=S.INK2, ls=(0, (4, 3)), shrinkA=3.6, shrinkB=0,
                                                            mutation_scale=8), zorder=2)
    red = "%s%.1f%%" % (S.MINUS, L["from_S3"]["reduction_pct"])
    note = dict(fontsize=6.5, color=S.INK2)
    ax.text(*at(P["S3"], -6.9, -1.0), red, ha="center", va="top", **note)                       # along the horizontal arrow
    ax.text(*at(P["S3"], 1.6, -20.5), red, ha="left", va="center", **note)                      # along the vertical arrow
    ax.text(*at((wx, P["S3"][1]), -1.6, -1.2), "%.1f km\u00b3" % wx, ha="right", va="top", **note)   # value reached on the line h = 1
    ax.text(*at((P["S3"][0], my), -1.6, -1.4), "share %.1f%%" % my, ha="right", va="top", **note)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_xticks([20, 25, 30, 35])
    ax.set_xticklabels(["20", "25", "30", "35"])
    ax.set_yticks([50, 60, 70, 80])
    ax.set_yticklabels(["50", "60", "70", "80"])
    ax.minorticks_off()
    ax.set_xlabel("Irrigation water (km\u00b3 per year, logarithmic scale)", fontsize=7.2)
    ax.set_ylabel("Groundwater share of irrigation water (%, logarithmic scale)", fontsize=7.2)
    hh = [plt.Line2D([], [], color=c, lw=1.8) for c in ("#555555", S.EFFIC, S.MIX)]
    ax.legend(hh, ["outlook to 2035/36", "efficiency levers", "mix levers"], loc="lower left", bbox_to_anchor=(0.012, 0.115), fontsize=6.7,
              handlelength=1.5, labelspacing=0.35, borderaxespad=0.2)

    label(ax0, 104.0, H - 3.4, "b", "Distance to the supply covered by the steps")
    bx = S.axes_mm(fig, 128.0, 99.0, 58.0, 33.0)
    bx.patch.set_alpha(0)
    lb, hd = A["headroom"]["log_budget"], A["headroom"]
    gap = [hd[lab]["gap_m3"] / 1e9 for lab in LAB]
    meas = [("Budget %sln $\\mathit{h}$" % S.MINUS, [lb["closed_by_outlook"], lb["closed_by_efficiency"], lb["closed_by_mix"], lb["remaining_s3"]]),
            ("Gap in km\u00b3", [gap[0] - gap[1], gap[1] - gap[2], gap[2] - gap[3], gap[3]])]
    cols = ["#555555", S.EFFIC, S.MIX, "#DCDCDC"]
    for r, (lab, parts) in enumerate(meas):
        tot, leftx = sum(parts), 0.0
        for v, col in zip(parts, cols):
            w = 100 * v / tot
            bx.barh(1 - r, w, left=leftx, height=0.56, color=col, edgecolor="white", linewidth=1.0, zorder=2)
            bx.text(leftx + w / 2, 1 - r, "%.0f%%" % w, ha="center", va="center", fontsize=6.7, color=S.INK if col == "#DCDCDC" else "white")
            leftx += w
    # Eq. (11) of the article: the parts of the budget in years at the pace of the outlook, which closes its own part in the
    # years between the two scenario years.
    pc, nq = A["pace"], A["nexus_inequality"]
    pace, leftx = pc["pace_per_year"], 0.0
    for v in meas[0][1]:
        w = 100 * v / sum(meas[0][1])
        bx.plot([leftx + 0.9, leftx + 0.9, leftx + w - 0.9, leftx + w - 0.9], [1.37, 1.43, 1.43, 1.37], color=S.INK2, lw=0.55,
                solid_capstyle="butt", solid_joinstyle="miter", zorder=2)
        bx.text(leftx + w / 2, 1.49, "%.0f" % (v / pace), ha="center", va="bottom", fontsize=6.7)
        leftx += w
    # Eq. (12) of the article, the nexus inequality: on the same scale of years, the years that remain until the target year
    # reach only a part of the budget, so that closing the gap by then requires a multiple of the pace of the outlook.
    target, bau = nq["target_year"], nq["scenarios"]["BAU"]
    w = 100 * bau["years_to_target"] / pc["time_to_close_years"]["BAU"]
    bx.plot([0.9, 0.9, w, w], [2.01, 2.08, 2.08, 2.01], color=S.INK, lw=0.9, solid_capstyle="butt", solid_joinstyle="miter", zorder=2)
    bx.text((0.9 + w) / 2, 2.14, "%d" % bau["years_to_target"], ha="center", va="bottom", fontsize=6.7, fontweight="bold")
    bx.text(w + 2.4, 2.20, "nexus inequality requires\n%.1f \u00d7 the pace of the outlook" % bau["required_pace_over_pace_of_outlook"],
            ha="left", va="center", fontsize=6.7, linespacing=1.2)
    bx.set_yticks([2.25, 1.62, 1, 0])
    bx.set_yticklabels(["Years to %d/%02d" % (target, (target + 1) % 100), "Years at the pace\nof the outlook"] + [m_[0] for m_ in meas],
                       fontsize=7.0)
    bx.set_xlim(0, 100)
    bx.set_ylim(-0.5, 2.5)
    bx.set_xticks([0, 25, 50, 75, 100])
    bx.set_xlabel("Share of the distance of BAU to the supply (%)", fontsize=7.0)
    bx.tick_params(axis="y", length=0)
    bx.spines["left"].set_visible(False)
    x = 106.0
    for col, txt, dx in ((cols[0], "outlook", 17.5), (cols[1], "efficiency levers", 27.5), (cols[2], "mix levers", 19.5), (cols[3], "remaining", 0)):
        swatch(ax0, x, 84.6, col, txt, size=6.7)
        x += dx

    label(ax0, 104.0, 73.6, "c", "Why the resource intensity of dietary energy changes")
    cy_, ch_ = 23.0, 42.0
    cx = S.axes_mm(fig, 128.0, cy_, 58.0, ch_)
    cx.patch.set_alpha(0)
    I = X["intensity"]["steps"]["BAU_to_S3"]
    ccol = {"structure": S.DEMAND, "efficiency": S.EFFIC, "mix": S.MIX}
    for r, (key, title) in enumerate(S.AGG):
        y = 4 - r
        neg = pos = 0.0
        for c in ("structure", "efficiency", "mix"):
            v = I[key]["by_class_pct"][c]
            if v < 0:
                cx.barh(y, v, left=neg, height=0.58, color=ccol[c], edgecolor="white", linewidth=0.8, zorder=2)
                neg += v
            elif v > 0:
                cx.barh(y, v, left=pos, height=0.58, color=ccol[c], edgecolor="white", linewidth=0.8, zorder=2)
                pos += v
        cx.text(neg - 0.9, y, "%s%%" % S.signed(I[key]["change_pct"]), ha="right", va="center", fontsize=6.8, fontweight="bold")
        yy = cy_ + ch_ * (y + 0.55) / 5.1
        S.disc(ax0, 124.2, yy, 2.2, ICON[key])
        ax0.text(120.8, yy, title, fontsize=7.0, ha="right", va="center")
    cx.axvline(0, color=S.INK, lw=0.6, zorder=3)
    cx.set_yticks([])
    cx.set_xlim(-47, 3)
    cx.set_xticks([-40, -30, -20, -10, 0])
    cx.set_ylim(-0.55, 4.55)
    cx.spines["left"].set_visible(False)
    S.grid(cx, "x")
    cx.set_xlabel("Change per unit of dietary energy, BAU to S3 (%)", fontsize=7.0)
    x = 106.0
    for col, txt, dx in ((ccol["structure"], "composition of the harvest", 39.0), (ccol["efficiency"], "efficiency links", 26.0), (ccol["mix"], "mix links", 0)):
        swatch(ax0, x, 8.0, col, txt, size=6.7)
        x += dx
    S.save(fig, "Figure_5")


FIGS = {"Figure_1": schematics.figure_1, "Figure_2": figure_2, "Figure_3": figure_3, "Figure_4": figure_4, "Figure_5": figure_5,
        "Graphical_Abstract": schematics.graphical_abstract}

if __name__ == "__main__":
    for name in (sys.argv[1:] or list(FIGS)):
        r = FIGS[name]()
        print("written", name, r if r else "")
