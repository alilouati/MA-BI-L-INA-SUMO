"""LaTeX result tables for Paper B from results/paperB/eval.csv (all runs present so far)."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
OUT = Path("/mnt/project-files/bi-level-ina/paperB/latex")
d = pd.read_csv(ROOT / "results/paperB/eval.csv").drop_duplicates(["controller", "scenario", "seed"], keep="last").replace({"controller": {"BI-L-INA (Paper A)": "BI-L-INA (single)"}})
SC = ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]
M = "delay_per_generated_veh"
d["rank"] = d.groupby(["scenario", "seed"])[M].rank()
mean = d.pivot_table(index="controller", columns="scenario", values=M, aggfunc="mean")[SC]
sd = d.pivot_table(index="controller", columns="scenario", values=M, aggfunc="std")[SC]
rk = d.groupby("controller")["rank"].mean()
fin = d.pivot_table(index="controller", columns="scenario", values="finished", aggfunc="mean")[SC]
order = rk.sort_values().index
n = d.groupby("scenario").seed.nunique()

def esc(c): return c.replace("_", r"\_")

def table(val, fmt, cap, lab, best_low=True, extra=None):
    L = [r"\begin{table}[t]", r"\centering\scriptsize", rf"\caption{{{cap}}}\label{{{lab}}}",
         r"\begin{tabular}{l" + "r" * (len(SC) + (1 if extra is not None else 0)) + "}", r"\toprule",
         "Controller & " + " & ".join(f"{s}" for s in SC) + (" & Mean rank" if extra is not None else "") + r"\\", r"\midrule"]
    best = val.min() if best_low else val.max()
    for c in order:
        cells = []
        for s in SC:
            v = val.loc[c, s]
            t = fmt(v)
            cells.append(r"\textbf{" + t + "}" if abs(v - best[s]) < 1e-9 else t)
        row = esc(c) + " & " + " & ".join(cells)
        if extra is not None: row += f" & {extra[c]:.1f}"
        if c.startswith("MA-BI-L-INA") and c == "MA-BI-L-INA": row = r"\rowcolor{blue!6}" + row
        L.append(row + r"\\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(L)

seeds = ", ".join(f"{s}: {n[s]}" for s in SC)
t1 = table(mean, lambda v: f"{v:.0f}", f"Mean delay per generated vehicle (s), including the wait of vehicles that could not enter, and mean rank over all scenario--seed blocks (1 = best). Lower is better; best per scenario in bold. Seeds per scenario: {seeds}.", "tab:delay", True, rk)
t2 = table(fin, lambda v: f"{v:.0f}", "Mean number of vehicles that left the network. Higher is better; best per scenario in bold.", "tab:finished", False)
(OUT / "tab_results.tex").write_text(t1 + "\n\n" + t2 + "\n")
print(mean.loc[order].round(0).to_string()); print(rk.loc[order].round(2).to_string())
