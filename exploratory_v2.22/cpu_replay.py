"""Exploratory (v2.22, 28 Nov 2026; asked for by an AI check of v2.21): does the label-free map still reduce missed incidents when the Q4
vectors come from the laptop CPU instead of the GPU?

Inputs (all saved earlier; nothing new is fitted beyond what export_folded_classifier.py fits with the same functions and seed):
  * live CPU Q4 vectors of the 400 style-B development reports from deployment run A (out/A_cpu_mmap_ctx4096_400reports,
    live_vectors_q4_prefix.npy; rows in the order of per_report.csv),
  * the saved GPU Q4 and FP16 vectors of the same reports (edgesar_heads/features),
  * the FP16 heads, the label-free map and the 1,000-label Q4 heads of the style-B setting (protocol B, prefix), refitted with the same
    functions and seed as export_folded_classifier.py; self-check: the folded map equals the shipped folded_q4.npz, and on the CPU vectors
    the map's records equal the 400 live records of the run.
Arms on each backend: FP16 classifier unchanged, label-free map, retrained Q4 heads (1,000 labels); plus the FP16 classifier on FP16 vectors
and gold records. Replay: the same 20 episodes of the deployment run (medium load, arrival seed 1, bounded CBBA); self-check: the map on
GPU vectors misses 65 and on CPU vectors 66 incidents, as recorded by the run. Paired episode bootstrap (10,000, seed 7).

    python cpu_replay.py
"""
import csv
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

from paths_v222 import CPU_VECTORS as LIVE, OUT, REPO, ROOT

ROOT = ROOT.resolve()
DEP = REPO / "deployment_check"
os.environ["EDGESAR_ROOT"] = str(ROOT)
for p in ("repair_package", "edgesar_shield", "edgesar_heads"):
    sys.path.insert(0, str(ROOT / p))
sys.path.insert(0, str(DEP))
import run_ppr as R1
from ppr_lib import AffineMap, Data, assemble
import export_folded_classifier as EX
from shield import data as sdata
from shield.alloc import make_allocator
from shield.episodes import EPISODE_REPORTS, make_episodes
from shield.policy import CommitPolicy
from shield.service import Service
from shield.sim import Sim, SimConfig

KEYCOLS = ("action", "incident", "landmark", "sensor", "priority")
res_run = json.loads((DEP / "out" / "A_cpu_mmap_ctx4096_400reports" / "results.json").read_text())

# ---------------------------------------------------------------- classifiers of the style-B setting (as export_folded_classifier.py)
D = Data(str(ROOT))
R1.D = D
A = np.where(D.split == "dev")[0]
B = np.where(D.split == "held")[0]
assert len(A) == 1000 and len(B) == 400
seed = R1.SEED + 999
Fp, Q4p = D.X[("f16", "prefix")], D.X[("Q4_K_M", "prefix")]
rows = {"action": A, "sensor": A[D.is_rec[A]], "prio": A[D.is_rec[A]]}
REFp = R1.fit_heads(Fp, rows, seed)
amap = AffineMap(Fp[A], Q4p[A], D.template[A], seed)
MATp = R1.fit_heads(Q4p, rows, seed)
Wm, bm = EX.fold_map_into_heads(amap, REFp)
shipped = np.load(DEP / "folded" / "folded_q4.npz")
fold_diff = float(max(np.abs(shipped["map_W"] - Wm).max(), np.abs(shipped["map_b"] - bm).max()))
assert fold_diff < 1e-6, fold_diff

# ---------------------------------------------------------------- vectors of the 400 reports, in the run's order
with open(DEP / "out" / "A_cpu_mmap_ctx4096_400reports" / "per_report.csv", encoding="utf-8", newline="") as f:
    per = list(csv.DictReader(f))
ids = [r["case_id"] for r in per]
pos = {c["id"]: k for k, c in enumerate(D.cases)}
ix = np.array([pos[i] for i in ids])
assert set(ix.tolist()) == set(B.tolist())
LV = np.load(LIVE).astype(np.float64)
assert LV.shape == (400, 2048)
X = {"GPU": Q4p[ix], "CPU": LV}


def recs_of(name, Xq):
    if name == "unchanged":
        L = R1.logits(REFp, Xq)
    elif name == "map":
        L = R1.logits(REFp, amap(Xq))
    elif name == "retrained":
        L = R1.logits(MATp, Xq)
    return assemble(D, ix, L)


R = {}
for be in ("GPU", "CPU"):
    for arm in ("unchanged", "map", "retrained"):
        R["%s %s" % (arm, be)] = recs_of(arm, X[be])
R["FP16"] = assemble(D, ix, R1.logits(REFp, Fp[ix]))
live_keys = [r["record_key"] for r in per]
k_cpu_map = [str(D.pc.strict_key(r)) for r in R["map CPU"]]
live_equal = sum(a == b for a, b in zip(k_cpu_map, live_keys))
assert live_equal == 400, live_equal

# ---------------------------------------------------------------- replay on the deployment run's episodes
cases = sdata.load_cases()
idxB = [k for k, c in enumerate(cases) if c["style"] == "B"]
eps = make_episodes(SimpleNamespace(cases=cases), idxB, res_run["mission"]["level"], res_run["mission"]["arrival_seed"] * 1000, EPISODE_REPORTS)[:20]
assert [ev.case_id for e in eps for ev in e.events] == ids, "episode order differs from the run"


def service(rs):
    cd, hier, conf = {}, {}, {}
    for i, nm in zip(ids, rs):
        c = {"key": D.pc.strict_key(nm), "norm": nm, "score": 1.0}
        cd[i], hier[i], conf[i] = [c], c, 1.0
    return Service(cd, hier, conf)


tab = {k: [] for k in ["gold"] + list(R)}
nn = []
for e in eps:
    sim = Sim(make_allocator("cbba_bounded"), SimConfig())
    g = sim.run(e, None, "gold", oracle=True)["counts"]
    tab["gold"].append(g["late"] + g["unverified"])
    nn.append(g["n"])
    for arm, rs in R.items():
        sim = Sim(make_allocator("cbba_bounded"), SimConfig())
        c = sim.run(e, CommitPolicy(service(rs)), arm)["counts"]
        assert c["n"] == g["n"]
        tab[arm].append(c["late"] + c["unverified"])
tab = {k: np.array(v, dtype=float) for k, v in tab.items()}
nn = np.array(nn, dtype=float)
assert tab["map GPU"].sum() == res_run["mission"]["missed_incidents_saved_replay"], tab["map GPU"].sum()
assert tab["map CPU"].sum() == res_run["mission"]["missed_incidents_live"], tab["map CPU"].sum()
assert nn.sum() == res_run["mission"]["incidents"]

rng = np.random.default_rng(7)
BS = rng.integers(0, len(nn), size=(10000, len(nn)))


def diff(a, b):
    d = 100.0 * (tab[a].sum() - tab[b].sum()) / nn.sum()
    bs = 100.0 * (tab[a][BS].sum(1) - tab[b][BS].sum(1)) / nn[BS].sum(1)
    return {"diff_pp": d, "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
            "episodes_a_worse": int((tab[a] > tab[b]).sum()), "episodes_b_worse": int((tab[b] > tab[a]).sum())}


share = {k: 100.0 * float(v.sum() / nn.sum()) for k, v in tab.items()}
missed = {k: int(v.sum()) for k, v in tab.items()}
D_ = {"unchanged minus map, CPU": diff("unchanged CPU", "map CPU"), "unchanged minus map, GPU": diff("unchanged GPU", "map GPU"),
      "unchanged minus FP16, CPU": diff("unchanged CPU", "FP16"), "map minus FP16, CPU": diff("map CPU", "FP16"),
      "map minus retrained, CPU": diff("map CPU", "retrained CPU"), "map minus retrained, GPU": diff("map GPU", "retrained GPU"),
      "unchanged CPU minus unchanged GPU": diff("unchanged CPU", "unchanged GPU"), "map CPU minus map GPU": diff("map CPU", "map GPU")}
keys = {k: [str(D.pc.strict_key(r)) for r in v] for k, v in R.items()}
changed = {arm: sum(a != b for a, b in zip(keys["%s GPU" % arm], keys["%s CPU" % arm])) for arm in ("unchanged", "map", "retrained")}
gold = [str(D.pc.strict_key(D.pc.gold_norm(D.cases[int(i)]))) for i in ix]
acc = {k: 100.0 * sum(a == b for a, b in zip(v, gold)) / 400 for k, v in keys.items()}
out = {"episodes": len(nn), "incidents": int(nn.sum()), "missed": missed, "missed_share_pct": share, "paired": D_,
       "records_changed_gpu_to_cpu": changed, "record_accuracy_pct": acc,
       "self_checks": {"folded_map_max_abs_diff_vs_shipped": fold_diff, "cpu_map_records_equal_live_run": live_equal,
                       "map_gpu_missed_equals_saved_replay": int(tab["map GPU"].sum()), "map_cpu_missed_equals_live": int(tab["map CPU"].sum())}}
(OUT / "cpu_replay.json").write_text(json.dumps(out, indent=1))
L = ["# CPU replay: unchanged FP16 heads against the label-free map on the laptop-CPU Q4 vectors (exploratory, v2.22)", "",
     "400 style-B development reports, the 20 episodes of deployment run A (medium load), %d incidents." % nn.sum(), "",
     "| Arm | Missed on GPU vectors (%) | Missed on CPU vectors (%) | Records changed GPU to CPU (of 400) | Record accuracy GPU / CPU (%) |", "|---|---:|---:|---:|---:|"]
for arm in ("unchanged", "map", "retrained"):
    L.append("| %s | %.2f (%d) | %.2f (%d) | %d | %.1f / %.1f |" % (arm, share["%s GPU" % arm], missed["%s GPU" % arm], share["%s CPU" % arm], missed["%s CPU" % arm],
                                                               changed[arm], acc["%s GPU" % arm], acc["%s CPU" % arm]))
L.append("| FP16 classifier on FP16 vectors | %.2f (%d) | | | %.1f |" % (share["FP16"], missed["FP16"], acc["FP16"]))
L.append("| gold records | %.2f (%d) | | | |" % (share["gold"], missed["gold"]))
L += ["", "| Paired difference (20 episodes) | pp (95% CI) |", "|---|---|"]
for k, v in D_.items():
    L.append("| %s | %+.2f (%+.2f to %+.2f) |" % (k, v["diff_pp"], *v["ci95"]))
(OUT / "cpu_replay.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
print(json.dumps(out["self_checks"]))
