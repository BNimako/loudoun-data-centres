"""Figure 1: real data. Data-centre buildings in Loudoun County by year built,
over 2020 census tracts shaded by housing density, with build-up over time and
the county's revenue and exposure figures.

Sources: Loudoun County GIS, Land Use Existing Structures (as of 1 July 2025),
use code COM_DATA_CENTER; Loudoun County GIS, Census 2020 tracts (simplified);
Loudoun County, Data Centers, Tax Revenues and the County Budget.
"""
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
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
from matplotlib.collections import PatchCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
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

plt.rcParams.update({
    "font.family": SANS, "font.size": 6.5, "axes.linewidth": 0.5,
    "axes.edgecolor": "#333333", "xtick.labelsize": 6, "ytick.labelsize": 6,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2,
    "ytick.major.size": 2, "pdf.fonttype": 42, "legend.frameon": False,
})
INK, GREY = "#222222", "#8C8C8C"
PLUM, TEAL, NAVY, MUSTARD = "#9C3D7C", "#1F8A84", "#263E73", "#E39A2D"

D = RAW + "/"
tracts = json.load(open(D + "loudoun_tracts_2020.json"))
dcs = list(csv.DictReader(open(D + "loudoun_data_centres.csv")))
pts = np.array([[float(d["lon"]), float(d["lat"])] for d in dcs])
yrs = np.array([int(d["year_built"]) for d in dcs])

LAT0 = 39.1
KX = 111.32 * np.cos(np.radians(LAT0))
KY = 110.57


def area_km2(ring):
    r = np.array(ring)
    x, y = r[:, 0] * KX, r[:, 1] * KY
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


dens = np.array([t[2] / area_km2(t[3]) for t in tracts])
host = np.array([Path(np.array(t[3])).contains_points(pts).any() for t in tracts])
pop = np.array([t[1] for t in tracts])

W, H = 7.1, 3.55
fig = plt.figure(figsize=(W, H))

# ------------------------------------------------------------------ a  map (eastern Loudoun)
from shapely.geometry import Polygon as SPoly
from shapely.ops import unary_union
county = unary_union([SPoly(t[3]).buffer(0) for t in tracts]).buffer(0.0012).buffer(-0.0012)
if county.geom_type == "MultiPolygon":
    county = max(county.geoms, key=lambda g: g.area)
crd = np.array(county.exterior.coords)

axA = fig.add_axes([0.005, 0.135, 0.60, 0.80])
x0, x1, y0, y1 = -77.665, -77.315, 38.868, 39.128
axA.set_xlim(x0, x1); axA.set_ylim(y0, y1)
axA.set_aspect(1 / np.cos(np.radians(LAT0)))
axA.set_xticks([]); axA.set_yticks([])
for sp in axA.spines.values():
    sp.set_linewidth(0.5); sp.set_color("#777777")
axA.set_facecolor("#F1F1EF")

cmT = LinearSegmentedColormap.from_list("hu", ["#F9FAFC", "#DCE6F0", "#AFC4DA", "#6F8FB5"])
normT = Normalize(0, 1200)
pc = PatchCollection([Polygon(np.array(t[3]), closed=True) for t in tracts],
                     fc=cmT(normT(dens)), ec="white", lw=0.45, zorder=2)
axA.add_collection(pc)
axA.add_patch(Polygon(crd, closed=True, fc="none", ec="#3A3A3A", lw=0.9, zorder=4))
for t, h in zip(tracts, host):
    if h:
        axA.add_patch(Polygon(np.array(t[3]), closed=True, fc="none", ec=PLUM, lw=0.75, zorder=3))

cmY = LinearSegmentedColormap.from_list("yr", [NAVY, "#6B4C9A", PLUM, "#E8743B", "#F6C34A"])
normY = Normalize(1998, 2025)
unk = yrs == 1000
known = ~unk
axA.scatter(pts[unk, 0], pts[unk, 1], s=12, marker="o", fc="white", ec="#555555", lw=0.5, zorder=5)
srt = np.argsort(yrs[known])
axA.scatter(pts[known, 0][srt], pts[known, 1][srt], s=14, marker="o",
            c=cmY(normY(np.clip(yrs[known][srt], 1998, 2025))), ec="white", lw=0.35, zorder=6)

# context labels
axA.plot(-77.4565, 38.9531, marker="^", ms=4, color=INK, zorder=7, mec="white", mew=0.4)
axA.text(-77.4505, 38.9531, "Dulles Airport", fontsize=5.6, color=INK, va="center", ha="left", zorder=7)
for name, (lx, ly) in {"Leesburg": (-77.564, 39.118), "Ashburn": (-77.505, 39.058), "Sterling": (-77.372, 38.998),
                       "South Riding": (-77.512, 38.905), "Brambleton": (-77.545, 38.985)}.items():
    axA.text(lx, ly, name, fontsize=5.6, color="#4A4A4A", ha="center", va="center", zorder=7, style="italic")
axA.annotate("Data Center Alley", xy=(-77.452, 39.018), xytext=(-77.40, 39.085), fontsize=6.2, color=PLUM,
             fontweight="bold", ha="center", zorder=8,
             arrowprops=dict(arrowstyle="-", color=PLUM, lw=0.6, shrinkA=1, shrinkB=2))
axA.text(-77.36, 38.975, "FAIRFAX", fontsize=5.4, color="#8A8A8A", ha="center")
axA.text(-77.335, 39.115, "MARYLAND", fontsize=5.4, color="#8A8A8A", ha="right")
axA.text(-77.655, 38.876, "PRINCE WILLIAM", fontsize=5.4, color="#8A8A8A", ha="left")

# scale bar (5 km) and north arrow
sx, sy = -77.655, 38.893
d5 = 5 / KX
axA.add_patch(Rectangle((sx, sy), d5 / 2, 0.0028, fc=INK, ec=INK, lw=0.4, zorder=8))
axA.add_patch(Rectangle((sx + d5 / 2, sy), d5 / 2, 0.0028, fc="white", ec=INK, lw=0.4, zorder=8))
axA.text(sx, sy + 0.0065, "0", fontsize=5.2, ha="center", zorder=8)
axA.text(sx + d5, sy + 0.0065, "5 km", fontsize=5.2, ha="center", zorder=8)
axA.annotate("", xy=(-77.335, 39.07), xytext=(-77.335, 39.05),
             arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.7, mutation_scale=6), zorder=8)
axA.text(-77.335, 39.073, "N", fontsize=6, ha="center", va="bottom", fontweight="bold")

# inset: whole county with the zoom box
axI = fig.add_axes([0.415, 0.15, 0.095, 0.17], zorder=10)
axI.patch.set_alpha(0)
axI.add_patch(Polygon(crd, closed=True, fc="#E6E6E6", ec="#555555", lw=0.5))
axI.scatter(pts[:, 0], pts[:, 1], s=0.6, color=PLUM, lw=0)
axI.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=INK, lw=0.6))
axI.set_xlim(-77.98, -77.30); axI.set_ylim(38.83, 39.42)
axI.set_aspect(1 / np.cos(np.radians(LAT0)))
axI.axis("off")
axI.text(-77.64, 39.37, "Loudoun County", fontsize=5.0, color="#555555", ha="center", va="bottom")

# legends below the map
cax = fig.add_axes([0.03, 0.055, 0.16, 0.02])
sm = plt.cm.ScalarMappable(cmap=cmY, norm=normY)
cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=[2000, 2010, 2020])
cb.outline.set_linewidth(0.4); cb.ax.tick_params(labelsize=5.4, width=0.4, length=1.5, pad=1)
cax.set_title("Data-centre building, year built", fontsize=5.6, pad=2.5, loc="left")
fig.text(0.205, 0.065, "\u25CB  no year recorded", fontsize=5.4, color="#555555", va="center")
cax2 = fig.add_axes([0.34, 0.055, 0.14, 0.02])
sm2 = plt.cm.ScalarMappable(cmap=cmT, norm=normT)
cb2 = fig.colorbar(sm2, cax=cax2, orientation="horizontal", ticks=[0, 600, 1200])
cb2.outline.set_linewidth(0.4); cb2.ax.tick_params(labelsize=5.4, width=0.4, length=1.5, pad=1)
cax2.set_title("Housing units per km\u00b2, 2020 tracts", fontsize=5.6, pad=2.5, loc="left")
fig.text(0.505, 0.062, "\u25A1", fontsize=7.5, color=PLUM, va="center")
fig.text(0.52, 0.062, "tract with a\ndata centre", fontsize=5.4, color=PLUM, va="center", linespacing=1.1)

fig.text(0.012, 0.955, "a", fontsize=9, fontweight="bold")
fig.text(0.035, 0.955, "Data-centre buildings in eastern Loudoun County", fontsize=7, fontweight="bold", color=INK)

# ------------------------------------------------------------------ b  build-up over time
axB = fig.add_axes([0.685, 0.585, 0.30, 0.31])
years = np.arange(2000, 2026)
counts = np.array([(yrs == y).sum() for y in years])
cols = cmY(normY(years))
axB.bar(years, counts, width=0.78, color=cols, lw=0)
axB.set_xlim(1999.3, 2025.7)
axB.set_xticks([2000, 2005, 2010, 2015, 2020, 2025])
axB.set_ylabel("Buildings added per year", labelpad=1.5)
axB.spines[["top", "right"]].set_visible(False)
k = yrs[yrs > 1000]
recent = ((k >= 2019)).sum()
axB.text(2000.0, counts.max() * 0.98, f"{recent} of {len(k)} dated buildings\nwere added from 2019 to mid-2025",
         fontsize=5.8, color=PLUM, va="top", linespacing=1.25)
fig.text(0.635, 0.955, "b", fontsize=9, fontweight="bold")
fig.text(0.658, 0.955, "Build-up over time", fontsize=7, fontweight="bold", color=INK)

# ------------------------------------------------------------------ c  benefits and exposure
axC = fig.add_axes([0.685, 0.10, 0.30, 0.30])
share_res = pop[host].sum() / pop.sum() * 100
items = [("Share of commercial\nparcels used", 4, "#9E9E9E"),
         ("Share of general fund\nrevenue (FY2026)", 38, TEAL),
         ("Residents in a tract with\na data centre (2020)", share_res, PLUM)]
for i, (lab, v, c) in enumerate(items[::-1]):
    axC.barh(i, v, height=0.56, color=c, lw=0)
    axC.text(v + 1.2, i, f"{v:.0f}%" if i != 2 else f"{v:.0f}%", va="center", fontsize=6.2, color=c, fontweight="bold")
axC.set_yticks(range(3)); axC.set_yticklabels([it[0] for it in items[::-1]], fontsize=5.8, linespacing=1.1)
axC.set_xlim(0, 50); axC.set_xticks([0, 25, 50]); axC.set_xticklabels(["0", "25", "50%"])
axC.spines[["top", "right"]].set_visible(False)
axC.tick_params(axis="y", length=0, pad=2)
fig.text(0.635, 0.465, "c", fontsize=9, fontweight="bold")
fig.text(0.658, 0.465, "Who gains, who lives nearby", fontsize=7, fontweight="bold", color=INK)

fig.savefig(os.path.join(OUT, "fig1_map.pdf"))
fig.savefig(os.path.join(OUT, "fig1_map.png"), dpi=300)
print("share residents", round(share_res, 1), "host tracts", host.sum(), "pop", pop[host].sum())
