"""Exploratory (v2.22, 28 Nov 2026): a field-weighted disagreement score as a cheap, consequence-aware rival of the mission check.
Design fixed before the score was computed on set C:
  score = w_a * action_dis + w_s * sensor_dis + w_p * prio_dis   (percent of reports whose field differs from the old record; fw_records.py)
  weights: for each load, non-negative least squares of the TRUE penalty on the three shares over the 39 candidates of sets A and B
           (the earlier exploratory run R11 on the first confirmation's sets; Q4_K_M), with the penalty and the shares centred within each
           set; then frozen and applied unchanged to set C (both targets) at the same load.
  compared with the mission check and the whole-record flips, per condition: Spearman correlation with the true penalty over 39 candidates,
  the loss of its pick among the six label-free options, and the excess of the better of its two smallest options.
Sensitivity: one set of weights pooled over the three loads.

    python fw_analysis.py
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import nnls
from scipy.stats import spearmanr

from paths_v222 import OUT, REPO

CC = REPO / "check_confirmation"
LF = ("rawp", "recp", "alnp", "plp", "coral", "proc")
F3 = ("action_dis", "sensor_dis", "prio_dis")
mAB = json.loads((OUT / "fw_records_AB.json").read_text())["measures"]
mC = json.loads((OUT / "fw_records_C.json").read_text())["measures"]
rAB = json.loads((CC / "exploratory_R11_setsAB" / "check_results.json").read_text())["rows"]
rC = json.loads((CC / "results" / "check_results.json").read_text())["rows"]


def feat(M, x):
    arm = x["arm"] if x["arm"] in ("tfidf", "rule") else "%s|%s" % (x["target"], x["arm"])
    m = M["%s %s" % (x["set"], arm)]
    return [m[f] for f in F3]


def fit(levels):
    Xs, ys = [], []
    for lev in levels:
        for st in ("A", "B"):
            sel = [x for x in rAB if x["set"] == st and x["level"] == lev]
            assert len(sel) == 39
            X = np.array([feat(mAB, x) for x in sel])
            y = np.array([x["true_pp"] for x in sel])
            Xs.append(X - X.mean(0))
            ys.append(y - y.mean())
    w, _ = nnls(np.vstack(Xs), np.concatenate(ys))
    return w


W = {lev: fit([lev]) for lev in ("L", "M", "H")}
W_pooled = fit(["L", "M", "H"])


def rho(a, b):
    return float(spearmanr(a, b).correlation)


def evaluate(weights):
    res = {}
    for T in ("Q4_K_M", "Q3_K_M"):
        for st in ("C1", "C2"):
            for lev in ("L", "M", "H"):
                sel = [x for x in rC if x["target"] == T and x["set"] == st and x["level"] == lev]
                w = weights[lev] if isinstance(weights, dict) else weights
                for x in sel:
                    x = x
                sc = {x["arm"]: float(np.dot(w, feat(mC, x))) for x in sel}
                t = [x["true_pp"] for x in sel]
                r = {"field_weighted": rho([sc[x["arm"]] for x in sel], t), "check": rho([x["check_pp"] for x in sel], t),
                     "flips": rho([x["flips"] for x in sel], t)}
                lf = [x for x in sel if x["arm"] in LF]
                best = min(lf, key=lambda x: x["true_pp"])["true_pp"]
                out = {"spearman": r}
                for nm, key in (("field_weighted", lambda x: sc[x["arm"]]), ("check", lambda x: x["check_pp"]), ("flips", lambda x: x["flips"])):
                    o = sorted(lf, key=key)
                    out[nm + "_pick_loss_pp"] = o[0]["true_pp"] - best
                    out[nm + "_top2_excess_pp"] = min(o[0]["true_pp"], o[1]["true_pp"]) - best
                    out[nm + "_top2"] = [o[0]["arm"], o[1]["arm"]]
                res["%s %s %s" % (T, st, lev)] = out
    return res


def summary(res):
    s = {}
    for nm in ("field_weighted", "check", "flips"):
        v = [c["spearman"][nm] for c in res.values()]
        s[nm] = {"spearman_min": min(v), "spearman_max": max(v), "spearman_median": float(np.median(v)),
                 "pick_within_025": sum(c[nm + "_pick_loss_pp"] <= 0.25 for c in res.values()),
                 "pick_best": sum(c[nm + "_pick_loss_pp"] <= 1e-12 for c in res.values()),
                 "pick_loss_max": max(c[nm + "_pick_loss_pp"] for c in res.values()),
                 "top2_contains_best": sum(c[nm + "_top2_excess_pp"] <= 1e-12 for c in res.values()),
                 "top2_excess_max": max(c[nm + "_top2_excess_pp"] for c in res.values())}
    s["check_above_field_weighted"] = sum(c["spearman"]["check"] > c["spearman"]["field_weighted"] for c in res.values())
    return s


main, pooled = evaluate(W), evaluate(W_pooled)
S, Sp = summary(main), summary(pooled)
res = {"weights_per_load": {k: v.tolist() for k, v in W.items()}, "weights_pooled": W_pooled.tolist(), "fields": F3,
       "per_condition": main, "summary": S, "pooled_per_condition": pooled, "pooled_summary": Sp}
(OUT / "fw_analysis.json").write_text(json.dumps(res, indent=1))

L = ["# Field-weighted disagreement score against the mission check (set C; exploratory, v2.22)", "",
     "Weights (pp of true penalty per percentage point of reports; fitted on sets A and B, then frozen):", ""]
for lev in ("L", "M", "H"):
    L.append("* %s load: action %.3f, sensor %.3f, priority %.3f" % ((lev,) + tuple(W[lev])))
L.append("* pooled: action %.3f, sensor %.3f, priority %.3f" % tuple(W_pooled))
L += ["", "| Condition | Spearman: field-weighted | check | flips | Pick loss (pp): field-weighted | check | Top-two excess (pp): field-weighted | check |",
      "|---|---:|---:|---:|---:|---:|---:|---:|"]
for k, c in main.items():
    L.append("| %s | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f |" % (k, c["spearman"]["field_weighted"], c["spearman"]["check"], c["spearman"]["flips"],
                                                                   c["field_weighted_pick_loss_pp"], c["check_pick_loss_pp"],
                                                                   c["field_weighted_top2_excess_pp"], c["check_top2_excess_pp"]))
L += ["", "| Score | Spearman (min to max; median) | Pick best / within 0.25 pp (of 12) | Largest pick loss | Top two contain best (of 12) | Largest top-two excess |",
      "|---|---|---|---:|---:|---:|"]
for nm, lab in (("check", "mission check"), ("field_weighted", "field-weighted (per-load weights)"), ("flips", "flips")):
    s = S[nm]
    L.append("| %s | %.2f to %.2f; %.2f | %d / %d | %.2f | %d | %.2f |" % (lab, s["spearman_min"], s["spearman_max"], s["spearman_median"], s["pick_best"],
                                                                      s["pick_within_025"], s["pick_loss_max"], s["top2_contains_best"], s["top2_excess_max"]))
s = Sp["field_weighted"]
L.append("| field-weighted (pooled weights) | %.2f to %.2f; %.2f | %d / %d | %.2f | %d | %.2f |" % (s["spearman_min"], s["spearman_max"], s["spearman_median"],
                                                                                          s["pick_best"], s["pick_within_025"], s["pick_loss_max"],
                                                                                          s["top2_contains_best"], s["top2_excess_max"]))
L += ["", "The check's Spearman correlation was higher than the field-weighted score's in %d of 12 conditions (pooled weights: %d of 12)." % (
    S["check_above_field_weighted"], Sp["check_above_field_weighted"])]
(OUT / "fw_analysis.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
