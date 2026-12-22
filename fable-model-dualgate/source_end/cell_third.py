# -*- coding: utf-8 -*-
"""A third program for the single pumped cell of Part V (2/2/2, continuous pump, no input), written from the equations of MODEL.md sections 2 to 4
and from Part I's Eq. (1) for the wave speed.  It imports nothing from the two codes.  The scheme follows Part VI's third program
(fable-model-driftgate/control/source_third.py): density h and viscous stress P in the middle of the grid cells, flow q on the cell faces, centred
differences, fourth-order Runge-Kutta steps, a weak smoothing by fourth differences that shrinks with the third power of the cell size.
New here: the pumped rest density, the source end that follows it, and a grid whose faces lie exactly on the steps of the stiffness
(8k + 5k + 8k cells).

Question: what are the onset and the state of the pumped cell for the three forms of the source end, and do they settle as the grid gets finer?
usage: cell_third.py <what> <k> [smooth [width]]      what = onset | onset2 | states;  21 k grid cells (k = 5, 10, 20);  smooth = strength of the smoothing (0.2);
       width = range of fluid speed over which the source end goes from one case to the other (0: sharp; see forms.py)
Result: third/cell_<what>_N<21k>[_s<smooth>][_w<width>].json.   numpy only.
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are, and a job
whose result is there is not run again."""
import json
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 3 or sys.argv[1] not in ("onset", "onset2", "states"):
    sys.exit(__doc__)
what, kk = sys.argv[1], int(sys.argv[2])
SMOOTH = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2
WIDTH = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
N = 21 * kk
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "third"); os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, "cell_%s_N%d%s.json" % (what, N, ("" if SMOOTH == 0.2 else "_s%g" % SMOOTH) + ("" if WIDTH == 0 else "_w%g" % WIDTH)))
if os.path.exists(fn):
    print("skip, done:", fn); sys.exit(0)

F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU = 576.62
W0, T0 = 2 * math.pi * F0, 1 / F0
LS, LG = 109.967 / LU, 68.936 / LU
L, B0, B1 = 2 * LS + LG, LS, LS + LG
W = 10.0 / LU / (2 * math.atanh(0.8))
# Part I's Eq. (1): s = v_F (1 + g)/sqrt(1 + 2 g), g = 2 e^2 k_F d/(pi eps0 eps_z hbar v_F); gates above and below act as parallel plates
E2, EPS0, EPSZ, HBAR, VF = 1.602176634e-19 ** 2, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6
KF = math.sqrt(math.pi * 1e16)
g_of = lambda d: 2 * E2 * KF * d * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)
speed = lambda g: (1 + g) / math.sqrt(1 + 2 * g)
S0 = speed(g_of(10.0))
KS, KG = (speed(g_of(1 / (1 / 2 + 1 / 2))) / S0) ** 2, (speed(g_of(1 / (1 / 2 + 1 / 4))) / S0) ** 2
print("third program: K over the S stretches %.6f, over the gap %.6f (Part V: 0.240009, 0.265803); cell %.3f nm, %d grid cells" % (KS, KG, L * LU, N))

FORMS = ["both", "density", "pressure"]
if what == "onset":
    cases = [(p, 1e-6) for p in (0.12, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155, 0.16)]; nper, ramp = 70, 40.0
elif what == "onset2":                                  # as in cell_second.py onset2: sudden pump start, seed 0.002, growth between t = 200 and 315
    cases = [(round(0.1325 + 0.0025 * i, 4), 2e-3) for i in range(9)]; nper, ramp = 79, 0.0
else:
    cases = [(p, 2e-3) for p in (0.1407, 0.1481, 0.156, 0.1635)] + [(0.156, -2e-3)]; nper, ramp = 160, 0.0
ROWS = [(f, p, s) for f in FORMS for p, s in cases]
form = np.array([FORMS.index(r[0]) for r in ROWS]); PD = np.array([r[1] for r in ROWS]); SEED = np.array([[r[2]] for r in ROWS])
both, pres = form == 0, form == 2

dxc = np.r_[np.full(8 * kk, LS / (8 * kk)), np.full(5 * kk, LG / (5 * kk)), np.full(8 * kk, LS / (8 * kk))]      # cell widths
xf = np.r_[0.0, np.cumsum(dxc)]; xc = 0.5 * (xf[1:] + xf[:-1])
dxf = np.r_[0.5 * dxc[0], xc[1:] - xc[:-1], 0.5 * dxc[-1]]                                                      # distances over the faces
Kc = np.r_[np.full(8 * kk, KS), np.full(5 * kk, KG), np.full(8 * kk, KS)]
prof = lambda x: 0.5 * (1 - np.tanh((x - B0) / W)) - 0.5 * (1 + np.tanh((x - B1) / W))
Pc, P00 = prof(xc), float(prof(np.array([0.0]))[0])
wl, wr = dxc[1:] / (dxc[1:] + dxc[:-1]), dxc[:-1] / (dxc[1:] + dxc[:-1])                                        # straight-line weights at the inner faces
npp = int(math.ceil(T0 / (0.6 * dxc.min() / 1.0)))
dt = T0 / npp
dm = dxc.mean()


def pump(t):
    e = 1.0 if t >= ramp or ramp == 0 else 0.5 * (1 - math.cos(math.pi * t / ramp))
    return PD * e * math.sin(2 * W0 * t)


def source(P, q0, H0):
    inside = 1.5 * P[:, 0] - 0.5 * P[:, 1]
    w = np.clip(0.5 - q0 / H0 / (2 * WIDTH), 0.0, 1.0) if WIDTH > 0 else (q0 < 0).astype(float)      # 1: fluid flows out, 0: it flows in
    Pb = np.where(both, 0.0, w * inside)
    return np.where(pres, np.sqrt(H0 ** 2 + 2 * Pb / KS), H0), Pb


def d4(v):
    d2 = v[:, 2:] - 2 * v[:, 1:-1] + v[:, :-2]
    o = np.zeros_like(v)
    o[:, 2:] += d2; o[:, 1:-1] -= 2 * d2; o[:, :-2] += d2
    return -SMOOTH / (16 * dm) * o


def faces(h, q, h0):
    H = np.empty_like(q)
    H[:, 0] = h0; H[:, 1:-1] = wl * h[:, :-1] + wr * h[:, 1:]; H[:, -1] = 1.5 * h[:, -1] - 0.5 * h[:, -2]
    return H, q / H


def rates(h, q, P, t):
    a = pump(t)
    H0 = 1 + a * P00
    h0, Pb = source(P, q[:, 0], H0)
    H, u = faces(h, q, h0)
    phi = Kc * (h - 1 - a[:, None] * Pc)
    dh = -(q[:, 1:] - q[:, :-1]) / dxc + d4(phi) / KS
    dP = (NU0 * h * (u[:, 1:] - u[:, :-1]) / dxc - P) / TEE
    qm = 0.5 * (q[:, 1:] + q[:, :-1])
    F = qm * qm / h - P
    dq = np.empty_like(q)
    dq[:, 1:-1] = -((F[:, 1:] - F[:, :-1]) + H[:, 1:-1] * (phi[:, 1:] - phi[:, :-1])) / dxf[1:-1]
    dq[:, 0] = -((F[:, 0] - (q[:, 0] ** 2 / h0 - Pb)) + 0.5 * (h0 + h[:, 0]) * (phi[:, 0] - KS * (h0 - H0))) / dxf[0]
    dq += -q / TAU + d4(q)
    dq[:, -1] = 0.0                                     # drain end: q = 0
    return dh, dq, dP


t0 = time.time()
h = 1 + SEED * np.sin(np.pi * xc / (2 * L)); q = np.zeros((len(ROWS), N + 1)); P = np.zeros_like(h)
Zs = np.zeros((len(ROWS), nper), dtype=complex); umax = np.zeros(len(ROWS)); out_steps = np.zeros(len(ROWS)); umin_s = np.full(len(ROWS), 9.0); umax_s = np.full(len(ROWS), -9.0)
dead = np.zeros(len(ROWS), bool)
for k in range(nper * npp):
    t = k * dt
    if k % 4 == 0:
        a = pump(t); h0, _ = source(P, q[:, 0], 1 + a * P00); H, u = faces(h, q, h0)
        umax = np.maximum(umax, np.abs(u).max(1))
        if k >= (nper - 1) * npp:
            out_steps += (q[:, 0] < 0); umin_s = np.minimum(umin_s, u[:, 0]); umax_s = np.maximum(umax_s, u[:, 0])
    y = 1.5 * h[:, -1] - 0.5 * h[:, -2] - 1
    Zs[:, k // npp] += 2j * y * np.exp(-1j * W0 * t) / npp
    a1 = rates(h, q, P, t)
    a2 = rates(h + 0.5 * dt * a1[0], q + 0.5 * dt * a1[1], P + 0.5 * dt * a1[2], t + 0.5 * dt)
    a3 = rates(h + 0.5 * dt * a2[0], q + 0.5 * dt * a2[1], P + 0.5 * dt * a2[2], t + 0.5 * dt)
    a4 = rates(h + dt * a3[0], q + dt * a3[1], P + dt * a3[2], t + dt)
    h, q, P = (v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4) for v, b1, b2, b3, b4 in zip((h, q, P), a1, a2, a3, a4))
    if k % 500 == 0:
        bad = ~(np.isfinite(h).all(1) & np.isfinite(q).all(1) & (h.min(1) > 1e-3))
        if bad.any():
            dead |= bad; h[bad] = 1.0; q[bad] = 0.0; P[bad] = 0.0; PD = np.where(dead, 0.0, PD)
res = dict(code="third", what=what, N=N, npp=npp, smooth=SMOOTH, width=WIDTH, KS=KS, KG=KG, rows=[], seconds=time.time() - t0)
looks = len(range((nper - 1) * npp + (-(nper - 1) * npp) % 4, nper * npp, 4))
for i, (f, p, s) in enumerate(ROWS):
    r = dict(form=f, p=p, seed=s, dead=bool(dead[i]), Zabs_per_period=[float(x) for x in np.abs(Zs[i])], umax=float(umax[i]))
    if what == "onset":
        Z = np.abs(Zs[i]); kp = np.arange(nper); m = (kp >= 20) & (Z > 1e-12) & (Z < 2e-3)
        r["rate"] = float(np.polyfit(kp[m] * T0, np.log(Z[m]), 1)[0]) if m.sum() >= 8 else float("nan")
    elif what == "onset2":
        Z = np.abs(Zs[i]); tp = (np.arange(nper) + 0.5) * T0; m = (tp >= 200) & (tp <= 315)
        r["rate"] = float(np.polyfit(tp[m], np.log(Z[m]), 1)[0])
    else:
        r.update(Zabs=float(abs(Zs[i, -1])), phase_deg=float(np.degrees(np.angle(Zs[i, -1]))), Zabs_20per_earlier=float(abs(Zs[i, -21])),
                 source_out_share=float(out_steps[i] / looks), source_u_min=float(umin_s[i]), source_u_max=float(umax_s[i]))
    res["rows"].append(r)
for f in FORMS:
    rr = [r for r in res["rows"] if r["form"] == f]
    if what in ("onset", "onset2"):
        p = np.array([r["p"] for r in rr]); g = np.array([r["rate"] for r in rr]); j = np.where((g[:-1] < 0) & (g[1:] >= 0))[0]
        on = float(p[j[0]] - g[j[0]] * (p[j[0] + 1] - p[j[0]]) / (g[j[0] + 1] - g[j[0]])) if len(j) else None
        res["onset_" + f] = on
        print("third N%d width %g %-8s onset %s rates %s" % (N, WIDTH, f, on, dict(zip(p.tolist(), np.round(g, 5).tolist()))))
    else:
        for r in rr:
            print("third N%d %-8s p %.4f seed %+.3f |Z| %.5f (20 periods earlier %.5f) phase %.2f umax %.4f | source: out %.0f %% of the last period, u %.3f to %.3f%s" % (
                N, f, r["p"], r["seed"], r["Zabs"], r["Zabs_20per_earlier"], r["phase_deg"], r["umax"], 100 * r["source_out_share"], r["source_u_min"], r["source_u_max"], "  DEAD" if r["dead"] else ""))
json.dump(res, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
print("saved", fn, "%d steps per period, %.0f s" % (npp, res["seconds"]))
