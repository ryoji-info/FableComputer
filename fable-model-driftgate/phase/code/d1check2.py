# D1 check, part 2: with a drift J = 0.10 and h_s = 1, the new path (p6core.TEngine, init h = 1, q = J) against
# Part V's engine (PEngine + ck_run, which starts from the same state), with the SAME time step (PEngine's own m for
# that row), on Part V's cell cut (va_cell.spec lengths). Clamp burst in Part V's slot window, bits 1, 0, viscous.
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
import va_h_core as hc, va_cell
from va_run import ck_run
S = P.SLOT
OUT = os.path.join(HERE, "..", "runs", "d1check2.json")
sp = va_cell.spec(pedge=10.0)
J = 0.10
rows = [dict(spec=sp, J=J, tau=P.TAU, p=0.0, follow=1.0, vis=(P.NU0_353, P.TEE_353),
             sig=dict(kind="bits", amp=0.0197, ph=0.0, bits=[1, 0], gated=False, slot=S, duty=0.8, edge=4.0, off=0.0))]
TEND = 2 * S + 1.0
t0 = time.time()
eng = hc.PEngine(rows, "RM", 240, "cpu", torch.float64, sample=0.04)
ro = ck_run(eng, TEND)
P.log("old done", time.time() - t0, "m", eng.m)
ls, lam = va_cell.lengths()
c = P.make_cell("G0partV", frac=P.FRAC0, st_fixed=ls)
nrows = [dict(cell=c, J=J, visc=True, init=None,
              drive=dict(kind="bits", amp=0.0197, ph=0.0, bits=[1, 0], slot=S, duty=0.8, edge=4.0, off=0.0))]
te = P.TEngine(nrows, 240, sample=0.04, m=int(eng.m[0]))
rn = te.run(TEND)
P.log("new done", time.time() - t0, "m", te.m)
per = 1 / P.F0
n = min(ro["dh"].shape[1], rn["dh"].shape[1])
b = 0.8 * S - 4.0; j1 = math.floor(b / per); ta = j1 * per - per
zo = P.fitZ(ro["t"][0], ro["dh"][0], ta, ta + per); zn = P.fitZ(rn["t"][0], rn["dh"][0], ta, ta + per)
out = dict(J=J, m_old=int(eng.m[0]), m_new=te.m, max_d_dh=float(np.max(np.abs(ro["dh"][0, :n] - rn["dh"][0, :n]))),
           max_d_t=float(np.max(np.abs(ro["t"][0, :n] - rn["t"][0, :n]))), G_old=abs(zo) / 0.0197, G_new=abs(zn) / 0.0197,
           ph_old=math.degrees(np.angle(zo)), ph_new=math.degrees(np.angle(zn)), umax_old=float(ro["umax"][0]),
           umax_new=float(rn["um"][0].max()))
print(json.dumps(out, indent=1))
P.save_json(OUT, out)
