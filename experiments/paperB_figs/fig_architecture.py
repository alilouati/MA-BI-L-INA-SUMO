"""Fig. 1: multi-agent architecture on the corridor (agents, immune networks, neighbour messages)."""
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from style import *
fig = plt.figure(figsize=(11, 5.2)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 110); ax.set_ylim(0, 52); ax.axis("off")
# road
ax.add_patch(FancyBboxPatch((2, 6), 106, 4, boxstyle="square,pad=0", fc="#dfe7f0", ec="none"))
for x in (22, 55, 88):
    ax.add_patch(FancyBboxPatch((x - 2, 1), 4, 14, boxstyle="square,pad=0", fc="#dfe7f0", ec="none"))
    ax.add_patch(Circle((x, 8), 1.4, fc=NAVY, ec="none"))
ax.text(3, 11.3, "W0 entry", fontsize=8.5, color=GREY); ax.text(99, 11.3, "E0 entry", fontsize=8.5, color=GREY)
ax.text(72, 12.2, "400 m links, 2 lanes per approach, split phasing", ha="center", fontsize=8.5, color=GREY)
rng = np.random.default_rng(3)
for i, x in enumerate((22, 55, 88)):
    J = f"J0{i}"
    ax.add_patch(FancyBboxPatch((x - 12, 19), 24, 27, boxstyle="round,pad=0.3,rounding_size=1.2", ec=BLUE, fc=PALE, lw=1.6))
    ax.text(x, 44.2, f"Agent {J}", ha="center", va="top", fontsize=11, weight="bold", color=NAVY)
    # mini immune network
    pts = [(x - 7, 36), (x + 1, 38.5), (x + 8, 34), (x - 3, 28.5)]
    for a, b in [(0, 1), (1, 2), (3, 1), (3, 2)][: 2 + i % 3]:
        ax.add_patch(FancyArrowPatch(pts[a], pts[b], arrowstyle="-|>", mutation_scale=9, color=MID, lw=1.1, shrinkA=13, shrinkB=13))
    for k, p in enumerate(pts):
        ax.add_patch(Circle(p, 2.1, fc="white", ec=NAVY, lw=1.3)); ax.text(*p, f"Ab{k+1}", ha="center", va="center", fontsize=7, color=NAVY)
    ax.text(x, 23.6, r"antigen (QL, QD, P, $\rho$)", ha="center", fontsize=8, color=INK)
    ax.text(x, 21.0, "response: strategy per 120-s epoch", ha="center", fontsize=8, color=INK)
    ax.add_patch(FancyArrowPatch((x, 18.6), (x, 10), arrowstyle="-|>", mutation_scale=11, color=NAVY, lw=1.4))
# messages
for x0, x1 in ((22, 55), (55, 88)):
    ax.add_patch(FancyArrowPatch((x0 + 12.6, 33), (x1 - 12.6, 33), arrowstyle="<|-|>", mutation_scale=14, color=NAVY, lw=1.8))
    ax.text((x0 + x1) / 2, 35.0, "messages", ha="center", fontsize=8.5, color=NAVY, weight="bold")
    ax.text((x0 + x1) / 2, 29.8, r"$\rho$ of link", ha="center", fontsize=8.5, color=NAVY)
    ax.text((x0 + x1) / 2, 27.4, "(if z = 1)", ha="center", fontsize=8.5, color=NAVY)
ax.text(55, 50.5, "Heterarchical multi-agent system: one bi-level designed immune network per intersection",
        ha="center", fontsize=12, weight="bold", color=INK)
fig.savefig(OUT + "fig_architecture.png", bbox_inches="tight"); print("ok")
