# -*- coding: utf-8 -*-
"""T7, second part: the kernel on the card (cell3_gpu.py) against the array program on the processor (cell3.py), rows with noise, switching levels and every new term.
Compared row by row: every recorded number of every block, the whole state at the end, and the read phasors.

usage: t7_gpu.py cpu <tend> <batch>     processor run, stored in raw\\t7_<batch>_cpu.npz
       t7_gpu.py gpu <name> <batch ...> (through with_gpu.py) compares with the stored files, writes t7_<name>.json;  batch@2: the same rows cut into two blocks per row
batches: qM, qG  quarter cell, law M / G: 150 ohm um with noise; ideal end with noise; drift 0.05975 with noise; form P and V
         mM, mG  mirrored arm MC2 with contact, kappa 0.45, smoothed noise at scale 1 and 2, the new friction time, one noise-free row, one row without contact
         pG      mirrored closed cell on the stack 28/6/50 with a level T and voltages at 1 and 2 THz with phases, law G;  pM: the same, law M
         oM      mirrored arm M220 with round 1's noise, contact rule and sharp K, law M"""
import os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C

RAW = os.path.join(HERE, "raw"); path = lambda n: os.path.join(RAW, "t7_%s_cpu.npz" % n); MC2 = (255.0, 50.0, 110.0)
s0 = 4900000000                                                             # seeds of the tests: 4,900,000,000 + number


def batch(name):
    a, b = [-0.2, 0.4, -0.2, 0.4], [0.4, -0.2, -0.2, 0.4]; law = name[1]
    if name[0] == "q":
        return C.quarter(240), [C.row(dict(Ss=a), [("T", 1, 0.12)], "P", law=law, W=0.686, seed=s0 + 1), C.row(dict(Ss=b), [("T", 1, 0.40)], "V", law=law, R=150.0, W=0.1715, seed=s0 + 2), C.row(dict(Ss=a), [("T", 1, 0.06)], "P", law=law, J=0.05975, W=0.686, seed=s0 + 3),
                                C.row(dict(Ss=b), [("T", 1, 0.06)], "P", law=law, J=0.05975, R=57.2, tau=C.TAUS["40"])]
    if name[0] == "m":
        clk = lambda A: [("TL", 1, -A), ("TR", 1, A)]; lv = lambda v: dict(Si=[-0.3 if x < 0 else 0.5 for x in v], So=[0.5 if x < 0 else 0.05 for x in v]); c = dict(gc=0.8248, lc=250.0, law=law)
        return C.mirror(C.cells_for(MC2), MC2), [C.row(lv(a), clk(0.13), W=0.686, seed=s0 + 4, **c), C.row(lv(b), clk(0.17), W=0.1715, seed=s0 + 5, tau=C.TAUS["40"], **c), C.row(lv(b), clk(0.15), **c), C.row(lv(a), clk(0.13), W=0.686, seed=s0 + 6, law=law), C.row(lv(a), clk(0.21), W=0.686, seed=s0 + 7, **dict(c, kappa=1.0))]
    if name[0] == "p":
        g = C.mirror(806, (339.503, 201.978, 57.797), stack=(28.0, 6.0, 50.0)); f = [("So", 2, 0.30, 0.0), ("Si", 2, 0.05, -120.0), ("SoR", 1, 0.01, 90.0), ("SoL", 1, -0.01, 90.0)]
        return g, [C.row(dict(T=[0.224]), f, law=law), C.row(dict(T=[0.224]), f, law=law, W=0.686, seed=s0 + 8, tau=C.TAUS["40"])]
    return C.mirror(480, k_edge=0), [C.row(dict(Si=v), [("TL", 1, -A), ("TR", 1, A)], law="M", gc=0.7258, lc=220.0, kappa=0.0, carry=False, sigma=0.0, W=w, seed=s0 + s) for v, A, w, s in ((a, 0.14, 0.686, 9), (b, 0.10, 0.1715, 10))]


def main():
    if sys.argv[1] == "cpu":
        tend, name = float(sys.argv[2]), sys.argv[3]; g, R = batch(name); e = C.Cell3(g, R); o = e.run(tend, C.log); np.savez(path(name), tend=tend, dt=o["dt"], t=o["t"], state=o["state"], x0=o["x0speed"], through=o["through_contact"], **{k: o[k] for k in C.NAMES})
        print("%s: processor, %d steps, %.0f s, lost at %s" % (name, o["nsteps"], o["seconds"], C.lost_at(o).tolist())); return
    import cell3_gpu as G
    res = {}
    for full in sys.argv[3:]:
        name, _, p = full.partition("@"); d = dict(np.load(path(name))); g, R = batch(name); k = G.Kernel3(g, R, parts=int(p) if p else None); o = k.run(float(d["tend"]), C.log); keys = [x for x in C.NAMES if g.mirror or x not in ("al", "bl")]; rows = []
        nsl = max(1, int(float(d["tend"]) // C.SLOT)); ends = [e for e in C.RT if e < float(d["tend"])] or [float(d["tend"]) - 0.2]; d2 = dict({x: d[x] for x in C.NAMES}, t=d["t"], dt=float(d["dt"])); za, zb = (C.reads(x, k.T, nsl, ends=ends) for x in (o, d2))
        for i in range(len(R)):
            low = [float(C.lost_at(x)[i]) for x in (o, d2)]; m = int((o["t"] < min(low)).sum()); dev = {x: float(np.abs(o[x][:max(m - 40, 1), i] - d[x][:max(m - 40, 1), i]).max()) for x in keys}
            if np.isinf(low).all():
                dev.update(state=float(np.abs(o["state"][i] - d["state"][i])[:, :-1].max()), stress=float(np.abs(o["state"][i, 2] - d["state"][i, 2]).max()), through=float(abs(o["through_contact"][i] - d["through"][i])), x0=float(abs(o["x0speed"][i] - d["x0"][i])))
                dev.update({"read_" + n: float(np.abs((za[n][i] - zb[n][i])[..., :(2 if g.mirror else 1)]).max()) for n in za})
            rows.append(dict(row=i, lost_at_card_processor=[None if np.isinf(x) else x for x in low], largest=max(dev.values()), differences=dev)); print("%-6s row %d: lost at %s; largest difference %.1e (%s); read %.1e; largest speed %.3f, lowest density %.3f" % (full, i, low, rows[-1]["largest"], max(dev, key=dev.get), dev.get("read_y", np.nan), np.nanmax(o["umax"][:, i]), np.nanmin(o["low"][:, i])), flush=True)
        res[full] = dict(tend=float(d["tend"]), steps=int(o["nsteps"]), seconds_card=o["seconds"], blocks_per_row=k.parts, cells=g.n, attributes=k.at, rows=rows); print("%-6s %d cells in %d blocks, %d steps, %.1f s; registers %d, threads possible %d, local bytes %d, shared %d" % (full, g.n, k.parts, o["nsteps"], o["seconds"], k.at["regs"], k.at["maxthreads"], k.at["local"], k.at["shared"]), flush=True); k.close()
    C.save(os.path.join(HERE, "t7_%s.json" % sys.argv[2]), res)
    if max(r["largest"] for b in res.values() for r in b["rows"]) > 1e-6:
        sys.exit(3)


if __name__ == "__main__":
    main()
