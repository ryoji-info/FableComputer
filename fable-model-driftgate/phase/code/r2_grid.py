# Round 2: arm rows of the two-cell half adder (BRIEF4 Sections 2-3) on the second code, batched.
# usage: r2_grid.py cfg.json      cfg = dict(tag, dev, graph, points=[dict(point, f, gates, s0, s1, A_clk, mode, cell,
#        rows=[dict(kind 'nf'|'th'|'th2', row, seedbase)] )])
# Each row of a point gives two arm rows (A with bit a, B with bit b). Writes r2\runs\arm_<tag>.json (per arm row: the
# drain phasors of y = h(L) - h_ref(L) in each of the 17 slots at the five read ends, the largest fluid speed per slot and
# over the row) and r2\runs\arm_<tag>_y.npz (traces).
import sys, os, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r2core as R2
cfg = json.load(open(sys.argv[1]))
RUNS = os.path.join(HERE, "..", "r2", "runs")
OUT = os.path.join(RUNS, "arm_%s.json" % cfg["tag"])
JT = 0.119222                          # round 1, G1 viscous, 240 cells (runs\matrix_lin.json)
BITA = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
BITB = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
NS = 17
RT = [38.864, 42.864, 46.864, 50.864, 54.864]
NOISE = {"nf": 0.0, "th": 0.00384, "th2": 0.00768}


def make_cell(spec):
    if spec == "G1":
        return P.G1()
    if isinstance(spec, dict):          # dict(stack=[d_top, d_S, d_back] in nm) -> my own cut (round 1 D5)
        d = spec["stack"]
        return P.make_cell("st%g_%g_%g" % tuple(d), d_top=d[0] * 1e-9, d_S=d[1] * 1e-9, d_back=d[2] * 1e-9, frac=P.FRAC0)
    raise ValueError(spec)


rows, meta = [], []
for pt in cfg["points"]:
    cell = make_cell(pt.get("cell", "G1"))
    Jth = pt.get("J_th", JT)
    J = pt["f"] * Jth
    lev = lambda b: pt["s1"] if b else pt["s0"]
    for rw in pt["rows"]:
        for arm, bits in (("A", BITA), ("B", BITB)):
            l1 = [lev(b) for b in bits]
            l2 = l1 if pt["gates"] == "both" else [0.0] * NS
            nz = NOISE[rw["kind"]]
            seed = rw.get("seedbase", 0) + (0 if arm == "A" else 1)
            rows.append(dict(cell=cell, J=J, l1=l1, l2=l2, clk=dict(amp=pt["A_clk"], mode=pt.get("mode", "tg"), win=True),
                             noise=(dict(amp=nz, seed=seed) if nz > 0 else None)))
            meta.append(dict(point=pt["point"], f=pt["f"], J=J, J_th=Jth, gates=pt["gates"], s0=pt["s0"], s1=pt["s1"],
                             A_clk=pt["A_clk"], mode=pt.get("mode", "tg"), cell=str(pt.get("cell", "G1")), kind=rw["kind"],
                             row=rw["row"], arm=arm, noise=nz, seed=(seed if nz > 0 else None), bits=bits))
P.log(cfg["tag"], "arm rows", len(rows))
t0 = time.time()
eng = R2.R2Engine(rows, dev=cfg.get("dev", "cuda"), m=cfg.get("m"))     # test rows: the tuning run's m
TEND = NS * P.SLOT + 1.0
P.log("m", eng.m, "dt", eng.dt, "steps", int(TEND / eng.dt), "newton max res", max(eng.newton_res))
res = eng.run(TEND, use_graph=cfg.get("graph", True), log=P.log)
out = dict(cfg=cfg, m=res["m"], dt=res["dt"], seconds=time.time() - t0, run_seconds=res["seconds"], nsteps=res["nsteps"],
           read_ends=RT, slot=P.SLOT, rows=[])
for i, mt in enumerate(meta):
    t = res["t"][i]; y = res["y"][i]; um = res["um"][i]
    Z = R2.slot_phasors(t, y, NS, RT)
    ums = [float(um[(t > k * P.SLOT) & (t <= (k + 1) * P.SLOT)].max()) for k in range(NS)]
    out["rows"].append(dict(mt, Z=[[[z.real, z.imag] for z in zk] for zk in Z], um_slot=ums, umax=float(um.max()),
                            bad=bool(res["bad"][i])))
P.save_json(OUT, out)
if cfg.get("traces", True):
    np.savez_compressed(OUT.replace(".json", "_y.npz"), t=res["t"][0], y=res["y"].astype(np.float32))
P.log("DONE", time.time() - t0)
