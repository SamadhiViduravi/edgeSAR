"""Post hoc analyses of the set-C check confirmation asked for by the AI checks of manuscript v2.21 (28 Nov 2026).
NOT pre-specified: Table 7 was already known. Reads only the saved outputs of the single frozen run
(repo/check_confirmation/results/check_results.json and check_episodes.json); no model is run and nothing is refitted.

A. Shortlist of two among the six label-free options (unchanged, recentering, map, pseudo-label retraining, CORAL, Procrustes):
   - by the check (the two smallest check penalties),
   - by the record flips (the two smallest shares of changed records; label-free, counts every change equally),
   - a fixed pair chosen without looking at set C: the map and pseudo-label retraining.
   For each: does it contain the best option (smallest true penalty)? Excess missed share of the best option it keeps (pp).
B. The two conditions where H3 failed (Q4_K_M at high load, C1 and C2): map minus pseudo-label retraining, paired by episode,
   under the old records (check) and under gold records (true), with 95% paired episode-bootstrap intervals (10,000, seed 7).

    python shortlist_failures.py
"""
import json
from pathlib import Path

import numpy as np

from paths_v222 import OUT, REPO as _REPO

REPO = _REPO / "check_confirmation" / "results"
LF = ("rawp", "recp", "alnp", "plp", "coral", "proc")
NAME = {"rawp": "unchanged", "recp": "recentering", "alnp": "map", "plp": "pseudo-labels", "coral": "CORAL", "proc": "Procrustes"}
FIXED = ("alnp", "plp")
R = json.loads((REPO / "check_results.json").read_text())
E = json.loads((REPO / "check_episodes.json").read_text())["tasks"]


def keep_eval(sel, key, k=2):
    best = min(sel, key=lambda x: x["true_pp"])
    kept = sorted(sel, key=lambda x: x[key])[:k] if key else [x for x in sel if x["arm"] in FIXED]
    b = min(kept, key=lambda x: x["true_pp"])
    return {"kept": [x["arm"] for x in kept], "contains_best": best["arm"] in [x["arm"] for x in kept],
            "excess_pp": b["true_pp"] - best["true_pp"], "best": best["arm"]}


res = {"conditions": {}}
lines = ["# Shortlists of two label-free options on set C (post hoc, exploratory; v2.22)", "",
         "Source: the saved outputs of the single frozen run (`results/check_results.json`). Excess = true penalty of the better kept option "
         "minus that of the best of the six (pp).", "",
         "| Condition | Best option | Check: kept | Excess | Flips: kept | Excess | Fixed pair (map, pseudo-labels): excess |",
         "|---|---|---|---:|---|---:|---:|"]
for T in ("Q4_K_M", "Q3_K_M"):
    for st in ("C1", "C2"):
        for lev in ("L", "M", "H"):
            sel = [x for x in R["rows"] if x["target"] == T and x["set"] == st and x["level"] == lev and x["arm"] in LF]
            assert len(sel) == 6
            c = {"check": keep_eval(sel, "check_pp"), "flips": keep_eval(sel, "flips"), "fixed": keep_eval(sel, None),
                 "check_top1": keep_eval(sel, "check_pp", 1), "check_top3": keep_eval(sel, "check_pp", 3)}
            c["check_pair_is_fixed_pair"] = sorted(c["check"]["kept"]) == sorted(FIXED)
            res["conditions"]["%s %s %s" % (T, st, lev)] = c
            lines.append("| %s %s %s | %s | %s | %.2f | %s | %.2f | %.2f |" % (
                T, st, lev, NAME[c["check"]["best"]], " + ".join(NAME[a] for a in c["check"]["kept"]), c["check"]["excess_pp"],
                " + ".join(NAME[a] for a in c["flips"]["kept"]), c["flips"]["excess_pp"], c["fixed"]["excess_pp"]))
S = {}
for k in ("check", "flips", "fixed", "check_top1", "check_top3"):
    v = [c[k] for c in res["conditions"].values()]
    S[k] = {"contains_best": sum(x["contains_best"] for x in v), "max_excess_pp": max(x["excess_pp"] for x in v),
            "mean_excess_pp": float(np.mean([x["excess_pp"] for x in v])), "n_excess_gt_025": sum(x["excess_pp"] > 0.25 for x in v)}
S["check_pair_is_fixed_pair"] = sum(c["check_pair_is_fixed_pair"] for c in res["conditions"].values())
res["summary"] = S
lines += ["", "| Shortlist | Contains the best (of 12) | Largest excess (pp) | Mean excess (pp) |", "|---|---:|---:|---:|"]
for k, nm in (("check_top1", "check, top one (the H3 pick)"), ("check", "check, top two"), ("check_top3", "check, top three"),
              ("flips", "flips, top two"), ("fixed", "fixed pair: map and pseudo-labels")):
    lines.append("| %s | %d | %.2f | %.3f |" % (nm, S[k]["contains_best"], S[k]["max_excess_pp"], S[k]["mean_excess_pp"]))
lines += ["", "The check's top two were the fixed pair in %d of 12 conditions." % S["check_pair_is_fixed_pair"]]

# ------------------------------------------------------------------ B. the two H3 failures, paired by episode
rng = np.random.default_rng(7)
fail = {}
lines += ["", "## The two H3 failures (Q4_K_M, high load): map minus pseudo-label retraining, paired by episode", "",
          "| Set | Under old records (check), pp (95% CI) | Under gold records (true), pp (95% CI) | True penalty of the map | of pseudo-labels | Episodes |",
          "|---|---|---|---:|---:|---:|"]
for st in ("C1", "C2"):
    out = {}
    for truth in ("referee", "gold"):
        t = E["%s_H_%s_default" % (st, truth)]
        n = np.asarray(t["n"])
        m = {k: np.asarray(v) for k, v in t["missed"].items()}
        a, p, f = m["Q4_K_M|alnp"], m["Q4_K_M|plp"], m["f16p"]
        d = 100.0 * (a.sum() - p.sum()) / n.sum()
        ne = len(n)
        bs = np.empty(10000)
        for b in range(10000):
            ix = rng.integers(0, ne, ne)
            bs[b] = 100.0 * (a[ix].sum() - p[ix].sum()) / n[ix].sum()
        out[truth] = {"diff_pp": d, "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                      "pen_map": 100.0 * (a.sum() - f.sum()) / n.sum(), "pen_pl": 100.0 * (p.sum() - f.sum()) / n.sum(),
                      "episodes": ne, "episodes_map_worse": int((a > p).sum()), "episodes_pl_worse": int((p > a).sum())}
    # consistency with the registered rows
    rr = {x["arm"]: x for x in R["rows"] if x["target"] == "Q4_K_M" and x["set"] == st and x["level"] == "H"}
    assert abs(out["gold"]["pen_map"] - rr["alnp"]["true_pp"]) < 1e-9 and abs(out["referee"]["pen_map"] - rr["alnp"]["check_pp"]) < 1e-9
    assert abs(out["gold"]["pen_pl"] - rr["plp"]["true_pp"]) < 1e-9 and abs(out["referee"]["pen_pl"] - rr["plp"]["check_pp"]) < 1e-9
    fail[st] = out
    lines.append("| %s | %+.2f (%+.2f to %+.2f) | %+.2f (%+.2f to %+.2f) | %+.2f | %+.2f | %d |" % (
        st, out["referee"]["diff_pp"], *out["referee"]["ci95"], out["gold"]["diff_pp"], *out["gold"]["ci95"],
        out["gold"]["pen_map"], out["gold"]["pen_pl"], out["gold"]["episodes"]))
res["h3_failures"] = fail
(OUT / "shortlist_failures.json").write_text(json.dumps(res, indent=1))
(OUT / "shortlist_failures.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
