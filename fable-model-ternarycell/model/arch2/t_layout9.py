# -*- coding: utf-8 -*-
"""t_layout9.py (lane arch, second sitting): is error_model2.json in the layout of arch\\error_model.json?  Every key of the first file has to be in the second with the same type (lists: the keys that ALL entries of the first file's list have, in every entry);
every changed or new case is marked.  Also: tables of result_arch2.json have a label and columns, FOR_THE_PAPER.md is within 900 words, and its file keys exist.
usage: PY_VENV -B -X utf8 t_layout9.py out\\t_layout9.json"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *a: json.load(open(os.path.join(HERE, *a), encoding="utf-8"))
A, B, RES = J("..", "arch", "error_model.json"), J("error_model2.json"), J("result_arch2.json")
bad, n = [], 0
kind = lambda x: "number" if isinstance(x, (int, float)) and not isinstance(x, bool) else type(x).__name__
SKIP = {"note", "to_replace_later", "sweep_for_lane_err", "sources"}                     # texts and notes, rewritten on purpose ; their first form stands under 'first_sitting'


def walk(a, b, path):
    global n
    if isinstance(a, dict):
        for k, v in a.items():
            if k in SKIP:
                continue
            n += 1
            if k not in b:
                bad.append(path + "/" + k + " missing"); continue
            if kind(v) != kind(b[k]) and v is not None and b[k] is not None:
                bad.append("%s/%s: %s in place of %s" % (path, k, kind(b[k]), kind(v))); continue
            walk(v, b[k], path + "/" + k)
    elif isinstance(a, list) and a and isinstance(a[0], dict):
        common = set.intersection(*(set(x) for x in a)) - SKIP
        for i, y in enumerate(b):
            for k in common:
                n += 1
                if k not in y:
                    bad.append("%s[%d]/%s missing" % (path, i, k))
                elif kind(y[k]) not in {kind(x[k]) for x in a} and y[k] is not None:
                    bad.append("%s[%d]/%s: %s" % (path, i, k, kind(y[k])))


walk(A, B, "")
marks = [(v, c.get("status")) for v, e in B["versions"].items() for c in e["cases"]]
unmarked = [m for m in marks if m[1] not in ("changed", "new", "as in the first sitting")]
changed_without_old = [(v, c["case"][:50]) for v, e in B["versions"].items() for c in e["cases"] if c["status"] == "changed" and not c.get("first_sitting")]
notab = [k for k, t in RES["tables"].items() if not t.get("label") or not t.get("columns") or any(len(r) != len(t["columns"]) for r in t["rows"])]
txt = open(os.path.join(HERE, "FOR_THE_PAPER.md"), encoding="utf-8").read()
words = len([w for w in re.split(r"\s+", re.sub(r"[|]|-{3,}", " ", txt)) if re.search(r"\w", w)])
keys = {"result_arch2.json": ["M3_energy_by_part", "M8_numbers", "M3_A8", "M3_three_forms", "M7", "M4_against_the_card", "M5"], "error_model2.json": ["versions", "whole_budget"]}
nokey = [k for k in keys["result_arch2.json"] if k not in RES] + [k for k in keys["error_model2.json"] if k not in B] + [k for k in ("published_parts", "ideal_reader") if k not in RES["M8_numbers"]] + ([] if "D4" in B["versions"] and B["versions"]["D4"]["cases"] else ["versions.D4.cases"])
rep = open(os.path.join(HERE, "REPORT.md"), encoding="utf-8").read()
R = dict(keys_compared=n, layout_differences=bad, cases=len(marks), cases_without_a_mark=unmarked, changed_cases_without_the_old_value=changed_without_old, tables_without_label_or_with_ragged_rows=notab, words_of_FOR_THE_PAPER=words, keys_named_there_that_do_not_exist=nokey, tables_in_the_report=len(re.findall(r"(?m)^\*\*Table ", rep)))
R["passed"] = not (bad or unmarked or changed_without_old or notab or nokey) and words <= 900
json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
print(json.dumps(R, indent=1)[:5000])
