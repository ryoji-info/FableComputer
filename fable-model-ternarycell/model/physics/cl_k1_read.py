# COPY of part8/cloud/part8-cloud-model/model/k1_read.py (the author's cloud task of 26 December 2026; SHA-256 of the original 82674e55c465f7c0). Changed: nothing
# -*- coding: utf-8 -*-
"""k1_read.py: reads kin_gate.py's output (kinetic arm with its own heat, bursts switched per slot).
A cell's read is the strip read of the arm at bit-1 levels minus the arm at bit-0 levels ("step").  For every slot the cold step is the row whose first burst is in that slot (same phase of the carrier).
Printed per cooling time: the step of each history against the cold step of the same slot, in cold steps (along the axis = real part, across = imaginary part), the electrons' mean temperature in the read period,
what a burst leaves in a later slot without a burst, and a burst of the opposite sign.
usage: python k1_read.py <k1.json>"""
import json
import sys

import numpy as np

d = json.load(open(sys.argv[1]))
C = lambda a: np.array(a)[..., 0] + 1j * np.array(a)[..., 1]
S, T, P = C(d["S"]), np.array(d["T"]), np.array(d["P"])
rows = d["rows"]
tcs = sorted(set(r["tc"] for r in rows))
print("friction time %.2f ps, clock %.3f, slot %.2f ps, read end %.2f ps, clock off at %.2f ps; %d rows, %d steps, %.0f s; speed up to %.3f, density %.3f to %.3f; SciPy %s" % (
    d["tau"], d["clock"], d["slot"], d["read_end"], d["clock_off"], len(rows), d["steps"], d["seconds"], max(d["u"]), min(d["nmin"]), max(d["nmax"]), "replaced by my stand-ins" if d.get("scipy_standin") else "present"))
out = {}
for tc in tcs:
    ix = {(r["seq"], r["lam"]): i for i, r in enumerate(rows) if r["tc"] == tc}
    seqs = [s for s in dict.fromkeys(r["seq"] for r in rows if r["tc"] == tc)]
    gate = {r["seq"]: r["gate"] for r in rows}
    st = lambda q, s, j=0: S[ix[(q, 1.0)], s, j] - S[ix[(q, 0.0)], s, j]
    cold = {0: "on on on", 1: "off on on", 2: "off off on"}
    cs = {s: st(q, s) for s, q in cold.items() if q in seqs}
    print("cooling time %.1f ps" % tc)
    print("  cold step (first burst in that slot): " + " ; ".join("slot %d: %.4f at %.1f deg, T %.0f / %.0f K, power %.1f / %.1f uW" % (
        s, abs(cs[s]), np.degrees(np.angle(cs[s])), T[ix[(cold[s], 0.0)], s, 0], T[ix[(cold[s], 1.0)], s, 0], P[ix[(cold[s], 0.0)], s, 0] * 1e6, P[ix[(cold[s], 1.0)], s, 0] * 1e6) for s in cs))
    print("  the period before the read period (9.60 ps) differs from the read period by %.4f steps in slot 0 (how settled the read is)" % abs((st("on on on", 0, 1) - cs[0]) / cs[0]))
    res = {}
    for q in seqs:
        for s in range(3):
            g = gate[q][s]
            if s not in cs:
                continue
            v = st(q, s) / cs[s]
            if g == 0:
                print("  %-15s slot %d, no burst: the cell reads %.4f steps (along the axis %+.4f) ; T %.0f / %.0f K" % (q, s, abs(v), v.real, T[ix[(q, 0.0)], s, 0], T[ix[(q, 1.0)], s, 0]))
                res["%s|%d" % (q, s)] = dict(burst=0, read=[v.real, v.imag])
            else:
                dv = v - g
                arm = [abs(S[ix[(q, l)], s, 0] - g * S[ix[(cold[s], l)], s, 0]) / abs(cs[s]) for l in (0.0, 1.0)]
                print("  %-15s slot %d, burst %+d: step %+.4f %+.4fi of the cold step, off by %.4f (along the axis %+.4f, across %+.4f) ; single arms off by %.4f (bit 0), %.4f (bit 1) ; T %.0f / %.0f K" % (
                    q, s, g, v.real, v.imag, abs(dv), (dv * g).real, (dv * g).imag, arm[0], arm[1], T[ix[(q, 0.0)], s, 0], T[ix[(q, 1.0)], s, 0]))
                res["%s|%d" % (q, s)] = dict(burst=g, step=[v.real, v.imag], off=[(dv * g).real, (dv * g).imag], arms=arm)
    tt, TT = np.array(d["trace_t"]), np.array(d["trace_T"])
    i1 = ix[("on on on", 1.0)]
    for s in (1, 2):
        k = int(np.argmin(np.abs(tt - s * d["slot"])))
        print("  bit-1 arm with a burst in every slot: temperature at the start of slot %d %.0f K (rest 353 K, read period of slot 0 %.0f K)" % (s, TT[i1, k], T[i1, 0, 0]))
    out[str(tc)] = res
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
