# -*- coding: utf-8 -*-
"""Recount of the first code: small checks that no other program of this folder makes.  Not blind (written after the driver's files were opened).

  1  parity rule: count and number of nonzero weights have the same parity in every read of the signed sets, every K; no read lies on a threshold
  2  would clipping the decoded count to what the row can give (-n ... n, or its range for sizes from zero) change any count of wrong reads?
  3  order in time from the row files: every base set stored before the first file of a full size (plan, Section 2)
  4  the driver's own files against each other: sets_first.json, t0_first.json, u_first.json, table8.json, result8_first.json; hash of result8_first.json in the texts
  5  noise at rest of Part VII's linear program, as quoted in noise8.json, against Part VII's file
  6  spread of the tuning rows against the test rows: is the plan's F within chance of the F of the test rows
Output: extra_checks8.json"""
import hashlib
import json
import math
import os
import re
import time

import numpy as np

from recount8 import BASE, Reads, dec_parity, dec_plain, frame_of, value
from rows_in import ROWS, Block, joined, read_set

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.dirname(ROWS)
J = lambda n: json.load(open(os.path.join(FIRST, n), encoding="utf-8"))
OUT = []


def say(name, ok, detail):
    OUT.append(dict(name=name, passed=None if ok is None else bool(ok), detail=detail))
    print("%-5s %-46s %s" % ("OK" if ok else ("FAIL" if ok is not None else "info"), name, detail), flush=True)


INP = {"R-SG": "sign", "R-OO": "on_off", "U": "sign", "S-SG": "sign", "B2-SG": "digit", "B2-OO": "digit"}
SETS = ["%s-%s" % (k, f) for k in INP for f in ("85", "40")]
R = {n: read_set(n) for n in SETS + ["A8-85", "A8-40"]}
fr = {n: frame_of(Block(R[n], "tune_nf")) for n in SETS if n[:2] in ("R-", "S-")}
for f in ("85", "40"):
    fr["U-" + f] = fr["B2-SG-" + f] = fr["R-SG-" + f]
    fr["B2-OO-" + f] = fr["R-OO-" + f]
reads = odd = 0
near, clip = (9.0, None), {}
for n in SETS:
    k = n.rsplit("-", 1)[0]
    unit = 3 if k.startswith("B2") else 1
    for w in ("test_n1", "test_n2"):
        b = Block([r for r in R[n] if r["what"] == w], w)
        if not b.G:
            continue
        q = value(b, INP[k])
        for K in (1, 2, 4, 8, 16, 32, 64):
            if K > (32 if k == "U" else 16 if unit == 3 else 64):
                continue
            x = Reads(b, fr[n], K, unit, q)
            signed = k in ("R-SG", "S-SG", "U", "B2-SG")
            if signed:
                reads += x.N
                odd += int(((x.c - x.n) % 2 != 0).sum())
            t = b.t[:, :, 0]
            top = joined(np.where(t > 0, t, 0), K)[:, 1:] * (3 if unit == 3 else 1)
            bot = joined(np.where(t < 0, -t, 0), K)[:, 1:] * (3 if unit == 3 else 1)
            hi, lo = (top + bot, -(top + bot)) if signed else (top, -bot)
            for nm, d in (("plain", dec_plain(x.v)),) + ((("parity", dec_parity(x.v, x.n)),) if signed else ()):
                a, c = int((d != x.c).sum()), int((np.clip(d, lo, hi) != x.c).sum())
                if a != c:
                    clip["%s %s K %d %s" % (n, w, K, nm)] = (a, c)
            m = float(np.abs(x.v - np.floor(x.v) - 0.5).min())
            if m < near[0]:
                near = (m, "%s %s K %d plain" % (n, w, K))
            if signed:
                m = float(np.abs(np.abs(x.d) - 1).min())
                if m < near[0]:
                    near = (m, "%s %s K %d parity" % (n, w, K))
say("1 parity rule in the signed sets", odd == 0, "%d reads of the test rows, %d with another parity" % (reads, odd))
say("1 no read on a threshold", near[0] > 1e-9, "nearest: %.1e of a unit at %s" % near)
say("2 clipping to the possible counts", None, "counts of wrong reads that would change (without; with): %s" % (clip or "none"))

# 3 order in time
base, full = [], []
for n, L in R.items():
    k = n.rsplit("-", 1)[0]
    for r in L:
        if r["what"] in ("table", "trim"):
            base.append((r["_time"], n, r["what"]))
            continue
        g = 10 ** 9 if r["what"] in ("tune_nf", "tune_n1") else BASE[k][{"test_n1": 1, "twin_nf": 1, "test_n2": 2}[r["what"]]]
        (base if r["group"] <= g else full).append((r["_time"], n, r["what"]))
early = sorted({(t, n, w) for t, n, w in full if t < max(base)[0]})
say("3 base sizes before full sizes", not early, "last base file %s (%s), first full file %s (%s)" % (max(base)[0], max(base)[1], min(full)[0], min(full)[1]))

# 4 the driver's files against each other
res = J("result8_first.json")
h = hashlib.sha256(open(os.path.join(FIRST, "result8_first.json"), "rb").read()).hexdigest()
txt = {f: re.findall(r"[0-9a-f]{64}", open(os.path.join(FIRST, f), encoding="utf-8").read()) for f in ("REPORT.md", "FOR_THE_PAPER.md")}
say("4 hash of result8_first.json in the texts", all(h in v for v in txt.values()), "%s... named in %s" % (h[:16], [f for f, v in txt.items() if h in v]))


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, p + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, p + "/%d" % i)
    else:
        yield p, x


for nm, a, b in (("sets_first.json", {s["name"]: s for s in J("sets_first.json")["sets"]}, {s["name"]: s for s in res["sets"]}),
                 ("t0_first.json", {str(t["friction_ps"]): t for t in J("t0_first.json")["T0"]}, {str(t["friction_ps"]): t for t in res["T0"]}),
                 ("u_first.json", J("u_first.json")["U"], res["U"])):
    A, B = dict(leaves(a)), dict(leaves(b))
    both = set(A) & set(B)
    dif = [k for k in both if A[k] != B[k]]
    say("4 %s in result8_first.json" % nm, not dif, "%d values in both, %d different; only there %d, only in the result %d" % (len(both), len(dif), len(set(A) - set(B)), len(set(B) - set(A))))

# 5 Part VII's linear program
L = {(e["friction_ps"], e["bit"]): e["rms"] for e in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3", "first", "lin_first.json"), encoding="utf-8"))["noise"] if e["arm"] == "A85S" and e["width"] == 1.0}
big = 0.0
for x in J("noise8.json")["sets"]:
    f = 0.85 if x["set"].endswith("85") else 0.4
    s = fr[x["set"]]["s"]
    big = max(big, abs(x["linear_noise_at_rest"]["H"] - L[f, 1] / s), abs(x["linear_noise_at_rest"]["L"] - L[f, 0] / s))
say("5 linear noise at rest quoted from Part VII", big < 1e-12, "largest difference %.1e steps" % big)

# 6 the plan's F (tuning rows) against F of the test rows, in chance errors of the tuning spread
rec = json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))
z, worst = [], None
for s in rec["sets"]:
    if s["name"].startswith("A8"):
        continue
    for e in s["per_K"]:
        if e["spread"]:
            o = [t for t in e["tests"] if t["noise_scale"] == 1][0]
            q = (e["spread"] - o["rms_v_minus_c"]) / (o["rms_v_minus_c"] * math.sqrt(1 / (2 * e["tuning_reads"]) + 1 / (2 * o["reads"])))
            z.append(q)
            if worst is None or abs(q) > abs(worst[0]):
                worst = (q, s["name"], e["K"], e["F_plain"], 0.5 / o["rms_v_minus_c"])
say("6 spread of tuning rows against test rows", max(abs(q) for q in z) < 4, "%d sets and K, differences in chance errors: mean %+.2f, rms %.2f, largest %+.1f at %s K %d (F %.2f from the tuning rows, %.2f from the test rows)" % ((len(z), float(np.mean(z)), float(np.sqrt(np.mean(np.square(z))))) + worst))
json.dump(dict(what="small checks", made_by="recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), checks=OUT), open(os.path.join(HERE, "extra_checks8.json"), "w", encoding="utf-8"), indent=1)
print("%d checks, %d failed" % (sum(o["passed"] is not None for o in OUT), sum(o["passed"] is False for o in OUT)))
