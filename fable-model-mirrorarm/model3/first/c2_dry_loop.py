# -*- coding: utf-8 -*-
"""Dry run of c2_loop.py with the made-up arm of c2_fake.py; writes only into c2_dry\\.  Written 24 December 2026.
Also pushes the made-up noise up so far that wrong decisions occur, and loses one row, so that the counts have something to count; a second count with plain loops (below) must agree."""
import json
import os
import sys
import types

import numpy as np

import c2_common
import c2_fake
import c2_loop as C

c2_fake.use(c2_common, C)
sys.modules["card4"] = types.SimpleNamespace(run=c2_fake.run)
LOSE = {}
C.run_loop = lambda run_, job, decide, **kw: c2_fake.run_loop(run_, job, decide, lose=LOSE or None)
big = "big" in sys.argv[1:]
if big:                                                               # ten times the noise in the test rows only: tuning as before
    c2_fake.DRY = os.path.join(C.M.HERE, "c2_dry", "big"); c2_fake.use(c2_common, C)


def second(S):
    """counts once more, with plain loops, straight from the row file"""
    k = C.SETS[S][0]; out = []
    for end in (("", "96") if k == "ACC" else ("",)):
        d = json.load(open(os.path.join(C.ROWS, "c2_loop%s_%s.json" % (end, S)), encoding="utf-8")); n = 2 if k == "ACC" else 3; tests = {}
        for i, g in enumerate(d["groups"]):
            R = d["rows"][n * i:n * i + n]; lev = [[int(x) for x in r["levels"]] for r in R]; t = tests.setdefault((g["kind"], g["noise_scale"], g["s_stage"]), dict(slots=0, wrong=0, a=0, b=0, words=0)); dead = [d["lost_at"][n * i + j] for j in range(n)]; ns = len(lev[0]); alive = lambda q: all(x is None or 150 + 58.58 * q + 42.864 <= x for x in dead); got = g["decoded_level"]
            if k == "ACC":
                want = g["start"]
                for q in range(1, ns):
                    want ^= lev[1][q]
                    if alive(q):
                        t["slots"] += 1; t["a"] += int(got[q] == 1) != lev[0][q] ^ lev[1][q]; t["b"] += int(got[q] == 1) != want
            else:
                for w in (0, 1):
                    A, B = (sum(lev[a][1 + 8 * w + j] << j for j in range(8)) for a in (0, 1)); tot = A + B; bad = False; car = 0; okw = True
                    for j in range(8):
                        q = 1 + 8 * w + j; car = (lev[0][q] + lev[1][q] + car) >= 2
                        if not alive(q):
                            okw = False; continue
                        t["slots"] += 1; s = int(got[q] % 2) != (tot >> j) & 1; c = (got[q] >= 2) != bool(car); t["a"] += s; t["b"] += c; bad |= s or (c and j == 7)
                    t["words"] += bad and okw
        out.append(tests)
    return out


if big:
    c2_fake.SIGMA = 0.0060
for S in C.SETS:
    C.tune(S); C.test(S)
if big:
    c2_fake.SIGMA = 0.0060 * 16; LOSE = {9: 7}
for S in C.SETS:
    C.run(S); C.twin(S)
res = {s["name"]: s for s in C.count()}
for S in C.SETS:
    for tests in second(S):
        for (kind, z, s), t in tests.items():
            e = next(x for x in res[S]["tests"] if (x["kind"], x["noise_scale"], x["s_stage"]) == (kind, z, s)); a, b, c = (e["wrong_updates"], e["reads_against_ideal_sequence"]["wrong"], 0) if S[:3] == "ACC" else (e["wrong_sum_bits"], e["wrong_carries"], e["wrong_words"])
            print(S, kind, z, s, "second count", t, "the program's", (e["slots_read"], a, b, c), "same:", (t["slots"], t["a"], t["b"], t["words"]) == (e["slots_read"], a, b, c))
