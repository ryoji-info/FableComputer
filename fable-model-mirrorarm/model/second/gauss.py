# -*- coding: utf-8 -*-
"""How many wrong outputs would 1,024 slots have on average, if the projected values scatter around their noise-free values as a normal distribution with the measured spread?  Each slot of the frozen
bit pattern has its own noise-free value and so its own distance from the threshold.  From the stored test rows; no run.  An estimate beside the counts, not a count.  Writes logs\\gauss.md"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
R = D.R; S = D.stored(); Phi = np.vectorize(lambda x: 0.5 * math.erfc(-x / math.sqrt(2)))
P = ["| set | noise scale | slots | counted wrong SUM / CARRY / OR | expected SUM / CARRY / OR of these slots | spread SUM / CARRY / OR | chance of no wrong output at all in 1,024 slots |", "|---|---|---|---|---|---|---|"]
for n in ("M50", "M220", "QB0", "QB0p", "MC2", "MC1", "QB150", "QB150p", "QV150", "QV150p"):
    st, fz = D.SETS[n], D.load(D.OUT, "choice_%s.json" % n); j, ax = fz["j"], fz["axes"]; A, B = [S[D.key(r)] for r in D.rows_of(st, "tune", 0, fz["clock"])]; v0 = np.array(R.proj(ax, *R.ports(A["Z"], B["Z"], j))); T = [np.asarray(x) for x in (R.MNE, R.M11, R.MANY)]
    for what, sc in (("less", 0.5), ("test", 1), ("test", 2)):
        rr = [S.get(D.key(r)) for r in D.rows_of(st, what, sc, fz["clock"])]
        if any(r is None for r in rr):
            continue
        good = [(a, b) for a, b in zip(rr[::2], rr[1::2]) if not (a["failed"] or b["failed"])]
        if len(good) < 5:
            continue
        v = np.array([R.proj(ax, *R.ports(a["Z"], b["Z"], j)) for a, b in good]); sd = (v - v0).std((0, 2)); c = (ax["c_S"], ax["c_C"], ax["c_O"]); cnt, ex = [], []
        for o in range(3):
            up = Phi((v0[o] - c[o]) / sd[o]); on = up + (Phi((-c[o] - v0[o]) / sd[o]) if o == 0 else 0.0)            # chance that the output reads 1
            ex.append(np.where(T[o], 1 - on, on)); d = np.abs(v[:, o]) > c[o] if o == 0 else v[:, o] > c[o]; cnt.append(int((d != T[o]).sum()))
        e = [x.sum() * len(good) for x in ex]; per = sum(x.sum() for x in ex) * 64
        P.append("| %s | %g | %d | %d / %d / %d | %s | %s | %s |" % (n, sc, v.shape[0] * v.shape[2], *cnt, " / ".join("< 1e-6" if x < 1e-6 else "%.2g" % x if x < 100 else "%.0f" % x for x in e), " / ".join("%.4f" % x for x in sd), "%.0f %%" % (100 * math.exp(-per)) if per < 7 else "< 0.1 %"))
t = "\n".join(P); print(v0.shape); print(t); open(os.path.join(HERE, "logs", "gauss.md"), "w", encoding="utf-8").write(t + "\n")
