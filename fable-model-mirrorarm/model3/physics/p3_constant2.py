# -*- coding: utf-8 -*-
"""P3 (physics check of round 3): what it costs to take the part that is common to all levels away on the strip itself.  Arithmetic on stored runs (hot arms A85S as to be built, 2.5 ps of cooling, strip read) and on the field calculation of the strip.
Forms:  plain            n arms
        outside          n arms and a constant wave from the clock line through a small capacitor
        middle           n arms and constant arms at the level lambda = 0.5 with exchanged clock halves (their output is minus that of a normal arm), as wide as needed (run levs_*: nine levels of A85S; if it does not exist, A85's)
        half and half    n arms and n constant arms with exchanged clock halves, half of their width at bit 0, half at bit 1
        pairs            every arm has a partner with exchanged clock halves at the opposite bit
For each: width in arms, clock power, step (relative), arms' noise, signal on the strip (field calculation: charge per unit of density Q, source capacitance C_s per arm, load C_L: V = Q sum(y) / (N C_s + C_L)),
 margin over all noise with the published mixer and amplifier (as p2_numbers.py, both strips), phase error of the reference and of the constant part that uses up half of the margin.
usage: python p3_constant2.py      printed: p3_constant2.out ; written: p3_constant2.json   (copy of the first subagent's p3_constant.py, only the name of the output changed; run after levs_* had ended, so the middle level is that of A85S itself)"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in L("p2_field")}
f1 = F[(46, 1, 0.0, 0.0)]
Q, Cs = f1["held_charge_aC_per_unit_of_one_arm"], f1["source_fF"]
PL = {0.85: (0.2855, 32.4), 0.40: (0.1983, 22.9)}
rec = math.sqrt(4 * 1.380649e-23 * 290 * 50 * 10 * 70e9) * 1e3 / 10 ** (-9.25 / 20) / math.sqrt(2)   # mV at the strip, both strips used
print("check of the formula against the field calculation: n 3, 0.5 fF %.2f and %.2f mV ; n 7, 0.2 fF %.2f and %.2f mV per unit of density" % (Q / (3 * Cs + 0.5), F[(46, 3, 0.0, 0.5)]["mV_per_unit_of_the_sum"], Q / (7 * Cs + 0.2), F[(46, 7, 0.0, 0.2)]["mV_per_unit_of_the_sum"]))
out = []
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    r = {q["lam"]: q for q in L("runs_a85s_076_%s_p1" % t2)["rows"] if q["tc"] == 2.5}
    P0, P1 = [complex(*r[b]["S"][-1]) for b in (0.0, 1.0)]
    pw = [r[b]["P"][-1] * 1e6 for b in (0.0, 1.0)]
    src = "levs_076_%s_p1" % t2
    key = "S"
    if not os.path.exists(os.path.join(HERE, src + ".json")):
        src, key = "lev_076_%s_p1" % t2, "Y"
    mid = [q for q in L(src)["rows"] if q["tc"] == 2.5 and q["lam"] == 0.5][0]
    b0, b1 = [complex(*[q for q in L(src)["rows"] if q["tc"] == 2.5 and q["lam"] == b][0][key][-1]) for b in (0.0, 1.0)]
    th, M = np.angle(P1 - P0), abs(P1 - P0) / 2
    co = ((P0 + P1) / 2 * np.exp(-1j * th)).imag
    co_mid = ((b0 + b1) / 2 * np.exp(-1j * np.angle(b1 - b0))).imag
    m1 = co_mid / (complex(*mid[key][-1]) * np.exp(-1j * np.angle(b1 - b0))).imag   # constant arms per arm
    Pm = mid["P"][-1] * 1e6
    s1 = PL[tau][0] / PL[tau][1] / math.sqrt(2) * math.sqrt((r[0.0]["T"][-1] + r[1.0]["T"][-1]) / 2 / 353)
    pav = sum(pw) / 2
    print("=== %.2f ps: margin %.4f, common part across the axis %.4f per arm ; constant arms at the middle level: %.2f per arm (from %s), %.1f uW each ; noise of a hot arm %.5f ; receiver %.2f mV" % (tau, M, co, m1, src, Pm, s1, rec))
    for n in (2, 3, 7):
        forms = [("plain", n, n * pav, 1.0, co, False), ("outside", n, n * pav, 1.0, 0.0, True), ("middle", n * (1 + m1), n * pav + n * m1 * Pm, 1.0, 0.0, True), ("half and half", 2 * n, 2 * n * pav, 1.0, 0.0, True), ("pairs", 2 * n, 2 * n * pav, 2.0, 0.0, False)]
        for nm, N, P, st, c, const in forms:
            s = "   n %d %-14s: width %5.2f arms, clock %6.1f uW, step x %.0f, arms' noise x %.2f, F arms %.1f |" % (n, nm, N, P, st, math.sqrt(N / n), st * M / (s1 * math.sqrt(N)))
            big = n * st * M
            ref = math.degrees(math.acos(max(-1, 1 - 1 / (2 * n)))) if c == 0 else math.degrees(M / 2 / (n * co))
            own = math.degrees(M / 2 / (n * co)) if const else None
            e = dict(tau=tau, n=n, form=nm, width_in_arms=N, clock_uW=P, step_factor=st, arms_noise_factor=math.sqrt(N / n), F_arms_hot=st * M / (s1 * math.sqrt(N)), reference_phase_deg=ref, constant_wave_phase_deg=own, strip={})
            for CL in (0.2, 0.5):
                g = Q / (N * Cs + CL)
                v = st * M * g
                na = s1 * math.sqrt(N) * g
                e["strip"]["%.1f_fF" % CL] = dict(margin_mV=v, F_all=v / math.hypot(na, rec))
                s += " %.1f fF: margin %.1f mV, F with receiver %.1f |" % (CL, v, v / math.hypot(na, rec))
            s += " reference may be off by %.1f deg" % ref + (", the constant part by %.1f deg" % own if own else "")
            print(s)
            out.append(e)
json.dump(out, open(os.path.join(HERE, "p3_constant2.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
