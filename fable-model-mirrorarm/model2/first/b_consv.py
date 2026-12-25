# -*- coding: utf-8 -*-
"""Stage B, parts B2 and B3 under law M with a momentum-conserving form of the pressure force in this lane's program.  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_consv.json
This lane's program (as Part VI's first code) writes the force as -(h_j / m) x (difference of phi).  Here h_j is replaced by the mean of the two nodes of the difference (b_cons.py says why).  Same to second order for smooth fields; law G has no such
term.  b_card.py and card3.py on the disk are not changed: the source is changed in memory after b_card's own changes.
usage: b_consv.py test | b3 | b2"""
import json
import os
import sys
import time

import numpy as np

import b_card as C
import card3
from cell3 import HERE, NU0, TEE

S = card3.SRC; s_ = C._swap
S = s_(S, "sm[(DRIFT ? 10 : 8) * NN]", "sm[10 * NN]"); S = s_(S, "sm + (DRIFT ? 8 : 0) * NN", "sm + 8 * NN"); S = s_(S, "sm + (DRIFT ? 9 : 0) * NN", "sm + 9 * NN")
S = s_(S, "au[j] = u; if (DRIFT) ah[j] = h;", "au[j] = u; ah[j] = h;"); S = s_(S, "bu[j] = us; if (DRIFT) bh[j] = hst;", "bu[j] = us; bh[j] = hst;")
S = s_(S, "c = LAWG ? m / (h_) : -(h_) * im;", "c = LAWG ? m / (h_) : -0.5 * ((h_) + hx) * im;")
S = s_(S, "    RATES(h, w, P, q, u, A, C, dq, dA, dC, du, rh, rw, rP, S0)", "    double hx = fwd ? ah[rr] : ah[ll];\n    RATES(h, w, P, q, u, A, C, dq, dA, dC, du, rh, rw, rP, S0)")
S = s_(S, "if (src) { double s; const double e = aq[1] - q,", "if (src) { double s; hx = ah[1]; const double e = aq[1] - q,")
S = s_(S, "    RATES(hst, wst, Pst, qs, us, As, Cs, dq, dA, dC, du, rh, rw, rP, S1)", "    hx = !fwd ? bh[rr] : bh[ll];\n    RATES(hst, wst, Pst, qs, us, As, Cs, dq, dA, dC, du, rh, rw, rP, S1)")
S = s_(S, "      double s, g; const double e = bq[1] - qs,", "      double s, g; hx = bh[1]; const double e = bq[1] - qs,")
card3.SRC = S
import b_closed as Q                                                    # after the change
import b_onset as O
import b_pump as B
import cell3 as M

F = os.path.join(HERE, "b_consv.json"); out = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {}


def save():
    out["what"], out["time"] = "law M with a momentum-conserving force", time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(F, "w", encoding="utf-8"))


def test():
    """against the processor (sim3.py with the same change), run B's cell, ten carrier periods"""
    import sim3

    def rate(self, h, w, P, p, plus, f):
        j = self.job; idx = 1 / self.c.dx; x = self.parts(h, w, P, p); g = self.ghosts(h, w, P, p, x); dq, du, dA, dC = ((v[:, 2:] - v[:, 1:-1] if plus else v[:, 1:-1] - v[:, :-2]) * idx for v in g); H = np.concatenate([h[:, 1:2], h, h[:, -2:-1]], 1)
        return -dq, -dA - 0.5 * (h + (H[:, 2:] if plus else H[:, :-2])) / p["m"] * dC - w * self.itau, (NU0 * h * du - P) / TEE, 0.0 * h, (dq, dA, dC, du), x
    old = sim3.Sim.rate; sim3.Sim.rate = rate; res = []
    c, row, d, npp = Q.build("run_B"); job = C.steady(c, [row(1.0)], "M", npp); s = job.start(0); s[:, 0] += 0.01 * np.sin(np.pi / 2 * c.x / c.L); a = C.Engine(job, None, 0.0).go(s.copy(), 0, 20 * npp)["state"].cpu().numpy(); b = sim3.run(job, nsteps=20 * npp, state=s.copy())["state"]; res.append(float(np.abs(a - b).max()))
    c = B.part5(None); job = C.steady(c, [B.row5(0.2, R, e) for R in (0.0, 57.2) for e in ("density", "both")], "M", 400); s = job.start(0); s[:, 0] += 0.02 * np.sin(np.pi / 2 * c.x / c.L); a = C.Engine(job, None, 0.0).go(s.copy(), 0, 8000)["state"].cpu().numpy(); b = sim3.run(job, nsteps=8000, state=s.copy())["state"]; res.append(float(np.abs(a - b).max()))
    sim3.Sim.rate = old; out["test_card_against_processor"] = res; save(); print("card against processor, ten carrier periods, largest difference: run B's cell %.1e, Part V's cell %.1e (the source node of the processor has the change too)" % tuple(res), flush=True)


def b3():
    out["B3"] = []
    for name, k, sc in (("run_B", 1, (0.0, 0.3, 0.5, 0.7, 0.8, 0.9, 1.0)), ("run_B", 2, (0.5, 0.9, 1.0)), ("cell_W", 1, (0.85, 0.90, 0.95, 1.0)), ("cell_W", 2, (0.9, 1.0)), ("law_G_closed", 1, (0.0, 1.0))):
        t = time.time(); c, row, d, npp = Q.build(name, k); job = C.steady(c, [row(s) for s in sc], "M", npp); P = C.pumped(job, 0.0, "odd"); A, E = C.matrix(job, P["S"], P["n0"], 0.0, "odd"); R = []
        for i, s in enumerate(sc):
            z = np.linalg.eigvals(A[i]); z = z[np.argsort(-np.abs(z))]; w = np.nonzero(np.abs(np.angle(z)) / np.pi > 0.5)[0][0]; R.append(dict(scale=s, rate_per_ps=float(np.log(abs(z[w])) / M.TP / M.PS), umax=float(P["umax"][i]), residual=float(P["residual"][i])))
        g = Q.slots(c, row, d["slot_scales"], "M", npp) if k == 1 else []; g = [{q: x[q] for q in ("scale", "gain_largest", "gain_smallest", "umax", "response", "lost")} for x in g]; out["B3"].append(dict(cell=name, cells=c.N, npp=npp, rates=R, one_slot=g)); save()
        print("%s, %d cells: rates %s | gains %s | %.0f s" % (name, c.N, "; ".join("x %.2f %+.4f (%.4f)" % (x["scale"], x["rate_per_ps"], x["umax"]) for x in R), "; ".join("x %.2f %.3f / %.3f (%.4f)" % (x["scale"], x["gain_largest"], x["gain_smallest"], x["umax"]) for x in g), time.time() - t), flush=True)


def b2():
    out["B2"] = []; Pp = np.array([0.10, 0.12, 0.13, 0.14, 0.15, 0.16, 0.20, 0.22, 0.24, 0.25, 0.26, 0.27, 0.28, 0.29, 0.30, 0.32, 0.36])
    for N, npp in ((80, 400), (160, 800)):
        c = B.part5(N)
        for R, tau in ((0.0, "85"), (20.0, "85"), (57.2, "85"), (0.0, "40")):
            for e in ("density", "both"):
                t = time.time(); r = O.rate(c, npp, "M", [B.row5(float(p), R, e, tau) for p in Pp], 0.01); g = [x["rate"] for x in r]; k = [i for i in range(len(Pp) - 1) if g[i] is not None and g[i + 1] is not None and g[i] < 0 <= g[i + 1]]; on = [float(Pp[i] - g[i] * (Pp[i + 1] - Pp[i]) / (g[i + 1] - g[i])) for i in k]; us = [float(np.interp(o, Pp, [np.nan if x["umax"] is None else x["umax"] for x in r])) for o in on]
                out["B2"].append(dict(cells=N, npp=npp, R_ohm_um=R, friction_ps=0.85 if tau == "85" else 0.40, source_end=e, p=Pp.tolist(), rate_per_ps=g, umax=[x["umax"] for x in r], onset_p=on, umax_at_onset=us)); save()
                print("%d cells, R %5.1f, %s ps, %-7s: onset %s (speed %s) | %s | %.0f s" % (N, R, tau, e, " ".join("%.4f" % o for o in on) or "none", " ".join("%.4f" % u for u in us) or "-", " ".join("%.2f:%s" % (p, "-" if x is None else "%+.3f" % x) for p, x in zip(Pp, g)), time.time() - t), flush=True)


for what in sys.argv[1:]:
    dict(test=test, b3=b3, b2=b2)[what]()
