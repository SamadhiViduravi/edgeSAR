"""Step 3 of the human-written pilot: score the frozen readers on the human messages. Fixed and hashed BEFORE any vector was extracted.

Nothing is fitted or tuned on the human messages: the readers are the paper's (classifiers, recentre, alignment map, all-label retraining on the
1,000 synthetic development reports; TF-IDF; keyword rules), loaded through the product's engine (V1_COMPLETE/apps/api/edgesar_lab).

Labels: labels_settled.json (two independent labellers, protocol section 8) when it exists; otherwise the cards' intended labels, and every
output is marked INTERIM (deviation D1). The 100-label retraining draws of the protocol are not in this interim run (D3).

Outputs results_human_pilot.json and results_human_pilot.md.
Usage: python analyze.py human_vectors.npz        (EDGESAR_ROOT and EDGESAR_FRESH_VECTORS as for the product)
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "V1_COMPLETE" / "apps" / "api"))
LEVELS = ("L", "M", "H")
SEEDS = (11, 12, 13)
R = 20
ARMS = ("f16p", "rawp", "recp", "alnp", "q4p", "tfidf", "rule")
N_BOOT, BOOT_SEED = 10000, 7


def load_engine():
    from edgesar_lab import config, engine
    eng = engine.Engine(config.discover())
    eng.load()
    return eng


def records_for(eng, cases, F, Q):
    """Records of every reader for every case. F, Q: hidden vectors (n x 2048) from FP16 and Q4 (None if missing)."""
    pc, pb = eng.pc, eng.pb
    P = {}
    if F is not None:
        P["f16p"] = eng._logits(eng.ref, F)
    if Q is not None:
        P["rawp"] = eng._logits(eng.ref, Q)
        P["recp"] = eng._logits(eng.ref, eng.rec(Q))
        P["alnp"] = eng._logits(eng.ref, eng.aln(Q))
        P["q4p"] = eng._logits(eng.mat, Q)
    out = {}
    for arm, lg in P.items():
        out[arm] = []
        for j, c in enumerate(cases):
            act = eng.ACTIONS[int(lg["action"][j].argmax())]
            s = eng.SENSORS[int(lg["sensor"][j].argmax())]
            p = eng.PRIOS[int(lg["prio"][j].argmax())]
            out[arm].append(pc.validate(pb._assemble(c, act, s, int(p)), c)[0])
    out["tfidf"] = [pc.validate(r, c)[0] for r, c in zip(eng.tfidf.predict(cases), cases)]
    out["rule"] = [pc.validate(pb.rule_decision(c), c)[0] for c in cases]
    return out


def record_scores(eng, recs, gold):
    sk = eng.pc.strict_key
    out = {}
    for arm, rs in recs.items():
        exact = [sk(r) == sk(g) for r, g in zip(rs, gold)]
        act = [r["action"] == g["action"] for r, g in zip(rs, gold)]
        out[arm] = {"whole_record": float(np.mean(exact)), "action": float(np.mean(act)), "n": len(rs)}
    return out


def episodes(eng, cases, gold, level, seed):
    from shield.episodes import LEVEL_GAP_S
    from shield.sim import Episode, ReportEvent
    rng = np.random.RandomState(seed)
    order = list(rng.permutation(len(cases)))
    eps = []
    for e in range(len(order) // R):
        t, evs = 0.0, []
        for j, i in enumerate(order[e * R:(e + 1) * R]):
            if j > 0:
                t += float(rng.exponential(LEVEL_GAP_S[level]))
            c = cases[i]
            evs.append(ReportEvent(round(t, 3), c["id"], c["id"], [dict(r) for r in c["open"]], gold[i]))
        eps.append(Episode("human-%s-s%d-e%02d" % (level, seed, e), evs, level))
    return eps


def mission_scores(eng, cases, gold, recs):
    services = {}
    for arm, rs in recs.items():
        cands, hier, conf = {}, {}, {}
        for c, r in zip(cases, rs):
            cc = {"key": eng.pc.strict_key(r), "norm": r, "score": 1.0}
            cands[c["id"]], hier[c["id"]], conf[c["id"]] = [cc], cc, 1.0
        services[arm] = eng.Service(cands, hier, conf)
    out = {}
    for lv in LEVELS:
        rows = []                       # one row per (seed, episode): missed per arm and incidents
        for seed in SEEDS:
            for ep in episodes(eng, cases, gold, lv, seed):
                row = {"episode": ep.id}
                for arm in ("gold",) + tuple(recs):
                    sim = eng.new_sim()
                    r = sim.run(ep, None, "gold", oracle=True) if arm == "gold" else sim.run(ep, eng.CommitPolicy(services[arm]), arm)
                    row[arm] = int(r["counts"]["late"] + r["counts"]["unverified"])
                    row["n"] = int(r["counts"]["n"])
                rows.append(row)
        n = np.array([r["n"] for r in rows], float)
        lvout = {"episodes": len(rows), "incidents": int(n.sum()), "arms": {}}
        for arm in ("gold",) + tuple(recs):
            m = np.array([r[arm] for r in rows], float)
            lvout["arms"][arm] = {"missed": int(m.sum()), "pct": float(m.sum() / n.sum() * 100) if n.sum() else 0.0}
        if "f16p" in recs:
            base = np.array([r["f16p"] for r in rows], float)
            rng = np.random.RandomState(BOOT_SEED)
            idx = rng.randint(0, len(rows), size=(N_BOOT, len(rows)))
            for arm in recs:
                if arm == "f16p":
                    continue
                m = np.array([r[arm] for r in rows], float)
                d = (m[idx].sum(1) - base[idx].sum(1)) / n[idx].sum(1)
                lvout["arms"][arm].update(diff_pp=float((m.sum() - base.sum()) / n.sum() * 100), lo_pp=float(np.percentile(d, 2.5) * 100),
                                          hi_pp=float(np.percentile(d, 97.5) * 100))
        out[lv] = lvout
    return out


def main(npz_path):
    eng = load_engine()
    cases = [json.loads(l) for l in open(HERE / "cases_human.jsonl", encoding="utf-8")]
    lab = HERE / "labels_settled.json"
    interim = not lab.exists()
    if interim:
        gold = [c["intended"] for c in cases]
    else:
        settled = json.loads(lab.read_text(encoding="utf-8"))
        gold = [settled[c["id"]] for c in cases]
    gold = [eng.pc.validate(g, c)[0] if g["action"] != "NO_ACTION" else {"action": "NO_ACTION"} for g, c in zip(gold, cases)]

    z = np.load(npz_path, allow_pickle=False)
    ids = [str(x) for x in z["ids"]]
    info = json.loads(str(z["info"]))
    pos = {k: i for i, k in enumerate(ids)}
    hum = np.array([pos[c["id"]] for c in cases])
    vec = {k: np.asarray(z[k], dtype=np.float64) for k in ("f16_gpu", "q4_gpu", "q4_cpu", "f16_cpu") if k in z.files}
    res = {"interim_intended_labels": interim, "n_messages": len(cases), "n_writers": len({c["writer"] for c in cases}),
           "settings": info, "analysis_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}

    # 1. does the laptop reproduce the paper's saved GPU vectors? (reference reports)
    ref = [(i, k[4:]) for i, k in enumerate(ids) if k.startswith("ref_")]
    chk = {}
    for name, saved in (("f16_gpu", eng.Fe), ("q4_gpu", eng.Qe), ("q4_cpu", eng.Qe), ("f16_cpu", eng.Fe)):
        if name not in vec:
            continue
        cos = []
        for i, rid in ref:
            a, b = vec[name][i], saved[eng.index[rid]]
            cos.append(float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b))))
        chk[name] = {"min_cosine_vs_saved_gpu": min(cos), "mean_cosine": float(np.mean(cos))}
    res["reference_check"] = chk

    # 2. records and record accuracy (GPU = the paper's setting; CPU = deployment check)
    settings = {"gpu": (vec.get("f16_gpu"), vec.get("q4_gpu")), "cpu": (vec.get("f16_cpu"), vec.get("q4_cpu"))}
    recs = {}
    for s, (F, Q) in settings.items():
        if F is None and Q is None:
            continue
        recs[s] = records_for(eng, cases, None if F is None else F[hum], None if Q is None else Q[hum])
        res["records_" + s] = record_scores(eng, recs[s], gold)

    # 3. CPU vs GPU: how many records change
    if "gpu" in recs and "cpu" in recs:
        sk = eng.pc.strict_key
        res["cpu_vs_gpu_changed"] = {arm: float(np.mean([sk(a) != sk(b) for a, b in zip(recs["gpu"][arm], recs["cpu"][arm])]))
                                     for arm in recs["cpu"] if arm in recs["gpu"] and arm not in ("tfidf", "rule")}

    # 4. missions (exploratory: 5 episodes of 20 per arrival seed, seeds 11-13, pooled; not independent)
    if "cpu" in recs and "f16p" not in recs["cpu"] and "gpu" in recs and "f16p" in recs["gpu"]:
        recs["cpu"]["f16p"] = recs["gpu"]["f16p"]        # FP16 on the CPU missing: the reference is FP16 on the GPU (cross-backend)
        res["cpu_reference"] = "FP16 on the GPU"
    with eng.sim_lock:
        for s in recs:
            res["missions_" + s] = mission_scores(eng, cases, gold, recs[s])
    (HERE / "results_human_pilot.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_md(res)
    print((HERE / "results_human_pilot.md").read_text(encoding="utf-8"))


def write_md(res):
    L = ["# Human-written pilot: results%s" % (" (INTERIM: card-intended labels, not the independent labels)" if res["interim_intended_labels"] else ""), "",
         "%d messages from %d writers. Readers frozen (fitted on synthetic development reports only)." % (res["n_messages"], res["n_writers"]), "",
         "## Laptop reproduces the paper's GPU vectors (reference reports)", ""]
    for k, v in res["reference_check"].items():
        L.append("- %s: minimum cosine %.6f, mean %.6f" % (k, v["min_cosine_vs_saved_gpu"], v["mean_cosine"]))
    for s in ("gpu", "cpu"):
        if "records_" + s not in res:
            continue
        L += ["", "## Records (%s)" % s.upper(), "", "| Reader | Whole record | Action |", "|---|---:|---:|"]
        for arm, v in res["records_" + s].items():
            L.append("| %s | %.1f%% | %.1f%% |" % (arm, v["whole_record"] * 100, v["action"] * 100))
    if "cpu_vs_gpu_changed" in res:
        L += ["", "## CPU vs GPU: share of records that change", ""] + ["- %s: %.1f%%" % (a, v * 100) for a, v in res["cpu_vs_gpu_changed"].items()]
    for s in ("gpu", "cpu"):
        if "missions_" + s not in res:
            continue
        L += ["", "## Missions (%s; exploratory, episodes pooled over 3 arrival seeds)" % s.upper(), "",
              "| Load | Reader | Missed | Missed % | vs FP16 (pp, 95% range) |", "|---|---|---:|---:|---|"]
        for lv, b in res["missions_" + s].items():
            for arm, v in b["arms"].items():
                d = "%+.2f (%+.2f to %+.2f)" % (v["diff_pp"], v["lo_pp"], v["hi_pp"]) if "diff_pp" in v else ""
                L.append("| %s | %s | %d of %d | %.2f | %s |" % (lv, arm, v["missed"], b["incidents"], v["pct"], d))
    (HERE / "results_human_pilot.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
