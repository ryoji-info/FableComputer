# -*- coding: utf-8 -*-
"""Stage B, part B2: the onsets, from the table in b_B2.json.  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_onset.json
For every law, friction time, resistance and form of the source end in the table: where the rate of the 1-THz wave (matrix) changes its sign from minus to plus between two pumps, the pump is divided into eight and the rate is
taken again (matrix about the pumped state), then once more around the zero; onset by a straight line between the two nearest pumps (0.00125 to 0.0006 apart); largest fluid speed of the pumped state there.
Where there is no change of sign up to 0.36: pumps up to 0.60 in steps of 0.04, to see whether an onset lies above (its speed then tells on which side of the ceiling it lies).
Second part ("runs"): the onset with a wave of 0.002, measured as in the known case (pump at full depth from t = 0, slope of ln|Z| between 200 and 315 units), for R = 0, with the 10-nm edge of K, both laws."""
import json
import os
import sys
import time

import numpy as np

import b_card as C
import b_pump as B
import pump3
from cell3 import HERE, TC

W = B.WIDTH


def rate(c, npp, law, rows, width=W):
    """list of (rate per ps, frequency in THz, largest speed, lowest density, ok) for rows of B.row5"""
    job = C.steady(c, rows, law, npp); P = C.pumped(job, width); ok = ~P["lost"] & (P["residual"] < 1e-6); g = np.nonzero(ok)[0]; out = [dict(rate=None, f=None, umax=B.num(P["umax"][i]), hmin=B.num(P["hmin"][i]), ok=bool(ok[i]), residual=B.num(P["residual"][i])) for i in range(job.B)]
    if len(g):
        A, _ = C.matrix(C.pick(job, g), P["S"][g], P["n0"], width)
        for i, a in zip(g, A):
            r = C.rates(a, 12); w = C.wave_rate(r); out[i].update(rate=w[0], f=w[1], top=r[0])
    return out


def crossing(p, r):
    """first change of sign from minus to plus: (index, zero by a straight line)"""
    for i in range(len(p) - 1):
        if r[i] is not None and r[i + 1] is not None and r[i] < 0 <= r[i + 1]:
            return i, p[i] - r[i] * (p[i + 1] - p[i]) / (r[i + 1] - r[i])
    return None


def main():
    T = json.load(open(os.path.join(HERE, "b_B2.json"), encoding="utf-8"))["rows"]; c = B.part5(None); npp = pump3.steps_for(c); out = []; keys = sorted({(r["law"], r["friction_ps"], r["source_end"], r["R_ohm_um"]) for r in T}, key=lambda k: (k[0] != "M", -k[1], k[2] != "density", k[3])); t = time.time()
    for law in "MG":
        todo = []
        for k in [k for k in keys if k[0] == law]:
            rows = sorted([r for r in T if (r["law"], r["friction_ps"], r["source_end"], r["R_ohm_um"]) == k], key=lambda r: r["p"]); p, g = [r["p"] for r in rows], [r.get("rate_matrix") for r in rows]; x = crossing(p, g); e = dict(law=k[0], friction_ps=k[1], source_end=k[2], R_ohm_um=k[3], best_in_the_table=max((v, q) for v, q in zip(g, p) if v is not None))
            todo.append((e, x, p)); out.append(e)
        mk = lambda e, p: B.row5(float(p), e["R_ohm_um"], e["source_end"], "85" if e["friction_ps"] == 0.85 else "40")
        for step in (1, 2):                                           # two refinements of the rows that have an onset in the table
            yes = [(i, e, x, p) for i, (e, x, p) in enumerate(todo) if x]; grids = [np.linspace(p[x[0]], p[x[0] + 1], 9) for _, _, x, p in yes]
            if yes:
                r = rate(c, npp, law, [mk(e, q) for (_, e, _, _), g in zip(yes, grids) for q in g])
                for n, ((i, e, x, p), g) in enumerate(zip(yes, grids)):
                    s = r[9 * n:9 * n + 9]; y = crossing(g, [v["rate"] for v in s]); e.setdefault("refinements", []).append([[float(a), v["rate"], v["f"], v["umax"], v["ok"]] for a, v in zip(g, s)])
                    if y:
                        j = y[0]; f = (y[1] - g[j]) / (g[j + 1] - g[j]); e.update(onset_p=float(y[1]), umax_at_onset=float(s[j]["umax"] + f * (s[j + 1]["umax"] - s[j]["umax"])), density_min_at_onset=float(s[j]["hmin"] + f * (s[j + 1]["hmin"] - s[j]["hmin"])), spacing=float(g[j + 1] - g[j]), rates_beside=[s[j]["rate"], s[j + 1]["rate"]]); todo[i] = (e, y, list(g))
        no = [e for e, x, _ in todo if not x]; q = np.arange(0.40, 0.601, 0.04)
        if no:
            r = rate(c, npp, law, [mk(e, v) for e in no for v in q])
            for n, e in enumerate(no):
                e["above_the_table"] = [[float(a), v["rate"], v["f"], v["umax"], v["ok"]] for a, v in zip(q, r[len(q) * n:len(q) * (n + 1)])]
    for e in out:
        a = e.get("above_the_table"); print("%s %.2f ps %-7s R %5.1f | %s | best in the table %+.4f at %.2f%s" % (e["law"], e["friction_ps"], e["source_end"], e["R_ohm_um"], "onset %.4f, speed %.4f, density %.3f" % (e["onset_p"], e["umax_at_onset"], e["density_min_at_onset"]) if "onset_p" in e else "no onset", *e["best_in_the_table"], "" if not a else " | above: " + "  ".join("%.2f: %s (speed %s%s)" % (x[0], "-" if x[1] is None else "%+.3f" % x[1], "-" if x[3] is None else "%.3f" % x[3], "" if x[4] else ", no state") for x in a)), flush=True)
    ps = np.round(np.arange(0.138, 0.1561, 0.002), 4); mid = (np.arange(79) + 0.5) * TC; use = np.nonzero((mid > 200) & (mid < 315))[0]; a, b = use[0], use[-1] + 1; runs = []
    for law in "MG":                                                  # the known protocol with the 10-nm edge
        q = ps if law == "M" else np.round(np.concatenate([ps, np.arange(0.16, 0.361, 0.02)]), 4); rows = [B.row5(p, 0, e) for e in ("density", "both") for p in q]; job = C.steady(c, rows, law, npp, ramp=1e-9); Z, U, H, dead = B.from_rest(job)
        for i, e in enumerate(("density", "both")):
            g = [C.slope(z, a, b) if np.isfinite(z[a:b]).all() else None for z in Z[i * len(q):(i + 1) * len(q)]]; y = crossing(list(q), g); runs.append(dict(law=law, source_end=e, p=[float(v) for v in q], rate_per_ps=g, onset_with_a_wave_of_0_002=None if y is None else float(y[1]), umax=[B.num(np.nanmax(v)) for v in U[i * len(q):(i + 1) * len(q)]], lost=[bool(v) for v in dead[i * len(q):(i + 1) * len(q)] > 0], Z=[B.cx(z) for z in Z[i * len(q):(i + 1) * len(q)]])); print("wave of 0.002, 10-nm edge, law %s, %s: onset %s | rates %s" % (law, e, runs[-1]["onset_with_a_wave_of_0_002"], " ".join("%.3f:%s" % (v, "-" if w is None else "%+.3f" % w) for v, w in zip(q, g))), flush=True)
    json.dump(dict(what="onsets of B2", cells=c.N, npp=npp, width=W, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out, runs_with_a_wave_of_0_002=runs), open(os.path.join(HERE, "b_onset.json"), "w", encoding="utf-8"), allow_nan=False); print("%.0f s" % (time.time() - t))


if __name__ == "__main__":
    main()
