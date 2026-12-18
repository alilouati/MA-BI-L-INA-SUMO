"""Record a sumo-gui frame sequence of a multi-agent run (needs Xvfb DISPLAY).
python rec.py REPO CONTROLLER SCEN SEED OUTDIR T0 T1 STEP ZOOM"""
import sys, json, os
import traci as _traci
sys.modules["libsumo"] = _traci
from pathlib import Path
repo, name, sname, seed, out, t0, t1, step, zoom = sys.argv[1:10]
seed, t0, t1, step, zoom = int(seed), int(t0), int(t1), int(step), float(zoom)
sys.path.insert(0, repo); sys.argv = sys.argv[:1]
from manet.env import MultiEnv, traci
from experiments.paperB_eval import factory, SCEN
from manet.scenarios import LEARN
from bilina.strategies import LIB_NAMES
out = Path(out); out.mkdir(parents=True, exist_ok=True)
sc = {**SCEN, **LEARN}[sname]
gs = out / "gui.xml"
gs.write_text('<viewsettings><scheme name="paper"><background backgroundColor="white" showGrid="0"/>'
              f'<vehicles vehicleMode="0" vehicleQuality="2" vehicle_exaggeration="{os.environ.get("EXAG","1")}" showBlinker="0"/>'
              '<junctions junctionMode="0" drawLinkTLIndex="0" drawLinkJunctionIndex="0" junctionName_show="0" drawShape="1"/>'
              '</scheme><delay value="0"/></viewsettings>')
env = MultiEnv(sc, seed=seed, workdir=f"/tmp/rec_work_{sname}", gui=True)
env.extra_args = ["--start", "--quit-on-end", "--gui-settings-file", str(gs), "--window-size", "1800,1000"]
env.start()
fac = factory(name, sc)
ctrls = {J: fac(J, env) for J in env.agents}
for J, c in ctrls.items(): c.reset(env.agents[J])
xs = [traci.junction.getPosition(J) for J in env.agents]
cx, cy = sum(x for x, _ in xs) / len(xs), sum(y for _, y in xs) / len(xs)
if os.environ.get("CENTER"): cx, cy = traci.junction.getPosition(os.environ["CENTER"])
info = {}
def hook(e):
    if t0 <= e.t <= t1 and (e.t - t0) % step == 0:
        broken = set(v for v in e._broken.values() if v not in (None, "done"))
        for v in traci.vehicle.getIDList():
            if v in broken: traci.vehicle.setColor(v, (200, 30, 30, 255))
            elif traci.vehicle.getSpeed(v) < 0.5: traci.vehicle.setColor(v, (11, 61, 145, 255))
            else: traci.vehicle.setColor(v, (120, 175, 230, 255))
        traci.gui.setZoom("View #0", zoom); traci.gui.setOffset("View #0", cx, cy)
        f = out / f"f{e.t:06d}.png"; traci.gui.screenshot("View #0", str(f), 1800, 1000)
        resp = {}
        for J, c in ctrls.items():
            l = c.log[-1] if getattr(c, "log", None) else None
            resp[J] = None if l is None else [int(l[1]), LIB_NAMES[int(l[2])]]
        info[str(f)] = {"t": e.t, "queues": {J: a.true_queues() for J, a in e.agents.items()},
                        "responses": resp, "vehicles": traci.vehicle.getIDCount(),
                        "nbroken": len(broken)}
while env.t < t1 + 2 and not env.done():
    env.step(ctrls, hook)
traci.close()
(out / "info.json").write_text(json.dumps(info, default=str))
print("frames", len(info))
