# COPY of part8\cloud\part8-cloud-rtd-pair\rtd-pair\runs-rtd\scripts\second_read.py (record of the author's cloud task), made 2026-12-27 for lane pump; unchanged except this line; it imports rtdsim.py from the folder given as code= (here: my folder p4pkg).
# -*- coding: utf-8 -*-
"""The same test as pairread.py in a second program: the package's fourth code of the pair (independent/fourth_code/
rebuild_t1y/rtdsim.py, written by another modeller from BLIND_SPEC_T1.md alone; BDF2, its own noise).  Nothing of that
code is changed: this wrapper only replaces its supply window and its drive by subclassing, and reads its odd signal.

usage: python3 -I second_read.py code=<folder with rtdsim.py> [B= amps= m= V= pump= edge= ton= tend= tauw= toff= dph= seed= dt=]
amps: the margin at the strip in uA (half the step between the bits).  m: impedance factor (drive x m, noise power x m).
"""
import json
import math
import sys
import time
args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
sys.path.insert(0, args["code"])
sys.dont_write_bytecode = True
import numpy as np
import rtdsim as R

B = int(args.get("B", "500"))
AMPS = [float(x) for x in args.get("amps", "40").split(",")]
M = float(args.get("m", "1"))
V = float(args.get("V", "0.94"))
PUMP = float(args.get("pump", "0.25"))
EDGE = float(args.get("edge", "3.0"))
TON = float(args.get("ton", "8.0"))
TEND = float(args.get("tend", "19.0"))
TAUW = float(args.get("tauw", "1.7"))
TOFF = float(args.get("toff", "11.59"))
DPH = float(args.get("dph", "0"))
SEED = int(args.get("seed", "4100"))
DT = float(args.get("dt", "0.0145"))
OUT = args.get("out", "")


class ReadSim(R.Sim):
    amp_mA = 0.0

    def supply(self, t, Vs, p):
        x = min(max((t - TON) / EDGE + 0.5, 0.0), 1.0)
        w = 0.5 - 0.5 * math.cos(math.pi * x)
        return Vs * w * (1 + p * np.cos(4 * np.pi * R.FD * t + self.pumpph))

    def drive(self, t):
        env = (1.0 - math.exp(-t / TAUW)) if t < TOFF else (1.0 - math.exp(-TOFF / TAUW)) * math.exp(-(t - TOFF) / TAUW)
        return np.array([self.amp_mA * env * math.cos(2 * math.pi * R.FD * t + math.radians(DPH))])


lay = R.Layout(["P"], [0], {0: np.ones(32)}, [])
print("second program (fourth code of the package): m=%g V=%g pump=%g edge=%g ton=%g dph=%g tauw=%g dt=%g B=%d" % (M, V, PUMP, EDGE, TON, DPH, TAUW, DT, B))
res = dict(args=args, rows=[])
nwin = int(TEND)
for A in AMPS:
    t0 = time.time()
    out = {}
    for name, nb, nf in (("ref", 1, 0.0), ("noisy", B, M)):
        sim = ReadSim(lay, DT, np.full((nb, 1), R.LODD))
        sim.amp_mA = A * 1e-3 * M
        o = sim.run(0.0, TEND, V, PUMP, noise_f=nf, seeds=[SEED + k for k in range(nb)] if nf > 0 else None)
        t = o["t"]
        odd = o["odd"][:, :, 0].astype(float)                 # (nb, nt)
        ph = np.exp(-1j * 2 * np.pi * R.FD * t)
        z = np.zeros((nwin, nb), complex)
        for j in range(nwin):
            msk = (t > j) & (t <= j + 1)
            z[j] = 2.0 * (odd[:, msk] * ph[None, msk]).mean(1)
        out[name] = z
    zr, zn = out["ref"][:, 0], out["noisy"]
    wrong = (np.real(zn * np.conj(zr[:, None])) < 0).mean(1)
    row = dict(amp_uA=A, ref_level_mV=[float(1e3 * abs(x)) for x in zr], ref_phase_deg=[float(np.degrees(np.angle(x))) for x in zr],
               wrong=[float(x) for x in wrong], nruns=B, seconds=time.time() - t0)
    res["rows"].append(row)
    print(" margin %6.1f uA (x m = %7.1f uA in the model)   (%.0f s)" % (A, A * M, time.time() - t0))
    print("   window end (ps): " + " ".join("%6.1f" % (j + 1) for j in range(nwin)))
    print("   ref level (mV):  " + " ".join("%6.1f" % x for x in row["ref_level_mV"]))
    print("   ref phase (deg): " + " ".join("%6.0f" % x for x in row["ref_phase_deg"]))
    print("   wrong fraction:  " + " ".join("%6.4f" % x for x in row["wrong"]), flush=True)
if OUT:
    with open(OUT, "w") as fh:
        json.dump(res, fh)
