"""ECO346 Lab Exam, Part II (Fall 2026, Section B) - Rubeem Afzal, FA24-BED-058
Q14, district change D1: domestic remittances beside foreign remittances.
Run from the repo root:  pip install -r requirements.txt  &&  python code/d1_domestic.py
All files are read straight from the course repository (no local copies).
"""
import io, os, urllib.request
import numpy as np, pandas as pd, geopandas as gpd, mapclassify as mc
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
os.makedirs("figures", exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"
GRAY = "#bdbdbd"
def show(*a): print(*a)
def read_map(path): return gpd.read_file(io.BytesIO(urllib.request.urlopen(B + path).read()))

# ------------------------------------------------------------ my numbers
reg = "FA24-BED-058"; N = int(reg[-3:])
FD = pd.read_csv(B + "geo/pslm2019_district_codes.csv").iloc[(N - 1) % 126]
show(f"[focus] N={N}: {FD.pslm_name} (dist_code {FD.dist_code}); district change: {({1: 'D1', 2: 'D2', 0: 'D3'})[N % 3]}")

# ============================================================ D1: domestic beside foreign remittances
hh = pd.read_csv(B + "pslm_hh_subset.csv")
def district_shares(col):
    d = hh.dropna(subset=[col])                             # missing values left out
    recv = (d[col] > 0).astype(int)
    out = pd.DataFrame({"share": (recv * d.hhweight).groupby(d.dist_code).sum()
                                 / d.hhweight.groupby(d.dist_code).sum() * 100,
                        "n_hh": d.groupby("dist_code").size()})
    show(f"[D1] {col}: {len(hh) - len(d)} missing households left out, {len(out)} districts")
    return out.reset_index()

pak = read_map("geo/pak_districts_pslm2019.gpkg")
CRS = "+proj=aea +lat_1=24 +lat_2=36 +lat_0=30 +lon_0=69 +datum=WGS84 +units=m"
CRS_TXT = "Albers equal-area conic (lat1 24, lat2 36, lon0 69)"
PAL = ["#eff3ff", "#c6dbef", "#6baed6", "#2171b5", "#08306b"]

res, maps = {}, {}
for name, col in [("foreign", "hh_inc_remit_for"), ("domestic", "hh_inc_remit_dom")]:
    s = district_shares(col)
    fj = mc.FisherJenks(s.share, k=5)
    s["fj"] = np.searchsorted(fj.bins, s.share, side="left") + 1      # classes 1..5
    f = s[s.dist_code == FD.dist_code].iloc[0]
    show(f"[D1] {name}: Fisher-Jenks upper breaks {np.round(fj.bins, 2)}, class counts {fj.counts.tolist()}")
    show(f"[D1] {name}: districts at exactly zero {(s.share == 0).sum()}, under 50 households {(s.n_hh < 50).sum()}")
    show(f"[D1] {name}: {FD.pslm_name} share {f.share:.2f}%, households {int(f.n_hh)}, class {int(f.fj)}, rank {(s.share > f.share).sum() + 1}")
    res[name] = s; maps[name] = (pak.merge(s, on="dist_code", how="left").to_crs(CRS), fj)

both = res["foreign"].merge(res["domestic"], on="dist_code", suffixes=("_foreign", "_domestic"))
both = both.merge(pak[["dist_code", "district", "pslm_prov"]], on="dist_code")
show("[D1] districts where domestic share > foreign share:", (both.share_domestic > both.share_foreign).sum())
zeros = both.groupby("pslm_prov")[["share_foreign", "share_domestic"]].agg(lambda x: (x == 0).sum())
show("[D1] zero districts by province (1 KP, 2 Punjab, 3 Sindh, 4 Balochistan):\n", zeros.to_string())
both.round(2).to_csv("figures/d1_district_shares.csv", index=False)

fig, axes = plt.subplots(1, 2, figsize=(16, 9.6), layout="constrained")
for ax, name in zip(axes, ["foreign", "domestic"]):
    p, fj = maps[name]
    gone = p[p.share.isna()]
    gone.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.3)
    p[p.share.notna()].plot(ax=ax, column="fj", cmap=ListedColormap(PAL), vmin=1, vmax=5, edgecolor="#9a9a9a", linewidth=0.2)
    p[p.n_hh < 50].plot(ax=ax, facecolor="none", edgecolor="#d7301f", hatch="////", linewidth=0.5)
    for _, u in gone.iterrows():
        c = u.geometry.representative_point()
        big = u.district in ("Gilgit-Baltistan", "Azad Jammu and Kashmir")
        ax.text(c.x, c.y, "not surveyed" if big else "not\nsurveyed", fontsize=6.5 if big else 4.5, ha="center", va="center", linespacing=0.9)
    f = p[p.dist_code == FD.dist_code]
    f.plot(ax=ax, facecolor="none", edgecolor="black", linewidth=1.1)
    c = f.geometry.representative_point().iloc[0]
    ax.annotate(f"Narowal {f.share.iloc[0]:.2f}%", (c.x, c.y), xytext=(28, -38), textcoords="offset points",
                fontsize=9, arrowprops=dict(arrowstyle="-", lw=0.7))
    b = [res[name].share.min()] + list(fj.bins)
    h = [Patch(facecolor=PAL[i], edgecolor="#9a9a9a", label=f"{b[i]:.2f} to {b[i+1]:.2f} ({fj.counts[i]} districts)") for i in range(5)]
    h += [Patch(facecolor=GRAY, label="Not surveyed (7 units)"),
          Patch(facecolor="white", edgecolor="#d7301f", hatch="////", label="Fewer than 50 households")]
    ax.legend(handles=h, title=f"% of households receiving {name} remittances", loc="upper center",
              bbox_to_anchor=(0.5, 0.02), ncol=2, fontsize=8, title_fontsize=9, frameon=False)
    ax.set_title(f"{name.capitalize()} remittances ({(res[name].share == 0).sum()} districts at exactly zero)", fontsize=11)
    ax.axis("off")
fig.suptitle("Households receiving remittances, %, 2019-20, five Fisher-Jenks classes. The class limits differ between the maps, so compare the legends, not the colors.\n"
             f"Source: PSLM 2019-20 household survey. Projection: {CRS_TXT}", fontsize=10)
fig.savefig("figures/d1_foreign_vs_domestic.svg", bbox_inches="tight"); plt.close(fig)
