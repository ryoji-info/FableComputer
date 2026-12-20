# Round 2 checks of BRIEF4 5.4 (processor):
#  (1) top-gate clock, small CW, unshifted G1 at 0.7 J_th: linear (round-1 quantity h(L) - rest, and y = h(L) - h_ref(L))
#      and time domain with r2core (y), plus the clamp clock for comparison;
#  (3) the clamp noise: rms of a sample against its size (A / sqrt(2) for a sum of tones of total amplitude A), and
#      recurrence inside a row (normalised autocorrelation for lags of 10 periods up to the row length).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r2core as R2
OUT = os.path.join(HERE, "..", "r2", "runs", "t_r2chk.json")
JT = 0.119222
cell = P.G1(); J = 0.7 * JT
out = {}
L = P.Lin(cell, J, visc=True); L.steady(); g = L.g
zc = L.resp(); zt = L.resp(kind="href", W=np.ones(g["n"]), W0v=1.0)
zr = lambda z: dict(G=abs(z), ph=math.degrees(np.angle(z)), re=z.real, im=z.imag)
out["lin"] = dict(clamp=zr(zc), tg_h_minus_rest=zr(zt), tg_y=zr(zt - 1.0), ratio_h=abs(zt) / abs(zc),
                  dph_h=math.degrees(np.angle(zt / zc)), ratio_y=abs(zt - 1) / abs(zc), dph_y=math.degrees(np.angle((zt - 1) / zc)), m=L.m)
P.log("lin", out["lin"])
# noise
A = 0.00384; tt = np.arange(0, 17 * P.SLOT, 0.05)
ns = []
for seed in range(424242, 424252):
    rng = np.random.default_rng(seed); k = 64; bw = 0.5 * P.F0
    f = P.F0 + bw * (np.arange(k) + rng.random(k)) / k - 0.5 * bw; ph = rng.random(k) * 2 * math.pi
    x = (A / 8) * np.sin(2 * math.pi * f[None] * tt[:, None] + ph[None]).sum(1)
    rms = float(np.sqrt(np.mean(x * x)))
    lag0 = int(10 / P.F0 / 0.05)
    X = np.fft.rfft(np.concatenate([x, np.zeros_like(x)])); ac = np.fft.irfft(X * np.conj(X))[:len(x)]
    ac = ac / (np.arange(len(x), 0, -1)); ac = ac / ac[0]
    lim = len(x) - int(50 / P.F0 / 0.05)                 # lags with at least 50 periods of overlap
    ns.append(dict(seed=seed, rms=rms, rms_over_A_sqrt2=rms / (A / math.sqrt(2)),
                   max_abs_autocorr=float(np.abs(ac[lag0:lim]).max())))
out["noise"] = ns
P.log("noise", ns[:3])
P.save_json(OUT, out)
# time domain, CW, no noise
T = float(sys.argv[1]) if len(sys.argv) > 1 else 400.0
rows = [dict(cell=cell, J=J, l1=[0.0], l2=[0.0], clk=dict(amp=0.002, mode="tg", win=False), noise=None),
        dict(cell=cell, J=J, l1=[0.0], l2=[0.0], clk=dict(amp=0.002, mode="clamp", win=False), noise=None)]
e = R2.R2Engine(rows, dev="cpu", m=L.m)
r = e.run(T, log=P.log)
per = 1 / P.F0; td = {}
for i, nm in enumerate(("tg_y", "clamp")):
    t = r["t"][i]; y = r["y"][i]
    z1 = R2.fitZ(t, y, t[-1] - per, t[-1] + 1e-9) / 0.002; z0 = R2.fitZ(t, y, t[-1] - 5 * per, t[-1] - 4 * per) / 0.002
    td[nm] = dict(zr(z1), settle=abs(z1 - z0) / abs(z1))
td["tg_y_over_clamp"] = abs(complex(td["tg_y"]["re"], td["tg_y"]["im"])) / td["clamp"]["G"]
td["tg_y_minus_clamp_deg"] = td["tg_y"]["ph"] - td["clamp"]["ph"]
out["td"] = td; out["td_T"] = T
P.log("td", td)
P.save_json(OUT, out)
