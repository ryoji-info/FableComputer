# -*- coding: utf-8 -*-
"""Why did the random-force run of clock_noise.py (thermal, density form) not give the equilibrium noise with the clock off?  Small test (reference subagent, 23 December 2026).
No clock, no drift, contacts 0 and 57.2, both levels, 16 copies.  Three ways to treat the source end:
   density    the plan's rule: stress zero while fluid flows in, continued from inside while it flows out; the contact holds the density
   pressure   the same, but while fluid flows out the contact holds the pressure (density and stress together): passive for noise from inside
and each on 50 and 100 cells.  Printed: noise of V/K at the drain by slot, against the linear value; rows that dropped out and when.
usage: noise_forms.py"""
import json, os, sys
import numpy as np
import torch
torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3, third_fast
n = json.load(open(os.path.join(HERE, "noise_ref.json"))); e = json.load(open(os.path.join(HERE, "noise_equi.json")))
lin = lambda R, s: [r["terminal_model_stress"] for r in e["rows"] if r["N"] == 120 and r["level"] == s and r["R"] == R][0]
M, out = 16, []
combos = [(f, R, s) for f in ("density", "pressure") for R in (0.0, 57.2) for s in (-0.20, 0.40)]
for N in (50, 100):
    rows = [dict(J=0.0, A=0.0, R=R, sig=s, form=f) for f, R, s in combos for _ in range(M)]
    r = third_fast.run(rows, N, nslot=4, slots_read=(0, 1, 2, 3), reads=(4.864, 14.864, 24.864, 34.864, 44.864, 54.864), dt_factor=0.75, t_start=120.0, every=20, langevin=dict(theta=n["theta_1um"], seed=5, terminal=True))
    Z = r["Z"].reshape(len(combos), M, 4, 6)
    for i, (f, R, s) in enumerate(combos):
        ok = np.isfinite(r["dead_t"][i*M:(i+1)*M]) == False
        z = Z[i][ok]
        v = (np.abs(z - z.mean(0)) ** 2).sum(0) / max(len(z) - 1, 1) / 2
        rec = dict(cells=N, form=f, R=R, level=s, alive=int(ok.sum()), by_slot=np.sqrt(v.mean(1)).tolist(), all=float(np.sqrt(v.mean())), linear=lin(R, s), umax=float(np.max(r["umax"][i*M:(i+1)*M])), hmin=float(np.min(r["hmin"][i*M:(i+1)*M])), dead=[float(x) for x in r["dead_t"][i*M:(i+1)*M] if np.isfinite(x)])
        out.append(rec)
        print("%3d cells %-8s R %5.1f level %+.1f: noise by slot %s, all %.5f, linear %.5f, ratio %.2f; copies alive %d of %d%s; largest speed %.2f, smallest density %.2f" % (N, f, R, s, " ".join("%.4f" % x for x in rec["by_slot"]), rec["all"], rec["linear"], rec["all"] / rec["linear"], rec["alive"], M, (", dropped at " + ", ".join("%.0f" % x for x in rec["dead"])) if rec["dead"] else "", rec["umax"], rec["hmin"]), flush=True)
    print("   %.0f s" % r["seconds"], flush=True)
    json.dump(out, open(os.path.join(HERE, "noise_forms.json"), "w"), indent=1)
