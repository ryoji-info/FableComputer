# -*- coding: utf-8 -*-
"""Growth rate per ps of a small 1-THz wave under a steady 2-THz voltage: how to measure it with this code (for HANDOVER.md), and at the same time a test of the general cell of PLAN2.md, 1.3
(far stacks, level T, voltages at 2 THz with phases) against the numbers of plan2_values.json, "pumped_cells" (law M).

Mirrored cell: the pump is even about x = 0, so the pumped state is even; a small odd wave is put in at t = 0 (density + eps sin(pi x / 2L)); the odd part of y at the two ends is that wave alone.
Quarter cell: two rows per pump, with + eps and - eps sin(pi x / 2L); half the difference of their y is the wave.  eps must be large here (0.06; after the switching-on about 0.005 is left): the ideal source end
changes its condition for the stress with the direction of the flow.  The program decides that once per step.  A wave whose own flow at x = 0 is below about 4e-4 cannot move the change by one step, so it sees another
end than a larger wave (its rate comes out lower), and an irregular rest of 1e-5 to 1e-4 stays at 1 THz.
The phasor at 1 THz is taken over each carrier period; the rate is the slope of the logarithm of its size against time, over the periods from t = T_FROM on in which the size lies between the limits of LIM.

usage (through with_gpu.py): rate3.py run | step | fine;   (no card): rate3.py read        -> rate3.json
The files rate_part5_M.npz (eps = 1e-4 in one of two rows) and rate_part5_[MG]_seeds.npz (eps = 0.01) are of earlier forms of this script: too small, see above."""
import json, math, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C

RAW = os.path.join(HERE, "raw"); PC = json.load(open(os.path.join(os.path.dirname(HERE), "common", "plan2_values.json"), encoding="utf-8"))["pumped_cells"]; EPS, EPSQ, TEND, T_FROM = 1e-4, 0.06, 60 * C.T0, dict(mirror=24.0, quarter=16.0, tiny=16.0)
LIM = dict(mirror=(1e-11, 1e-2), quarter=(1e-3, 3e-2), tiny=(1e-12, 1e-5))


def cell(name, laws=("M", "G"), fine=1):
    """geometry, rows (one per law and scale); one batch per law; fine: that many times the cells"""
    c = PC[name]; st = tuple(c["half_lengths_nm"][k] for k in ("Si", "gap", "So")); g = C.mirror(C.cells_for(st) * fine, st, stack=c["stack_nm"]); out = {}
    for law in laws:
        out[law] = [C.row({k: [v] for k, v in c["levels"].items()}, [(v["electrode"], v["THz"], s * v["a"], v["phase_deg"]) for v in c["voltages_at_scale_1"]], "V", law=law, env=("steady", "steady"), scale=s) for s in c["rate_scales"]]
    return g, out


PART5, P5 = (109.967, 68.936, 109.967), (0.10, 0.13, 0.14, 0.1465, 0.16)


def part5(law, R=0.0, P=P5, tau=C.TAUS["85"], k_edge=10):
    """Part V's quarter cell, pump in form P on the two S gates in antiphase; two rows per pump (seeds + and -)"""
    g = C.quarter(C.cells_for(PART5, "quarter"), PART5, stack=(2.0, 2.0, 2.0), k_edge=k_edge); return g, [C.row(dict(Ss=[0.0]), [("Ss", 2, p, 0.0), ("Sd", 2, p, 180.0)], "P", law=law, R=R, tau=tau, env=("steady", "steady"), p=p) for p in P for _ in (0, 1)]


def go(tag, g, rows, seeds):
    """rows from rest with density + seed sin(pi x / 2L); the records are stored in raw\\rate_<tag>.npz"""
    import cell3_gpu as G
    tb = C.Tables(g, rows); s = tb.first(); L = (-g.x[0] + 0.5 * g.dx) if g.mirror else g.n * g.dx; s[:, 0, :g.n] += np.array(seeds)[:, None] * np.sin(0.5 * math.pi * g.x / L)[None]
    k = G.Kernel3(g, rows, tables=tb, state=s); o = k.run(TEND, C.log); np.savez(os.path.join(RAW, "rate_%s.npz" % tag), t=o["t"], dt=o["dt"], yr=o["yr"], yl=o["yl"], umax=o["umax"], low=o["low"], cells=g.n, m=tb.m, seconds=o["seconds"])
    C.log("%s: %d cells in %d blocks, m %d (needed %d), %d steps, %.0f s, lost %s" % (tag, g.n, k.parts, tb.m, tb.m_need, o["nsteps"], o["seconds"], C.lost_at(o).tolist())); k.close()


def run():
    g, R = part5("M"); go("part5_M_006", g, R, [EPSQ, -EPSQ] * len(P5))   # a check of the way for a quarter cell: known onset under law M 0.1465 for this code (PLAN2.md, B2)
    g, R = part5("G"); go("part5_G_006", g, R, [EPSQ, -EPSQ] * len(P5))


def step():
    g, R = part5("M", k_edge=0); go("part5_M_step_006", g, R, [EPSQ, -EPSQ] * len(P5))          # K as a step, as in Part V: the known onset belongs to it


def fine():
    for name in ("run_B", "cell_W"):                                        # the closed cells on twice the cells, law M
        g, R = cell(name, "M", 2); go(name + "_M_x2", g, R["M"], [EPS] * len(R["M"]))


def rate(t, y, kind):
    """(rate per ps, scatter = largest distance of ln(size) from the line, number of periods used)"""
    lim = LIM[kind]; a = np.arange(T_FROM[kind], t[-1] - C.T0, C.T0); z = np.array([abs(C.fit(t, y[:, None], x, x + C.T0)[0][0]) for x in a]); ok = (z > lim[0]) & (z < lim[1]); i0 = int(np.argmax(ok)) if kind == "tiny" else 0; a, z, ok = a[i0:], z[i0:], ok[i0:]; n = int(np.argmin(ok)) if not ok.all() else len(ok)            # from T_FROM on (a tiny wave: from the first period inside on), as long as the size stays inside
    if n < 3:
        return float("nan"), float("nan"), n
    a, l = a[:n], np.log(z[:n]); p = np.polyfit(a, l, 1); return p[0] / C.F0, float(np.abs(l - np.polyval(p, a)).max()), n


def read():
    out = []; print("| cell | law | cells | scale | rate per ps | scatter of ln(size), periods used | largest speed (last ten periods) | lowest density | expected under law M: rate, speed |\n|---|---|---|---|---|---|---|---|---|")
    for name in ("run_B", "cell_W"):
        c = PC[name]; ex = c["expected_law_M"]; sp = ex.get("speed", ex.get("speed_of_the_pumped_state")); f = lambda d, s: next((v for k, v in d.items() if abs(float(k) - s) < 1e-9), "-")
        for tag, law in (("M", "M"), ("M_x2", "M"), ("G", "G")):
            fn = os.path.join(RAW, "rate_%s_%s.npz" % (name, tag))
            if not os.path.exists(fn):
                continue
            d = np.load(fn); last = d["t"] > d["t"][-1] - 10 * C.T0
            for i, s in enumerate(c["rate_scales"]):
                r, sc, n = rate(d["t"], 0.5 * (d["yr"][:, i] - d["yl"][:, i]), "mirror"); u, lo = float(d["umax"][last, i].max()), float(d["low"][last, i].min()); out.append(dict(cell=name, law=law, scale=s, rate_per_ps=r, scatter=sc, periods=n, umax=u, density_min=lo, cells=int(d["cells"]))); print("| %s | %s | %d | %g | %.4f | %.2f, %d | %.3f | %.3f | %s |" % (name, law, d["cells"], s, r, sc, n, u, lo, "%s, %s" % (f(ex["rate_per_ps"], s), f(sp, s)) if law == "M" else ""))
    print("\n| Part V's quarter cell, R = 0, 0.85 ps | pump p | rate per ps (size 0.001 to 0.03) | scatter, periods used | rate per ps of a tiny wave (size 1e-12 to 1e-5) | scatter, periods used | largest speed (last ten periods) | lowest density |\n|---|---|---|---|---|---|---|---|")
    for tag, law, lab in (("M_step_006", "M", "law M, K as a step"), ("M_006", "M", "law M"), ("G_006", "G", "law G")):
        fn = os.path.join(RAW, "rate_part5_%s.npz" % tag)
        if os.path.exists(fn):
            d = np.load(fn); last = d["t"] > d["t"][-1] - 10 * C.T0; q = []; v = lambda x, n: "-" if x != x else "%.*f" % (n, x)
            for i, p in enumerate(P5):
                y = 0.5 * (d["yr"][:, 2 * i] - d["yr"][:, 2 * i + 1]); r, sc, n = rate(d["t"], y, "quarter"); r2, sc2, n2 = rate(d["t"], y, "tiny"); r2, sc2 = (r2, sc2) if sc2 < 0.3 else (float("nan"), float("nan")); u, lo = float(d["umax"][last, 2 * i].max()), float(d["low"][last, 2 * i].min()); q.append((p, r))
                out.append(dict(cell="part V, quarter", law=law, k_edge=0 if "step" in tag else 10, p=p, rate_per_ps=None if r != r else r, periods=n, rate_tiny=None if r2 != r2 else r2, periods_tiny=n2, umax=u, density_min=lo, cells=int(d["cells"]))); print("| %s | %g | %s | %s, %d | %s | %s, %d | %.3f | %.3f |" % (lab, p, v(r, 4), v(sc, 2), n, v(r2, 4), v(sc2, 2), n2, u, lo))
            o = [a[0] - a[1] * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(q, q[1:]) if a[1] < 0 <= b[1]]; print("| %s | rate 0 at p = %s | | | | | | |" % (lab, ", ".join("%.4f" % x for x in o) or "not between two pumps of this list")); out.append(dict(cell="part V, quarter", law=law, k_edge=0 if "step" in tag else 10, onset=o))
    C.save(os.path.join(HERE, "rate3.json"), out)


if __name__ == "__main__":
    dict(run=run, step=step, fine=fine, read=read)[sys.argv[1]]()
