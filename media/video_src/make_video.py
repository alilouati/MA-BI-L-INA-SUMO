"""Paper B (MA-BI-L-INA) explainer video: renders slides with PIL/matplotlib, encodes with ffmpeg."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

P = "/mnt/project-files/bi-level-ina/paperB/latex/"
OUT = sys.argv[1]
TMP = "/tmp/vb/slides"; os.makedirs(TMP, exist_ok=True)
W, H = 1920, 1080
BLUE, DARK, GREY, LIGHT = (11, 61, 145), (30, 30, 30), (95, 95, 95), (227, 236, 248)
F = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
def font(s, b=False): return ImageFont.truetype(F % ("Bold" if b else "Regular"), s)

def base(title=None):
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=BLUE)
    if title: d.text((90, 60), title, font=font(52, True), fill=DARK)
    return im, d

def lines(d, x, y, items, gap=18):
    for txt, size, col, bold in items:
        if txt is None: y += size; continue
        d.text((x, y), txt, font=font(size, bold), fill=col); y += int(size * 1.25) + gap
    return y

def paste(im, path, box):
    x0, y0, x1, y1 = box
    f = Image.open(path).convert("RGB"); f.thumbnail((x1 - x0, y1 - y0), Image.LANCZOS)
    im.paste(f, (x0 + (x1 - x0 - f.width) // 2, y0 + (y1 - y0 - f.height) // 2))

TITLE = ["A multi-agent bi-level evolutionary optimized", "artificial immune network to control interrupted",
         "flow at signalized intersections"]
slides = []

# 1 title
im, d = base()
y = lines(d, 90, 300, [(t, 64, DARK, False) for t in TITLE], gap=6)
lines(d, 90, y + 60, [("Ali Louati", 44, BLUE, False), (None, 10, 0, 0),
                      ("Prince Sattam bin Abdulaziz University, Saudi Arabia", 34, GREY, False),
                      ("University of Tunis, Tunisia", 34, GREY, False)], gap=8)
slides.append((im, 6))

# 2 question
im, d = base("The question")
lines(d, 90, 190, [
    ("Artificial immune networks are readable signal controllers:", 40, DARK, False),
    ("each antibody pairs a traffic situation with a response,", 36, GREY, False),
    ("and idiotypic links decide which response wins.", 36, GREY, False), (None, 20, 0, 0),
    ("In a network of intersections, each intersection is an agent", 40, DARK, False),
    ("with its own immune network. Two choices stay open:", 40, DARK, False), (None, 20, 0, 0),
    ("1.  How large should each agent's network be?", 44, BLUE, False),
    ("2.  Which neighbours should each agent listen to?", 44, BLUE, False)])
slides.append((im, 10))

# 3 architecture
im, d = base("One immune network per intersection")
lines(d, 90, 140, [("Agents choose a signal strategy every 120 s from local queues and,", 34, GREY, False),
                   ("if the link is switched on, the pressure of a neighbour.", 34, GREY, False)], gap=4)
paste(im, P + "fig_architecture.png", (80, 260, W - 80, H - 40))
slides.append((im, 10))

# 4 bi-level
im, d = base("Bi-level design (MA-BI-L-INA)")
lines(d, 90, 140, [("Upper level: size of every network and the communication graph (minimise complexity within 1% of the best delay).", 30, GREY, False),
                   ("Lower level: each agent designs its antibodies and links by counterfactual replay in SUMO.", 30, GREY, False)], gap=4)
paste(im, P + "fig_bilevel_ma.png", (80, 250, W - 80, H - 30))
slides.append((im, 12))

# 5 test bed
im, d = base("Test bed: the corridor and grid of the 2017 INAMAS study, in SUMO")
lines(d, 90, 140, [("7 scenarios (heavy demand, blocked approaches, incidents, tidal flow, surges), 10 seeds each,", 32, GREY, False),
                   ("against 21 controllers: actuated, max-pressure, the original immune controller and six deep RL agents.", 32, GREY, False)], gap=4)
paste(im, P + "screen_N1_full.png", (60, 270, 960, H - 40))
paste(im, P + "screen_N2_full.png", (980, 270, W - 60, H - 40))
slides.append((im, 11))

# 6 agents close-up
im, d = base("Real SUMO run: corridor, scenario S1, t = 1500 s")
lines(d, 90, 140, [("Each agent reads its own queues and picks a response. The middle agent J01 has three full approaches:", 32, GREY, False),
                   ("its antibody 0 fires and runs ACT60 (shorter greens), while J00 and J02 keep the default ACT90.", 32, GREY, False)], gap=4)
paste(im, P + "screen_N1_agents.png", (40, 300, W - 40, H - 60))
slides.append((im, 11))

# 7 results chart
ctrl = ["MA-BI-L-INA", "ACT90", "MA-BI-L-INA-nocomm", "MA-BI-L-INA-fullcomm", "ACT90+G", "BI-L-INA (single)",
        "FX(240)", "Actuated", "Webster", "Advanced-MP", "FX(120)", "GreenWave", "Max-Pressure", "FRAP", "IDQN",
        "INAMAS (2017)", "PressLight", "MAS-LQF-MWM", "MA2C", "MPLight", "CoLight", "SOTL"]
rank = [4.1, 4.4, 4.8, 4.8, 5.0, 5.2, 6.2, 6.6, 8.4, 11.7, 11.8, 12.1, 12.2, 12.8, 14.4, 15.7, 16.4, 17.5, 18.9, 19.3, 19.7, 21.0]
fig, ax = plt.subplots(figsize=(10, 8.2), dpi=110)
cols = ["#0b3d91"] + ["#a9c4e8"] * (len(ctrl) - 1)
ax.barh(range(len(ctrl))[::-1], rank, color=cols, height=0.7)
for i, r in enumerate(rank): ax.text(r + 0.2, len(ctrl) - 1 - i, f"{r:.1f}", va="center", fontsize=10)
ax.set_yticks(range(len(ctrl))[::-1]); ax.set_yticklabels(ctrl, fontsize=11)
ax.set_xlabel("Mean rank over 7 scenarios x seeds (1 = best of 22)", fontsize=12); ax.set_xlim(0, 23)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(TMP + "/rank.png"); plt.close(fig)
im, d = base("Results: best mean rank of 22 controllers")
lines(d, 90, 140, [("Mean delay per generated vehicle, ranked in every scenario and seed.", 32, GREY, False)])
paste(im, TMP + "/rank.png", (60, 220, 1150, H - 30))
lines(d, 1200, 300, [
    ("4 to 30% less delay than", 38, DARK, False), ("every classical and deep RL", 38, DARK, False), ("baseline (Holm p <= 0.001)", 38, DARK, False),
    (None, 30, 0, 0),
    ("Best in heavy uniform demand", 34, GREY, False), ("(-6.8% vs ACT90 in S2)", 34, GREY, False), (None, 20, 0, 0),
    ("Statistically tied with its own", 34, GREY, False), ("default response ACT90;", 34, GREY, False),
    ("loses to it in incident and", 34, GREY, False), ("tidal scenarios", 34, GREY, False)], gap=6)
slides.append((im, 13))

# 8 communication lesson
im, d = base("Who listens to whom matters")
lines(d, 90, 140, [
    ("Grid, scenario S4: blocked approaches for two hours.", 38, DARK, False),
    ("Vehicles that left the network:", 38, DARK, False), (None, 10, 0, 0),
    ("MA-BI-L-INA (designed graph)", 38, BLUE, True), ("22.5k vehicles", 38, BLUE, False), (None, 6, 0, 0),
    ("All communication links on", 38, GREY, True), ("15.2k vehicles", 38, GREY, False), (None, 6, 0, 0),
    ("ACT90 with suppression by all neighbours", 38, GREY, True), ("7.4k vehicles", 38, GREY, False), (None, 24, 0, 0),
    ("Listening to every neighbour helps on the corridor", 34, GREY, False),
    ("but locks the grid after blockages.", 34, GREY, False), (None, 10, 0, 0),
    ("Design the communication graph, do not fix it.", 38, BLUE, False)], gap=4)
paste(im, P + "screen_N2_full.png", (1100, 160, W - 50, H - 60))
slides.append((im, 12))

# 9 end card
im, d = base()
y = lines(d, 90, 260, [(t, 52, DARK, False) for t in TITLE], gap=4)
lines(d, 90, y + 60, [("Ali Louati   |   a.louati@psau.edu.sa", 38, BLUE, False), (None, 10, 0, 0),
                      ("Code, scenarios and all results:", 34, GREY, False),
                      ("github.com/alilouati/MA-BI-L-INA-SUMO", 44, BLUE, False), (None, 40, 0, 0),
                      ("Supported by Prince Sattam bin Abdulaziz University", 28, GREY, False),
                      ("project number PSAU/2027/R/1448", 28, GREY, False)], gap=6)
slides.append((im, 7))

parts = []
for i, (im, dur) in enumerate(slides):
    p = f"{TMP}/s{i}.png"; im.save(p); m = f"{TMP}/s{i}.mp4"; parts.append(m)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "25", "-i", p, "-t", str(dur),
                    "-vf", f"scale=1280:720:flags=lanczos,fade=in:0:12,fade=out:{dur*25-12}:12,format=yuv420p",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-tune", "stillimage", m], check=True)
with open(f"{TMP}/list.txt", "w") as f: f.writelines(f"file '{m}'\n" for m in parts)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy",
                "-movflags", "+faststart", OUT], check=True)
print("total", sum(d for _, d in slides), "s")
