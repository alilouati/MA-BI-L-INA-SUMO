"""Paper B result figures: relative delay vs ACT90 per scenario for the main controllers, and vehicles served."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from style import plt, NAVY, BLUE, MID, LIGHT, PALE, INK, GREY, BLUES, OUT
ROOT = Path(__file__).resolve().parents[2]
d = pd.read_csv(ROOT / "results/paperB/eval.csv").drop_duplicates(["controller", "scenario", "seed"], keep="last").replace({"controller": {"BI-L-INA (Paper A)": "BI-L-INA (single)"}})
SC = [s for s in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"] if s in set(d.scenario)]
SHOW = ["MA-BI-L-INA", "MA-BI-L-INA-nocomm", "MA-BI-L-INA-fullcomm", "ACT90+G", "BI-L-INA (single)", "FX(240)",
        "Actuated", "Max-Pressure", "INAMAS", "IDQN", "CoLight", "MA2C"]
COL = [NAVY, "#2b5fa8", "#4f7fc0", BLUE, MID, "#7fa7d4", LIGHT, "#c6dbef", GREY, "#b8c4d2", "#d5dde7", "#e6ebf1"]
ref = d[d.controller == "ACT90"].set_index(["scenario", "seed"])["delay_per_generated_veh"]
fig, ax = plt.subplots(figsize=(10, 3.6))
w = 0.8 / len(SHOW)
for i, c in enumerate(SHOW):
    x = d[d.controller == c].set_index(["scenario", "seed"])["delay_per_generated_veh"]
    rel = (100 * (x - ref.reindex(x.index)) / ref.reindex(x.index)).groupby(level=0)
    m, se = rel.mean().reindex(SC), rel.sem().reindex(SC)
    ax.bar(np.arange(len(SC)) + (i - len(SHOW) / 2 + 0.5) * w, m.clip(upper=60), w, yerr=se, color=COL[i],
           edgecolor="white", lw=0.3, label=c, error_kw=dict(lw=0.6, capsize=0, ecolor=INK))
ax.axhline(0, color=INK, lw=0.8)
ax.set_xticks(range(len(SC))); ax.set_xticklabels(SC)
ax.set_ylabel("Delay per generated vehicle\nrelative to ACT90 (%)"); ax.set_ylim(-25, 62)
ax.grid(axis="y", color=PALE, lw=0.8); ax.set_axisbelow(True)
ax.legend(ncol=6, fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))
ax.text(1.0, 1.01, "bars capped at +60%", transform=ax.transAxes, ha="right", fontsize=7, color=GREY)
fig.savefig(OUT + "fig_rel_delay.png", bbox_inches="tight"); plt.close(fig)
print("ok", SC)
