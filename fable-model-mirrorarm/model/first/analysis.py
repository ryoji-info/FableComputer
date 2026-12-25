# -*- coding: utf-8 -*-
"""Looks at the stored rows of stage 3 (numpy only): 1. noise-free bridge rows against this morning's rows of the same code; 2. memory from slot to slot in the noise-free rows of the mirrored arm;
3. spread at the ports against the linear thermal noise of two arms; 4. the bridge sets beside this morning's counts.     usage: analysis.py     writes analysis.json"""
import json
import math
import os

import numpy as np

import rows_first as R
from cellmodel import HERE, LU, MK1, Geo

F2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "first2"); out = {}
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
res = load(HERE, "result_first.json"); every = {c["name"]: c for c in res["sets"] + res["extra_sets_pressure_kept"]}
# 1
old = {}
i = 0
while os.path.exists(os.path.join(F2, "rows", "tune_%d.json" % i)):
    d = load(F2, "rows", "tune_%d.json" % i); Z = np.array(d["Zre"], float) + 1j * np.array(d["Zim"], float)
    old.update({r["tag"]: (Z[k], d["umax"][k]) for k, r in enumerate(d["job"]["rows"]) if r["tag"].endswith("nf")}); i += 1
print("1. noise-free rows against this morning's rows (contact\\first2)")
for s, g in (("QB0", "N_R0_B_c0.120"), ("QB150", "N_R150_B_c0.400")):
    T = R.results("tune", s); clk = every[s]["chosen_clock"]
    for a in "AB":
        z, u = old["%s_%s_nf" % (g, a)]; n = T["%s_c%.3f_%s_nf" % (s, clk, a)]; d = float(np.abs(n["Z"] - z).max()); out["nf_%s_%s" % (s, a)] = dict(largest_distance=d, speed_new=n["u"], speed_old=float(u))
        print("   %s arm %s: largest distance of the phasors %.1e; largest speed %.10f (morning %.10f)" % (s, a, d, n["u"], u))
# 2
print("2. noise-free arm B: output phasor by (bit before, bit) against the mean of the slots with the same bit before; read end of the set")
for s in ("M50", "M220", "QB0", "QB150"):
    c = every[s]; T = R.results("tune", s)
    for x in c["clocks"]:
        j = x["more"]["j"]; o = []
        for a, b in (("A", R.RC.A_BITS), ("B", R.RC.B_BITS)):
            z = T["%s_c%.3f_%s_nf" % (s, x["clock"], a)]["Z"][j]; o += [(int(b[k - 1]), int(b[k]), z[k]) for k in range(1, 17)]
        g = {(p, q): np.mean([v for a, b, v in o if (a, b) == (p, q)]) for p in (0, 1) for q in (0, 1)}
        m = [abs(g[1, 0] - g[0, 0]), abs(g[0, 1] - g[1, 1])]; w = abs(np.mean([g[0, 1], g[1, 1]]) - np.mean([g[0, 0], g[1, 0]])); out["memory_%s_%.3f" % (s, x["clock"])] = dict(shift_bit0=m[0], shift_bit1=m[1], wave=w)
        print("   %s clock %.3f: wave between the bits %.4f; shift by the bit before: bit 0 %.4f, bit 1 %.4f (%.0f %%, %.0f %% of the wave)" % (s, x["clock"], w, m[0], m[1], 100 * m[0] / w, 100 * m[1] / w))
g = Geo("mirror"); L2 = 2 * g.L
for n, (gc, lc) in R.CON.items():
    if gc:
        mk = np.mean((np.sqrt(1.0) * g.K0)[1:-1]); tau = L2 / (gc * mk); t = 58.58 - 54 + 42.864 - 2.02
        print("   contact %s: the charge of the arm follows the bit with about 2 L/(g_c m K) = %.1f units (%.2f ps); from the switch to the middle of the read %.1f units: exp(-t/tau) = %.3f" % (n, tau, tau * 0.24735, t, math.exp(-t / tau)))
        out["charge_time_" + n] = dict(tau=tau, left=math.exp(-t / tau))
# 3
print("3. spread at the ports, test rows, divided by the noise scale, against sqrt(2) x the linear thermal noise at rest of one arm of 0.686 um (own values, model's own stress, mean square of the two bit levels)")
lin = load(HERE, "lin_noise.json"); q = {(x["R"], x["level"]): x["model"] for x in lin["quarter"]}; m = {(x["contact"], x["level"]): x["model"] for x in lin["mirror"]}
for n, c in every.items():
    a = [q[c["R_ohm_um"], l] for l in (-0.2, 0.4)] if c["geometry"] == "quarter" else [m[c["contact"], l] for l in (-0.2, 0.4)]
    ref = math.sqrt(np.mean(np.square(a)) / 0.686) * math.sqrt(2)
    for t in c["test"]:
        r = {k: v / t["noise_scale"] / ref for k, v in t["more"]["spread"].items()}; out["spread_%s_%g" % (n, t["noise_scale"])] = r
        print("   %-7s scale %-3g: linear %.5f; spread SUM / CARRY / OR over it %.3f / %.3f / %.3f" % (n, t["noise_scale"], ref, *r.values()))
# 4
print("4. bridge sets beside this morning's rows (contact\\first2\\result_first.json, rule B)")
mor = {c["name"]: c for c in load(F2, "result_first.json")["sets"]}
for s, g in (("QB0", "N_R0_B"), ("QB150", "N_R150_B")):
    for lab, c in (("morning", mor[g]), ("now, density kept", every[s]), ("now, pressure kept", every[s + "p"])):
        b = [x for x in c["clocks"] if x["clock"] == c["chosen_clock"]][0]
        print("   %-6s %-19s tuning F %s, speed %.4f; %s" % (s, lab, R.t3(b["F"]), b["speed_thermal"], "; ".join("%gx: wrong %s of %d, F %s, speed %.4f" % (t["noise_scale"], R.t3(t["wrong"], "%d", "/"), t["slots"], R.t3(t["F"]), t["speed"]) for t in c["test"])))
json.dump(out, open(os.path.join(HERE, "analysis.json"), "w"), indent=1)
