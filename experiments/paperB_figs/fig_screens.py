"""Annotated SUMO screenshots for Paper B (full networks + one panel per intersection)."""
import json, sys, shutil
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from style import plt, NAVY, BLUE, MID, LIGHT, PALE, INK, GREY, OUT
import matplotlib.image as mpimg
sys.path.insert(0, "/mnt/project-files/bi-level-ina/sumo")
from bilina.strategies import LIB_NAMES as LIB
from matplotlib.patches import Patch, FancyBboxPatch

RAW = "/mnt/project-files/bi-level-ina/paperB/figures/" + __import__("os").environ.get("RAWDIR", "raw") + "/"
FIG = "/mnt/project-files/bi-level-ina/paperB/figures/"
RED = "#c81e1e"
APP = ["A1 (N)", "A2 (E)", "A3 (S)", "A4 (W)"]


def legend(ax, loc="lower right", broken=True, ncol=1):
    h = [Patch(color="#78afe6", label="moving vehicle"), Patch(color=NAVY, label="stopped vehicle (< 0.5 m/s)")]
    if broken:
        h.append(Patch(color=RED, label="blocked vehicle (incident)"))
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, 0.0), frameon=False, fontsize=8, ncol=ncol)


def tag(ax, x, y, s, fs=9, fc="white", ec=BLUE, c=NAVY, w="bold"):
    ax.text(x, y, s, ha="center", va="center", fontsize=fs, color=c, weight=w,
            bbox=dict(boxstyle="round,pad=0.25", fc=fc, ec=ec, lw=0.8))


def full(prefix, t, crop, J, ends, title, out, comm, broken):
    img = mpimg.imread(f"{RAW}{prefix}_t{t}.png")
    x0, x1, y0, y1 = crop
    fig, ax = plt.subplots(figsize=(7.2, 7.2 * (y1 - y0) / (x1 - x0) + 0.35))
    ax.imshow(img[y0:y1, x0:x1]); ax.axis("off")
    for j, (x, y) in J.items():
        tag(ax, x - x0 + 34, y - y0 - 30, j, fs=9, fc=PALE)
    for e, (x, y) in ends.items():
        tag(ax, x - x0, y - y0, e, fs=7, fc="white", ec=LIGHT, c=BLUE, w="normal")
    for a, b in comm:
        (xa, ya), (xb, yb) = J[a], J[b]
        ax.annotate("", xy=(xb - x0, yb - y0 + (14 if ya == yb else 0)), xytext=(xa - x0, ya - y0 + (14 if ya == yb else 0)),
                    arrowprops=dict(arrowstyle="<->", color=MID, lw=1.0, ls="--", shrinkA=12, shrinkB=12))
    ax.text(0, -8, title, fontsize=9, color=INK, va="bottom")
    legend(ax, broken=broken, loc="lower left", ncol=3)
    fig.savefig(FIG + out, bbox_inches="tight", dpi=250); plt.close(fig)


def zooms(prefix, ts, Js, nb, info, out, ncols, scen, broken=True):
    rows = (len(Js) + ncols - 1) // ncols
    fig, axs = plt.subplots(rows, ncols, figsize=(3.6 * ncols, 2.35 * rows + 0.4))
    axs = axs.ravel() if hasattr(axs, "ravel") else [axs]
    for k, (t, J) in enumerate(zip(ts, Js)):
        ax = axs[k]
        img = mpimg.imread(f"{RAW}{prefix}_t{t}.png")
        ax.imshow(img[100:900, 300:1500]); ax.axis("off")   # centre crop, junction at (600, 400)
        q = info[f"{RAW}{prefix}_t{t}.png"]["queues"][J]
        pos = [(470, 60), (1100, 330), (720, 760), (130, 480)]
        for a in range(4):
            tag(ax, *pos[a], f"{APP[a]}  q={q[a]}", fs=6.5)
        n = nb[J]
        nbs = ", ".join(v for v in (n["N"], n["E"], n["S"], n["W"]) if v.startswith("J"))
        r = info[f"{RAW}{prefix}_t{t}.png"]["responses"].get(J)
        resp = "" if not r else ("   response: ACT90 (default)" if r[1] < 0 else f"   response: {LIB[r[2]]} (antibody {r[1]})")
        ax.set_title(f"({chr(97 + k)}) agent {J}   neighbours: {nbs}{resp}", fontsize=7.5, color=INK, loc="left")
        ax.annotate("stop line /\nsignal head", xy=(555, 410), xytext=(230, 650), fontsize=6, color=BLUE,
                    arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.7))
    for ax in axs[len(Js):]:
        ax.axis("off")
    fig.text(0.01, 0.005, f"{scen}; q = longest lane queue on the approach (veh, 52 = 400-m lane full)",
             fontsize=7, color=GREY)
    h = [Patch(color="#78afe6", label="moving"), Patch(color=NAVY, label="stopped"), Patch(color=RED, label="blocked")][:3 if broken else 2]
    fig.legend(handles=h, loc="lower right", ncol=3, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG + out, bbox_inches="tight", dpi=250); plt.close(fig)


CTRL = __import__("os").environ.get("CTRL", "ACT90")
if __name__ == "__main__":
    i1 = json.load(open(RAW + "N1_S1_info.json")); i2 = json.load(open(RAW + "N2_S4_info.json"))
    nb1 = json.load(open("network/N1.topo.json"))["nb"]; nb2 = json.load(open("network/N2.topo.json"))["nb"]
    J1 = {"J00": (472, 593), "J01": (893, 593), "J02": (1314, 593)}
    e1 = {"N0": (472, 232), "N1": (893, 232), "N2": (1314, 232), "S0": (472, 955), "S1": (893, 955),
          "S2": (1314, 955), "W0": (38, 570), "E0": (1745, 570)}
    full("N1_S1", 1500, (20, 1775, 215, 975), J1, e1,
         f"Corridor N1, scenario S1 (1200 veh/h per entry), {CTRL}, t = 1500 s, {i1[RAW + 'N1_S1_t1500.png']['vehicles']} vehicles in the network",
         "screen_N1_full.png", [("J00", "J01"), ("J01", "J02")], False)
    J2 = {"J00": (614, 480), "J01": (893, 480), "J02": (1172, 480), "J10": (614, 708), "J11": (893, 708), "J12": (1172, 708)}
    e2 = {"N0": (614, 235), "N1": (893, 235), "N2": (1172, 235), "S0": (614, 952), "S1": (893, 952),
          "S2": (1172, 952), "W0": (318, 458), "W1": (318, 686), "E0": (1470, 458), "E1": (1470, 686)}
    full("N2_S4", 1800, (300, 1495, 220, 970), J2, e2,
         f"Grid N2, scenario S4 (N/S/W approaches blocked 900-8100 s), {CTRL}, t = 1800 s, {i2[RAW + 'N2_S4_t1800.png']['vehicles']} vehicles",
         "screen_N2_full.png", [("J00", "J01"), ("J01", "J02"), ("J10", "J11"), ("J11", "J12"),
                                ("J00", "J10"), ("J01", "J11"), ("J02", "J12")], True)
    zooms("N1_S1", [1501, 1502, 1503], ["J00", "J01", "J02"], nb1, i1, "screen_N1_agents.png", 3,
          "Corridor N1, S1, t = 1500 s", broken=False)
    zooms("N2_S4", [1801, 1802, 1803, 1804, 1805, 1806], ["J00", "J01", "J02", "J10", "J11", "J12"], nb2, i2,
          "screen_N2_agents.png", 3, "Grid N2, S4 during blocking, t = 1800 s")
    for f in ["screen_N1_full.png", "screen_N2_full.png", "screen_N1_agents.png", "screen_N2_agents.png"]:
        shutil.copy(FIG + f, OUT + f)
