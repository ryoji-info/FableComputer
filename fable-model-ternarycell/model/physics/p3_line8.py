# -*- coding: utf-8 -*-
"""p3_line8.py (lane physics, Part VIII): the strip of a row of K cells (2 K arms) as a line at 1 THz.  ARITHMETIC on the field calculation (p3_field8.json).
Part VII's p2_line.py did this for up to seven arms with the metal's resistance alone; here 2 to 64 arms, with the line's inductance.
Line: series r + i w l per um, shunt i w c per um (c: source capacitance of the arms under the strip and of the spaces, per um), open ends, tap (reader) at the middle or at one end, load C_L at the tap.
Weight of a place y in the tap's voltage or in the current into a held tap (reciprocity): cosh(g (h - |y|)) / cosh(g h), g = sqrt((r + i w l) i w c).
Exact count = every cell has the same weight.  Row of the weights w_j (complex, mean over the cell's 2 arms, divided by the row's mean):
   as it is      : along = Re(w_j e^(-i a)), a = phase of the mean
   phases set    : each clock line's phase is set so that all w_j have the same phase (one setting per column, the same for all rows): along = |w_j|
   error of a count for random weights and signs: rms = sqrt(2/3 sum (along_j / mean - 1)^2) steps ; worst count K: 0 by the setting of the scale.
   mean weight   : for a tap that is held at a fixed voltage (current read) |mean of the weights| against an ideal strip ; for an open tap (voltage read) the mean is 1 whatever the line is, because the charge is kept.  The errors of a count are the same for both.
Strips: "plain" 46 nm x 20 nm, 54 ohm/um (Part VII: 5e-8 ohm m) ; "head A" 200 x 100 nm, 2.0 ohm/um ; "head B" 300 x 150 nm, 0.9 ohm/um (4e-8 ohm m: assumed for metal lines this wide, between bulk gold 2.2e-8 and Part VII's 5e-8 for 46 nm) ; inductance 0.25 pH/um (return in the back gate about 70 nm below: mu0 h/w with the edges, estimate) or 0.5 pH/um (return about 1 um away, estimate).
written: p3_line8.json ; printed: p3_line8.out"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "p3_field8.json")))
w = 2 * math.pi * 1e12
W, GAP = 0.686, 0.2
cs, cg = F["arm_source_fF"], F["space_200nm_fF"]
hA, hB = F["strip_with_head"][0], F["strip_with_head"][1]
PITCH = 2 * (W + GAP)                                                          # um per cell
STRIPS = [("plain, 46 x 20 nm", 54.0, (cs + cg) / (W + GAP), 0.4), ("head A, 200 x 100 nm", hA["ohm_per_um_at_4e8"], (hA["source_fF_per_arm"] + 0.2 * (hA["extra_fF_per_um"] + cg / 0.2)) / (W + GAP), 0.25),
          ("head B, 300 x 150 nm", hB["ohm_per_um_at_4e8"], (hB["source_fF_per_arm"] + 0.2 * (hB["extra_fF_per_um"] + cg / 0.2)) / (W + GAP), 0.25), ("head B, return 1 um away", hB["ohm_per_um_at_4e8"], (hB["source_fF_per_arm"] + 0.2 * (hB["extra_fF_per_um"] + cg / 0.2)) / (W + GAP), 0.5)]


def weights(K, r, c, l, tap, CL=0.0):
    z, y = r + 1j * w * l * 1e-12, 1j * w * c * 1e-15
    g, Zc = np.sqrt(z * y), np.sqrt(z / y)
    L = K * PITCH - GAP
    n = 40
    pos = np.array([[j * PITCH + (a * (W + GAP)) + (q + 0.5) / n * W for a in (0, 1) for q in range(n)] for j in range(K)])
    if tap == "middle":
        h, d = L / 2, np.abs(pos - L / 2)
        Yl = 2 * np.tanh(g * h) / Zc
    else:
        h, d = L, pos
        Yl = np.tanh(g * h) / Zc
    v = np.cosh(g * (h - d)) / np.cosh(g * h)
    YL = 1j * w * CL * 1e-15
    ideal = 1j * w * c * 1e-15 * L + YL
    return v.mean(1) * ideal / (Yl + YL), v.mean(1), g, Zc


out = []
print("strip, tap | propagation per um | K: length um ; loss of the mean weight ; phase from cell to cell (largest difference, deg) ; size |w| smallest and largest ; rms error of a count, steps: as it is, phases set")
for nm, r, c, l in STRIPS:
    for tap in ("middle", "end"):
        g = weights(1, r, c, l, tap)[2]
        print("%s (%.1f ohm/um, %.2f fF/um, %.2f pH/um), tap at the %s: attenuation %.3f, phase %.3f rad per um (a quarter wave is %.0f um)" % (nm, r, c, l, tap, g.real, g.imag, math.pi / 2 / g.imag))
        for K in (1, 2, 4, 8, 16, 32):
            _, v, _, _ = weights(K, r, c, l, tap)
            m = v.mean()
            wj = v / m
            ph = np.degrees(np.angle(v / v[len(v) // 2 if tap == "middle" else 0]))
            al = wj.real
            sz = np.abs(v) / np.abs(v).mean()
            e1 = math.sqrt(2 / 3 * ((al - 1) ** 2).sum())
            e2 = math.sqrt(2 / 3 * ((sz - 1) ** 2).sum())
            e = dict(strip=nm, tap=tap, K=K, length_um=K * PITCH - GAP, mean_weight=abs(m), mean_weight_phases_set=float(np.abs(v).mean()), largest_phase_difference_deg=float(ph.max() - ph.min()), size=[float(sz.min()), float(sz.max())], rms_error_as_it_is_steps=e1, rms_error_phases_set_steps=e2, r=r, c=c, l=l)
            out.append(e)
            print("    K %2d %5.1f um: mean weight %.3f (phases set %.3f) ; %5.1f deg ; %.3f to %.3f ; error %.3f, %.3f steps" % (K, e["length_um"], abs(m), e["mean_weight_phases_set"], e["largest_phase_difference_deg"], sz.min(), sz.max(), e1, e2))
print("\nlargest K with an rms error below 0.057 steps (0.85 ps) and 0.080 steps (0.40 ps), the thermal noise of a row of 16 (lane design), as it is | phases set:")
lim = []
for nm, r, c, l in STRIPS:
    for tap in ("middle", "end"):
        q = {}
        for key, ph in (("as_it_is", False), ("phases_set", True)):
            for L_ in (0.057, 0.080):
                k = 0
                for K in range(1, 65):
                    v = weights(K, r, c, l, tap)[1]
                    x = np.abs(v) / np.abs(v).mean() if ph else (v / v.mean()).real
                    # the thermal noise of a row grows as the root of K ; limit scaled from K = 16
                    if math.sqrt(2 / 3 * ((x - 1) ** 2).sum()) <= L_ * math.sqrt(K / 16):
                        k = K
                    else:
                        break
                q["%s_%.3f" % (key, L_)] = k
        lim.append(dict(strip=nm, tap=tap, **q))
        print("   %-26s tap at the %-6s: %s" % (nm, tap, "  ".join("%s %d" % (a, b) for a, b in q.items())))
json.dump(dict(rows=out, largest_K=lim, pitch_um=PITCH), open(os.path.join(HERE, "p3_line8.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
