# -*- coding: utf-8 -*-
"""Extra to step 4: are the stored phasors what the plan's part A asks for?  A few rows run again on the processor for the first slot; from the time series of h - h_ref and of the stress P at the walls I make the
phasors with my own function, not with the driver's:  V/m = K (h - h_ref) - P/h_s,  Z = (2/T0) x integral over one carrier period of V/m (sin + i cos), over K + nu^ s, nu^ = nu0/(1 + s tau_ee), s = i w0,
with the plan's numbers (plan_values.json) and K from its closed form; y = Im(Z exp(i w0 t)).  The driver fits (constant, 1 THz, 2 THz) by least squares.  Output of a mirrored arm: (right - left)/2.
usage: own_phasor.py"""
import json, math, os, sys, time
import numpy as np
import torch
from scipy.interpolate import CubicSpline
torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(H, ".."); sys.path.insert(0, os.path.join(MOD, "second")); sys.path.insert(0, H)
import cell2b as B, kwide as KW, rowsio as IO                               # the driver's time step; its reading functions are not used
M = B.M; PV = json.load(open(os.path.join(MOD, "common", "plan_values.json"), encoding="utf-8")); DC = {d["name"]: d for d in json.load(open(os.path.join(MOD, "mirror", "design_choice.json"), encoding="utf-8"))["designs"]}
mo = PV["model"]; f0, nu0, tee = mo["f0"], mo["nu0"], mo["tau_ee"]; T0 = 1 / f0; w0 = 2 * math.pi * f0; nus = nu0 / (1 + 1j * w0 * tee) * 1j * w0; b0 = PV["bit_levels"]["bit0"]
ROWS = {(r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]): r for r in IO.load_all()}; g = lambda t: np.linspace(0, 1, 4001)


def own(t, a, b, hw, end):
    K = M.P.Kclosed(hw, M.CS); v = K * a - b / hw; s = CubicSpline(t, v); x = np.linspace(end - T0, end, 4001); y = s(x); w = np.full(x.size, x[1] - x[0]); w[[0, -1]] *= 0.5
    return 2 / T0 * complex((w * y * np.sin(w0 * x)).sum(), (w * y * np.cos(w0 * x)).sum()) / (K + nus)


def job(name, geo, keys, make, wall):
    t0 = time.time(); rows = [make(k, None if k[2] == 0 else 0.686 / k[2] ** 2, None if k[2] == 0 else ROWS[k]["seed"]) for k in keys]; k = B.Cell2B(geo, rows, "cpu", m=1751, nslot=1); o = k.run(M.SLOT + 0.5)
    t = o["t"] - 12 * o["dt"] + 0.5 * o["dt"]; res = []                       # mean of the samples after 8, 16, 24, 32 steps, taken half a step later
    for i, key in enumerate(keys):
        z0 = IO.arm_output(ROWS[key])[0]
        for j, e in enumerate(IO.ENDS):
            r = own(t, o["ar"][:, i], o["br"][:, i], wall(key), e); z = r if not geo.mirror else 0.5 * (r - own(t, o["al"][:, i], o["bl"][:, i], wall(key), e)); res.append(abs(z - z0[j]))
        n = np.array(res[-5:]); print("   %-42s |own - stored| at the five read ends: %s   |Z| %.4f" % (key, " ".join("%.1e" % x for x in n), abs(z0[1])), flush=True)
    print("%s: %d rows, %.0f s" % (name, len(rows), time.time() - t0), flush=True); return res


out = {}
q = [("QB0", "tune", 0, 0.12, 0, "A"), ("QB0", "test", 1, 0.12, 17, "A"), ("QV150", "tune", 0, 0.4, 0, "A"), ("QV150", "test", 1, 0.4, 17, "B"), ("QB150p", "less", 0.5, 0.4, 9, "A")]
out["quarter"] = job("quarter cell", M.quarter(240), q, lambda k, W, s: M.row({"Ss": [b0]}, [("T", 1, k[3])], "V" if k[0].startswith("QV") else "P", R=0.0 if k[0].startswith("QB0") else 150.0, W=W, seed=s, end="pressure" if k[0].endswith("p") else "density"), lambda k: 1.0)
d = DC["MC1"]; L = d["lengths_nm"]; geo = M.mirror(480, (L["inner_S"], L["gap"], L["outer_S"])); KW.widen(geo, [d["levels"]["bit0"], d["levels"]["bit1"]]); lev = d["levels"]["bit0"]
q = [("MC1", "tune", 0, 0.14, 0, "A"), ("MC1", "test", 1, 0.14, 17, "B"), ("MC1", "tune", 1, 0.1, 2, "A")]
out["MC1"] = job("MC1 (rest density 2 at the wall in bit 0)", geo, q, lambda k, W, s: M.row({n: [v] for n, v in lev.items()}, [("TL", 1, -k[3]), ("TR", 1, k[3])], "V", gc=d["contact"]["g_c"], lc=d["contact"]["l_c_nm"], W=W, seed=s), lambda k: 1.0 + lev["SoR"])
v = PV["contact_mirror"]["variants"]["c50"]; q = [("M50", "tune", 0, 0.1, 0, "A"), ("M50", "test", 1, 0.1, 17, "B"), ("M50", "test", 2, 0.1, 17, "A")]
out["M50"] = job("M50", M.mirror(480), q, lambda k, W, s: M.row({"Si": [b0]}, [("TL", 1, -k[3]), ("TR", 1, k[3])], "V", gc=v["g_c"], lc=float(v["l_c_nm"]), W=W, seed=s), lambda k: 1.0)
big = max(max(x) for x in out.values()); print("largest |own - stored| %.1e in %d phasors (the noise of one arm is about 0.007)" % (big, sum(len(x) for x in out.values()))); json.dump(out, open(os.path.join(H, "own_phasor.json"), "w"), indent=1)
