"""Figure 2: slim one-row framework. Thumbnails use real Loudoun geometry where
they show places, and plain pictograms elsewhere. No invented numbers."""
import json, csv
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "figures")
os.makedirs(OUT, exist_ok=True)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.textpath import TextPath
from matplotlib.patches import PathPatch, Polygon, Circle, Rectangle, FancyArrowPatch
from matplotlib.transforms import Affine2D
from matplotlib.path import Path

def pick_sans():
    """Liberation Sans (an Arial match) if installed, else Arial, else the matplotlib default."""
    for d in ["/usr/share/fonts/truetype/liberation/", "/usr/share/fonts/liberation/"]:
        for f in ["LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LiberationSans-Italic.ttf"]:
            if os.path.exists(d + f):
                fm.fontManager.addfont(d + f)
    for name in ["Liberation Sans", "Arial", "Helvetica"]:
        try:
            fm.findfont(name, fallback_to_default=False)
            return name
        except ValueError:
            pass
    return "DejaVu Sans"


SANS = pick_sans()

FA = fm.FontProperties(fname=os.path.join(ROOT, "fonts", "FontAwesome5Free-Solid-900.otf"))
plt.rcParams.update({"font.family": SANS, "font.size": 6.5, "pdf.fonttype": 42})
INK, GREY = "#222222", "#8C8C8C"
GREEN, BLUE, PLUM, MUSTARD, NAVY, TEAL = "#3B8E4E", "#2F6F9F", "#9C3D7C", "#E39A2D", "#263E73", "#1F8A84"
ICON = {"satellite": "", "graph": "", "scale": "", "bolt": "", "tint": "",
        "therm": "", "shield": "", "users": "", "home": "", "server": ""}

D = RAW + "/"
tracts = json.load(open(D + "loudoun_tracts_2020.json"))
pts = np.array([[float(d["lon"]), float(d["lat"])] for d in csv.DictReader(open(D + "loudoun_data_centres.csv"))])
host = np.array([Path(np.array(t[3])).contains_points(pts).any() for t in tracts])

W, H = 7.1, 2.05
fig = plt.figure(figsize=(W, H))
OV = fig.add_axes([0, 0, 1, 1], zorder=50)
OV.set_xlim(0, W); OV.set_ylim(0, H); OV.axis("off"); OV.patch.set_alpha(0)


def icon_in(key, xin, yin, size_pt, color):
    tp = TextPath((0, 0), ICON[key], size=size_pt / 72.0, prop=FA)
    bb = tp.get_extents()
    tr = Affine2D().translate(xin - (bb.x0 + bb.x1) / 2, yin - (bb.y0 + bb.y1) / 2)
    OV.add_patch(PathPatch(tr.transform_path(tp), fc=color, ec="none", lw=0, zorder=20))


stages = [
    ("1", "Map", GREEN, "satellite", "Date each site from imagery\nand county records"),
    ("2", "Link", BLUE, "graph", "Join sites to parcels, tracts,\nsubstations and water areas"),
    ("3", "Attribute", PLUM, "scale", "Estimate effects on homes,\ntaxes and air quality"),
    ("4", "Project", MUSTARD, "bolt", "Project grid and water stress\nunder growth and heat"),
    ("5", "Ledger", TEAL, "users", "Benefits and burdens\nby census tract"),
]
n = len(stages)
L, R = 0.02, 0.98
gap = 0.045
cw = (R - L - gap * (n - 1)) / n
tile_w = cw * 0.80
tile_h_in = tile_w * W
ty = 0.36
th = tile_h_in / H

xs = [L + i * (cw + gap) for i in range(n)]
EXT = (-77.62, -77.36, 38.89, 39.10)


def tile(i):
    x = xs[i] + (cw - tile_w) / 2
    ax = fig.add_axes([x, ty, tile_w, th])
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_linewidth(0.5); sp.set_color("#9A9A9A")
    return ax, x


for i, (num, name, col, ic, desc) in enumerate(stages):
    cx = xs[i] + cw / 2
    icon_in(ic, (cx - 0.05) * W, (ty + th + 0.085) * H, 8, col)
    fig.text(cx - 0.035, ty + th + 0.085, f"{num}  {name}", fontsize=7.5, fontweight="bold", color=col, va="center")
    fig.text(cx, ty - 0.05, desc, fontsize=6, color=INK, ha="center", va="top", linespacing=1.25)

# 1 Map: real data-centre points over real tracts
ax, _ = tile(0)
for t in tracts:
    ax.add_patch(Polygon(np.array(t[3]), closed=True, fc="#EEF1F4", ec="white", lw=0.3))
ax.scatter(pts[:, 0], pts[:, 1], s=3, color=GREEN, lw=0)
ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect(1.29)

# 2 Link: real tract adjacency graph for host tracts, linked to data centres
ax, _ = tile(1)
cent = np.array([np.mean(np.array(t[3])[:-1], axis=0) for t in tracts])
H_idx = np.where(host)[0]
for a in range(len(H_idx)):
    for b in range(a + 1, len(H_idx)):
        p, q = cent[H_idx[a]], cent[H_idx[b]]
        if np.hypot(*(p - q)) < 0.045:
            ax.plot(*zip(p, q), color=BLUE, lw=0.5, alpha=0.6)
sub = pts[::9]
for p in sub:
    k = H_idx[np.argmin(np.hypot(*(cent[H_idx] - p).T))]
    ax.plot(*zip(p, cent[k]), color="#B8B8B8", lw=0.35)
ax.scatter(cent[H_idx, 0], cent[H_idx, 1], s=10, color=BLUE, ec="white", lw=0.3, zorder=3)
ax.scatter(sub[:, 0], sub[:, 1], s=5, marker="s", color=PLUM, lw=0, zorder=4)
ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect(1.29)

# 3 Attribute: distance bands around a site, homes near and far
ax, x3 = tile(2)
ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_aspect("equal")
for r, a in [(0.85, 0.10), (0.55, 0.16), (0.28, 0.24)]:
    ax.add_patch(Circle((0, 0), r, fc=PLUM, alpha=a, ec=PLUM, lw=0.4))
ax.add_patch(Rectangle((-0.09, -0.09), 0.18, 0.18, fc=PLUM, ec="white", lw=0.5, zorder=3))
for (hx, hy) in [(0.38, 0.18), (-0.35, -0.3), (0.62, -0.45), (-0.7, 0.55), (0.1, 0.72)]:
    px = ax.transData.transform((hx, hy)) / fig.dpi
    icon_in("home", px[0], px[1], 6.5, "#555555")
ax.text(0.0, -0.94, "near  ↔  far", fontsize=5.4, color=PLUM, ha="center", va="bottom")

# 4 Project: power, water and heat
ax, x4 = tile(3)
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
for key, (u, v), c in [("bolt", (0.27, 0.62), MUSTARD), ("tint", (0.73, 0.62), BLUE), ("therm", (0.5, 0.27), "#C0392B")]:
    px = ax.transData.transform((u, v)) / fig.dpi
    icon_in(key, px[0], px[1], 14, c)

# 5 Ledger: real tracts, host tracts highlighted (where the ledger will be read)
ax, _ = tile(4)
for t, h in zip(tracts, host):
    ax.add_patch(Polygon(np.array(t[3]), closed=True, fc=("#E7C3DA" if h else "#D9EDEB"), ec="white", lw=0.3))
ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect(1.29)

# arrows between tiles
for i in range(n - 1):
    x_a = xs[i] + (cw + tile_w) / 2 + 0.006
    x_b = xs[i + 1] + (cw - tile_w) / 2 - 0.006
    yy = ty + th / 2
    fig.patches.append(FancyArrowPatch((x_a, yy), (x_b, yy), transform=fig.transFigure, figure=fig,
                                       arrowstyle="-|>", mutation_scale=7, lw=0.8, color="#9A9A9A"))

# trust layer band under stages 1 to 4
bx0 = xs[0] + (cw - tile_w) / 2
bx1 = xs[3] + (cw + tile_w) / 2
fig.patches.append(Rectangle((bx0, 0.03), bx1 - bx0, 0.085, transform=fig.transFigure, figure=fig,
                             fc="none", ec="#9A9A9A", lw=0.5))
icon_in("shield", (bx0 + 0.016) * W, 0.0725 * H, 7.5, INK)
fig.text(bx0 + 0.032, 0.0725, "Trust layer", fontsize=6.6, fontweight="bold", color=INK, va="center")
fig.text(bx0 + 0.11, 0.0725,
         "explanations tested on planted effects   •   placebo sites and random graphs   •   uncertainty bands",
         fontsize=6, color="#444444", va="center")

fig.savefig(os.path.join(OUT, "fig2_framework.pdf"))
fig.savefig(os.path.join(OUT, "fig2_framework.png"), dpi=300)
print("ok")
