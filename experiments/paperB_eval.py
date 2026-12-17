"""Paper B evaluation: every controller x test scenario x seed, one CSV row per run (resumable).
python experiments/paperB_eval.py --controllers all --procs 4
Seeds 100-109 (S4: 100-104, it is an 8.25-h run on the 2x3 grid)."""
import argparse, csv, json, os, sys, glob
from multiprocessing import Pool
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from manet.scenarios import TEST, NEW
from manet.runner import run

OUT = ROOT / "results" / "paperB"
CSV = OUT / "eval.csv"
SCEN = {**TEST, **NEW}
SEEDS = {s: list(range(100, 110)) for s in SCEN}
SEEDS["S4"] = list(range(100, 105))
FIELDS = ["controller", "scenario", "seed", "generated", "entered", "finished", "delay_per_generated_veh",
          "avg_delay", "avg_travel_time", "avg_stops", "avg_queue", "teleports", "switches", "wall_s"]
_C = {}


def best_design(algo):
    fs = sorted(glob.glob(str(OUT / f"design_{algo}_s*.json")))
    ds = [json.loads(Path(f).read_text()) for f in fs]
    return min(ds, key=lambda d: d["D"]) if ds else None


def best_drl(kind):
    logs = sorted(glob.glob(str(OUT / "drl" / f"{kind}_seed*_trainlog.json")))
    best = min(logs, key=lambda f: json.loads(Path(f).read_text())["best_val"]) if logs else None
    return best.replace("_trainlog.json", ".pt") if best else None


def factory(name, sc):
    from manet.controllers import baseline_factories
    B = baseline_factories(sc)
    if name in B:
        return B[name]
    if name.startswith("MA-BI-L-INA"):
        from manet.immune import load_pools, AgentNetCtrl
        from bilina.network import Net
        algo = {"MA-BI-L-INA": "mabilina", "MA-BI-L-INA-nocomm": "mabilina-nocomm",
                "MA-BI-L-INA-fullcomm": "mabilina-fullcomm"}[name]
        d = best_design(algo)["design"]
        pools = load_pools()
        J0 = sorted(d)[1]                    # middle corridor agent: template for agents not in the corridor
        def f(J, env):
            # grid: an intersection uses the design of the corridor agent in the same column
            src = J if J in d else f"J0{J[2]}"
            dd = d[src]
            mask = np.array(dd["mask"], bool) & np.array([a in env.agents[J].neigh for a in ("A1", "A2", "A3", "A4")])
            return AgentNetCtrl(pools[src], Net(dd["sigma"], dd["A"]), mask, sc.period, name)
        f.name = name
        return f
    if name == "BI-L-INA (Paper A)":
        from bilina.network2 import load_pool2, NetController2
        from bilina.network import Net
        from bilina.strategies import LIB_NAMES
        pool = load_pool2(); pool["default"] = LIB_NAMES.index("ACT90")
        d = json.loads((ROOT / "results/bilina2/design_bilina-act90_s1.json").read_text())["net"]
        f = lambda J, env: NetController2(pool, Net(d["sigma"], d["A"]), sc.period, name)
        f.name = name
        return f
    kind = name
    from manet.drl import make, factory as dfac
    core = make(kind, 0)
    path = best_drl(kind)
    if kind == "MA2C":
        core.load(path)
    elif kind == "CoLight":
        core._build(0); core.q.load_state_dict(__import__("torch").load(path)["state"])
    else:
        st = __import__("torch").load(path)["state"]
        n_obs = {"IDQN": 12, "PressLight": 36}.get(kind, 13)
        core._build(n_obs); core.q.load_state_dict(st)
    core.training = False
    if hasattr(core, "eps"): core.eps = 0.0
    return dfac(core)


def job(args):
    name, scen, seed = args
    sc = SCEN[scen]
    for _ in range(2):
        try:
            m = run(factory(name, sc), sc, seed, f"/tmp/paperB_eval/{os.getpid()}", name)
            return {k: m.get(k) for k in FIELDS}
        except Exception as e:
            err = repr(e)
            try:
                from manet.env import traci; traci.close()
            except Exception:
                pass
    return {"controller": name, "scenario": scen, "seed": seed, "error": err}


ALL = ["FX(120)", "FX(240)", "Webster", "GreenWave", "Actuated", "SOTL", "Max-Pressure", "Advanced-MP",
       "MAS-LQF-MWM", "ACT90", "ACT90+G", "INAMAS", "BI-L-INA (Paper A)",
       "IDQN", "PressLight", "FRAP", "MPLight", "CoLight", "MA2C",
       "MA-BI-L-INA", "MA-BI-L-INA-nocomm", "MA-BI-L-INA-fullcomm"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--controllers", default="all"); ap.add_argument("--scenarios", default="all")
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    ctrls = ALL if a.controllers == "all" else a.controllers.split(",")
    scens = list(SCEN) if a.scenarios == "all" else a.scenarios.split(",")
    done = set()
    if CSV.exists():
        with open(CSV) as f:
            for r in csv.DictReader(f): done.add((r["controller"], r["scenario"], int(r["seed"])))
    jobs = [(c, s, k) for s in scens for c in ctrls for k in SEEDS[s] if (c, s, k) not in done]
    # long runs first so the pool stays busy at the end
    order = {"S1": 0, "S5": 1, "S6": 2, "S2": 3, "S7": 4, "S3": 5, "S4": 9}   # fast corridor runs first, the 8-h grid S4 last
    jobs.sort(key=lambda j: (j[2] >= 105, j[1] in ("S3", "S4") and j[2] >= 103, j[1] == "S4", order.get(j[1], 8)))   # S3/S4: seeds 100-102 first
    print(len(jobs), "runs to do", flush=True)
    new = not CSV.exists()
    if new:
        with open(CSV, "w", newline="") as f: csv.DictWriter(f, FIELDS).writeheader()
    with Pool(a.procs, maxtasksperchild=20) as p:
        for r in p.imap_unordered(job, jobs):
            if "error" in r:
                print("ERROR", r, flush=True); continue
            # open and close per row: the project mount keeps a file only once it is closed (container restarts)
            with open(CSV, "a", newline="") as f: csv.DictWriter(f, FIELDS).writerow(r)
            print(r["controller"], r["scenario"], r["seed"], round(r["delay_per_generated_veh"], 1), flush=True)


if __name__ == "__main__":
    main()
