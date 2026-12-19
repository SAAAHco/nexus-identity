"""Shared style of all figures of the article and of the supplementary material.

Colors. Every color has one job, and the categorical sets were checked with the palette validator of the data visualization
method used for the figures (lightness band, chroma floor, separation under simulated protanopia and deuteranopia, separation
under normal vision, contrast against white). Results of the validator for a white surface:

  classes of links   demand, efficiency, mix             #D55E00 #0072B2 #009E73    all pairs pass
  crops              corn, sorghum, wheat, rice, soy      #E69F00 #CC79A7 #6A4CE2 #56B4E9 #882255   all pairs pass
  branches           pumping, field operations, fertilizer #882255 #E69F00 #6A4CE2    all pairs pass
  water sources      groundwater, surface water           #0072B2 #56B4E9            adjacent pass
  energy carriers    electricity, natural gas, oil        #F2A600 #6A4CE2 #EC4647    adjacent pass
  generation         coal, gas, nuclear, hydro, wind, solar #882255 #6A4CE2 #CC79A7 #0072B2 #00B894 #E69F00   adjacent pass
  scenarios          BAU, S1, S2, S3 (ordered)            #B3B3B3 #8A8A8A #5C5C5C #2E2E2E   ordinal ramp passes
  nutrients          N, P2O5, K2O (ordered)               #3F2A9E #6A4CE2 #A898F0   ordinal ramp passes

The light fills (amber, sky blue, aqua) lie below a contrast of 3:1 against white; every chart that uses them prints the values
or the names next to the marks, so that no reading depends on the fill alone. Text is always set in the ink colors below.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import colors as mcolors  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, PathPatch, Polygon, Rectangle, Wedge  # noqa: E402
from matplotlib.path import Path  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "figures")
FIG_SI = os.path.join(FIG, "supplementary")

FULL = 7.48                 # width of a full-page figure in inches (190 mm)
INK, INK2, GRID, AXIS = "#191919", "#555555", "#E3E3E3", "#9A9A9A"
DEMAND, EFFIC, MIX, CONST, NODE = "#D55E00", "#0072B2", "#009E73", "#8C8C8C", "#222222"
CLASS = {"demand": DEMAND, "efficiency": EFFIC, "mix": MIX, "fixed": CONST}
CROP = {"Corn": "#E69F00", "Sorghum": "#CC79A7", "Wheat": "#6A4CE2", "Rice": "#56B4E9", "Soybeans": "#882255"}
BRANCH = {"pumping": "#882255", "field operations": "#E69F00", "fertilizer": "#6A4CE2"}
NUTRIENT = {"N": "#3F2A9E", "P": "#6A4CE2", "K": "#A898F0"}
SOURCE = {"groundwater": "#0072B2", "surface": "#56B4E9"}
CARRIER = {"electricity": "#F2A600", "gas": "#6A4CE2", "oil": "#EC4647"}
GENERATION = {"coal": "#882255", "gas": "#6A4CE2", "nuclear": "#CC79A7", "hydro": "#0072B2", "wind": "#00B894", "solar": "#E69F00",
              "other": "#B9B9B9"}
SCEN = {"BAU": "#B3B3B3", "S1": "#8A8A8A", "S2": "#5C5C5C", "S3": "#2E2E2E"}
NEUTRAL = "#7A7A7A"
LAB = ["BAU", "S1", "S2", "S3"]
LEVERS = ["Population", "Use per person", "Sourcing", "Land per ton", "Water per hectare", "Nitrogen rate", "Water source mix",
          "Generation mix"]
LEVER_CLASS = {"Population": "demand", "Use per person": "demand", "Sourcing": "demand", "Land per ton": "efficiency",
               "Water per hectare": "efficiency", "Nitrogen rate": "efficiency", "Water source mix": "mix", "Generation mix": "mix"}
AGG = [("land", "Land"), ("water", "Water"), ("groundwater", "Groundwater"), ("energy", "Energy"), ("carbon", "Carbon")]
MINUS = "\u2212"

# one hue for magnitude; two opposite hues around a neutral midpoint for signed values
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#F4F8FC", "#CCE3FD", "#84B9F3", "#338CED", "#1757AC", "#0E3D7E"])
DIV = LinearSegmentedColormap.from_list("div_blue_orange", ["#0E4C8A", "#0072B2", "#8DBBDD", "#EFEFEF", "#EBAE85", "#D55E00", "#9A4300"])

plt.rcParams.update({
    "font.family": "Arial", "font.size": 7.5, "mathtext.default": "regular", "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.linewidth": 0.6, "axes.edgecolor": AXIS, "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 8, "axes.labelsize": 7.5, "xtick.labelsize": 7,
    "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False, "hatch.linewidth": 0.5, "figure.dpi": 100})


def signed(x, d=1):
    """A signed number with a true minus sign."""
    s = ("%+." + str(d) + "f") % x
    if float(s) == 0:
        return ("%." + str(d) + "f") % 0.0
    return s.replace("-", MINUS)


def fmt(x, d=1):
    return (("%." + str(d) + "f") % x).replace("-", MINUS)


def save(fig, name, folder=FIG, dpi=600, pdf=True, quality=95):
    knock_all(fig)
    os.makedirs(folder, exist_ok=True)
    if pdf:
        fig.savefig(os.path.join(folder, name + ".pdf"))
    fig.savefig(os.path.join(folder, name + ".jpg"), dpi=dpi, pil_kwargs={"quality": quality})
    plt.close(fig)


def panel(ax, letter, title="", x=0.0, y=1.03, size=8):
    """Panel label in the form '(a) Title', left-aligned above the axes."""
    ax.text(x, y, "(%s)" % letter, transform=ax.transAxes, ha="left", va="bottom", fontsize=size, fontweight="bold", color=INK)
    if title:
        ax.text(x, y, "       " + title, transform=ax.transAxes, ha="left", va="bottom", fontsize=size, color=INK)


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.has_grid = True


def knock(ax, pad=0.12):
    """A white ground under every dark label of an axes, so that no grid line runs through a label."""
    for t in list(ax.texts):
        if t.get_bbox_patch() is None and t.get_text().strip() and tuple(mcolors.to_rgb(t.get_color())) != (1.0, 1.0, 1.0):
            t.set_bbox(dict(boxstyle="square,pad=%s" % pad, fc="white", ec="none"))


def knock_all(fig):
    """knock() for every axes of the figure that has grid lines; an axes with the attribute keep_labels is left as it is."""
    for ax in fig.axes:
        if getattr(ax, "has_grid", False) and not getattr(ax, "keep_labels", False):
            knock(ax)


def bare(ax):
    """Axes used as a drawing surface."""
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def box(ax, x, y, w, h, text="", fc="white", ec=INK2, lw=0.9, size=7, color=INK, weight="normal", round_=0.8, va="center", pad=0.0,
        align="center", ls="-"):
    """A rounded box centered on (x, y) with centered text."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=%s" % round_, fc=fc, ec=ec, lw=lw, ls=ls))
    if text:
        tx = x if align == "center" else x - w / 2 + pad
        ax.text(tx, y, text, ha=align, va=va, fontsize=size, color=color, fontweight=weight, linespacing=1.25)


def arrow(ax, x0, y0, x1, y1, color="#444444", lw=0.8, scale=7, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=lw, color=color, shrinkA=0, shrinkB=0, mutation_scale=scale, ls=ls))


def ribbon(ax, x0, x1, y0b, y0t, y1b, y1t, color, alpha=0.6):
    """A flow between two vertical node faces, drawn as a band with smooth edges."""
    xm = 0.5 * (x0 + x1)
    verts = [(x0, y0b), (xm, y0b), (xm, y1b), (x1, y1b), (x1, y1t), (xm, y1t), (xm, y0t), (x0, y0t), (x0, y0b)]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="none", alpha=alpha, lw=0))


def flows(ax, left, right, value, color_left, x0=0.0, x1=1.0, node_w=0.035, gap=0.018, left_label=None, right_label=None, size=7,
          right_color=None, min_label=0.0, alpha=0.6):
    """Two-column flow diagram. left, right: ordered node names; value[(l, r)]: flow. Heights are shares of the total.

    Returns the vertical extent of every node, {"left": {name: (bottom, top)}, "right": {...}}.
    """
    tot = float(sum(value.values()))
    lsum = {l: sum(value.get((l, r), 0.0) for r in right) / tot for l in left}
    rsum = {r: sum(value.get((l, r), 0.0) for l in left) / tot for r in right}
    span_l = 1.0 + gap * (len(left) - 1)
    span_r = 1.0 + gap * (len(right) - 1)
    span = max(span_l, span_r)
    pos = {"left": {}, "right": {}}
    y = span - (span - span_l) / 2
    for l in left:
        pos["left"][l] = (y - lsum[l], y)
        y -= lsum[l] + gap
    y = span - (span - span_r) / 2
    for r in right:
        pos["right"][r] = (y - rsum[r], y)
        y -= rsum[r] + gap
    used_l = {l: pos["left"][l][1] for l in left}
    used_r = {r: pos["right"][r][1] for r in right}
    for l in left:
        for r in right:
            v = value.get((l, r), 0.0) / tot
            if v <= 0:
                continue
            ribbon(ax, x0 + node_w, x1 - node_w, used_l[l] - v, used_l[l], used_r[r] - v, used_r[r], color_left[l], alpha=alpha)
            used_l[l] -= v
            used_r[r] -= v
    for l in left:
        b, t = pos["left"][l]
        ax.add_patch(plt.Rectangle((x0, b), node_w, t - b, fc=color_left[l], ec="none"))
        if lsum[l] >= min_label:
            ax.text(x0 - 0.012, 0.5 * (b + t), (left_label or (lambda n, s: "%s  %.0f%%" % (n, 100 * s)))(l, lsum[l]), ha="right", va="center",
                    fontsize=size)
    for r in right:
        b, t = pos["right"][r]
        ax.add_patch(plt.Rectangle((x1 - node_w, b), node_w, t - b, fc=(right_color or {}).get(r, NEUTRAL), ec="none"))
        if rsum[r] >= min_label:
            ax.text(x1 + 0.012, 0.5 * (b + t), (right_label or (lambda n, s: "%s  %.0f%%" % (n, 100 * s)))(r, rsum[r]), ha="left", va="center",
                    fontsize=size)
    ax.set_ylim(-0.01, span + 0.01)
    return pos, lsum, rsum


# ------------------------------------------------------------------------------------------------ drawing in millimeters
# The schematic figures are drawn on a canvas whose coordinates are millimeters, so that every distance is set explicitly.
MM = 1 / 25.4
PT = 72 / 25.4                      # points per millimeter
TINT = {"demand": "#FBE6D8", "efficiency": "#DAE9F5", "mix": "#D8EFE7", "fixed": "#EDEDED", "outlook": "#EEEEEE"}
PAPER = "#F5F4F1"                   # quiet ground for bands and capsules


def canvas(w_mm, h_mm):
    """A figure whose data coordinates are millimeters from the lower left corner."""
    fig = plt.figure(figsize=(w_mm * MM, h_mm * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_mm)
    ax.set_ylim(0, h_mm)
    ax.axis("off")
    return fig, ax


def axes_mm(fig, x, y, w, h):
    """Axes placed by millimeters on a figure made with canvas()."""
    W, H = fig.get_figwidth() / MM, fig.get_figheight() / MM
    return fig.add_axes([x / W, y / H, w / W, h / H])


def pill(ax, x, y, w, h, text="", fc=NODE, tc="white", size=7, weight="bold", ec="none", lw=0, z=4, style="normal"):
    """A stadium of total width w and height h centered on (x, y)."""
    ax.add_patch(FancyBboxPatch((x - w / 2 + h / 2, y), w - h, 0, boxstyle="round,pad=%s,rounding_size=%s" % (h / 2, h / 2), fc=fc, ec=ec, lw=lw,
                                zorder=z))
    if text:
        ax.text(x, y, text, ha="center", va="center", fontsize=size, color=tc, fontweight=weight, zorder=z + 1, style=style)


def card(ax, x0, y0, w, h, fc="white", ec="#C9C9C9", lw=0.7, r=1.6, z=1):
    """A rounded rectangle given by its lower left corner."""
    ax.add_patch(FancyBboxPatch((x0 + r, y0 + r), w - 2 * r, h - 2 * r, boxstyle="round,pad=%s,rounding_size=%s" % (r, r), fc=fc, ec=ec, lw=lw, zorder=z))


def route(ax, pts, r=2.4, color="#3A3A3A", lw=1.4, z=2, ls="-"):
    """A line through pts whose corners are rounded with radius r."""
    def toward(a, b, d):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        d = min(d, length / 2)
        return (a[0] + (b[0] - a[0]) * d / length, a[1] + (b[1] - a[1]) * d / length)

    verts, codes = [pts[0]], [Path.MOVETO]
    for i in range(1, len(pts) - 1):
        verts += [toward(pts[i], pts[i - 1], r), pts[i], toward(pts[i], pts[i + 1], r)]
        codes += [Path.LINETO, Path.CURVE3, Path.CURVE3]
    verts.append(pts[-1])
    codes.append(Path.LINETO)
    ax.add_patch(PathPatch(Path(verts, codes), fc="none", ec=color, lw=lw, capstyle="butt", joinstyle="round", zorder=z, ls=ls))


def head(ax, x, y, direction, size=1.7, color="#3A3A3A", z=3):
    """A filled arrowhead with its tip at (x, y); direction is 'r', 'l', 'u' or 'd'."""
    dx, dy = {"r": (1, 0), "l": (-1, 0), "u": (0, 1), "d": (0, -1)}[direction]
    px, py = -dy, dx
    pts = [(x, y), (x - dx * size + px * size * 0.52, y - dy * size + py * size * 0.52),
           (x - dx * size - px * size * 0.52, y - dy * size - py * size * 0.52)]
    ax.add_patch(Polygon(pts, closed=True, fc=color, ec="none", zorder=z))


_DROP = [(0, 1.0), (0.10, 0.62), (0.66, 0.12), (0.66, -0.32), (0.66, -0.70), (0.36, -0.98), (0, -0.98), (-0.36, -0.98), (-0.66, -0.70),
         (-0.66, -0.32), (-0.66, 0.12), (-0.10, 0.62), (0, 1.0)]
_BOLT = [(0.24, 1.0), (-0.62, -0.10), (-0.06, -0.10), (-0.30, -1.0), (0.62, 0.16), (0.06, 0.16)]


def icon(ax, kind, x, y, s, color="white", bg=NODE, z=6):
    """A flat pictogram drawn from simple shapes inside the square of half-width s around (x, y).

    kinds: people, crop, land, water, groundwater, energy, carbon, food, tool
    """
    k = PT * s                                   # points per icon unit

    def add(p):
        p.set_zorder(z)
        ax.add_patch(p)

    def at(pts):
        return [(x + s * a, y + s * b) for a, b in pts]

    def poly(pts, c=color):
        add(Polygon(at(pts), closed=True, fc=c, ec="none"))

    def circ(cx, cy, r, c=color):
        add(Circle((x + s * cx, y + s * cy), s * r, fc=c, ec="none"))

    def line(pts, w, c=color, cap="round"):
        ax.plot([x + s * a for a, _ in pts], [y + s * b for _, b in pts], color=c, lw=w * k, solid_capstyle=cap, zorder=z)

    def bez(verts, c=color):
        add(PathPatch(Path(at(verts), [Path.MOVETO] + [Path.CURVE4] * (len(verts) - 1)), fc=c, ec="none"))

    if kind == "water":
        bez(_DROP)
    elif kind == "energy":
        poly(_BOLT)
    elif kind == "crop":
        line([(0, -0.98), (0, 0.5)], 0.11)
        for h in (-0.34, 0.08, 0.50):
            for sg in (-1, 1):
                add(Ellipse((x + s * sg * 0.31, y + s * h), s * 0.32, s * 0.60, angle=-sg * 32, fc=color, ec="none"))
        add(Ellipse((x, y + s * 0.82), s * 0.30, s * 0.54, fc=color, ec="none"))
    elif kind == "land":
        poly([(-1.0, -0.56), (0.40, -0.56), (1.0, 0.56), (-0.40, 0.56)])
        for f in (0.26, 0.5, 0.74):
            x0 = -1.0 + 1.40 * f
            line([(x0 + 0.05, -0.47), (x0 + 0.55, 0.47)], 0.085, c=bg, cap="butt")
    elif kind == "groundwater":
        line([(-0.92, 0.36), (0.92, 0.36)], 0.15)
        bez([(a * 0.62, b * 0.62 - 0.36) for a, b in _DROP])
        line([(-0.92, -0.66), (-0.56, -0.66)], 0.10)
        line([(0.56, -0.66), (0.92, -0.66)], 0.10)
        line([(0, 0.36), (0, 0.74)], 0.13, cap="butt")
        poly([(0, 1.02), (-0.24, 0.68), (0.24, 0.68)])
    elif kind == "carbon":
        circ(-0.46, -0.14, 0.40)
        circ(0.02, 0.18, 0.54)
        circ(0.52, -0.10, 0.38)
        add(FancyBboxPatch((x - s * 0.62, y - s * 0.33), s * 1.30, s * 0.0, boxstyle="round,pad=%s,rounding_size=%s" % (s * 0.21, s * 0.21),
                           fc=color, ec="none"))
        ax.text(x + s * 0.03, y - s * 0.10, "CO$_2$", ha="center", va="center", fontsize=k * 0.50, color=bg, fontweight="bold", zorder=z + 1)
    elif kind == "people":
        circ(0, 0.50, 0.35)
        v = [(-0.76, -0.90), (-0.76, -0.18), (-0.42, 0.04), (0, 0.04), (0.42, 0.04), (0.76, -0.18), (0.76, -0.90), (-0.76, -0.90)]
        add(PathPatch(Path(at(v), [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]),
                      fc=color, ec="none"))
    elif kind == "food":
        add(Wedge((x, y + s * 0.02), s * 0.86, 180, 360, fc=color, ec="none"))
        add(Rectangle((x - s * 0.98, y + s * 0.02), s * 1.96, s * 0.15, fc=color, ec="none"))
        add(Rectangle((x - s * 0.34, y - s * 0.98), s * 0.68, s * 0.14, fc=color, ec="none"))
        for cx_, cy_ in ((-0.44, 0.48), (0.0, 0.62), (0.44, 0.48)):
            circ(cx_, cy_, 0.14)
    elif kind == "tool":
        add(FancyBboxPatch((x - s * 0.86, y - s * 0.62), s * 1.72, s * 1.24, boxstyle="round,pad=%s,rounding_size=%s" % (s * 0.12, s * 0.16),
                           fc="none", ec=color, lw=0.11 * k))
        line([(-0.98, 0.42), (0.98, 0.42)], 0.11, cap="butt")
        for i, hh in enumerate((0.34, 0.66, 0.48, 0.20)):
            add(Rectangle((x + s * (-0.66 + i * 0.37), y - s * 0.52), s * 0.24, s * hh, fc=color, ec="none"))
    else:
        raise KeyError(kind)


def disc(ax, x, y, r, kind=None, fc=NODE, ic="white", z=5):
    """A filled circle with a pictogram, the mark of a resource."""
    ax.add_patch(Circle((x, y), r, fc=fc, ec="none", zorder=z))
    if kind:
        icon(ax, kind, x, y, r * 0.58, color=ic, bg=fc, z=z + 1)
