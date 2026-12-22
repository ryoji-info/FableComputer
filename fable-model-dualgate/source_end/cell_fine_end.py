# -*- coding: utf-8 -*-
"""The single pumped cell of cell_third.py, same equations and same scheme, on a grid that is finer next to the source end.

Question: with the density kept the onset depends on how a program finds the viscous stress at x = 0 while fluid flows out.  Do the two ways come together when the grid follows
what happens next to the source end?  The slowest of the three waves carries the stress along.  What it brings in while fluid flows in gets only a short way into the cell (key slow,
0.012 to 0.022 of a cell that is 0.50 long, or 3 to 5 of 105 grid cells) and leaves it again in the same period.
usage: cell_fine_end.py <k> <refine> <way>
  k        21 k grid cells (k = 5, 10), as in cell_third.py
  refine   the first grid cells, over 0.025 from the source end, are this many times shorter; behind them each is 6 % longer than the one before until the old length is reached.
           1: the grid and the time steps of cell_third.py, whose stored growth rates come out again
  way      both (both conditions at all times) | pressure (pressure kept) | inside (density kept, the stress of the inside continued to x = 0 in a straight line, as in cell_third.py) |
           equation (density kept, the stress from the stress equation at x = 0, starting from zero when the flow turns outward, as in the first code)
Sudden start of the pump, seed 0.002, growth from 200 to 315 time units, as in cell_third.py onset2.
Result: fine_end/cell_onset2_N<21k>_r<refine>_<way>.json, in the folder named by the environment variable SE_RESULTS; without it in ends/ beside this script, where the stored
results are, and a job whose result is there is not run again.   numpy only."""
import json
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WAYS = ("both", "pressure", "inside", "equation")
if len(sys.argv) != 4 or sys.argv[3] not in WAYS:
    sys.exit(__doc__)
kk, refine, way = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "ends"), "fine_end"); fn = os.path.join(OUT, "cell_onset2_N%d_r%g_%s.json" % (21 * kk, refine, way))
if os.path.exists(fn):
    print("skip, done:", fn); sys.exit(0)
DEPTHS = (0.1425, 0.1435, 0.1445, 0.145, 0.1455, 0.146, 0.1465, 0.147, 0.1475) if way in ("both", "pressure") else (0.1375, 0.1385, 0.1395, 0.14, 0.1405, 0.141, 0.1415, 0.142, 0.1425, 0.143, 0.1435)
SEED, NPER, SMOOTH = 2e-3, 79, 0.2

# the numbers of cell_third.py
F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU = 576.62
W0, T0 = 2 * math.pi * F0, 1 / F0
LS, LG = 109.967 / LU, 68.936 / LU
L, B0, B1 = 2 * LS + LG, LS, LS + LG
W = 10.0 / LU / (2 * math.atanh(0.8))
E2, EPS0, EPSZ, HBAR, VF = 1.602176634e-19 ** 2, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6
KF = math.sqrt(math.pi * 1e16)
g_of = lambda d: 2 * E2 * KF * d * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)
speed = lambda g: (1 + g) / math.sqrt(1 + 2 * g)
S0 = speed(g_of(10.0))
KS, KG = (speed(g_of(1 / (1 / 2 + 1 / 2))) / S0) ** 2, (speed(g_of(1 / (1 / 2 + 1 / 4))) / S0) ** 2

# the grid: short cells over the first 0.025, then longer and longer ones up to the old length c; the rest of the cell as in cell_third.py
c = LS / (8 * kk); first = [c] * (8 * kk)
if refine > 1:
    first = [c / refine] * int(math.ceil(0.025 * refine / c)); d = c / refine
    while 1.06 * d < c:
        d *= 1.06; first.append(d)
    m = int(math.ceil((LS - sum(first)) / c)); first += [(LS - sum(first)) / m] * m
dxc = np.r_[first, np.full(5 * kk, LG / (5 * kk)), np.full(8 * kk, c)]; nS, N = len(first), len(first) + 13 * kk
xf = np.r_[0.0, np.cumsum(dxc)]; xc = 0.5 * (xf[1:] + xf[:-1])
dxf = np.r_[0.5 * dxc[0], xc[1:] - xc[:-1], 0.5 * dxc[-1]]
Kc = np.r_[np.full(nS, KS), np.full(5 * kk, KG), np.full(8 * kk, KS)]
prof = lambda x: 0.5 * (1 - np.tanh((x - B0) / W)) - 0.5 * (1 + np.tanh((x - B1) / W))
Pc, P00 = prof(xc), float(prof(np.array([0.0]))[0])
wl, wr = dxc[1:] / (dxc[1:] + dxc[:-1]), dxc[:-1] / (dxc[1:] + dxc[:-1])
npp = int(math.ceil(T0 / ((0.6 if refine == 1 else 1.0) * dxc.min()))); dt = T0 / npp
smooth_c, smooth_f = (SMOOTH / (16 * dxc.mean()),) * 2 if refine == 1 else (SMOOTH / (16 * dxc), SMOOTH / (16 * np.r_[dxc[0], dxf[1:-1], dxc[-1]]))      # with cells of many lengths each has its own
PD = np.array(DEPTHS)


def d4(v):
    d2 = v[:, 2:] - 2 * v[:, 1:-1] + v[:, :-2]
    o = np.zeros_like(v)
    o[:, 2:] += d2; o[:, 1:-1] -= 2 * d2; o[:, :-2] += d2
    return o


def source(P, q0, H0, Pe):
    """density and stress at x = 0; Pe: the stress that the stress equation gives there"""
    if way == "both":
        return H0, np.zeros_like(H0)
    Pb = np.where(q0 < 0, Pe if way == "equation" else 1.5 * P[:, 0] - 0.5 * P[:, 1], 0.0)
    return np.sqrt(H0 ** 2 + 2 * Pb / KS) if way == "pressure" else H0, Pb


def rates(h, q, P, Pe, t):
    a = PD * math.sin(2 * W0 * t); H0 = 1 + a * P00
    h0, Pb = source(P, q[:, 0], H0, Pe)
    H = np.empty_like(q); H[:, 0] = h0; H[:, 1:-1] = wl * h[:, :-1] + wr * h[:, 1:]; H[:, -1] = 1.5 * h[:, -1] - 0.5 * h[:, -2]
    u = q / H; phi = Kc * (h - 1 - a[:, None] * Pc); slope = (u[:, 1:] - u[:, :-1]) / dxc
    dh = -(q[:, 1:] - q[:, :-1]) / dxc - smooth_c * d4(phi) / KS
    dP = (NU0 * h * slope - P) / TEE
    qm = 0.5 * (q[:, 1:] + q[:, :-1]); F = qm * qm / h - P; dq = np.empty_like(q)
    dq[:, 1:-1] = -((F[:, 1:] - F[:, :-1]) + H[:, 1:-1] * (phi[:, 1:] - phi[:, :-1])) / dxf[1:-1]
    dq[:, 0] = -((F[:, 0] - (q[:, 0] ** 2 / h0 - Pb)) + 0.5 * (h0 + h[:, 0]) * (phi[:, 0] - KS * (h0 - H0))) / dxf[0]
    dq -= q / TAU + smooth_f * d4(q)
    dq[:, -1] = 0.0
    return dh, dq, dP, np.where(q[:, 0] < 0, (NU0 * H0 * slope[:, 0] - Pe) / TEE, 0.0)


t0 = time.time(); M = len(PD)
y = 1 + SEED * np.sin(np.pi * np.tile(xc, (M, 1)) / (2 * L)), np.zeros((M, N + 1)), np.zeros((M, N)), np.zeros(M)
Zs = np.zeros((M, NPER), dtype=complex); way_in, lowest, highest = np.zeros(M), np.zeros(M), np.zeros(M)
print("third program, %s: %d grid cells, the first %.6f long, %d steps a period, %d depths" % (way, N, dxc[0], npp, M), flush=True)
for n in range(NPER * npp):
    t = n * dt
    Zs[:, n // npp] += 2j * (1.5 * y[0][:, -1] - 0.5 * y[0][:, -2] - 1) * np.exp(-1j * W0 * t) / npp
    if n >= (NPER - 1) * npp:                             # the way of the slowest wave at x = 0 in the last period; its speed is about u (nu0/tee) / (nu0/tee + K h)
        h0 = 1 + PD * math.sin(2 * W0 * t) * P00; way_in += dt * y[1][:, 0] / h0 * (NU0 / TEE) / (NU0 / TEE + KS * h0); lowest = np.minimum(lowest, way_in); highest = np.maximum(highest, way_in)
    a1 = rates(*y, t)
    a2 = rates(*(v + 0.5 * dt * a for v, a in zip(y, a1)), t + 0.5 * dt)
    a3 = rates(*(v + 0.5 * dt * a for v, a in zip(y, a2)), t + 0.5 * dt)
    a4 = rates(*(v + dt * a for v, a in zip(y, a3)), t + dt)
    y = tuple(v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4) for v, b1, b2, b3, b4 in zip(y, a1, a2, a3, a4))
    y[3][y[1][:, 0] >= 0] = 0.0                           # fluid flows in: no stress at x = 0
    if (n + 1) % (8 * npp) == 0:
        print("   period %d, %.0f s" % ((n + 1) // npp, time.time() - t0), flush=True)
assert all(np.isfinite(v).all() for v in y)
res = dict(code="third", what="fine_end", way=way, N=21 * kk, refine=refine, cells=N, first=float(dxc[0]), npp=npp, smooth=SMOOTH, rows=[], seconds=time.time() - t0)
tp = (np.arange(NPER) + 0.5) * T0; m = (tp >= 200) & (tp <= 315)
for i, p in enumerate(DEPTHS):
    Z = np.abs(Zs[i]); res["rows"].append(dict(p=p, seed=SEED, rate=float(np.polyfit(tp[m], np.log(Z[m]), 1)[0]), Zabs_per_period=[float(x) for x in Z], slow=float(highest[i] - lowest[i])))
    print("%-8s depth %.4f: growth per time unit %+.6f, |Z| in the last period %.4f, way of the slowest wave %.4f" % (way, p, res["rows"][-1]["rate"], Z[-1], res["rows"][-1]["slow"]))
os.makedirs(OUT, exist_ok=True); json.dump(res, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn); print("saved", os.path.basename(fn), "%.0f s" % res["seconds"])