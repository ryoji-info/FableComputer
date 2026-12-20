# Control without drift: arm rows of the second code (engine phase/code/r3core.py, unchanged).
# Builds the rows as phase/code/r3_rows.py does and writes the result where it is told to.
# usage: second_rows.py <cfg.json> <out.json>
#   cfg = dict(dev, graph, m, groups = [dict(group, f, s0, s1, A_clk, rows = [dict(kind, row, mult, seedbase)])])
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.environ.get("DRIFTGATE") or os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(TOP, "phase", "code"))
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r3core as R3
JT = 0.119222                          # threshold of the main cell with viscosity, second code (as r3_rows.py)
BITS = dict(A=[0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], B=[0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
RT = [38.864, 42.864, 46.864, 50.864, 54.864]
TH = 0.00384
cfg = json.load(open(sys.argv[1])); rows, meta = [], []
for gp in cfg["groups"]:
    J = gp["f"] * JT
    for rw in gp["rows"]:
        for ia, arm in enumerate("AB"):
            l1 = [gp["s1"] if b else gp["s0"] for b in BITS[arm]]; mult = rw.get("mult", 0); seed = rw.get("seedbase", 0) + ia
            rows.append(dict(cell=P.G1(), J=J, l1=l1, l2=[0.0] * 17, clk=dict(amp=gp["A_clk"], mode="tg", win=True),
                             noise=(dict(amp=mult * TH, seed=seed) if mult > 0 else None), edge="E6", x=1.0))
            meta.append(dict(group=gp["group"], f=gp["f"], J=J, s0=gp["s0"], s1=gp["s1"], A_clk=gp["A_clk"], kind=rw["kind"], row=rw["row"],
                             arm=arm, mult=mult, noise=mult * TH, seed=(seed if mult > 0 else None), bits=BITS[arm]))
P.log("arm rows", len(rows)); t0 = time.time()
eng = R3.R3Engine(rows, dev=cfg.get("dev", "cuda"), m=cfg.get("m"))
TEND = 17 * P.SLOT + 1.0
P.log("m", eng.m, "m needed", eng.m_need, "dt", eng.dt, "steps", int(TEND / eng.dt), "newton max res", max(eng.newton_res))
if eng.m < eng.m_need:
    raise SystemExit("time step too long for a row")
res = eng.run(TEND, use_graph=cfg.get("graph", True), log=P.log)
out = dict(cfg=cfg, m=res["m"], m_need=eng.m_need, dt=res["dt"], seconds=time.time() - t0, nsteps=res["nsteps"], read_ends=RT, slot=P.SLOT, rows=[])
for i, mt in enumerate(meta):
    t, y, um = res["t"][i], res["y"][i], res["um"][i]
    Z = R3.slot_phasors(t, y, 17, RT, P.SLOT); sel = t <= 17 * P.SLOT + 1e-9
    out["rows"].append(dict(mt, Z=[[[z.real, z.imag] for z in zk] for zk in Z], umax=float(um[sel].max()), bad=bool(res["bad"][i])))
P.save_json(sys.argv[2], out)
P.log("DONE", time.time() - t0)
