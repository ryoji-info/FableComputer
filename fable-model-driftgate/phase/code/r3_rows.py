# Round 3: arm rows (BRIEF4 Sections 2-3, BRIEF5) on the second code, batched, with the repaired edge (r3core.R3Engine).
# usage: r3_rows.py cfg.json
# cfg = dict(tag, dev, graph, m, groups=[dict(group, f, J_th, gates, s0, s1, A_clk, mode, cell, edge, x, nslot, traces,
#            arms=[dict(arm, bits | l1 (+ l2), cell, doff)] (default A/B with BITA/BITB), rows=[dict(kind, row, mult, seedbase)])],
#            ext=dict(npz, dt) for rows fed by links (row key 'ext' = index into the table))
# Writes r3\runs\arm_<tag>.json (per arm row: phasors of y = h(L) - h_ref(L) per slot at the x-scaled read ends, largest
# fluid speed per slot and over the row with its grid index and time) and r3\runs\arm_<tag>_y.npz (traces of groups with
# traces=True, float64).
import sys, os, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r3core as R3
cfg = json.load(open(sys.argv[1]))
RUNS = os.path.join(HERE, "..", "r3", "runs")
OUT = os.path.join(RUNS, "arm_%s.json" % cfg["tag"])
JT = 0.119222                          # round 1, G1 viscous, 240 cells (runs\matrix_lin.json)
BITA = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
BITB = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
RT = [38.864, 42.864, 46.864, 50.864, 54.864]
TH = 0.00384


def make_cell(spec):
    if spec == "G1":
        return P.G1()
    if isinstance(spec, dict) and "stack" in spec:          # my own cut (round 1 D5)
        d = spec["stack"]
        return P.make_cell("st%g_%g_%g" % tuple(d), d_top=d[0] * 1e-9, d_S=d[1] * 1e-9, d_back=d[2] * 1e-9, frac=P.FRAC0)
    if isinstance(spec, dict) and "st_nm" in spec:          # G1 stack with fixed lengths (R4: every stretch 1 % longer)
        return P.make_cell("G1fix", d_top=5e-9, d_S=5e-9, d_back=5e-9, frac=P.FRAC0, st_fixed=tuple(spec["st_nm"]))
    raise ValueError(spec)


ext_tab = None; ext_dt = None
if cfg.get("ext"):
    z = np.load(cfg["ext"]["npz"]); ext_tab = z["tab"]; ext_dt = float(z["dt"])
rows, meta = [], []
for gp in cfg["groups"]:
    Jth = gp.get("J_th", JT); J = gp["f"] * Jth
    ns = gp.get("nslot", 17)
    arms = gp.get("arms") or [dict(arm="A", bits=BITA), dict(arm="B", bits=BITB)]
    for rw in gp["rows"]:
        for ia, am in enumerate(arms):
            cspec = am.get("cell", gp.get("cell", "G1")); cell = make_cell(cspec)
            d = am.get("doff", 0.0)
            if "l1" in am:
                l1 = list(am["l1"]); l2 = list(am.get("l2", [0.0] * len(l1))); bits = am.get("bits")
            else:
                bits = am["bits"][:ns]
                l1 = [(gp["s1"] if b else gp["s0"]) + d for b in bits]
                l2 = l1 if gp["gates"] == "both" else [0.0] * len(l1)
            mult = rw.get("mult", 0)
            seed = rw.get("seedbase", 0) + ia
            rows.append(dict(cell=cell, J=J, l1=l1, l2=l2, clk=dict(amp=gp.get("A_clk", 0.0), mode=gp.get("mode", "tg"), win=gp.get("win", True)),
                             noise=(dict(amp=mult * TH, seed=seed) if mult > 0 else None), edge=gp.get("edge", "E6"),
                             x=gp.get("x", 1.0), ext=rw.get("ext", [None, None])[ia] if rw.get("ext") else None))
            meta.append(dict(group=gp["group"], f=gp["f"], J=J, J_th=Jth, gates=gp["gates"], s0=gp.get("s0"), s1=gp.get("s1"),
                             A_clk=gp.get("A_clk", 0.0), mode=gp.get("mode", "tg"), cell=json.dumps(cspec), edge=gp.get("edge", "E6"),
                             x=gp.get("x", 1.0), nslot=ns, kind=rw["kind"], row=rw["row"], arm=am["arm"], doff=d, mult=mult,
                             noise=mult * TH, seed=(seed if mult > 0 else None), bits=bits, l1=l1, l2=l2,
                             traces=bool(gp.get("traces", False)), ext=rows[-1]["ext"], rte=gp.get("read_ends")))
P.log(cfg["tag"], "arm rows", len(rows))
t0 = time.time()
eng = R3.R3Engine(rows, dev=cfg.get("dev", "cuda"), m=cfg.get("m"), ext_tab=ext_tab, ext_dt=ext_dt)
TEND = max(mt["nslot"] * mt["x"] * P.SLOT for mt in meta) + 1.0
P.log("m", eng.m, "m needed", eng.m_need, "dt", eng.dt, "steps", int(TEND / eng.dt), "newton max res", max(eng.newton_res))
if eng.m < eng.m_need:
    P.log("WARNING: m below the stable m of some row")
res = eng.run(TEND, use_graph=cfg.get("graph", True), log=P.log)
out = dict(cfg=cfg, m=res["m"], m_need=eng.m_need, dt=res["dt"], seconds=time.time() - t0, run_seconds=res["seconds"],
           nsteps=res["nsteps"], read_ends=RT, slot=P.SLOT, rows=[])
xg = eng.dxt.cpu().numpy()
tr_idx = []
for i, mt in enumerate(meta):
    t = res["t"][i]; y = res["y"][i]; um = res["um"][i]; x = mt["x"]; S = x * P.SLOT
    rte = mt["rte"] or [x * r for r in RT]
    Z = R3.slot_phasors(t, y, mt["nslot"], rte, S)
    ums = [float(um[(t > k * S) & (t <= (k + 1) * S)].max()) for k in range(mt["nslot"])]
    sel = t <= mt["nslot"] * S + 1e-9
    kb = int(np.argmax(np.where(sel, um, -1)))
    ux = (res["uloc"][i][kb] + 0.5) * xg[i]
    out["rows"].append(dict(mt, Z=[[[z.real, z.imag] for z in zk] for zk in Z], read_ends_x=rte, um_slot=ums,
                            umax=float(um[sel].max()), umax_x=float(ux), umax_xfrac=float(ux / (xg[i] * eng.n)),
                            umax_t=float(res["utim"][i][kb]), bad=bool(res["bad"][i])))
    if mt["traces"]:
        tr_idx.append(i)
P.save_json(OUT, out)
if tr_idx:
    np.savez_compressed(OUT.replace(".json", "_y.npz"), t=res["t"][tr_idx[0]], y=res["y"][tr_idx], idx=np.array(tr_idx))
P.log("DONE", time.time() - t0)
