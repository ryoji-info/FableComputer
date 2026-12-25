# -*- coding: utf-8 -*-
"""cuts3.py - the driver's frozen cut files (axis, thresholds, margins, spread; what the stage and the test counts used) against mine, the hash of the tuning file in
them, and the four row files of round 2 that C0 uses against the hashes in round 2's report."""
import json
import os
import re

import reader3 as R

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
R2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "first")
M = {s["name"]: s for s in json.load(open(os.path.join(HERE, "recount3_first.json"), encoding="utf-8"))["sets"]}


def find(x, key):
    """all values stored under `key`, anywhere"""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k == key:
                out.append(v)
            out += find(v, key)
    elif isinstance(x, list):
        for v in x:
            out += find(v, key)
    return out


for name in ("G3-85", "G3-40", "G7-85", "G7-40", "HS-85", "HS-40", "ACC-85", "ACC-40", "SER-85", "SER-40"):
    loop = name[:3] in ("ACC", "SER")
    p = os.path.join(FIRST, ("c2_cut_%s.json" if loop else "cut_%s.json") % name)
    c = json.load(open(p, encoding="utf-8"))
    tune = os.path.join(FIRST, *(("c2_rows", "c2_tune_%s.json" % name) if loop else ("rows", "tune_%s.json" % name)))
    m = M[name]
    th = find(c, "thresholds")
    ok_th = any(isinstance(t, list) and len(t) == len(m["thresholds"]) and max(abs(a - b) for a, b in zip(t, m["thresholds"])) == 0 for t in th)
    ok_an = m["theta_deg"] in find(c, "theta_deg")
    ok_sp = any(isinstance(s, float) and abs(s - m["spread"]) < 1e-15 for s in find(c, "spread"))
    text = json.dumps(c)
    print("%-7s keys %s | axis equal %s, thresholds equal %s, spread equal %s, names the hash of its tuning file %s | written %s" % (name, sorted(c)[:9], ok_an, ok_th, ok_sp, R.sha(tune) in text, find(c, "frozen_at")[:1] or find(c, "time")[:1]))
    if loop:
        for f in ("c2_loop_%s.json" % name,) + (("c2_loop96_%s.json" % name,) if name[:3] == "ACC" else ()):
            st = json.load(open(os.path.join(FIRST, "c2_rows", f), encoding="utf-8"))["job"]["stage"]
            print("        stage of %-22s axis %s thresholds %s spread %s read end %s" % (f, st["theta_deg"] == m["theta_deg"], st["thresholds"] == m["thresholds"], st["spread_of_the_tuning_rows"] == m["spread"], st["read_end"]))
rep = ""
for f in ("REPORT.md", "ROWS.md", "HANDOVER.md", "REPORT_B.md"):
    q = os.path.join(R2, f)
    if os.path.exists(q):
        rep += open(q, encoding="utf-8").read()
for f in ("tune_A85-G-85.json", "test_A85-G-85_c0.185.json", "tune_A40-G-40.json", "test_A40-G-40_c0.255.json"):
    h = R.sha(os.path.join(R2, "rows", f))
    print("round 2's %-28s %s... stands in round 2's report: %s" % (f, h[:16], h in rep))
