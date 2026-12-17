"""Time series from results/paperB/traces: vehicles that left the network and vehicles halted on internal links."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from style import plt, NAVY, BLUE, MID, LIGHT, PALE, INK, GREY, OUT
T = Path(__file__).resolve().parents[2] / "results/paperB/traces"
CTRL = [("MA-BI-L-INA", NAVY, "-"), ("ACT90+G", MID, "--"), ("Max-Pressure", GREY, ":")]
SC = [s for s in ["S3", "S4", "S7"] if (T / f"{s}_s100_MA-BI-L-INA.json").exists()]
INFO = {"S3": "S3 corridor, N/S/W blocked 1-3 h", "S4": "S4 grid, N/S/W blocked 0.25-2.25 h", "S7": "S7 grid, +30% surge 1-2 h"}
BLOCK = {"S3": (3600, 10800), "S4": (900, 8100), "S7": (3600, 7200)}
fig, axs = plt.subplots(len(SC), 2, figsize=(9, 2.4 * len(SC)), squeeze=False)
for r, s in enumerate(SC):
    for name, col, ls in CTRL:
        f = T / f"{s}_s100_{name}.json"
        if not f.exists(): continue
        d = json.loads(f.read_text())
        a = np.array(d["arr_log"]); axs[r, 0].plot(a[:, 0] / 3600, a[:, 1] / 1000, color=col, ls=ls, lw=1.4, label=name)
        inner = [e for e in d["links"] if e.count("J") == 2]
        h = np.sum([d["links"][e] for e in inner], axis=0)
        axs[r, 1].plot(np.arange(len(h)) * 30 / 3600, h, color=col, ls=ls, lw=1.2, label=name)
    for c in (0, 1):
        b0, b1 = BLOCK[s]; axs[r, c].axvspan(b0 / 3600, b1 / 3600, color=PALE, zorder=0)
        axs[r, c].set_xlabel("time (h)"); axs[r, c].grid(color=PALE, lw=0.6)
    axs[r, 0].set_ylabel("vehicles out (thousands)"); axs[r, 1].set_ylabel("halted on internal links")
    axs[r, 0].set_title(f"({chr(97 + 2 * r)}) {INFO[s]}: cumulative vehicles out", fontsize=9, loc="left")
    axs[r, 1].set_title(f"({chr(98 + 2 * r)}) {INFO[s]}: vehicles halted", fontsize=9, loc="left")
axs[0, 0].legend(fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(OUT + "fig_traces.png", bbox_inches="tight"); print("ok", SC)
