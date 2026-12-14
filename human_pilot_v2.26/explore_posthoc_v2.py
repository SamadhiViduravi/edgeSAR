"""EXPLORATORY, POST HOC (14 Dec 2026, evening), after the CPU-only re-run (D6). Extends explore_posthoc.py:
GPU and CPU vectors; action head alone (with a bootstrap over messages); CPU-vs-GPU changes; frozen matcher vs a matcher that ignores
upper/lower case (D7). Same frozen readers, intended (card) labels, same episodes and episode bootstrap as analyze.py."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze as A

eng = A.load_engine(); pb = eng.pb
cases = [json.loads(l) for l in open(HERE / "cases_human.jsonl", encoding="utf-8")]
z = np.load(HERE / "human_vectors_joined.npz")
pos = {str(k): i for i, k in enumerate(z["ids"])}
hum = np.array([pos[c["id"]] for c in cases])
V = {k: np.asarray(z[k], dtype=np.float64)[hum] for k in ("f16_gpu", "q4_gpu", "f16_cpu", "q4_cpu")}
gold0 = [c["intended"] for c in cases]
ARMS = ("f16p", "rawp", "recp", "alnp", "q4p")

def head_actions(F, Q):
    lg = {"f16p": eng._logits(eng.ref, F), "rawp": eng._logits(eng.ref, Q), "recp": eng._logits(eng.ref, eng.rec(Q)),
          "alnp": eng._logits(eng.ref, eng.aln(Q)), "q4p": eng._logits(eng.mat, Q)}
    return {a: np.array([eng.ACTIONS[int(l["action"][j].argmax())] for j in range(len(cases))]) for a, l in lg.items()}

orig = pb._mentioned_landmarks
def ci(text):
    t = text.lower(); found = [(t.find(lm.lower()), lm) for lm in pb.LANDMARKS if t.find(lm.lower()) >= 0]
    return [lm for _, lm in sorted(found)]

out = {"note": "EXPLORATORY, POST HOC; intended (card) labels"}
gi = np.array([g["action"] for g in gold0])
rng = np.random.RandomState(7); bidx = rng.randint(0, len(cases), size=(10000, len(cases)))
H = {}
for dev in ("gpu", "cpu"):
    ha = head_actions(V["f16_" + dev], V["q4_" + dev])
    H[dev] = ha
    d = {}
    for a in ARMS:
        ok = (ha[a] == gi).astype(float)
        d[a] = {"acc": float(ok.mean())}
        if a != "f16p":
            diff = ok - (ha["f16p"] == gi).astype(float)
            bs = diff[bidx].mean(1)
            d[a].update(diff=float(diff.mean()), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)),
                        same_as_f16=float((ha[a] == ha["f16p"]).mean()))
    out["head_" + dev] = d
out["head_cpu_vs_gpu_changed"] = {a: float((H["cpu"][a] != H["gpu"][a]).mean()) for a in ARMS}

res = {}
for mname, fn in (("exact_case", orig), ("ignore_case", ci)):
    pb._mentioned_landmarks = fn
    gold = [eng.pc.validate(g, c)[0] if g["action"] != "NO_ACTION" else {"action": "NO_ACTION"} for g, c in zip(gold0, cases)]
    R = {}
    for dev in ("gpu", "cpu"):
        recs = A.records_for(eng, cases, V["f16_" + dev], V["q4_" + dev])
        R[dev] = {"records": A.record_scores(eng, recs, gold), "missions": A.mission_scores(eng, cases, gold, recs), "_recs": recs}
    R["cpu_vs_gpu_record_changed"] = {a: float(np.mean([eng.pc.strict_key(x) != eng.pc.strict_key(y) for x, y in zip(R["cpu"]["_recs"][a], R["gpu"]["_recs"][a])])) for a in ARMS}
    for dev in ("gpu", "cpu"):
        R[dev].pop("_recs")
    res[mname] = R
pb._mentioned_landmarks = orig
out["matcher"] = res
(HERE / "results_posthoc_v2.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

L = ["# Human-written pilot, POST HOC exploratory checks v2 (GPU and CPU-only vectors)", "",
     "Intended (card) labels; 110 messages from 12 writers. Written after the frozen results were seen (deviations D6, D7).", "",
     "## Action head alone (before the landmark/incident string matcher)", "",
     "| Reader | GPU: = intended | vs FP16 head, pp (95% CI, bootstrap over messages) | same action as FP16 head | CPU: = intended | changed CPU vs GPU |", "|---|---:|---|---:|---:|---:|"]
for a in ARMS:
    g, c = out["head_gpu"][a], out["head_cpu"][a]
    diff = "" if a == "f16p" else "%+.1f (%+.1f to %+.1f)" % (100 * g["diff"], 100 * g["lo"], 100 * g["hi"])
    same = "" if a == "f16p" else "%.1f%%" % (100 * g["same_as_f16"])
    L.append("| %s | %.1f%% | %s | %s | %.1f%% | %.1f%% |" % (a, 100 * g["acc"], diff, same, 100 * c["acc"], 100 * out["head_cpu_vs_gpu_changed"][a]))
for mname in ("exact_case", "ignore_case"):
    R = res[mname]
    L += ["", "## Matcher: %s%s" % (mname, " (frozen pipeline)" if mname == "exact_case" else " (post hoc)"), "",
          "| Reader | Whole record GPU | Action GPU | Whole record CPU | Records changed CPU vs GPU |", "|---|---:|---:|---:|---:|"]
    for a in R["gpu"]["records"]:
        ch = R["cpu_vs_gpu_record_changed"].get(a)
        L.append("| %s | %.1f%% | %.1f%% | %.1f%% | %s |" % (a, 100 * R["gpu"]["records"][a]["whole_record"], 100 * R["gpu"]["records"][a]["action"],
                 100 * R["cpu"]["records"][a]["whole_record"], "" if ch is None else "%.1f%%" % (100 * ch)))
    for dev in ("gpu", "cpu"):
        L += ["", "Missions, %s vectors (missed %% of real incidents; vs FP16 reader in pp, episode bootstrap; episodes reuse the same messages, so the ranges are too narrow)" % dev.upper(), "",
              "| Reader | L | M | H |", "|---|---|---|---|"]
        for a in R[dev]["missions"]["M"]["arms"]:
            cells = []
            for lv in A.LEVELS:
                v = R[dev]["missions"][lv]["arms"][a]
                s = "%.2f%%" % v["pct"]
                if "diff_pp" in v:
                    s += " (%+.2f; %+.2f to %+.2f)" % (v["diff_pp"], v["lo_pp"], v["hi_pp"])
                cells.append(s)
            L.append("| %s | %s |" % (a, " | ".join(cells)))
(HERE / "results_posthoc_v2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
