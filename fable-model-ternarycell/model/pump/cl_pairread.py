# COPY of part8\cloud\part8-cloud-rtd-pair\rtd-pair\runs-rtd\scripts\pairread.py (record of the author's cloud task), made 2026-12-27 for lane pump; unchanged except this line; it imports Part IV's modules from the folder given as pkg= (here: my folder p4pkg with copies under their own names).
# -*- coding: utf-8 -*-
"""One pair of Part IV's 1-THz-class cell, fed by the read of an arm of Part VII in place of Part IV's 0.4 mA.

The integrator is Part IV's own (fdtd3.PairFabric, unchanged, imported from the package folder given as pkg=).
This driver only makes the supply (clock window and pump, Part IV's formula), the drive current (the arm's wave
at the two strips, opposite signs, with the arm's build-up) and counts wrong decisions with Part IV's noise.

A pair with every impedance times m (currents / m, capacitances / m, inductances and resistances x m, voltages
kept) is the same set of equations with the drive current times m and every noise power times m.  So
m is run as: drive x m, noise scale x m.  (Valid while the strip's own 0.186 fF x m fits into the pad capacitor.)

usage: python3 -I pairread.py pkg=<folder of fable-model-parametron> out=<file.json> [key=value ...]
keys: B (runs per amplitude and sign), amps (uA at the strip, comma list: the MARGIN, half the step between the bits),
      m (impedance factor), V, pump, pph (pump phase / pi), edge (ps), ton (centre of the pair's rising edge, ps),
      tend (ps), tauw (build-up time of the arm's wave, ps), toff (end of the arm's clock, ps), dph (drive phase, deg),
      fano, seed, common (uA: a part of the wave that is the same for both bits, in quadrature to the margin), cph (its phase offset, deg)
Model units: V, mA, fF, nH, kohm, ps.  Estimates only.
"""
import json
import math
import sys
import time
args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
PKG = args["pkg"]
sys.path.insert(0, PKG)
sys.dont_write_bytecode = True
import numpy as np
import cellbase
import fdtd3
import rtdiv

B = int(args.get("B", "256"))
AMPS = [float(x) for x in args.get("amps", "40").split(",")]
M = float(args.get("m", "1"))
V = float(args.get("V", "0.94"))
PUMP = float(args.get("pump", "0.25"))
PPH = float(args.get("pph", "0.25"))
EDGE = float(args.get("edge", "3.0"))
TON = float(args.get("ton", "8.0"))
TEND = float(args.get("tend", "16.0"))
TAUW = float(args.get("tauw", "1.7"))
TOFF = float(args.get("toff", "11.59"))
DPH = float(args.get("dph", "0"))
FANO = float(args.get("fano", "1"))
SEED = int(args.get("seed", "5"))
COMMON = float(args.get("common", "0"))
CPH = float(args.get("cph", "90"))
DT = float(args.get("dt", "0.0025"))
FD = float(args.get("fd", "1.076"))
OUT = args.get("out", "")
WIN = float(args.get("win", "1.0"))
SCALE = float(args.get("scale", "1.0"))        # 1 = the 1-THz-class cell at 353 K

IV = rtdiv.variant(*cellbase.IV)
PAR = dict(cellbase.CELL_F)
PAR["RL"] *= float(args.get("rl_x", "1"))      # the tank's damping resistor times this (the arm's action back on the strip changes the tank's loss)
PAR["Cp"] *= float(args.get("cp_x", "1"))      # the pad capacitor times this
AX = float(args.get("area_x", "1"))            # diode area (current and junction capacitance) times this; the pad capacitor takes up the difference
if AX != 1.0:
    PAR["Cp"] += PAR["cd"] * PAR["area"] * (1.0 - AX)
    PAR["area"] *= AX
    PAR["rho"] /= AX
na = len(AMPS)
# rows: for each amplitude: 2 reference rows (sign +, sign -, no noise) then B rows sign + and B rows sign - with noise
rows_per = 2 + 2 * B
NB = na * rows_per
sign = np.zeros(NB)
amp = np.zeros(NB)
noisy = np.zeros(NB)
for a, A in enumerate(AMPS):
    o = a * rows_per
    amp[o:o + rows_per] = A
    sign[o] = 1.0
    sign[o + 1] = -1.0
    sign[o + 2:o + 2 + B] = 1.0
    sign[o + 2 + B:o + rows_per] = -1.0
    noisy[o + 2:o + rows_per] = 1.0
fab = fdtd3.PairFabric(NB, 1, N=4, dt=DT, iv=IV, **PAR)
fab.enable_noise(T=353.0, fano=FANO, scale=noisy * SCALE * M, seed=SEED)
w = fdtd3.W0 * FD
half = np.array([1.0, -1.0]).reshape(1, 1, 2)
drive = (amp * sign * 1e-3 * M).reshape(NB, 1, 1) * half          # mA into the two ends, opposite signs
comm = (COMMON * 1e-3 * M) * half
nt = int(round(TEND / DT))
nw = int(round(WIN / DT))
nwin = nt // nw
theta = math.pi * PPH


def rc(x, e):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(x / e + 0.5, 0.0), 1.0))


# reader: least squares of [1, tau, cos, sin] per window, as Part IV's Reader
acc = np.zeros((4, NB))
G = np.zeros((4, 4))
lev = np.zeros((nwin, NB), np.float32)
ph = np.zeros((nwin, NB), np.float32)
pw = np.zeros((nwin, NB), np.float32)
pacc = np.zeros(NB)
t0 = time.time()
k = 0
for i in range(nt):
    t = (i + 1) * DT
    win_ = rc(t - TON, EDGE)
    vclk = V * win_ * (1.0 + PUMP * math.cos(2.0 * w * t + theta))
    env = (1.0 - math.exp(-t / TAUW)) if t < TOFF else (1.0 - math.exp(-TOFF / TAUW)) * math.exp(-(t - TOFF) / TAUW)
    iB = drive * (env * math.cos(w * t + math.radians(DPH))) + comm * (env * math.cos(w * t + math.radians(DPH + CPH)))
    fab.step(vclk, iB)
    sig = fab.odd_B()[:, 0]
    tau = (k + 0.5) / nw - 0.5
    c, s = math.cos(w * t), math.sin(w * t)
    b = np.array([1.0, tau, c, s])
    G += np.outer(b, b)
    acc += b[:, None] * sig[None, :]
    pacc += vclk * (vclk - fab.vb[:, 0]) / fab.Rb[:, 0]
    k += 1
    if k == nw:
        j = (i + 1) // nw - 1
        x = np.linalg.solve(G, acc)
        lev[j] = np.hypot(x[2], x[3])
        ph[j] = np.arctan2(-x[3], x[2])
        pw[j] = pacc / nw
        acc[:] = 0.0
        G[:] = 0.0
        pacc[:] = 0.0
        k = 0
el = time.time() - t0
res = dict(args=args, B=B, amps=AMPS, m=M, V=V, pump=PUMP, pph=PPH, edge=EDGE, ton=TON, tend=TEND, tauw=TAUW, toff=TOFF, dph=DPH,
           fano=FANO, scale=SCALE, win=WIN, seconds=el, rows=[])
tw = [(j + 1) * WIN for j in range(nwin)]
print("pair read: m=%g V=%g pump=%g pph=%g edge=%g ton=%g dph=%g tauw=%g scale=%g fano=%g B=%d  (%.0f s)" % (M, V, PUMP, PPH, EDGE, TON, DPH, TAUW, SCALE, FANO, B, el))
for a, A in enumerate(AMPS):
    o = a * rows_per
    zr = lev[:, o:o + 2] * np.exp(1j * ph[:, o:o + 2])                       # references, per window
    zn = lev[:, o + 2:o + rows_per] * np.exp(1j * ph[:, o + 2:o + rows_per])
    sg = sign[o + 2:o + rows_per]
    ref = np.where(sg[None, :] > 0, zr[:, 0:1], zr[:, 1:2])
    wrong = (np.real(zn * np.conj(ref)) < 0).mean(1)                        # per window
    row = dict(amp_uA=A, ref_level_mV=[float(1e3 * abs(z)) for z in zr[:, 0]], ref_phase_deg=[float(np.degrees(np.angle(z))) for z in zr[:, 0]],
               ref_level_minus_mV=[float(1e3 * abs(z)) for z in zr[:, 1]], ref_phase_minus_deg=[float(np.degrees(np.angle(z))) for z in zr[:, 1]],
               wrong=[float(x) for x in wrong], nruns=int(2 * B), power_mW=[float(x) for x in pw[:, o]],
               mean_level_mV=[float(1e3 * x) for x in np.abs(zn).mean(1)])
    res["rows"].append(row)
    print(" margin %6.1f uA (x m = %7.1f uA in the model)" % (A, A * M))
    print("   window end (ps): " + " ".join("%6.1f" % x for x in tw))
    print("   ref level (mV):  " + " ".join("%6.1f" % x for x in row["ref_level_mV"]))
    print("   ref phase (deg): " + " ".join("%6.0f" % x for x in row["ref_phase_deg"]))
    print("   ref- phase (deg):" + " ".join("%6.0f" % x for x in row["ref_phase_minus_deg"]))
    print("   wrong fraction:  " + " ".join("%6.4f" % x for x in row["wrong"]))
    print("   power (mW):      " + " ".join("%6.2f" % x for x in row["power_mW"]))
if OUT:
    with open(OUT, "w") as fh:
        json.dump(res, fh)
