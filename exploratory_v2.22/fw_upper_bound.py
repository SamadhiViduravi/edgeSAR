"""Exploratory (v2.22): how good could ANY non-negative field weighting be on set C? Weights fitted on each set-C condition itself
(in-sample, optimistic upper bound for a field-weighted score); also with weights refitted per load on set C (both targets, both sets)."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import nnls
from scipy.stats import spearmanr
import fw_analysis as FA

res = {}
for T in ("Q4_K_M", "Q3_K_M"):
    for st in ("C1", "C2"):
        for lev in ("L", "M", "H"):
            sel = [x for x in FA.rC if x["target"] == T and x["set"] == st and x["level"] == lev]
            X = np.array([FA.feat(FA.mC, x) for x in sel]); y = np.array([x["true_pp"] for x in sel])
            w, _ = nnls(X - X.mean(0), y - y.mean())
            res["%s %s %s" % (T, st, lev)] = {"w": w.tolist(), "spearman_in_sample": float(spearmanr(X @ w, y).correlation),
                                             "check": float(spearmanr([x["check_pp"] for x in sel], y).correlation)}
v = [c["spearman_in_sample"] for c in res.values()]
k = sum(c["check"] > c["spearman_in_sample"] for c in res.values())
out = {"per_condition": res, "in_sample_min": min(v), "in_sample_max": max(v), "in_sample_median": float(np.median(v)), "check_higher": k}
(FA.OUT / "fw_upper_bound.json").write_text(json.dumps(out, indent=1))
for kk, c in res.items():
    print(kk, "in-sample %.2f  check %.2f  w=%s" % (c["spearman_in_sample"], c["check"], np.round(c["w"], 3)))
print("in-sample field-weighted Spearman %.2f to %.2f (median %.2f); check higher in %d of 12" % (min(v), max(v), np.median(v), k))
