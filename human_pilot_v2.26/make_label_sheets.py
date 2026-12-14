"""Make the two labelling workbooks (protocol v1, section 8): every message, shuffled differently for each labeller, with only the message,
its time and the open-case list. No card, no card kind, no intended label and no model output. The key from row code to message id is
kept in label_key_PRIVATE.json (do not give it to the labellers)."""
import json
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
LANDMARKS = ["Clinic Gate", "Market Square", "School Ground", "Temple Junction", "Fuel Station", "Railway Crossing", "Hill Road Bend",
             "Rice Field A", "Rice Field B", "North Bridge", "Boat Jetty", "Canal Lock"]
CAM = {"RGB": "Normal", "THERMAL": "Thermal", "ANY": "Any"}

GUIDE = [
    ("How to label (about 1.5 hours; please do it alone, without talking to the other labeller)", True),
    ("Each row is one message that a helper texted to a flood control room. Read the message and the list of open cases next to it. "
     "Then fill the coloured columns. Use only what the message says. If you are not sure, pick your best answer and write Y in 'Unsure'.", False),
    ("", False),
    ("1. Action", True),
    ("New check: the message says people need (or may need) help at a place that is NOT one of the open cases.", False),
    ("Update case: the message is about one of the open cases and something important changed: it got worse, the camera needed changed, "
     "or the people moved to another place.", False),
    ("Close case: the message says an open case is finished: the people were rescued, it was a false alarm (no person there), or the people left by themselves.", False),
    ("No action: anything else, for example a status or chit-chat message, 'same as before / nothing changed', only animals or objects and no people, "
     "or 'I searched and found nobody' about a place that is not an open case.", False),
    ("", False),
    ("2. Case number: only for Update or Close. The number of the open case the message is about (for example 7).", True),
    ("", False),
    ("3. Place (New check and Update only): the place where the people are now. For a move, the NEW place.", True),
    ("", False),
    ("4. Camera (New check and Update only)", True),
    ("Thermal: the message says it is dark or night, or there is smoke or fog.", False),
    ("Normal: the message says it is clear, bright daylight.", False),
    ("Any: the message says nothing about how well you can see.", False),
    ("Update: if the message is only about a move or about danger, keep the camera of the open case. If it is about seeing (dark / smoke / clear), "
     "choose the new camera.", False),
    ("", False),
    ("5. Priority (New check and Update only): 3 = most urgent, 1 = least urgent", True),
    ("New check: 3 if there is a child, an old person or an injured person, OR a danger (water rising fast, fire, a building falling). "
     "2 if people need help without those. 1 if it is not confirmed (someone only heard or thinks there may be people).", False),
    ("Update: 3 if the message says it got worse (danger or a child / old / injured person). For a camera change or a move, keep the priority of the open case.", False),
    ("", False),
    ("Leave the cells you do not need empty (for example Place, Camera and Priority for Close and No action).", False),
]


def make(cases, name, seed):
    rng = random.Random(seed)
    order = list(range(len(cases)))
    rng.shuffle(order)
    wb = Workbook()
    g = wb.active
    g.title = "How to label"
    g.column_dimensions["A"].width = 150
    for i, (t, bold) in enumerate(GUIDE, 1):
        c = g.cell(row=i, column=1, value=t)
        c.font = Font(bold=bold, size=12 if bold else 11)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws = wb.create_sheet("Label here")
    head = ["Row", "Time", "Open cases (number | place | camera | priority)", "Message", "Action", "Case number", "Place", "Camera", "Priority",
            "Unsure (Y)", "Note"]
    ws.append(head)
    for col, w in zip("ABCDEFGHIJK", [7, 7, 44, 70, 14, 12, 18, 11, 9, 10, 30]):
        ws.column_dimensions[col].width = w
    fill = PatternFill("solid", fgColor="FFF4CC")
    key = {}
    for k, idx in enumerate(order, 1):
        c = cases[idx]
        code = "%s%03d" % (name, k)
        key[code] = c["id"]
        open_txt = "\n".join("Case %s | %s | %s | %s" % (o["id"][1:], o["landmark"], CAM[o["sensor"]], o["priority"]) for o in c["open"]) or "(none)"
        ws.append([code, c["time"], open_txt, c["text"], None, None, None, None, None, None, None])
        for col in range(1, 12):
            ws.cell(row=k + 1, column=col).alignment = Alignment(wrap_text=True, vertical="top")
        for col in range(5, 12):
            ws.cell(row=k + 1, column=col).fill = fill
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "E2"
    n = len(cases) + 1
    for rng_, opts in (("E", "New check,Update case,Close case,No action"), ("G", ",".join(LANDMARKS)), ("H", "Normal,Thermal,Any"), ("I", "1,2,3"), ("J", "Y")):
        dv = DataValidation(type="list", formula1='"%s"' % opts, allow_blank=True)
        ws.add_data_validation(dv)
        dv.add("%s2:%s%d" % (rng_, rng_, n))
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="20", allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("F2:F%d" % n)
    out = HERE / ("LABELLER_%s_messages.xlsx" % name)
    wb.save(out)
    return key


if __name__ == "__main__":
    cases = [json.loads(l) for l in open(HERE / "cases_human.jsonl", encoding="utf-8")]
    key = {}
    key.update(make(cases, "A", 101))
    key.update(make(cases, "B", 202))
    (HERE / "label_key_PRIVATE.json").write_text(json.dumps(key, indent=0), encoding="utf-8")
    print("two workbooks, %d messages each" % len(cases))
