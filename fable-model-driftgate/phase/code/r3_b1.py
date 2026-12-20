# Round 3, B1 (one code): what a port wave can make as a steady level in a following cell. Detector cell: unshifted G1,
# no clock of its own, bias 0 / 0.3 / 0.5 / 0.7 J_th, fed at its source clamp by a continuous wave at the carrier of
# amplitude 0.02 ... 0.40. After settling (400 units), averages over the last 8 carrier periods (and the 8 before, as the
# settling check): (i) h(L) - 1, (ii) the cell mean of h - 1, (iii) K (h - h_ref) at the drain, (iv) the mean of h - 1 over
# the drain-side S stretch; the largest fluid speed (whole run and the last 8 periods).
import sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r3core as R3
from va_h_core import TP
OUT = os.path.join(HERE, "..", "r3", "runs", "b1.json")
JT = 0.119222
TEND = float(sys.argv[1]) if len(sys.argv) > 1 else 400.0
cell = P.G1(); g = P.grid(cell, 240)
FS = [0.0, 0.3, 0.5, 0.7]; AS = [0.02, 0.05, 0.10, 0.20, 0.40]
rows = []; meta = []
for fj in FS:
    for a in AS:
        rows.append(dict(cell=cell, J=fj * JT, l1=[0.0], l2=[0.0], clk=dict(amp=a, mode="clamp", win=False), noise=None))
        meta.append(dict(f=fj, J=fj * JT, A=a))
eng = R3.R3Engine(rows, dev="cpu", m=1751)
dt = eng.dt; nst = int(math.ceil(TEND / dt)); n8 = int(round(8 * TP / dt))
xs = g["x"]; b1 = cell["b1"] / P.L_NM
dsel = torch.tensor(xs > b1)
KL = float(P.Kclosed(1.0, g["Cg"][-1]))
acc = {k: torch.zeros(len(rows), dtype=torch.float64) for k in ("hL", "hm", "hd", "hL_prev", "hm_prev", "hd_prev")}
um_last = torch.zeros(len(rows), dtype=torch.float64); um_all = torch.zeros(len(rows), dtype=torch.float64)
t0 = time.time()
for s in range(nst):
    eng.step(s % R3.BLK)
    um_all = torch.maximum(um_all, eng.um);
    if s % R3.BLK == R3.BLK - 1:
        eng.um.zero_()
    k = nst - s
    if k <= 2 * n8:
        h = eng.h
        sfx = "" if k <= n8 else "_prev"
        acc["hL" + sfx] += h[:, -1] - 1.0; acc["hm" + sfx] += h.mean(1) - 1.0; acc["hd" + sfx] += h[:, dsel].mean(1) - 1.0
        if k <= n8:
            um_last = torch.maximum(um_last, (eng.q / eng.h).abs().amax(1))
    if s % (nst // 10) == 0:
        P.log("b1 %3.0f %%, %.0f s" % (100.0 * s / nst, time.time() - t0))
fin = (torch.isfinite(eng.h).all(1) & (eng.h.amin(1) > 1e-6)).numpy()
out = dict(T_end=TEND, dt=dt, n_avg=n8, K_drain=KL, rows=[])
for i, mt in enumerate(meta):
    hL = float(acc["hL"][i] / n8); hm = float(acc["hm"][i] / n8); hd = float(acc["hd"][i] / n8)
    out["rows"].append(dict(mt, hL_minus1=hL, cellmean_minus1=hm, K_h_minus_href_drain=KL * hL, drainS_mean_minus1=hd,
                            prev8=dict(hL=float(acc["hL_prev"][i] / n8), hm=float(acc["hm_prev"][i] / n8), hd=float(acc["hd_prev"][i] / n8)),
                            umax_run=float(um_all[i]), umax_last8=float(um_last[i]), usable=bool(float(um_all[i]) <= 0.429 and fin[i]),
                            finite=bool(fin[i])))
    P.log(mt, "%.5f %.5f %.5f %.5f um %.3f" % (hL, hm, KL * hL, hd, float(um_all[i])))
P.save_json(OUT, out)
P.log("DONE", time.time() - t0)
