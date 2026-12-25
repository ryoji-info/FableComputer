# -*- coding: utf-8 -*-
"""Voltages at the electrodes, wave speeds, free waves and pump power of the cells for the next round; writes cells_for_next_round.json"""
import os; import json
import warnings

from exactlin import *
from tdg import *

warnings.filterwarnings("ignore")
H = os.path.dirname(os.path.abspath(__file__))
V0 = 169.75e-6 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)
PW = V0 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)                                     # W per m of width, unit of power
U, W = [json.load(open(H + "\\" + f))["best"]["row"] for f in ("search_c2_U.json", "search_c2_W.json")]
B = dict(stack=[28, 6, 50], len=[339.50314133528735, 201.97824595939963, 57.79712706354892], lev={"T": 0.224178726536608}, form="V", dr=[["So", 2, 0.3512137769964725, 0.0, "cw"]])
out = {}
sets = [("run B (lane D)", B, 1.0, 20), ("U", U, 0.85, 20), ("W", W, 1.0, 10), ("W", W, 0.9, 10)]
rows = [dict(r, kw=kw, dr=[(d[0], d[1], d[2] * s, d[3], "cw") for d in r["dr"]]) for _, r, s, kw in sets]
d = DG(rows, ne=(5, 4, 2), p=4, grade=0.8)
for _ in range(14 * d.npp):
    d.step1()
pf, pv = np.zeros(d.B), np.zeros(d.B)
for _ in range(d.npp):
    u = d.q / d.h
    pf += (d.wt * d.m * d.q ** 2 / d.h * d.it).sum((0, 1)) / d.npp
    pv += (d.wt * d.m / d.h * d.P ** 2 / (d.nup * TEE) ).sum((0, 1)) / d.npp        # work of the viscous stress that is lost
    d.step1()
for b, (n, r, s, kw) in enumerate(sets):
    gS, gG, tS, tG = stack(r["stack"])
    lv = r["lev"]
    ns = [1 + lv.get("T", 0) + lv.get("Si", 0), 1 + lv.get("T", 0), 1 + lv.get("T", 0) + lv.get("So", 0)]
    ks = [float(stiff(ns[0], gS)), float(stiff(ns[1], gG)), float(stiff(ns[2], gS))]
    volt = {e: [round(a * s * float(stiff(1.0, gS)) * V0 / (tS if e[0] == "T" else 1 - tS), 4), round(ph, 1)] for e, h, a, ph, _ in r["dr"]}
    f1 = [tuple(round(float(v), 4) for v in free(dict(r, lev=lv), f, odd)[:2]) for f, odd in ((1.0, True), (1.7, False), (3.2, False))]
    print("%s x %.2f, step %g nm: density %s, K %s, wave speeds %s (1e6 m/s %s)" % (n, s, kw, np.round(ns, 3), np.round(ks, 3), np.round([math.sqrt(k * v) for k, v in zip(ks, ns)], 3), np.round([math.sqrt(k * v) * SU / 1e6 for k, v in zip(ks, ns)], 2)))
    print("   amplitudes at the electrodes (V, phase): %s;  free waves (THz, decay per unit): odd %s, even %s %s;  pump power %.1f uW per um of width (friction %.1f, viscosity %.1f)" % (volt, *f1, (pf[b] + pv[b]) * PW, pf[b] * PW, pv[b] * PW), flush=True)
    out["%s x %.2f, step %g nm" % (n, s, kw)] = dict(stack_nm=list(r["stack"]), half_lengths_nm=list(r["len"]), rest_density=ns, levels=lv, form="V", voltages_at_x1=[list(v[:4]) for v in r["dr"]], scale=s, step_nm=kw, electrode_volts=volt, power_uW_per_um=float((pf[b] + pv[b]) * PW))
L = json.load(open(H + r"\loadsearch_LB.json"))["best"]["row"]
out["LB, wire behind 57.2 ohm um at each end"] = dict(stack_nm=L["stack"], half_lengths_nm=L["len"], levels=L["lev"], form="V", voltages_at_x1=[v[:4] for v in L["dr"]], load=L["load"])
json.dump(out, open(H + r"\cells_for_next_round.json", "w"), indent=1)
