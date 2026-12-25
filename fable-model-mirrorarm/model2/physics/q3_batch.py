# -*- coding: utf-8 -*-
"""Runs a list of q3_ft.py jobs in one process.  usage: python q3_batch.py <job> <job> ...
job = <arm>:<length factor>:<friction ps>:<cooling times, comma | 0>:<clocks, comma>[:key=value;key=value]    label = the job text"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import q3_ft

for q in sys.argv[1:]:
    v = q.split(":")
    kw = {}
    if len(v) > 5:
        for p in v[5].split(";"):
            k, w = p.split("=")
            kw[k] = int(w) if k in ("teeT", "nocontact") else (tuple(int(c) for c in w.split(",")) if k == "bits" else float(w))
    q3_ft.main(q, float(v[1]), float(v[2]), [float(c) for c in v[3].split(",")], v[4].split(","), arm=v[0], **kw)
