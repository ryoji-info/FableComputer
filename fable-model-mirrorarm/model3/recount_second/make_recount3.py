# -*- coding: utf-8 -*-
"""Before the result is frozen: does anything that the row files flag hide a slot or a row from the count?  Then recount3_second.json from the two parts."""
import json, math, os, time

import numpy as np

import reader3 as R

bad = []


def need(ok, what):
    if not ok:
        bad.append(what)


rows, files = R.load("*_[0-9][0-9].json")
n = dict(rows=len(rows), lost=0, empty_y=0, odd_part=0.0, uncounted_tail=0)
for r in rows:
    n["lost"] += bool(r["lost"])
    n["empty_y"] += int(np.isnan(r["y"]).sum())
    n["odd_part"] = max(n["odd_part"], float(np.nanmax(np.abs(r["y"] - (r["y_right"] - r["y_left"]) / 2))))
    if "bits" in r:
        need([float(b) for b in r["bits"]] == r["lam"], ("bits are not the levels", r["file"], r["at"]))
    need((r["lost_at"] is None) == (not r["lost"]), ("lost without a time", r["file"], r["at"]))
# analogue rows: the slots that do not count must be slot 0 and the free slots at the end of the last group of a batch
B = {}
for r in rows:
    if r["kind"] == "analogue":
        B.setdefault((r["set"], r["case_index"], r["variant"], r["noise_scale"]), []).append(r)
for k, rr in sorted(B.items()):
    last = max(r["group"] for r in rr)
    for r in rr:
        c = r["counted"]
        need(not c[0], ("slot 0 counted", k))
        if r["group"] < last:
            need(all(c[1:]), ("a slot inside a batch does not count", k, r["group"], r["arm"]))
        else:
            m = sum(c)
            need(all(c[1:1 + m]) and not any(c[1 + m:]), ("holes in the last group", k))
            n["uncounted_tail"] += 16 - m if r["arm"] == "A" else 0
print(time.strftime("%Y-%m-%d %H:%M:%S"), n, "problems:", len(bad))
for b in bad[:20]:
    print("   ", b)
assert not bad

a, b = (json.load(open(os.path.join(R.HERE, p), encoding="utf-8")) for p in ("part_ladder.json", "part_analogue.json"))
order = ["C0-85", "C0-40", "HS-85", "HS-40", "G3-85", "G3-40", "G7-85", "G7-40", "ACC-85", "ACC-40", "SER-85", "SER-40"]
sets = sorted(a["sets"], key=lambda s: order.index(s["name"]))
assert [s["name"] for s in sets] == order
out = dict(code="second", made_by="recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), blind="written before result3_second.json, c2_result3_second.json, the reports, the notes, the logs and the choice files of the driver were opened",
           read_end=42.864, sets=sets, analogue=b["analogue"], twins=a["twins"], row_files={**a["files"], **b["files"]})
p = os.path.join(R.HERE, "recount3_second.json")
assert not os.path.exists(p), "the frozen recount is not overwritten"
json.dump(out, open(p, "w", encoding="utf-8"), indent=1, allow_nan=False)
print(time.strftime("%Y-%m-%d %H:%M:%S"), "recount3_second.json", os.path.getsize(p), "bytes, SHA-256", R.sha(p))
