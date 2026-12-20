# K4 / Q9 (BRIEF4 5.5): unshifted G1 at 0.7 J_th, CW clock through the top gate A = 0.0197, 0.040 and no clock; after
# settling (T units), averages over 8 carrier periods of (i) h(L) - h_s(L), (ii) mean over the cell of h - h_s,
# (iii) K (h - h_ref) at the drain (h_ref = h_s + a(t)). Also the same minus the no-clock row (what the wave adds to the
# drifting steady state) and a settling check (the same averages over the 8 periods before).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r2core as R2
OUT = os.path.join(HERE, "..", "r2", "runs", "q9.json")
JT = 0.119222; cell = P.G1(); J = 0.7 * JT
T = float(sys.argv[1]) if len(sys.argv) > 1 else 400.0
amps = [0.0197, 0.040, 0.0]
rows = [dict(cell=cell, J=J, l1=[0.0], l2=[0.0], clk=dict(amp=a, mode="tg", win=False), noise=None) for a in amps]
e = R2.R2Engine(rows, dev="cpu", m=1751)
per = 1 / P.F0
nb_av = int(round(8 * per / (R2.BLK * e.dt)))
r = e.run(T - 2 * nb_av * R2.BLK * e.dt, log=P.log)
acc = []
for win in range(2):
    s = np.zeros((3, 3)); cnt = 0
    for kb in range(nb_av):
        for j in range(R2.BLK):
            Hs = e.step(j)
            a = (e.clock(e.t) * e.c_tg).numpy()
            h = e.h.numpy(); Hn = Hs.numpy(); K = e._prof[1].numpy()
            s[:, 0] += h[:, -1] - Hn[:, -1]
            s[:, 1] += (h - Hn).mean(1)
            s[:, 2] += K[:, -1] * (h[:, -1] - Hn[:, -1] - a)
            cnt += 1
    acc.append(s / cnt)
out = dict(T=T, J=J, amps=amps, nper=8, window_steps=cnt, dt=e.dt, umax=e.um.numpy().tolist(), rows=[])
for i, a in enumerate(amps):
    out["rows"].append(dict(A=a, drain_minus_hs=acc[1][i, 0], cellmean_minus_hs=acc[1][i, 1], K_h_minus_href_drain=acc[1][i, 2],
                            prev_window=acc[0][i].tolist(),
                            wave_adds=dict(drain=acc[1][i, 0] - acc[1][2, 0], cellmean=acc[1][i, 1] - acc[1][2, 1],
                                           K_drain=acc[1][i, 2] - acc[1][2, 2])))
    P.log(out["rows"][-1])
P.save_json(OUT, out)
