"""Step 1 of the human-written pilot: turn the study export into cases and model prompts. Run BEFORE any hidden vector is extracted.

Input : the Google Sheet export (Reports, Cards, Writers tabs).
Output: cases_human.jsonl   one case per included message, in the paper's case format
        excluded.json       every left-out message and why
        prompts.json        the exact model prompts (paper code: heads_common.prompt_for(case, "prefix")), plus 8 reference reports
                            from the paper's fresh set whose saved GPU vectors are known (to check the laptop reproduces them)

Fixed choices (protocol v1, 1 Dec 2026, and the dated deviations in DEVIATIONS.md):
* exclusion: big_chunk AND fast_typing; writer asked for deletion; personal data;  plus D2: the researcher's own test accounts (W001, W002).
* source: "Ground team" for every message (the cards cast the writer as a helper walking around; the prompt needs a source word).
* time and open cases: from the card the message was written for.
* labels: INTENDED card labels are stored as `intended` only. They are not gold (protocol section 8). The analysis uses the two labellers'
  settled labels when they exist; an interim analysis on intended labels is marked as such (D1).
"""
import hashlib
import json
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
RESEARCHER_ACCOUNTS = {"W001", "W002"}          # D2
SOURCE = "Ground team"


def rows(ws):
    it = ws.iter_rows(values_only=True)
    head = next(it)
    return [dict(zip(head, r)) for r in it if r and r[0]]


def intended(card):
    a = card["intended_action"]
    if a == "NO_ACTION":
        return {"action": "NO_ACTION"}
    if a == "CREATE_VERIFICATION":
        return {"action": a, "landmark": card["intended_landmark"], "sensor": card["intended_sensor"], "priority": int(card["intended_priority"])}
    if a == "UPDATE_INCIDENT":
        return {"action": a, "incident": card["intended_incident"], "landmark": card["intended_landmark"], "sensor": card["intended_sensor"],
                "priority": int(card["intended_priority"])}
    if a == "CLOSE_INCIDENT":
        return {"action": a, "incident": card["intended_incident"]}
    raise ValueError(a)


def main(xlsx, engine_root=None):
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    reports, cards = rows(wb["Reports"]), {c["card_id"]: c for c in rows(wb["Cards"])}
    cases, excluded = [], []
    for r in sorted(reports, key=lambda x: str(x["created_at"])):
        flags = set(filter(None, str(r.get("flags") or "").split(",")))
        why = None
        if r["writer_id"] in RESEARCHER_ACCOUNTS:
            why = "researcher's own test account (D2)"
        elif {"big_chunk", "fast_typing"} <= flags:
            why = "big_chunk and fast_typing (protocol 7)"
        elif str(r.get("status") or "ok") != "ok":
            why = "status " + str(r.get("status"))
        if why:
            excluded.append({"report_id": r["report_id"], "writer_id": r["writer_id"], "reason": why})
            continue
        card = cards[r["card_id"]]
        cases.append({"id": "h" + r["report_id"].lower(), "report_id": r["report_id"], "writer": r["writer_id"], "card": r["card_id"],
                      "kind": card["kind"], "text": " ".join(str(r["text"]).split()), "source": SOURCE, "time": str(card["time"]),
                      "open": json.loads(card["open_json"] or "[]"), "intended": intended(card)})
    (HERE / "cases_human.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
    (HERE / "excluded.json").write_text(json.dumps(excluded, indent=1), encoding="utf-8")
    print("included %d messages from %d writers; excluded %d" % (len(cases), len({c["writer"] for c in cases}), len(excluded)))

    if engine_root:                                       # build the prompts with the paper's own code
        sys.path.insert(0, str(Path(engine_root) / "edgesar_heads"))
        sys.path.insert(0, str(Path(engine_root) / "edgesar_pilot"))
        import heads_common as hc
        prompts = [{"id": c["id"], "prompt": hc.prompt_for(c, "prefix")} for c in cases]
        fresh = [json.loads(l) for l in open(HERE.parent / "V1_COMPLETE" / "data" / "paper" / "cases_fresh.jsonl", encoding="utf-8")]
        refs = [{"id": "ref_" + f["id"], "prompt": hc.prompt_for(f, "prefix")} for f in fresh[::875][:8]]
        out = {"made": "2026-12-14", "n_human": len(prompts), "n_reference": len(refs), "items": prompts + refs}
        (HERE / "prompts.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        h = hashlib.sha256((HERE / "prompts.json").read_bytes()).hexdigest()
        print("prompts.json: %d prompts, sha256 %s" % (len(out["items"]), h))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
