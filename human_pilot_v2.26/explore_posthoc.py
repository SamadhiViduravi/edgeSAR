"""EXPLORATORY, POST HOC (written 14 Dec 2026 after the frozen analysis showed that most action records became NO_ACTION).
Not part of the hashed plan. Two questions:
 1. Head level: how often does each reader's action head (before the landmark/incident string matcher) give the intended action?
 2. What if the landmark matcher ignored upper/lower case (one-line change, applied to every reader the same way)?
Uses the same frozen readers, the same intended (INTERIM) labels and the same episode/bootstrapping code as analyze.py."""
import json, sys, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze as A

eng = A.load_engine()
pb = eng.pb
cases = [json.loads(l) for l in open(HERE / "cases_human.jsonl", encoding="utf-8")]
z = np.load(HERE / "human_vectors.npz")
ids = [str(x) for x in z["ids"]]
pos = {k: i for i, k in enumerate(ids)}
hum = np.array([pos[c["id"]] for c in cases])
F = np.asarray(z["f16_gpu"], dtype=np.float64)[hum]
Q = np.asarray(z["q4_gpu"], dtype=np.float64)[hum]
gold0 = [c["intended"] for c in cases]
out = {"note": "EXPLORATORY, POST HOC; intended (card) labels; GPU vectors"}

# 1. head level
heads = {"f16p": eng._logits(eng.ref, F), "rawp": eng._logits(eng.ref, Q), "recp": eng._logits(eng.ref, eng.rec(Q)),
         "alnp": eng._logits(eng.ref, eng.aln(Q)), "q4p": eng._logits(eng.mat, Q)}
hl = {}
for arm, lg in heads.items():
    act = [eng.ACTIONS[int(lg["action"][j].argmax())] for j in range(len(cases))]
    ok = [a == g["action"] for a, g in zip(act, gold0)]
    hl[arm] = {"action_head_acc": float(np.mean(ok)), "agree_with_f16p": None}
f16a = [eng.ACTIONS[int(heads["f16p"]["action"][j].argmax())] for j in range(len(cases))]
for arm, lg in heads.items():
    act = [eng.ACTIONS[int(lg["action"][j].argmax())] for j in range(len(cases))]
    hl[arm]["agree_with_f16p"] = float(np.mean([a == b for a, b in zip(act, f16a)]))
out["head_level"] = hl

# 2. case-insensitive landmark matching
orig = pb._mentioned_landmarks
def ci(text):
    t = text.lower(); found = []
    for lm in pb.LANDMARKS:
        i = t.find(lm.lower())
        if i >= 0:
            found.append((i, lm))
    return [lm for _, lm in sorted(found)]
res = {}
for name, fn in (("exact_case", orig), ("ignore_case", ci)):
    pb._mentioned_landmarks = fn
    gold = [eng.pc.validate(g, c)[0] if g["action"] != "NO_ACTION" else {"action": "NO_ACTION"} for g, c in zip(gold0, cases)]
    recs = A.records_for(eng, cases, F, Q)
    res[name] = {"records": A.record_scores(eng, recs, gold), "missions": A.mission_scores(eng, cases, gold, recs)}
pb._mentioned_landmarks = orig
out["matcher"] = res
(HERE / "results_posthoc_exploratory.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

L = ["# Human-written pilot: POST HOC exploratory checks (not in the hashed plan)", "",
     "Intended (card) labels, GPU vectors, 110 messages from 12 writers. Written after the frozen analysis was seen.", "",
     "## 1. Action head alone (before the landmark/incident string matcher)", "", "| Reader | Action head = intended | Same action as FP16 head |", "|---|---:|---:|"]
for arm, v in hl.items():
    L.append("| %s | %.1f%% | %.1f%% |" % (arm, 100 * v["action_head_acc"], 100 * v["agree_with_f16p"]))
L += ["", "## 2. Landmark matcher: exact case (frozen pipeline) vs ignore case (post hoc)", "",
      "| Reader | Whole record, exact | Whole record, ignore case | Action, exact | Action, ignore case |", "|---|---:|---:|---:|---:|"]
for arm in res["exact_case"]["records"]:
    a, b = res["exact_case"]["records"][arm], res["ignore_case"]["records"][arm]
    L.append("| %s | %.1f%% | %.1f%% | %.1f%% | %.1f%% |" % (arm, 100 * a["whole_record"], 100 * b["whole_record"], 100 * a["action"], 100 * b["action"]))
for lv in A.LEVELS:
    L += ["", "### Missions, load %s (missed %% of real incidents; difference vs FP16 reader, pp, 95%% range)" % lv, "",
          "| Reader | Exact case | Ignore case |", "|---|---|---|"]
    for arm in res["exact_case"]["missions"][lv]["arms"]:
        cell = []
        for name in ("exact_case", "ignore_case"):
            v = res[name]["missions"][lv]["arms"][arm]
            s = "%.2f%%" % v["pct"]
            if "diff_pp" in v:
                s += " (%+.2f; %+.2f to %+.2f)" % (v["diff_pp"], v["lo_pp"], v["hi_pp"])
            cell.append(s)
        L.append("| %s | %s | %s |" % (arm, cell[0], cell[1]))
(HERE / "results_posthoc_exploratory.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
