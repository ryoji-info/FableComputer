# -*- coding: utf-8 -*-
"""R3, what rule B leaves out with the clock on: thermal noise and source noise of the driven cell in the third program (reference subagent, 23 December 2026).

Two runs over the same held states, 100 grid cells, each state in M copies that differ only in their noise.  Form of the source end: pressure (main; see noise_forms.py and noise_forms_lin.py:
with random stress in the fluid the density form pumps energy in at the wall while fluid flows out, without a limit on finer grids), or density (first try, kept for the record; its thermal
run is not usable, its source run is):
   thermal   random forces at the places of loss, new in every time step, of the size that belongs to 353 K and a cell 1 um wide:
             friction <F F'> = 2 theta (h/m)/tau, viscous stress <N N'> = 2 theta nu0 h/(m tau_ee^2) (as a rate of P), contact 2 theta Zs in series, all white in space and time (the contact's random voltage acts
             as a force on the half cell at x = 0; put into the density at the wall, as in the first try, it grows with 1/sqrt(dt) there and a few copies run away)
   source    Part VI's source noise in series with the contact: 64 tones within f0 (1 +- 0.25), total rms A/sqrt(2), A = 0.00384 for every contact
Read: the phasor over one carrier period that ends 26.9, 30.9, 34.9, 38.9, 42.9, 46.9 units after the start of a slot (all inside the burst), slots 1 ... 5 of 6; for the thermal run the pressure at the wall over
K, V/K, which has no short-range noise.  Noise = phasor minus the mean over the copies at the same slot and read; rms per quadrature, unbiased.
Compared: thermal(clock on)/thermal(clock off) with source(clock on)/source(clock off).  If they are equal, rule B holds with the clock on.
Check: with the clock off both must give the linear numbers (noise_equi.py's row with the model's stress; k_lin of noise_fdt.py).
With the noise of a cell 1 um wide a part of the thermal copies runs away (95 of 352, bit 0 mostly): the velocity noise of one grid cell is about 0.06, and with the clock's or the drift's speed on top the
source end passes the wave speed.  Option wide=25: the noise of a cell 25 um wide, five times smaller, results scaled back to 1 um; the ratio clock on over clock off is that of a small noise.
usage: clock_noise.py thermal|source [density] [wide=25] [states=0-5]"""
import json
import math
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3

THETA = json.load(open(os.path.join(HERE, "noise_ref.json")))["theta_1um"]
STATES = [(0.0, 0.0, 0.0), (0.0, 0.0, 0.140), (0.0, 57.2, 0.0), (0.0, 57.2, 0.140), (0.0, 57.2, 0.320), (0.0, 100.0, 0.0), (0.0, 100.0, 0.320), (0.05975, 0.0, 0.0), (0.05975, 0.0, 0.060), (0.05975, 57.2, 0.0), (0.05975, 57.2, 0.200)]
OPT = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
WIDE = float(OPT.get("wide", 1))
THETA /= WIDE
if "states" in OPT:
    lo, hi = [int(x) for x in OPT["states"].split("-")]
    STATES = STATES[lo:hi + 1]
M, A_N = 16, 0.00384
kind = sys.argv[1]
FORM = "density" if "density" in sys.argv[2:] else "pressure"
import third_fast
rows = [dict(J=J, A=A, R=R, sig=s, form=FORM, copy=c, noise=A_N if kind == "source" else 0.0, seed=20261223 + 1000 * i + 100 * (s > 0) + c) for i, (J, R, A) in enumerate(STATES) for s in (-0.20, 0.40) for c in range(M)]
print("%s, %s form: %d rows" % (kind, FORM, len(rows)), flush=True)
r = third_fast.run(rows, 100, nslot=6, slots_read=(1, 2, 3, 4, 5), reads=(26.864, 30.864, 34.864, 38.864, 42.864, 46.864), dt_factor=0.75, t_start=90.0, log=10000, every=20,
           langevin=dict(theta=THETA, seed=20261223, terminal=True, contact_as_force=FORM == "pressure") if kind == "thermal" else None)
Z = r["Z"].reshape(len(STATES), 2, M, 5, 6)
out = dict(kind=kind, form=FORM, wide_um=WIDE, dropped=int(np.isfinite(r["dead_t"]).sum()), dropped_by_state=np.isfinite(r["dead_t"]).reshape(len(STATES), 2, M).sum(2).tolist(), theta=THETA, size=A_N, copies=M, states=[dict(J=J, R=R, A=A) for J, R, A in STATES], rms=[], rms_level=[], error=[], mean_wave=[], steps_per_period=r["npp"], seconds=r["seconds"])
for i, (J, R, A) in enumerate(STATES):
    d = Z[i] - np.nanmean(Z[i], 1, keepdims=True)
    alive = np.isfinite(Z[i][:, :, 0, 0]).sum(1)                     # copies that did not run away; the statistics use them only
    v = np.nansum(np.abs(d) ** 2, 1) / (alive[:, None, None] - 1) / 2       # [level, slot, read]: mean square per quadrature
    lev = np.sqrt(v.mean((1, 2)))
    per_slot = v.mean(2)                                             # independent from slot to slot
    tot = math.sqrt(v.mean())
    err = 0.5 * per_slot.std(ddof=1) / math.sqrt(per_slot.size) / v.mean() * tot
    f = math.sqrt(WIDE) if kind == "thermal" else 1 / A_N
    out["rms"].append(tot * f)
    out["rms_level"].append((lev * f).tolist())
    out["error"].append(err * f)
    out["mean_wave"].append(np.abs(np.nanmean(Z[i], (1, 2, 3))).tolist())
    for j in np.where(np.isfinite(r["dead_t"].reshape(len(STATES), 2, M)[i]).ravel())[0]:
        k = i * 2 * M + j
        print("      lost: level %+.2f copy %d at t = %.1f after slot 0; largest speed before %.3f at %.0f nm, smallest density %.3f" % (rows[k]["sig"], rows[k]["copy"], r["dead_t"][k], r["umax"][k], r["umax_x_nm"][k], r["hmin"][k]))
    print("J %.5f R %5.1f clock %.3f: %s both bits %.5f +- %.5f (bit 0 %.5f, bit 1 %.5f)" % (J, R, A, "thermal noise, 1 um," if kind == "thermal" else "source noise per unit size,", tot * f, err * f, *(lev * f)), flush=True)
json.dump(out, open(os.path.join(HERE, "clock_noise_%s%s.json" % (kind, ("" if FORM == "density" else "_pressure") + ("_wide%g" % WIDE if WIDE != 1 else "") + ("_" + OPT["states"] if "states" in OPT else ""))), "w"), indent=1)
print("%d steps per period, %.0f s" % (r["npp"], r["seconds"]))
