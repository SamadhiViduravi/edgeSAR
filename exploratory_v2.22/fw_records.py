"""Exploratory (v2.22, 28 Nov 2026; asked for by the AI checks of v2.21): record-level disagreements of every candidate with the old records,
FIELD BY FIELD, for the first confirmation's sets A and B (as in the earlier exploratory run R11) and for set C.

The candidates are rebuilt with the frozen check script itself: the block of check_confirm.py main() from "development data" to the line
before "arms = list(recs.keys())" is read from the frozen file and executed unchanged (same code, same seeds). No mission is replayed.
Self-check: the whole-record flips, the sensor flips and the accuracy drop must equal the saved values of the frozen runs for every
candidate (set C: results/check_results.json; sets A and B: exploratory_R11_setsAB/check_results.json).

New measures per candidate and set (percent of the set's reports), against the old records (FP16 classifier on FP16 vectors):
  action_dis  the action differs
  sensor_dis  the action is the same and the sensor differs
  prio_dis    the action is the same and the priority differs
(the landmark and the incident link come from the shared text parser, so they can only differ when the action differs)
and, against gold records: fixed_old (candidate right, old record wrong) and broke_old (candidate wrong, old record right).

    python fw_records.py C      # set C, Q4_K_M and Q3_K_M
    python fw_records.py AB     # sets A and B, Q4_K_M
"""
import json
import os
import sys
import textwrap
import time
from argparse import Namespace
from pathlib import Path

from paths_v222 import FRESH_CASES, FRESH_VECTORS, OUT, REPO, ROOT, VECTORS_C

CC_DIR = REPO / "check_confirmation"
sys.path.insert(0, str(CC_DIR))
import check_confirm as CC                                   # frozen file, imported read-only (main() is not run)
import numpy as np

ROOT = ROOT.resolve()
WHICH = sys.argv[1]
if WHICH == "C":
    a = Namespace(cases=str(CC_DIR / "cases_C.jsonl"), vectors=str(VECTORS_C), dev_vectors=str(VECTORS_C))
    targets, sets_arg = ["Q4_K_M", "Q3_K_M"], {"C1": "check_eval_C1", "C2": "check_eval_C2"}
    registered = CC_DIR / "results" / "check_results.json"
elif WHICH == "AB":
    a = Namespace(cases=str(FRESH_CASES), vectors=str(FRESH_VECTORS), dev_vectors=None)
    targets, sets_arg = ["Q4_K_M"], {"A": "fresh_eval_A", "B": "fresh_eval_B"}
    registered = CC_DIR / "exploratory_R11_setsAB" / "check_results.json"
else:
    sys.exit("usage: fw_records.py C|AB")
reg = json.loads(registered.read_text())
assert CC.sha(a.cases) == reg["log"]["cases_sha256"], "cases file differs from the registered run"
assert CC.sha(CC_DIR / "check_confirm.py") == reg["log"]["script_sha256"], "check_confirm.py differs from the frozen script"

# ---------------------------------------------------------------- the frozen block, executed unchanged
src = (CC_DIR / "check_confirm.py").read_text(encoding="utf-8")
i0 = src.index("    # ------------------------------------------------------------------ development data")
i1 = src.index("    arms = list(recs.keys())")
block = textwrap.dedent(src[i0:i1])
os.environ["EDGESAR_ROOT"] = str(ROOT)
for p in ("repair_package", "edgesar_shield", "edgesar_heads"):
    sys.path.insert(0, str(ROOT / p))
import run_ppr as R1
from ppr_lib import ACTIONS, HEADS, PRIOS, REC, SENSORS, AffineMap, Data, Recentre
from scipy.optimize import minimize

ns = dict(vars(CC))
ns.update(dict(a=a, root=ROOT, targets=targets, sets_arg=sets_arg, log={}, R1=R1, ACTIONS=ACTIONS, HEADS=HEADS, PRIOS=PRIOS, REC=REC,
               SENSORS=SENSORS, AffineMap=AffineMap, Data=Data, Recentre=Recentre, minimize=minimize))
t0 = time.time()
exec(compile(block, "check_confirm.py[main: development data .. recs]", "exec"), ns)
recs, ev, sets, pc = ns["recs"], ns["ev"], ns["sets"], ns["pc"]
print("candidates rebuilt in %.0f s; arms: %d" % (time.time() - t0, len(recs)), flush=True)

# ---------------------------------------------------------------- measures
gold_key = [pc.strict_key(pc.gold_norm(c)) for c in ev]
ref = recs["f16p"]
ref_key = [pc.strict_key(nm) for nm in ref]
M = {}
for st, ix in sets.items():
    for arm, rs in recs.items():
        k_ = [pc.strict_key(rs[j]) for j in ix]
        a_same = np.array([rs[j]["action"] == ref[j]["action"] for j in ix])
        s_diff = np.array([rs[j].get("sensor") != ref[j].get("sensor") for j in ix])
        p_diff = np.array([rs[j].get("priority") != ref[j].get("priority") for j in ix])
        flip = np.array([k_[t] != ref_key[j] for t, j in enumerate(ix)])
        ok = np.array([k_[t] == gold_key[j] for t, j in enumerate(ix)])
        ok_ref = np.array([ref_key[j] == gold_key[j] for j in ix])
        # identity: a record changes exactly when its action, sensor or priority changes
        assert np.array_equal(flip, (~a_same) | (a_same & (s_diff | p_diff))), (st, arm)
        M["%s %s" % (st, arm)] = {"flips": 100.0 * float(flip.mean()), "sensor_flips": 100.0 * float(s_diff.mean()), "accuracy": 100.0 * float(ok.mean()),
                                  "action_dis": 100.0 * float((~a_same).mean()), "sensor_dis": 100.0 * float((a_same & s_diff).mean()),
                                  "prio_dis": 100.0 * float((a_same & p_diff).mean()),
                                  "fixed_old": 100.0 * float((ok & ~ok_ref).mean()), "broke_old": 100.0 * float((~ok & ok_ref).mean()), "n": len(ix)}

# ---------------------------------------------------------------- self-check against the frozen runs
nchk = 0
for x in reg["rows"]:
    arm = x["arm"] if x["arm"] in ("tfidf", "rule") else "%s|%s" % (x["target"], x["arm"])
    m = M["%s %s" % (x["set"], arm)]
    acc_drop = M["%s f16p" % x["set"]]["accuracy"] - m["accuracy"]
    assert abs(m["flips"] - x["flips"]) < 1e-9 and abs(m["sensor_flips"] - x["sensor_flips"]) < 1e-9 and abs(acc_drop - x["accuracy_drop"]) < 1e-9, x
    nchk += 1
print("self-check passed: flips, sensor flips and accuracy drop equal the frozen run for %d of %d candidate-condition rows" % (nchk, len(reg["rows"])))
(OUT / ("fw_records_%s.json" % WHICH)).write_text(json.dumps({"which": WHICH, "measures": M, "self_check_rows": nchk,
                                                               "registered": str(registered)}, indent=1))
