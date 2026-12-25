# -*- coding: utf-8 -*-
"""Rows that failed (a density reached zero): which, when, and what the slots before the failure say.  Extra to the plan's rule: by the rule a failed row counts as failed as a whole
and its pair is left out of the counts.  Here every counted slot is taken whose read end lies before the failure of either arm of the pair; frozen axes, thresholds and read end.
usage: failed_rows.py     writes failed_rows.json and logs\\failed_rows.md"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
R = D.R; S = D.stored(); out = []; P = ["| set | scale | rows failed of | pairs left | median time of the failure (slot) | first failure (slot) | slots read before a failure, all pairs | wrong SUM / CARRY / OR in them | F SUM / CARRY / OR in them |", "|---|---|---|---|---|---|---|---|---|"]
for n, st in D.SETS.items():
    fn = os.path.join(D.OUT, "choice_%s.json" % n)
    if not os.path.exists(fn):
        continue
    fz = json.load(open(fn)); j, ax, c = fz["j"], fz["axes"], fz["clock"]; A, B = [S[D.key(r)] for r in D.rows_of(st, "tune", 0, c)]; v0 = R.proj(ax, *R.ports(A["Z"], B["Z"], j)); tru = (R.MNE, R.M11, R.MANY); th = (ax["c_S"], ax["c_C"], ax["c_O"]); mg = (ax["m_S"], ax["m_C"], ax["m_O"])
    for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
        rr = [S.get(D.key(r)) for r in D.rows_of(st, what, sc, c)]
        if any(r is None for r in rr) or not any(r["failed"] for r in rr):
            continue
        w = [0, 0, 0]; d = [[], [], []]; k = 0; tf = [r["failed_at"] for r in rr if r["failed"]]
        for a, b in zip(rr[::2], rr[1::2]):
            t = min([r["failed_at"] for r in (a, b) if r["failed"]] or [1e9]); good = np.array([s * R_SLOT + R.TR[j] < t for s in range(1, 17)]) if (R_SLOT := D.PV["model"]["slot"]) else None
            v = R.proj(ax, *R.ports(a["Z"], b["Z"], j)); k += int(good.sum()); dec = (np.abs(v[0]) > th[0], v[1] > th[1], v[2] > th[2])
            for q in range(3):
                w[q] += int((dec[q] != tru[q])[good].sum()); d[q].append((v[q] - v0[q])[good])
        F = [mg[q] / float(np.sqrt(np.mean(np.concatenate(d[q]) ** 2))) if k else None for q in range(3)]; sl = lambda t: int(t // D.PV["model"]["slot"])
        out.append(dict(set=n, what=what, scale=sc, rows=len(rr), rows_failed=len(tf), slots_before_failure=k, wrong=w, F=F, failures=[dict(pair=r["pair"], arm=r["arm"], seed=r["seed"], t=r["failed_at"], slot=sl(r["failed_at"])) for r in rr if r["failed"]]))
        P.append("| %s | %g | %d of %d | %d | %.0f (%d) | %.0f (%d) | %d | %s | %s |" % (n, sc, len(tf), len(rr), sum(not (a["failed"] or b["failed"]) for a, b in zip(rr[::2], rr[1::2])), np.median(tf), sl(np.median(tf)), min(tf), sl(min(tf)), k, " / ".join(map(str, w)) if k else "-", " / ".join("%.2f" % x for x in F) if k else "-"))
t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "failed_rows.md"), "w", encoding="utf-8").write(t + "\n"); json.dump(out, open(os.path.join(HERE, "failed_rows.json"), "w"), indent=1)
