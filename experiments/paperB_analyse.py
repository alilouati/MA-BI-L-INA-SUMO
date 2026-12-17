"""Paper B tables, statistics and the critical-difference figure from results/paperB/eval.csv."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments" / "paperB_figs"))
OUT = ROOT / "results" / "paperB"
OURS = "MA-BI-L-INA"
M = "delay_per_generated_veh"


def holm(p):
    p = np.asarray(p); o = np.argsort(p); adj = np.empty_like(p); run = 0
    for r, i in enumerate(o):
        run = max(run, (len(p) - r) * p[i]); adj[i] = min(1, run)
    return adj


def a12(x, y):
    x, y = np.asarray(x), np.asarray(y)
    return float(((x[:, None] < y[None]).sum() + 0.5 * (x[:, None] == y[None]).sum()) / (len(x) * len(y)))


def main():
    df = pd.read_csv(OUT / "eval.csv").drop_duplicates(["controller", "scenario", "seed"], keep="last").replace({"controller": {"BI-L-INA (Paper A)": "BI-L-INA (single)"}})
    scen = [s for s in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"] if s in set(df.scenario)]
    ctrls = sorted(set(df.controller))
    # keep only blocks (scenario, seed) where every controller ran
    full = df.groupby(["scenario", "seed"]).controller.nunique()
    blocks = full[full == len(ctrls)].index
    d = df.set_index(["scenario", "seed"]).loc[blocks].reset_index()
    scen = [x for x in scen if x in set(d.scenario)]
    d["rank"] = d.groupby(["scenario", "seed"])[M].rank()
    mean = d.pivot_table(index="controller", columns="scenario", values=M, aggfunc="mean")[scen]
    fin = d.pivot_table(index="controller", columns="scenario", values="finished", aggfunc="mean")[scen]
    ind = d.pivot_table(index="controller", columns="scenario", values="avg_delay", aggfunc="mean")[scen]
    tele = d.pivot_table(index="controller", columns="scenario", values="teleports", aggfunc="mean")[scen]
    rk = d.groupby("controller")["rank"].mean()
    mean["mean rank"] = rk
    mean = mean.sort_values("mean rank")
    # statistics: ours vs each, per scenario (paired by seed, Wilcoxon, Holm over controllers)
    rows = []
    for s in scen:
        x = d[(d.controller == OURS) & (d.scenario == s)].set_index("seed")[M]
        ps, recs = [], []
        for c in ctrls:
            if c == OURS: continue
            y = d[(d.controller == c) & (d.scenario == s)].set_index("seed")[M].loc[x.index]
            p = stats.wilcoxon(x, y).pvalue if (x != y).any() else 1.0
            ps.append(p); recs.append({"scenario": s, "vs": c, "ours": x.mean(), "other": y.mean(),
                                       "diff_pct": 100 * (x.mean() - y.mean()) / y.mean(), "p": p, "A12": a12(x, y)})
        for r, pa in zip(recs, holm(ps)):
            r["p_holm"] = pa; r["verdict"] = ("better" if r["diff_pct"] < 0 else "worse") if pa < 0.05 else "tie"
            rows.append(r)
    st = pd.DataFrame(rows)
    st.to_csv(OUT / "stats_vs_baselines.csv", index=False)
    summ = st.groupby("vs").agg(better=("verdict", lambda v: (v == "better").sum()), tie=("verdict", lambda v: (v == "tie").sum()),
                                worse=("verdict", lambda v: (v == "worse").sum()), mean_diff_pct=("diff_pct", "mean"))
    R = d.pivot_table(index=["scenario", "seed"], columns="controller", values=M)
    # pooled test over all (scenario, seed) blocks: relative difference so that long scenarios do not dominate
    pooled = []
    for c in ctrls:
        if c == OURS: continue
        rel = (R[OURS] - R[c]) / R[c]
        p = stats.wilcoxon(rel).pvalue if (rel != 0).any() else 1.0
        pooled.append({"vs": c, "mean_rel_diff_pct": 100 * rel.mean(), "wins": int((rel < 0).sum()), "losses": int((rel > 0).sum()),
                       "p": p, "win_share": float(((rel < 0).sum() + 0.5 * (rel == 0).sum()) / len(rel))})
    pooled = pd.DataFrame(pooled); pooled["p_holm"] = holm(pooled.p.values)
    pooled = pooled.sort_values("mean_rel_diff_pct", ascending=False)
    pooled.to_csv(OUT / "stats_pooled.csv", index=False)
    fr = stats.friedmanchisquare(*[R[c] for c in R.columns])
    info = {"blocks": int(len(blocks)), "controllers": len(ctrls), "friedman_chi2": float(fr.statistic), "friedman_p": float(fr.pvalue)}
    (OUT / "stats.json").write_text(json.dumps(info, indent=1))
    with open(OUT / "tables.md", "w") as f:
        f.write(f"# Paper B results ({info})\n\n## Delay per generated vehicle (s), mean over seeds\n\n")
        f.write(mean.round(1).to_markdown() + "\n\n## Vehicles that left the network\n\n" + fin.loc[mean.index].round(0).to_markdown())
        f.write("\n\n## Delay of vehicles that entered (s)\n\n" + ind.loc[mean.index].round(1).to_markdown())
        f.write("\n\n## Teleports per run\n\n" + tele.loc[mean.index].round(1).to_markdown())
        f.write(f"\n\n## {OURS} vs each controller (Wilcoxon + Holm per scenario)\n\n" + summ.round(2).to_markdown() + "\n")
        f.write(f"\n\n## {OURS} vs each controller, pooled over all blocks (Wilcoxon on relative difference + Holm)\n\n" + pooled.round(4).to_markdown(index=False) + "\n")
    mean.to_csv(OUT / "table_delay.csv"); fin.loc[mean.index].to_csv(OUT / "table_finished.csv")
    ind.loc[mean.index].to_csv(OUT / "table_delay_entered.csv")
    # critical-difference diagram (Nemenyi, alpha = 0.05)
    from style import plt, NAVY, BLUE, MID, INK, GREY, OUT as FIG
    k, n = len(ctrls), len(blocks)
    q = {2: 1.960, 5: 2.728, 10: 3.164, 15: 3.391, 20: 3.544, 25: 3.658}
    qa = np.interp(k, list(q), list(q.values()))
    cd = qa * np.sqrt(k * (k + 1) / (6 * n))
    rks = rk.sort_values()
    fig, ax = plt.subplots(figsize=(10, 0.32 * k + 1.6))
    lo, hi = np.floor(rks.min()), np.ceil(rks.max())
    ax.set_xlim(hi + 0.3, lo - 0.3); ax.set_ylim(-k / 2 - 1, 1.6); ax.axis("off")
    ax.hlines(0, lo, hi, color=INK, lw=1)
    for v in np.arange(lo, hi + 1):
        ax.vlines(v, 0, 0.15, color=INK); ax.text(v, 0.3, f"{v:.0f}", ha="center", fontsize=8)
    ax.hlines(1.2, lo, lo + cd, color=NAVY, lw=2); ax.text(lo + cd / 2, 1.35, f"CD = {cd:.2f}", ha="center", fontsize=8.5, color=NAVY)
    half = (k + 1) // 2
    for i, (c, r) in enumerate(rks.items()):
        left = i < half
        y = -(i + 1) * 0.5 if left else -(k - i) * 0.5
        xt = lo - 0.2 if left else hi + 0.2
        col = NAVY if c.startswith(OURS) else INK
        ax.plot([r, r, xt], [0, y, y], color=col, lw=1.4 if c == OURS else 0.8)
        ax.text(xt + (0.05 if left else -0.05), y, f"{c} ({r:.2f})", ha="right" if left else "left", va="center",
                fontsize=8.5, color=col, weight="bold" if c == OURS else "normal")
    # cliques: groups not significantly different
    rl = rks.values; yb = -0.15
    for i in range(k):
        j = max(jj for jj in range(i, k) if rl[jj] - rl[i] <= cd)
        if j > i and not any(rl[jj] - rl[ii] <= cd and ii <= i and jj >= j and (ii, jj) != (i, j) for ii in range(i + 1) for jj in range(j, k)):
            ax.hlines(yb, rl[i] - 0.03, rl[j] + 0.03, color=MID, lw=3); yb -= 0.12
    fig.savefig(FIG + "fig_cd.png", bbox_inches="tight")
    print(open(OUT / "tables.md").read())


if __name__ == "__main__":
    main()
