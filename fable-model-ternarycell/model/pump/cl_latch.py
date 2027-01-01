# COPY of part8\cloud\part8-cloud-rtd-pair\rtd-pair\runs-rtd\scripts\latch.py (record of the author's cloud task), made 2026-12-27 for lane pump; unchanged except this line; pkg= as in cl_pairread.py.
# -*- coding: utf-8 -*-
"""Two diodes of Part IV in series on a clocked supply, as a latch that sets an S gate of the next arm (my model, numpy).

  rail +V_L(t)/2 -- [contact rho + junction (C_d parallel to the delayed conduction current)] -- node X
  node X -- [the same diode] -- rail -V_L(t)/2 ;  node X -- C_x -- ground (the gate it drives, plus strays)
  (two rails of opposite sign, as in the tunnel-diode twin, so that the load on X does not tilt the decision)
  input: a current into X: a held current (mA) or the pad of a pumped pair (v_in = A cos(w t + phi)) through C_c

  C_d du_t/dt = (V_L/2 - v_X - u_t)/rho - i_t ;  C_d du_b/dt = (v_X + V_L/2 - u_b)/rho - i_b
  (C_x + C_c) dv_X/dt = (V_L/2 - v_X - u_t)/rho - (v_X + V_L/2 - u_b)/rho + I_in + C_c dv_in/dt
  tau_d di/dt = area J(u) - i        (Part IV's diode law and delay)
Noise (optional): thermal noise of the contacts at 353 K and full shot noise of the conduction currents, as Part IV.
Integration: classical Runge-Kutta, noise added once per step.  Units: V, mA, fF, kohm, ps.

usage: python3 -I latch.py pkg=<folder of fable-model-parametron> [key=value ...]
keys: area (diode area factor, 0.25 = Part IV's 6.35 mA), cd (fF per diode at area 0.25), taud (ps), cx (fF), cc (fF),
      VL (V), ts (centre of the supply's rising edge, ps), edge (ps), iin (held input, uA, comma list), ain (V, pad swing),
      phis (deg, comma list: phase of the pad swing at ts), B (runs with noise per case), tend, dt
"""
import json
import math
import sys
args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
sys.path.insert(0, args["pkg"])
sys.dont_write_bytecode = True
import numpy as np
import cellbase
import rtdiv

IV = rtdiv.variant(*cellbase.IV) if args.get("law", "part4") == "part4" else rtdiv.variant(float(args.get("jsc", "0.9333")), 1.0, 2.218 * float(args.get("jsc", "0.9333")) / 0.9333)
AREA = float(args.get("area", "0.25"))
CD = float(args.get("cd", "0.5233")) * AREA / 0.25
TAUD = float(args.get("taud", "0.02093"))
RHO = 0.012 * 0.25 / AREA
CX = float(args.get("cx", "2.72"))
CC = float(args.get("cc", "0"))
VL = float(args.get("VL", "1.65"))
TS = float(args.get("ts", "3.0"))
EDGE = float(args.get("edge", "0.5"))
IIN = [float(x) * 1e-3 for x in args.get("iin", "50").split(",")]
AIN = float(args.get("ain", "0"))
PHIS = [float(x) for x in args.get("phis", "0").split(",")]
B = int(args.get("B", "0"))
TEND = float(args.get("tend", "8.0"))
DT = float(args.get("dt", "0.0005"))
FD = 1.076
W = 2 * math.pi * FD
KB, QE, TEMP = 1.380649e-23, 1.602176634e-19, 353.0
SEED = int(args.get("seed", "7"))
OUT = args.get("out", "")
TOFF = float(args.get("toff", "1e9"))        # centre of the supply's falling edge (reset)

cases = []
if AIN > 0:
    for p in PHIS:
        cases.append(("pad swing %.0f mV through %.2f fF, phase %.0f deg at the edge" % (AIN * 1e3, CC, p), 0.0, p))
else:
    for i in IIN:
        cases.append(("held input %+.0f uA" % (i * 1e3), i, 0.0))
nc = len(cases)
rows = max(B, 1)
N = nc * (1 + B)                                # per case: one row without noise, then B with noise
iin = np.zeros(N)
phs = np.zeros(N)
nz = np.zeros(N)
for c, (_, i, p) in enumerate(cases):
    o = c * (1 + B)
    iin[o:o + 1 + B] = i
    phs[o:o + 1 + B] = math.radians(p)
    nz[o + 1:o + 1 + B] = 1.0
rng = np.random.default_rng(SEED)


def vsup(t):
    x = min(max((t - TS) / EDGE + 0.5, 0.0), 1.0)
    y = min(max((t - TOFF) / EDGE + 0.5, 0.0), 1.0)
    return VL * ((0.5 - 0.5 * math.cos(math.pi * x)) - (0.5 - 0.5 * math.cos(math.pi * y)))


def dvin(t):
    return -AIN * W * np.sin(W * (t - TS) + phs) if AIN > 0 else 0.0


def deriv(t, ut, ub, vx, it, ib, et=0.0, eb=0.0):
    v = vsup(t)
    jt = (0.5 * v - vx - ut + et) / RHO          # two rails, +V_L/2 and -V_L/2, so that the load on X is symmetric
    jb = (vx + 0.5 * v - ub + eb) / RHO
    dut = (jt - it) / CD
    dub = (jb - ib) / CD
    dvx = (jt - jb + iin + CC * dvin(t)) / (CX + CC)
    dit = (AREA * rtdiv.J(ut, IV) - it) / TAUD
    dib = (AREA * rtdiv.J(ub, IV) - ib) / TAUD
    return dut, dub, dvx, dit, dib


ut = np.zeros(N); ub = np.zeros(N); vx = np.zeros(N); it = np.zeros(N); ib = np.zeros(N)
nt = int(round(TEND / DT))
rec_every = max(1, int(round(0.01 / DT)))
tr = []
trace = []
sig_r = math.sqrt(2 * KB * TEMP * RHO * 1e3 / (DT * 1e-12))          # V per step
for k in range(nt):
    t = k * DT
    if B:
        et = sig_r * rng.standard_normal(N) * nz
        eb = sig_r * rng.standard_normal(N) * nz
    else:
        et = eb = 0.0
    y = (ut, ub, vx, it, ib)
    k1 = deriv(t, *y, et, eb)
    k2 = deriv(t + 0.5 * DT, *[a + 0.5 * DT * b for a, b in zip(y, k1)], et, eb)
    k3 = deriv(t + 0.5 * DT, *[a + 0.5 * DT * b for a, b in zip(y, k2)], et, eb)
    k4 = deriv(t + DT, *[a + DT * b for a, b in zip(y, k3)], et, eb)
    ut, ub, vx, it, ib = [a + DT / 6.0 * (b1 + 2 * b2 + 2 * b3 + b4) for a, b1, b2, b3, b4 in zip(y, k1, k2, k3, k4)]
    if B:
        # shot noise: a charge step on each junction, sqrt(q |i| dt)
        ut = ut - np.sqrt(QE * 1e-3 * 1e-12 * DT * np.abs(it)) / (1e-15 * CD) * rng.standard_normal(N) * nz
        ub = ub - np.sqrt(QE * 1e-3 * 1e-12 * DT * np.abs(ib)) / (1e-15 * CD) * rng.standard_normal(N) * nz
    if (k + 1) % rec_every == 0:
        tr.append(t + DT)
        trace.append(vx.copy())
tr = np.array(tr)
trace = np.array(trace)                     # [time, N]
res = dict(args=args, cases=[])
print("latch: area %.3f (peak %.2f mA), C_d %.3f fF, tau_d %.4f ps, rho %.1f ohm, C_x %.2f fF, C_c %.2f fF, V_L %.2f V, edge %.2f ps centred at %.2f ps%s" %
      (AREA, AREA * rtdiv.features(IV)["Jp"], CD, TAUD, RHO * 1e3, CX, CC, VL, EDGE, TS, ", %d runs with noise" % B if B else ""))
for c, (name, i, p) in enumerate(cases):
    o = c * (1 + B)
    v = trace[:, o]
    vend = v[tr <= min(TEND, TOFF - EDGE)][-1]
    v0 = v[tr < TS - EDGE][-1] if np.any(tr < TS - EDGE) else 0.0
    # time when the node stays within 10 % of the step from its final level
    step = vend - v0
    far = np.where((np.abs(v - vend) > 0.1 * abs(step)) & (tr <= min(TEND, TOFF - EDGE)))[0]
    t90 = tr[far[-1] + 1] if len(far) and far[-1] + 1 < len(tr) else float("nan")
    cur = float(it[o])
    row = dict(case=name, v_before=float(v0), v_end=float(vend), t_within_10pct=float(t90), t_after_edge_centre=float(t90 - TS), current_mA=cur, power_mW=cur * VL)
    msg = "  %-58s node %.3f -> %.3f V, within 10 %% at %.2f ps (%.2f ps after the edge's centre), %.2f mA, %.2f mW" % (name, v0, vend, t90, t90 - TS, cur, cur * VL)
    if B:
        ve = trace[tr <= min(TEND, TOFF - EDGE)][-1, o + 1:o + 1 + B]
        mid = 0.0
        wrong = float(((ve > mid) != (vend > mid)).mean())
        row["wrong"] = wrong
        msg += ", wrong %.4f of %d" % (wrong, B)
    res["cases"].append(row)
    print(msg)
if args.get("trace"):
    np.savez_compressed(args["trace"], t=tr, v=trace[:, ::(1 + B)])
if OUT:
    with open(OUT, "w") as fh:
        json.dump(res, fh)
