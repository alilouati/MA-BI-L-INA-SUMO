"""Real sumo-gui screenshots of the multi-agent networks (needs Xvfb, e.g. DISPLAY=:99).
python experiments/paperB_gui.py CONTROLLER SCEN SEED out_prefix t:zoom[:x:y] ..."""
import sys, json
import traci as _traci
sys.modules["libsumo"] = _traci
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from manet.env import MultiEnv, traci
sys.argv, args = sys.argv[:1], sys.argv[1:]
from experiments.paperB_eval import factory, SCEN
from manet.scenarios import LEARN
name, sname, seed, out = args[0], args[1], int(args[2]), args[3]
shots = {}
for a in args[4:]:
    p = a.split(":"); shots[int(p[0])] = [float(p[1])] + p[2:]     # t:zoom[:J or :x:y]
sc = {**SCEN, **LEARN}[sname]
gs = Path("/tmp/viz/gui.xml"); gs.parent.mkdir(parents=True, exist_ok=True)
EXAG = float(__import__("os").environ.get("EXAG", "1"))
gs.write_text('<viewsettings><scheme name="paper"><background backgroundColor="white" showGrid="0"/>'
              f'<vehicles vehicleMode="0" vehicleQuality="2" vehicle_exaggeration="{EXAG}" showBlinker="0"/>'
              '<junctions junctionMode="0" drawLinkTLIndex="0" drawLinkJunctionIndex="0" junctionName_show="0" drawShape="1"/>'
              '</scheme><delay value="0"/></viewsettings>')
env = MultiEnv(sc, seed=seed, workdir="/tmp/viz/maguiwork", gui=True)
env.extra_args = ["--start", "--quit-on-end", "--gui-settings-file", str(gs), "--window-size", "1800,1000"]
env.start()
fac = factory(name, sc)
ctrls = {J: fac(J, env) for J in env.agents}
for J, c in ctrls.items(): c.reset(env.agents[J])
xs = [traci.junction.getPosition(J) for J in env.agents]
cx, cy = sum(x for x, _ in xs) / len(xs), sum(y for _, y in xs) / len(xs)
info = {}
def hook(e):
    if e.t in shots:
        z = shots[e.t]
        if len(z) == 2: x, y = traci.junction.getPosition(z[1])
        elif len(z) > 2: x, y = float(z[1]), float(z[2])
        else: x, y = cx, cy
        broken = set(v for v in e._broken.values() if v not in (None, "done"))
        for v in traci.vehicle.getIDList():          # white/blue style: queued = navy, moving = light blue
            if v in broken: traci.vehicle.setColor(v, (200, 30, 30, 255))
            elif traci.vehicle.getSpeed(v) < 0.5: traci.vehicle.setColor(v, (11, 61, 145, 255))
            else: traci.vehicle.setColor(v, (120, 175, 230, 255))
        traci.gui.setZoom("View #0", z[0]); traci.gui.setOffset("View #0", x, y)
        f = f"{out}_t{e.t}.png"; traci.gui.screenshot("View #0", f, 1800, 1000)
        info[f] = {"t": e.t, "queues": {J: a.true_queues() for J, a in e.agents.items()},
                   "responses": {J: (c.log[-1] if getattr(c, "log", None) else None) for J, c in ctrls.items()},
                   "vehicles": traci.vehicle.getIDCount(), "broken": dict(e._broken)}
last = max(shots) + 2
while env.t < last and not env.done():
    env.step(ctrls, hook)
traci.close()
Path(f"{out}_info.json").write_text(json.dumps(info, indent=1, default=str)); print(json.dumps(info, indent=1, default=str)[:1500])
