# D1 check: the new time-domain path (p6core.TEngine) against Part V's engine (va_h_core.PEngine + va_run.ck_run)
# for the passive cell G0 (J = 0, h_s = 1, no pump, viscous), clamp burst in Part V's slot window, 2 slots (bits 1, 0);
# and the same with a drift J = 0.10 (uniform h_s: both paths start from the exact rest state h = 1, q = J).
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
import va_h_core as hc, va_cell
from va_run import ck_run
S = P.SLOT
OUT = os.path.join(HERE, "..", "runs", "d1check.json")
sp = va_cell.spec(pedge=10.0)
rows = []
for J in (0.0, 0.10):
    rows.append(dict(spec=sp, J=J, tau=P.TAU, p=0.0, follow=1.0, vis=(P.NU0_353, P.TEE_353),
                     sig=dict(kind="bits", amp=0.0197, ph=0.0, bits=[1, 0], gated=False, slot=S, duty=0.8, edge=4.0, off=0.0)))
TEND = 2 * S + 1.0
t0 = time.time()
eng = hc.PEngine(rows, "RM", 240, "cpu", torch.float64, sample=0.04)
ro = ck_run(eng, TEND)
P.log("old done", time.time() - t0, "m", eng.m)
c = P.G0()
nrows = [dict(cell=c, J=J, visc=True, init=None,
              drive=dict(kind="bits", amp=0.0197, ph=0.0, bits=[1, 0], slot=S, duty=0.8, edge=4.0, off=0.0)) for J in (0.0, 0.10)]
te = P.TEngine(nrows, 240, sample=0.04, m=int(eng.m[0]))
rn = te.run(TEND)
P.log("new done", time.time() - t0, "m", te.m)
per = 1 / P.F0
out = dict(m_old=[int(x) for x in eng.m], m_new=te.m, rows=[])
for i, J in enumerate((0.0, 0.10)):
    n = min(ro["dh"].shape[1], rn["dh"].shape[1])
    d = float(np.max(np.abs(ro["dh"][i, :n] - rn["dh"][i, :n]))); dt_ = float(np.max(np.abs(ro["t"][i, :n] - rn["t"][i, :n])))
    du = float(np.max(np.abs(ro["um"][i, :n] - rn["um"][i, :n])))
    b = 0.8 * S - 4.0; j1 = math.floor(b / per); ta = j1 * per - per
    zo = P.fitZ(ro["t"][i], ro["dh"][i], ta, ta + per); zn = P.fitZ(rn["t"][i], rn["dh"][i], ta, ta + per)
    out["rows"].append(dict(J=J, max_d_dh=d, max_d_t=dt_, max_d_um=du, P0_old=abs(zo) / 0.0197, P0_new=abs(zn) / 0.0197,
                            ph_old=math.degrees(np.angle(zo)), ph_new=math.degrees(np.angle(zn)),
                            umax_old=float(ro["umax"][i]), umax_new=float(rn["um"][i].max())))
print(json.dumps(out, indent=1))
P.save_json(OUT, out)
