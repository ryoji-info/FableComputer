# -*- coding: utf-8 -*-
"""Memory between slots in the mirrored sets, from stored rows without noise.
1  the noise-free pairs of the tuning rows: how far the read phasor of a slot depends on the bit of the slot before (read end of the frozen choice, else 42.864);
2  the charge after a switch of the bit, from test 4 (raw2\\t4.npz, clock 0.060, no noise): time constant of its approach to the new value.   Writes memory.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
S = D.stored(); out = []; P = ["| set, clock | read end | mean Z of bit 1 minus mean Z of bit 0 | same bit, bit before differs: bit 0 | bit 1 | largest share of the wave for unequal bits |", "|---|---|---|---|---|---|"]
for n, st in D.SETS.items():
    if st["geometry"] != "mirror":
        continue
    for c in st["clocks"]:
        A, B = [S.get(D.key(r)) for r in D.rows_of(st, "tune", 0, c)]
        if A is None or B is None:
            continue
        x = D.point(S, st, c); j = x["j"]; z = np.concatenate([A["Z"][j][1:], B["Z"][j][1:]]); b = np.concatenate([D.BITS["A"][1:], D.BITS["B"][1:]]); p = np.concatenate([D.BITS["A"][:-1], D.BITS["B"][:-1]]); u = abs(z[b == 1].mean() - z[b == 0].mean())
        m = [abs(z[(b == k) & (p == 1)].mean() - z[(b == k) & (p == 0)].mean()) for k in (0, 1)]; out.append(dict(set=n, clock=c, read_end=x["read_end"], unequal=float(u), previous_bit=[float(v) for v in m]))
        P.append("| %s, %.3f | %.3f | %.4f | %.4f | %.4f | %.0f %% |" % (n, c, x["read_end"], u, *m, 100 * max(m) / u))
q = np.load(os.path.join(HERE, "raw2", "t4.npz")); t, ch, sl = q["t"], q["charge"], D.PV["model"]["slot"]; tau = {}
for name, k in (("c50", 4),):                                    # rows of stage1b.held(), test 4: 4 rows per contact, the first one without noise at the clock 0.060
    v = []
    for s in (1, 2, 3):                                                       # after the switch into slot s: mean charge per carrier period, from 6 units after the switch to its end
        w = [(a, ch[(t >= a) & (t < a + 4.0429), k].mean()) for a in np.arange(s * sl - 4.58 + 6.0, (s + 1) * sl - 12.0, 4.0429)]; a, y = np.array(w).T; i = np.arange(len(y) - 1); d = np.abs(np.diff(y)); g = d > 0.02 * d[0]
        v.append(-1.0 / np.polyfit(a[:-1][g], np.log(d[g]), 1)[0])
    tau[name] = [float(x) for x in v]
import cell2 as M                                                            # charge time from the model's numbers: integral of dx/(m K) over the arm, divided by g_c
g = M.mirror(480); rc = {}
for lev in (-0.2, 0.4):
    hs, K = g.rest(dict(Si=lev)); C = float((g.dx / (np.sqrt(hs) * K)).sum()); rc[lev] = {n: C / v[0] for n, v in D.CON.items() if v[0]}
P += ["", "Charge after a switch of the bit (test 4, 50-nm contact, clock 0.060, no noise): it approaches its new value with the time constant %s units (three switches; one unit is 0.24735 ps, a slot has 58.58 units, and the read lies about 47 units after the switch). Estimate from the model's numbers, capacitance of the arm over g_c: %.1f (bit 0) and %.1f (bit 1) units for the 50-nm contact, %.1f and %.1f for the 220-nm contact." % (" / ".join("%.1f" % x for x in tau["c50"]), rc[-0.2]["c50"], rc[0.4]["c50"], rc[-0.2]["c220"], rc[0.4]["c220"])]
s = "\n".join(P); print(s); open(os.path.join(HERE, "logs", "memory.md"), "w", encoding="utf-8").write(s + "\n"); json.dump(dict(slots=out, time_constants=tau), open(os.path.join(HERE, "memory.json"), "w"), indent=1)
