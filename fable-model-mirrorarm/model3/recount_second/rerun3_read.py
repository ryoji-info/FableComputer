# -*- coding: utf-8 -*-
"""The records that rerun3.py saved, read again per read end: how far are my reads from the stored outputs at 38.864, 42.864 (the one that decides) and 46.864?  Controls are left out.  Nothing of the driver's module is used here.
The phasor of the swing of h_ref at the wall is a sum over evenly spaced points of the read period, the left end of each step.  rerun3.py takes 2,000 points, the driver's read 1,200.  Where the swing is a pure sine this makes no difference.
At 46.864 the clock's window falls inside the read period; the sum then depends a little on the number of points.  (A first form of this file, rerun3_read_v1.log, compared the sum with a least squares fit; on evenly spaced points these are the same.)"""
import ast, json, math, os, time

import numpy as np

import reader3 as R

SLOT = 58.581193853837874; # the program's carrier: half a period is 2.021427127552052 units (1751 steps)
F0 = 1 / (2 * 2.021427127552052); W0, T0 = 2 * math.pi * F0, 1 / F0; NU0, TEE, G10 = 0.01544, 0.3356, 9.343570619760712
KS = lambda h, d: ((1 + G10 * d / 10 * math.sqrt(h)) / math.sqrt(1 + 2 * G10 * d / 10 * math.sqrt(h)) / ((1 + G10) / math.sqrt(1 + 2 * G10))) ** 2 / h
KS1 = KS(1.0, 2.5); TAUC = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255}
rows, _ = R.load("*_[0-9][0-9].json"); IX = {}
for r in rows:
    if r["file"].startswith(("c2_plain", "c2_replay")): continue
    k = ("table", r["arm_type"], r["W_over_W0"], r["friction_ps"], r["level_index"]) if r["set"] == "table" else ("zero", r["arm_type"], r["W_over_W0"], r["friction_ps"], r["variant"]) if r["set"] == "zero" else (r["set"], r["case_index"], r["variant"], r["noise_scale"], r["group"], r["arm"]) if r["kind"] == "analogue" else (r["set"], r["kind"], r["noise_scale"], r.get("s_stage"), r["clock"], r["group"], r["arm"], "loop file" if r["file"].startswith("c2_loop") else "")
    IX[k] = r


def window(t):
    e = 0.8 * SLOT; return np.where((t <= 0) | (t >= e), 0.0, 0.5 * (1 - np.cos(math.pi * np.minimum(np.minimum(t, e - t), 4.0) / 4.0)))


def basis(s):
    return np.stack([np.ones(s.shape)] + [f(j * W0 * s) for j in (1, 2) for f in (np.sin, np.cos)], -1)


def phasor(te, dt, x, end):
    s = te[:, None] - 8 * dt * np.array([3, 2, 1, 0])[None] + 0.5 * dt; mid = s.mean(1); u = (mid >= end - T0) & (mid < end); c = np.linalg.lstsq(basis(s[u]).mean(1), x[u], rcond=None)[0]; return c[1] + 1j * c[2]


z = np.load(os.path.join(R.HERE, "rerun3_A85_record.npz"), allow_pickle=False); te, dt = z["t"], float(z["dt"]); q = 1j * W0; nus = NU0 * q / (1 + q * TEE); D = {(m, e): [] for m in (0, 1, 2) for e in range(3)}; n = 0
for i, lab in enumerate(str(x) for x in z["labels"]):
    key, ch = lab.split(" | ")
    if ast.literal_eval(ch): continue
    r = IX[ast.literal_eval(key)]; n += 1; ck = r["clock"]
    for s in range(3):
        for e, re_ in enumerate(R.ENDS):
            end = s * SLOT + re_; lam = r["lam"][s]; hs = 2 - 0.8 * lam; m = math.sqrt(hs); K = KS(hs, 2.5); sw = [2j * np.mean(window(tt - s * SLOT) * np.sin(W0 * tt) * np.exp(-1j * W0 * tt)) for tt in (np.linspace(end - T0, end, 2001)[:-1], np.linspace(end - T0, end, 1201)[:-1], np.linspace(end - T0, end, 200001)[:-1])]
            for side, sg, st in (("r", 1.0, "y_right"), ("l", -1.0, "y_left")):
                a, b = phasor(te, dt, z["a" + side][:, i], end), phasor(te, dt, z["b" + side][:, i], end)
                for w_, f in enumerate(sw):
                    y = (m * K * a - m / hs * b - m / hs * nus * f * sg * ck * KS1 / (m * K)) / (m * K + m / hs * nus); D[w_, e].append(abs(y - r[st][s, e]))
print(time.strftime("%Y-%m-%d %H:%M:%S"), n, "rows of A85, first three slots, both ends: largest difference between my read of my own run and the stored output")
for w_, nm in ((0, "swing with 2,000 points (rerun3.py)"), (1, "swing with 1,200 points (the driver's number)"), (2, "swing with 200,000 points (the integral itself)")):
    print("  %-46s %s" % (nm, "; ".join("%.3f: %.1e (%d outputs)" % (R.ENDS[e], max(D[w_, e]), len(D[w_, e])) for e in range(3))))
json.dump({"%d_%s" % (w_, R.ENDS[e]): max(v) for (w_, e), v in D.items()}, open(os.path.join(R.HERE, "rerun3_read.json"), "w"), indent=1)
