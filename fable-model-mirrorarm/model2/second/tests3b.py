# -*- coding: utf-8 -*-
"""Side runs to tests T2 and T3 (tests3.py): where do the small differences come from?
  t2b: clock 0.001 and 0.0005 beside 0.002 (if the difference between the laws is of second order in the clock it falls by 4 and by 16)
  t3b: the rows of T3 on 480 cells (if the difference to dlaw.py comes from the grid it falls by 2)
usage (through with_gpu.py): tests3b.py run;   (no card): tests3b.py read      -> tests3b.json"""
import os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, tests3 as T

T3 = 3 * C.SLOT; W = (0.001, 0.0005)


def jobs():
    J = {}
    for law in "MG":
        J["t2bq_" + law] = (C.quarter(240), [C.row(dict(Ss=[l] * 3), [("T", 1, A)], "P", law=law) for A in W for l in T.CLKS], None, T3)
        J["t2bm_" + law] = (C.mirror(480), [C.row(dict(Si=[l] * 3), T.anti(A), "V", law=law) for A in W for l in T.CLKS], None, T3)
        J["t3b_" + law] = (C.quarter(480), [C.row(dict(Ss=[l] * 3), [("T", 1, A)], "P", law=law, J=J_) for J_, A in ((0.05975, 0.060), (0.05975, 0.002), (0.0, 0.002)) for l in T.CLKS], None, T3)
    return J


def run():
    import cell3_gpu as G
    for name, (g, R, m, tend) in jobs().items():
        k = G.Kernel3(g, R, m=m); o = k.run(tend, C.log); tb = k.T
        np.savez(os.path.join(T.RAW, "t_%s.npz" % name), t=o["t"], dt=o["dt"], through=o["through_contact"], seconds=o["seconds"], hw=tb.hw, kw=tb.kw, sw=tb.sw, use=np.array(tb.use), nl=tb.nl, m=tb.m, cells=g.n, blocks=k.parts, mirror=g.mirror, x0speed=o["x0speed"], dx=g.dx, **{x: o[x] for x in C.NAMES})
        C.log("%s: %d rows on %d cells (%d blocks), m %d, %d steps, %.0f s, lost %d" % (name, len(R), g.n, k.parts, tb.m, o["nsteps"], o["seconds"], np.isfinite(C.lost_at(o)).sum())); k.close()


def read():
    P = print; out = {}
    P("Difference between the laws at small clocks (third slot, read of 1.5, in % of the phasor; three read ends inside the window / all five)\n\n| cell | level | clock 0.002 | 0.001 | 0.0005 |\n|---|---|---|---|---|"); rows = []
    for a, b, lab in (("t2m_", "t2bm_", "mirrored M0, no contact, form V"), ("t2q_", "t2bq_", "quarter cell, form P")):
        o = [T.zread(a + law)[3]["y"][:, 2] for law in "MG"]; n = [T.zread(b + law)[3]["y"][:, 2] for law in "MG"]; off = 3 if a == "t2m_" else 0
        for i, l in enumerate(T.CLKS):
            e = [100 * np.abs(y - x) / np.abs(x) for x, y in ((o[0][off + i], o[1][off + i]), (n[0][i], n[1][i]), (n[0][3 + i], n[1][3 + i]))]; rows.append(dict(cell=lab, level=l, percent=[[float(v[:3].max()), float(v.max())] for v in e])); P("| %s | %+.2f | %s |" % (lab, l, " | ".join("%.4f / %.4f" % (v[:3].max(), v.max()) for v in e)))
    out["T2"] = rows; P("\nGain of a weak clock (0.002) at J = 0.05975 against no drift, third slot, Part VI's y (dB), levels 0, -0.20, +0.40\n"); ref = dict(G=(2.608, 2.592, 1.525), M=(6.252, 7.012, 2.474)); out["T3"] = {}
    for law in "GM":
        z = T.zread("t3b_" + law)[3]; w = z["part6"][:, 2, 1]; g = [T.dB(abs(w[3 + i]) / abs(w[6 + i])) for i in range(3)]; o = T.zread("t3_" + law)[3]["part6"][:, 2, 1]; q = T.zread("t2q_" + law)[3]["part6"][:, 2, 1]; g0 = [T.dB(abs(o[9 + i]) / abs(q[i])) for i in range(3)]
        D = [float(abs(x[2, 2, 1] - x[1, 2, 1])) for x in (T.zread("t3_" + law)[3]["y"], z["y"])]; out["T3"][law] = dict(gain_240=g0, gain_480=g, reference=ref[law], design_D_wave=D); P("- law %s: 240 cells %s; 480 cells %s; reference %s; design D held, wave for unequal bits %.4f and %.4f" % (law, " / ".join("%.3f" % x for x in g0), " / ".join("%.3f" % x for x in g), " / ".join("%.3f" % x for x in ref[law]), *D))
    C.save(os.path.join(HERE, "tests3b.json"), out)


if __name__ == "__main__":
    dict(run=run, read=read)[sys.argv[1]]()
