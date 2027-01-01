# -*- coding: utf-8 -*-
"""P2 (physics check of round 3): signal of n arms on one strip against the thermal noise of the arms and against the noise of what reads the strip.  Arithmetic.
Inputs: p2_field.json (field calculation), runs_a85s_076_*_p1.json (hot arm A85S as to be built: wave for unequal bits D of the strip read, electron temperatures), ..\\design\\strip_choice.json and PLAN3 A3 (noise of one arm on the strip read at 353 K).
Noise of one arm: from the plan's F of the half adder at the nominal clocks (32.4 and 22.9 at margins 0.2855 and 0.1983, linear noise): spread per arm = margin / (F sqrt(2)).  Hot electrons: times sqrt(T / 353 K) (inferred: thermal noise power in proportion to the temperature at the same friction).
Reader, taken over from round 2 (sources R2-20, R2-28): Schottky mixer 9.25 dB conversion loss, 2660 K ; ideal detector 2/pi ; amplifier with 10 dB noise figure at 50 ohm.
Printed: p2_numbers.out ; written: p2_numbers.json"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f)))
KB = 1.380649e-23
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in L("p2_field.json")}
PL = {0.85: (0.2855, 32.4), 0.40: (0.1983, 22.9)}
w1 = 2 * math.pi * 1e12
amp = lambda B, NF=10.0, R=50.0, T=290.0: math.sqrt(4 * KB * T * R * 10 ** (NF / 10) * B)
B = 70e9
schottky = 10 ** (-9.25 / 20)
out = []
print("noise of an amplifier with 10 dB noise figure at 50 ohm: %.2f mV in 70 GHz, %.2f mV in 240 GHz ; a mixer with 9.25 dB loss gives %.3f of the wave, an ideal detector %.3f" % (amp(B) * 1e3, amp(240e9) * 1e3, schottky, 2 / math.pi))
print("noise of a charge that is sampled on the strip itself (sqrt(kT/C), 353 K): " + ", ".join("%.1f fF %.2f mV" % (c, math.sqrt(KB * 353 / (c * 1e-15)) * 1e3) for c in (0.4, 0.7, 1.0, 2.0)))
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    r = L("runs_a85s_076_%s_p1.json" % t2)
    q = {int(v["lam"]): v for v in r["rows"] if v["tc"] == 2.5}
    z = [complex(*q[b]["S"][-1]) for b in (0, 1)]
    D = abs(z[1] - z[0])
    T = [q[b]["T"][-1] for b in (0, 1)]
    m, f = PL[tau]
    s353 = m / f / math.sqrt(2)
    shot = s353 * math.sqrt((T[0] + T[1]) / 2 / 353)
    print("=== %.2f ps: wave for unequal bits %.4f, margin %.4f (units of density) ; noise of one arm %.5f at 353 K, about %.5f at %.0f K" % (tau, D, D / 2, s353, shot, (T[0] + T[1]) / 2))
    print("  n | margin over the arms' noise: 353 K, hot | load fF: margin of a level on one strip mV ; arms' noise (hot) mV ; noise of mixer + amplifier (70 GHz) seen at the strip mV ; margin over all noise, one strip and both strips: Schottky mixer | ideal detector")
    for n in (1, 2, 3, 7):
        s = "  %d | %5.1f %5.1f |" % (n, D / 2 / (s353 * math.sqrt(n)), D / 2 / (shot * math.sqrt(n)))
        for c in (0.0, 0.2, 0.5, 1.0):
            g = F[(46, n, 0.0, c)]["mV_per_unit_of_the_sum"]
            mm, na = D / 2 * g, shot * math.sqrt(n) * g
            e = dict(tau=tau, n=n, load_fF=c, margin_mV=mm, arms_noise_mV=na, F_arms_353=D / 2 / (s353 * math.sqrt(n)), F_arms_hot=D / 2 / (shot * math.sqrt(n)))
            txt = " %.1f: %5.2f ; %.2f ;" % (c, mm, na)
            for nm, k in (("schottky", schottky), ("ideal", 2 / math.pi)):
                ne = amp(B) * 1e3 / k
                e["F_one_strip_" + nm] = mm / math.hypot(na, ne)
                # both strips: the signals add with opposite signs, the arms' noise is the odd part (fully correlated in the read y), the two receivers are independent
                e["F_both_strips_" + nm] = mm / math.hypot(na, ne / math.sqrt(2))
                txt += " %.2f, %.1f %.1f |" % (ne, e["F_one_strip_" + nm], e["F_both_strips_" + nm])
            out.append(e)
            s += txt
        print(s)
    Tsys = 2660 + 10 ** 0.925 * 2900
    print("  held strip (current read): margin of a level %.4f mA peak on one strip, the same for every n ; as a voltage on an input of 50 ohm: n, margin mV, its power nW, margin over noise sqrt(P / (k T B)) in 70 GHz of one strip for 2660 K (the published mixer alone) and %.0f K (that mixer and an amplifier with 10 dB noise figure) ; strip potential for all arms at bit 1 (mV)" % (D / 2 * F[(46, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"], Tsys))
    for n in (1, 2, 3, 7):
        X = F[(46, n, 0.0, 0.0)]["source_ohm_1THz"]
        I = D / 2 * F[(46, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"]
        v = I * 50 / math.sqrt(1 + (50 / X) ** 2)
        P = (v * 1e-3) ** 2 / 100
        Fs = [math.sqrt(P / (KB * T_ * B)) for T_ in (2660, Tsys)]
        print("     n %d: %.2f mV, %.0f nW ; %.1f and %.1f ; %.1f mV" % (n, v, P * 1e9, *Fs, v / (D / 2) * n * abs(z[1])))
        out.append(dict(tau=tau, n=n, load="50 ohm", margin_mV=v, power_nW=P * 1e9, F_mixer_alone=Fs[0], F_mixer_and_amplifier=Fs[1], strip_potential_mV=v / (D / 2) * n * abs(z[1])))
    print("  power of half a level step into a resistor equal to the strip's reactance ; margin over noise sqrt(P / (k T B)) of one strip for a receiver of 2660 K (the mixer alone, %.2f nW in 70 GHz), %.0f K (mixer with 9.25 dB loss and an amplifier with 10 dB noise figure, %.1f nW), 3e-19 W/Hz (barrier diode at 0.3 THz, %.0f nW):" % (KB * 2660 * B * 1e9, Tsys, KB * Tsys * B * 1e9, 3e-19 * B * 1e9))
    for n in (1, 2, 3, 7):
        X = F[(46, n, 0.0, 0.0)]["source_ohm_1THz"]
        I = D / 2 * F[(46, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"] * 1e-3
        P = I * I * X / 4
        Fs = [math.sqrt(P / v) for v in (KB * 2660 * B, KB * Tsys * B, 3e-19 * B)]
        out.append(dict(tau=tau, n=n, load="matched resistor", power_nW=P * 1e9, F_mixer_alone=Fs[0], F_mixer_and_amplifier=Fs[1], F_barrier=Fs[2]))
        print("     n %d: %.0f nW ; margin over noise %.1f, %.1f and %.1f" % (n, P * 1e9, *Fs))
json.dump(out, open(os.path.join(HERE, "p2_numbers.json"), "w"), indent=1)
print("written %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
