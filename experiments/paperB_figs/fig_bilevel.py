"""Fig. 2: system-level bi-level model with one lower-level problem per agent."""
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from style import *
fig = plt.figure(figsize=(11, 6.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 110); ax.set_ylim(0, 61); ax.axis("off")
def box(x, y, w, h, title, lines, ec=BLUE, fc="white", ts=11.5, ls=9.3, tc=NAVY):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.9", ec=ec, fc=fc, lw=1.7))
    ax.text(x + 1.3, y + h - 1.6, title, color=tc, fontsize=ts, weight="bold", va="top")
    for i, l in enumerate(lines):
        ax.text(x + 1.3, y + h - 5.6 - i * 2.6, l, color=INK, fontsize=ls, va="top")
def arrow(p, q, txt=None, tx=0, ty=0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=15, color=NAVY, lw=1.7))
    if txt: ax.text((p[0] + q[0]) / 2 + tx, (p[1] + q[1]) / 2 + ty, txt, fontsize=9, color=NAVY)
box(2, 46, 106, 14, "Upper level (leader): sizes of the agents' networks and the communication graph", [
    r"Decision  $U = (u_1, \dots, u_n;\ z_1, \dots, z_n)$,  $u_i = (K_i, c_{i1}, \dots, c_{iK_i})$,  $z_i \in \{0,1\}^{|\mathcal{N}(i)|}$ (listen to neighbour or not)",
    r"min  $C(U) = (1/n)\,\Sigma_i\,[K_i/N + \bar{c}_i/(N-1)] + |z| / |z|_{max}$     s.t.   $D(U) \leq (1+\varepsilon)\, D^{*}$,  $\varepsilon = 1\%$",
    r"$D(U)$: network delay per generated vehicle of the best joint design, closed-loop SUMO on the corridor (F2)"], fc=PALE)
for i, x in enumerate((2, 38, 74)):
    box(x, 14, 34, 22, f"Lower level of agent J0{i} (follower)", [
        r"Decision $l_i = (\sigma_i, E_i)$: antibodies and links",
        r"max $F1_i(l_i; z_i)$: replay score on the",
        r"agent's saved states, 17 strategies x 900 s,",
        r"other agents on their default response",
        "CODBA: 4 sub-populations x 5"])
    arrow((x + 10, 45.6), (x + 10, 36.4), r"$u_i, z_i$", 1, 0)
    arrow((x + 24, 36.4), (x + 24, 45.6), r"top-T $l_i$", 1, 0)
box(20, 1, 70, 9.5, "Joint evaluation (F2)", [
    r"Rank-t networks of all agents are combined into T joint designs and simulated on L2-L4;",
    r"the best one gives $D(U)$. The lower level is separable: agents are coupled only through F2 and $z$."], ts=10.5)
for x in (19, 55, 91):
    ax.add_patch(FancyArrowPatch((x, 13.6), (55 + (x - 55) * 0.5, 10.9), arrowstyle="-|>", mutation_scale=12, color=MID, lw=1.3))
fig.savefig(OUT + "fig_bilevel_ma.png", bbox_inches="tight"); print("ok")
