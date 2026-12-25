# -*- coding: utf-8 -*-
"""R5: thermal noise and source noise of the driven cell at the clocks that the sets with noise are likely to choose (reference subagent, second part, 23 December 2026).

Method of ref/clock_noise.py: third program (third_fast.py), 100 grid cells, pressure form of the source end, every state in M copies that differ only in their noise.
   thermal   random forces at the places of loss (friction, viscous stress, contact), new in every time step, 353 K, of a cell 25 um wide; results scaled back to 1 um
   source    Part VI's source noise in series with the contact: 64 tones within f0 (1 +- 0.25), size 0.00384 for every state; results per unit size
Read: phasor over one carrier period that ends 26.9, 30.9, 34.9, 38.9, 42.9, 46.9 units after the start of a slot, all five slots; for the thermal run the pressure at the wall over K.
Noise = phasor minus the mean over the copies at the same slot and read; rms per quadrature.
The run starts 8 units before the first slot (slot 0 starts at 150), so the noise has 31 units to settle before the first read.
New here: copy c of a bit level has the same random numbers in every state (clock on and clock off, all contacts), so chance drops out of the ratio 'on over off' as far as the two answers are alike;
the scatter of the ratios is taken by leaving out one copy after the other (jackknife over the copies).
usage: clock_noise2.py thermal|source [copies] [wide]      writes clock_noise2_<kind>.npz and .json"""
import json
import math
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third_fast

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ref")
THETA = json.load(open(os.path.join(REF, "noise_ref.json")))["theta_1um"]
JD = 0.05975
# (name of the contact, R of bit 0, R of bit 1, drift, clocks; the clock 0 is the reference)
CASES = [("0", 0.0, 0.0, 0.0, (0.0, 0.120)), ("20", 20.0, 20.0, 0.0, (0.0, 0.200)), ("57.2", 57.2, 57.2, 0.0, (0.0, 0.320)), ("65 law 0.5", 65 * 0.8 ** -0.5, 65 * 1.4 ** -0.5, 0.0, (0.0, 0.320, 0.400)),
         ("100", 100.0, 100.0, 0.0, (0.0, 0.400)), ("150", 150.0, 150.0, 0.0, (0.0, 0.400)), ("200", 200.0, 200.0, 0.0, (0.0, 0.400)), ("57.2", 57.2, 57.2, JD, (0.0, 0.200, 0.260)), ("150", 150.0, 150.0, JD, (0.0, 0.320)),
         ("65 law 0.5", 65 * 0.8 ** -0.5, 65 * 1.4 ** -0.5, JD, (0.0, 0.260))]      # the last case and N 65 law 0.5 / 0.400 are not in the brief: the held states make these clocks likely
kind = sys.argv[1]
M = int(sys.argv[2]) if len(sys.argv) > 2 else 16
WIDE = float(sys.argv[3]) if len(sys.argv) > 3 else 25.0
SIZE = 0.00384
states = [dict(contact=c, R0=a, R1=b, J=J, A=A) for c, a, b, J, As in CASES for A in As]
rows = [dict(J=s["J"], A=s["A"], R=s["R1"] if b else s["R0"], sig=0.40 if b else -0.20, form="pressure", noise=SIZE if kind == "source" else 0.0, seed=20262300 + 100 * b + c) for s in states for b in (0, 1) for c in range(M)]
print("%s: %d states, %d rows" % (kind, len(states), len(rows)), flush=True)
r = third_fast.run(rows, 100, nslot=5, slots_read=(0, 1, 2, 3, 4), reads=(26.864, 30.864, 34.864, 38.864, 42.864, 46.864), dt_factor=0.75, t_start=142.0, log=10000, every=20,
                   langevin=dict(theta=THETA / WIDE, seed=20262399, terminal=True, contact_as_force=True, common=2 * M) if kind == "thermal" else None)
Z = r["Z"].reshape(len(states), 2, M, 5, 6)
scale = math.sqrt(WIDE) if kind == "thermal" else 1 / SIZE
np.savez(os.path.join(HERE, "clock_noise2_%s.npz" % kind), Z=Z, scale=scale)
dead = np.isfinite(r["dead_t"]).reshape(len(states), 2, M)
json.dump(dict(kind=kind, copies=M, wide_um=WIDE if kind == "thermal" else None, size=SIZE if kind == "source" else None, states=states, steps_per_period=r["npp"], seconds=r["seconds"], lost=dead.sum(2).tolist(),
               fastest=r["umax"].reshape(len(states), 2, M).max(2).tolist(), lowest_density=r["hmin"].reshape(len(states), 2, M).min(2).tolist()), open(os.path.join(HERE, "clock_noise2_%s.json" % kind), "w"), indent=1)
for i, s in enumerate(states):
    d = Z[i] - np.nanmean(Z[i], 1, keepdims=True)
    n = np.isfinite(Z[i][:, :, 0, 0]).sum(1)
    v = np.nansum(np.abs(d) ** 2, 1) / (n[:, None, None] - 1) / 2
    print("contact %-10s J %.5f clock %.3f: %.5f (bit 0 %.5f, bit 1 %.5f), lost %s" % (s["contact"], s["J"], s["A"], scale * math.sqrt(v.mean()), *(scale * np.sqrt(v.mean((1, 2)))), dead[i].sum(1).tolist()), flush=True)
print("%d steps per period, %.0f s" % (r["npp"], r["seconds"]))
