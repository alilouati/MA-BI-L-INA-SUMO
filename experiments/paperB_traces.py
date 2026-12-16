"""Time series for the figures: per-link halting vehicles every 30 s and cumulative arrivals, for selected
controllers on one seed. python experiments/paperB_traces.py SCEN SEED ctrl1,ctrl2,..."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
sys.argv, args = sys.argv[:1], sys.argv[1:]
from multiprocessing import Pool
from experiments.paperB_eval import factory, SCEN
from manet.runner import run
from manet.env import traci
OUT = ROOT / "results" / "paperB" / "traces"


def job(a):
    name, sname, seed = a
    sc = SCEN[sname]
    links = {}
    def hook(env):
        if env.t % 30 == 0:
            if not links:
                for e in traci.edge.getIDList():
                    if not e.startswith(":"): links[e] = []
            for e in links: links[e].append(traci.edge.getLastStepHaltingNumber(e))
    m, env = run(factory(name, sc), sc, seed, f"/tmp/traces/{name}", name, keep_env=True, hook=hook)
    out = {"metrics": m, "arr_log": env.arr_log, "links": links,
           "queues": [(t, q) for t, q in env.queue_log[::3]]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{sname}_s{seed}_{name.replace(' ', '_').replace('(', '').replace(')', '')}.json").write_text(json.dumps(out))
    return name


if __name__ == "__main__":
    sname, seed, names = args[0], int(args[1]), args[2].split(",")
    with Pool(min(4, len(names))) as p:
        for n in p.imap_unordered(job, [(n, sname, seed) for n in names]): print("done", n, flush=True)
