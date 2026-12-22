"""ECO346 Lab Exam, Part II (Fall 2026, Section B) - Rubeem Afzal, FA24-BED-058
Q13, world change W2: 2023 remittances in Robinson beside Equal Earth.
Run from the repo root:  pip install -r requirements.txt  &&  python code/w2_robinson.py
All files are read straight from the course repository (no local copies).
"""
import io, os, urllib.request
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Patch

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
R = B + "external/wb_remittances_raw/"
REM = R + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
META = R + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
os.makedirs("figures", exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"
GRAY = "#bdbdbd"
def show(*a): print(*a)
def read_map(path): return gpd.read_file(io.BytesIO(urllib.request.urlopen(B + path).read()))

# ------------------------------------------------------------ my numbers
reg = "FA24-BED-058"; N = int(reg[-3:])
FC = pd.read_csv(B + "countries.csv").iloc[(N - 1) % 217]
show(f"[focus] N={N}: {FC.country} ({FC.iso3}); world change: {'W1' if N % 2 else 'W2'}")

# ============================================================ W2: Robinson beside Equal Earth
raw = pd.read_csv(REM, skiprows=4)                          # 4 lines of notes above the header
v23 = raw[["Country Code", "2023"]].rename(columns={"2023": "remit"})
meta = pd.read_csv(META)
econ = meta.loc[meta.Region.notna(), "Country Code"]        # aggregates have no Region
v23 = v23[v23["Country Code"].isin(econ) & v23.remit.notna()]

world = read_map("geo/world_ne110.gpkg")
world["KEY"] = world.ISO_A3_EH.where(world.ADMIN != "Kosovo", "XKX")   # best key, Kosovo recoded
j = world.merge(v23, left_on="KEY", right_on="Country Code", how="left")
j = j[j.ADMIN != "Antarctica"].reset_index(drop=True)
show("[W2] map units with a 2023 value:", j.remit.notna().sum())

EE, ROB = "EPSG:8857", "ESRI:54030"
area = pd.DataFrame({"Equal Earth": j.to_crs(EE).area, "Robinson": j.to_crs(ROB).area})
shares = area.groupby(j.CONTINENT).sum() / area.sum() * 100
shares["Difference"] = shares["Robinson"] - shares["Equal Earth"]
show("[W2] continent share of area (%), Antarctica excluded:\n", shares.round(1).to_string())
shares.round(2).to_csv("figures/w2_area_shares.csv")
area["ratio"] = area["Robinson"] / area["Equal Earth"]
for iso in [FC.iso3, "PAK", "COD", "RUS", "GRL"]:
    show(f"[W2] area in Robinson / area in Equal Earth, {iso}: {area.ratio[j.KEY == iso].iloc[0]:.2f}")

vmax = j.remit.quantile(0.95)                               # same limits as Assignment 3
fig, axes = plt.subplots(1, 2, figsize=(16, 5.6), layout="constrained")
for ax, crs, nm in zip(axes, [EE, ROB], ["Equal Earth (EPSG:8857), equal-area", "Robinson (ESRI:54030), compromise"]):
    p = j.to_crs(crs)
    p[p.remit.isna()].plot(ax=ax, color=GRAY, linewidth=0.2, edgecolor="white")
    p[p.remit.notna()].plot(ax=ax, column="remit", cmap="YlGnBu", vmin=0, vmax=vmax, linewidth=0.2, edgecolor="white")
    f = p[p.KEY == FC.iso3]
    f.plot(ax=ax, facecolor="none", edgecolor="#d7301f", linewidth=1.2)
    sh = shares["Equal Earth" if crs == EE else "Robinson"]
    ax.set_title(f"{nm}\nAfrica {sh['Africa']:.1f}% of area, Europe {sh['Europe']:.1f}%", fontsize=10)
    ax.axis("off")
axes[0].legend(handles=[Patch(facecolor=GRAY, label="No data"),
                        Patch(facecolor="none", edgecolor="#d7301f", label="Egypt (focus country)")],
               loc="lower left", frameon=False, fontsize=8)
sm = plt.cm.ScalarMappable(norm=Normalize(0, vmax), cmap="YlGnBu")
fig.colorbar(sm, ax=axes, orientation="horizontal", shrink=0.4, pad=0.03, extend="max", label="% of GDP (same scale on both maps)")
fig.suptitle("Personal remittances received, % of GDP, 2023. Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS). Antarctica left out", fontsize=11)
fig.savefig("figures/w2_equal_earth_vs_robinson.svg", bbox_inches="tight"); plt.close(fig)
