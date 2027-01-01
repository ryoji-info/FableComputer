# -*- coding: utf-8 -*-
"""p2_noise8.py (lane physics, Part VIII): the thermal noise of the strip read in the kinetic program itself (kin8.py with its fluctuation-dissipation noise), for hot arms and for arms whose electrons are held at 353 K.
The clock rises within 1 ps and stays on; every carrier period from 6.6 ps on is one read.  Rows with noise and one noise-free twin per level; deviation = phasor with noise - phasor of the twin in the same period,
turned by the axis of the step and divided by the step (both from the twins).  Cell = arm P at H and arm N at L (or exchanged): its spread is the root of the sum of the two squares.
Chance error: from the spread between rows (each row's mean square over its periods is one sample).
usage: python p2_noise8.py <friction ps> <hot | iso> <seed> [rows per level] [T_end] [length factor] [noise scale] [size of the clock] [old | events]     -> p2_noise8_<85|40>_<hot|iso>_<seed>.json"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8

k8.torch.set_num_threads(1)
tau, mode, seed = float(sys.argv[1]), sys.argv[2], int(sys.argv[3])
R = int(sys.argv[4]) if len(sys.argv) > 4 else 12
T_end = float(sys.argv[5]) if len(sys.argv) > 5 else 21.6
sc = float(sys.argv[6]) if len(sys.argv) > 6 else (0.76 if mode == "hot" else {0.85: 0.86, 0.40: 0.82}[tau])
amp = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
gk = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0                          # size of the clock over the nominal one
t2 = {0.85: "85", 0.40: "40"}[tau]
H, L = (1.0, 0.2), (-0.2, 1.0)
grid = dict(dx=7.3 * sc / 0.76, dt=0.005, dp=1 / 3)
rows = [dict(lam=lv, A=k8.NOMS[tau] * gk) for lv in (H, L)] + [dict(lam=lv, A=k8.NOMS[tau] * gk) for lv in (H, L) for _ in range(R)]
mn = sys.argv[9] if len(sys.argv) > 9 else "old"                               # form of the momentum noise (kin8.py): old or events
kw = dict(iso=True, power=0.0) if mode == "iso" else dict(mnoise=mn)
a = k8.Arm8(rows, tau=tau, scale=sc, noise=[0.0, 0.0] + [amp] * (2 * R), seed=seed, **grid, **kw)
reads = [7.6 + k for k in range(int(round(T_end - 7.6)) + 1)]
env = lambda t: np.full(len(rows), k8.smooth((t - k8.T_ON) / k8.RISE))
beg = time.strftime("%Y-%m-%d %H:%M:%S")
o = a.go(env, reads[-1], reads=reads, log=True, trace=False)
S = o["S"]
st = S[0] - S[1]                                                              # step of every period, from the twins
n = len(reads)
u = np.exp(-1j * np.angle(st)) / np.abs(st)
dev = {"H": (S[2:2 + R] - S[0]) * u, "L": (S[2 + R:] - S[1]) * u}
out = dict(tau=tau, mode=mode, seed=seed, rows_per_level=R, T_end=T_end, scale=sc, noise_scale=amp, clock_factor=gk, momentum_noise=mn, grid=dict(N=a.N, dx=a.dx, dt=a.dt, dp=a.dp), clock=k8.NOMS[tau], step=[[z.real, z.imag] for z in st], T_twins=o["T"][:2].tolist(), reads=reads, begun=beg, written=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=o["seconds"], program="kin8.py", label="in-model, one program (kinetic), with noise",
           dev={k: k8.cx(v) for k, v in dev.items()}, u=o["u"].tolist(), nmin=o["nmin"].tolist())


def spread(d, m):
    """rms along and across of the mean over m neighbouring periods (non-overlapping groups), with chance error from row to row"""
    k = d.shape[1] // m
    q = d[:, :k * m].reshape(d.shape[0], k, m).mean(2)
    al, ac = (q.real ** 2).mean(1), (q.imag ** 2).mean(1)
    f = lambda v: (math.sqrt(v.mean()), 0.5 * v.std(ddof=1) / math.sqrt(len(v)) / v.mean() if len(v) > 1 else 0.0)       # (until 09:24 on 27 December this divided by the root of the mean: the relative errors printed by the runs before are wrong; p2_noise_sum8.py has its own)
    return f(al), f(ac), float(q.real.mean()), float(q.imag.mean())


print("friction %.2f ps, %s, lengths x %.2f, noise scale %g, %d rows per level, %d reads per row, %.0f s ; step %.4f at %.1f deg (first period), %.4f at %.1f deg (last) ; T of the twins H %.0f, L %.0f K ; speed %.3f, density at least %.3f" % (
    tau, mode, sc, amp, R, n, o["seconds"], abs(st[0]), k8.deg(st[0]), abs(st[-1]), k8.deg(st[-1]), o["T"][0, -1], o["T"][1, -1], o["u"].max(), o["nmin"].min()))
res = {}
for m in (1, 2, 3, 4):
    v = {k: spread(d, m) for k, d in dev.items()}
    c = math.hypot(v["H"][0][0], v["L"][0][0])
    er = math.sqrt((v["H"][0][0] ** 2 * v["H"][0][1]) ** 2 + (v["L"][0][0] ** 2 * v["L"][0][1]) ** 2) / c ** 2
    res[m] = dict(H=dict(along=v["H"][0], across=v["H"][1], mean=v["H"][2:]), L=dict(along=v["L"][0], across=v["L"][1], mean=v["L"][2:]), cell_along=c, relative_error=er, F_plain_cell=0.5 / c * amp, density_units=dict(H=v["H"][0][0] * abs(st).mean(), L=v["L"][0][0] * abs(st).mean()))
    print("   read over %d period(s): spread along the axis, steps: H %.4f (%.0f %%), L %.4f (%.0f %%) ; across: H %.4f, L %.4f ; mean shift along H %+.4f, L %+.4f ; a cell %.4f +- %.0f %%, F_plain %.1f ; in units of density H %.5f, L %.5f" % (
        m, v["H"][0][0], 100 * v["H"][0][1], v["L"][0][0], 100 * v["L"][0][1], v["H"][1][0], v["L"][1][0], v["H"][2], v["L"][2], c, 100 * er, 0.5 / c * amp, res[m]["density_units"]["H"], res[m]["density_units"]["L"]))
out["result"] = res
json.dump(out, open(os.path.join(HERE, "p2_noise8_%s_%s_%d%s.json" % (t2, mode, seed, ("" if amp == 1 else "_x%g" % amp) + ("" if gk == 1 else "_g%g" % gk) + ("" if mn == "old" else "_" + mn))), "w"))
