# -*- coding: utf-8 -*-
"""P2 / P4 (physics check of round 3): the strip's own metal as a line across n arms that lie side by side.  Arithmetic.
The strip is long (n x 0.686 um) and thin (46 nm).  Its series resistance r per um and its capacitance c per um make a line with losses; the charge that each arm puts on it has to run to the tap.
Line equations, open ends, tap at the middle or at one end, load C_L at the tap.  Weight of an arm at place y in the tap's voltage (reciprocity): cosh(g (h - |y|)) for a tap at the middle of a strip of length 2 h, g = sqrt(i w r c).
c: source capacitance of the strip over the arm as to be built, 0.186 fF per 0.686 um (p2_field.out; the sheet's charge given), upper limit 0.402 fF per um (the sheet held).
r: metal of 46 nm width and thickness t, resistivity rho = 5e-8 ohm m (narrow lines; bulk gold 2.2e-8 at 293 K), and a wide head on the strip (T shape) as smaller values.
An arm's weight matters only through its step between the bits: the level is the sum of w_i b_i D, and the constant part sum of w_i P0 is taken into the thresholds.  So the error of a level is the spread of Re(w_i e^(-i a)), a = phase of the mean weight.
Printed: p2_line.out ; written: p2_line.json"""
import cmath
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = 0.686
w = 2 * math.pi * 1e12
out = []


def weights(n, r, c, tap, CL, nn=None):
    """complex weights of the n arms (1 = ideal strip without resistance, same load) and the source's series resistance seen at the tap"""
    Ltot, nn = n * W, nn or 200 * n
    g = cmath.sqrt(1j * w * r * c * 1e-15)                                   # 1/um ; r ohm/um, c fF/um
    ys = [(i + 0.5) / nn * Ltot for i in range(nn)]
    if tap == "middle":
        h, y0 = Ltot / 2, Ltot / 2
        Yl = 2 * cmath.tanh(g * h) * g / r                                    # admittance of the two open halves
        k = [cmath.cosh(g * (h - abs(y - y0))) / cmath.cosh(g * h) for y in ys]
    else:
        h = Ltot
        Yl = cmath.tanh(g * h) * g / r
        k = [cmath.cosh(g * (h - y)) / cmath.cosh(g * h) for y in ys]
    YL = 1j * w * CL * 1e-15
    y_id = 1j * w * c * 1e-15 * Ltot + YL
    ws = [0j] * n
    for y, v in zip(ys, k):
        ws[min(int(y / W), n - 1)] += v / (nn / n)
    return [v * y_id / (Yl + YL) for v in ws], (1 / Yl).real


print("resistance of a strip 46 nm wide: " + ", ".join("%.0f nm thick %.0f ohm/um" % (t, 5e-8 / (46e-9 * t * 1e-9) * 1e-6) for t in (10, 20, 50, 100)) + " (resistivity 5e-8 ohm m)")
print("tap, load, n | r ohm/um : mean weight, its phase | phase of the arms' weights, lowest and highest (deg) | weights along the read's axis relative to their mean, lowest and highest | worst error of a level, in margins | noise of the strip's own resistance, mV rms in 70 GHz at 353 K without load")
for c, cn in ((0.186 / W, "c = 0.271 fF/um"), (0.402, "c = 0.402 fF/um (upper limit)")):
    print(cn)
    for tap in ("middle", "end"):
        for CL in (0.0, 0.5):
            for n in (1, 2, 3, 7):
                s = "  %-6s %.1f fF n %d |" % (tap, CL, n)
                for r in (54.0, 22.0, 5.0, 1.0):
                    ws, rs = weights(n, r, c, tap, CL)
                    m = sum(ws) / n
                    a = cmath.phase(m)
                    al = [(v * cmath.exp(-1j * a)).real / abs(m) for v in ws]
                    # worst pattern: thresholds are set at the middle between the levels of the mean weight ; error of a level = sum over the arms at bit 1 of (al - 1) steps = 2 (al - 1) margins, plus nothing for the arms at bit 0
                    dev = sorted(v - 1 for v in al)
                    worst = 2 * max(abs(sum(v for v in dev if v > 0)), abs(sum(v for v in dev if v < 0)))
                    ph = [math.degrees(cmath.phase(v)) for v in ws]
                    nz = math.sqrt(4 * 1.380649e-23 * 353 * rs * 70e9) * 1e3
                    e = dict(c=c, tap=tap, load_fF=CL, n=n, r_ohm_per_um=r, mean_weight=abs(m), mean_phase_deg=math.degrees(a), phase_deg=[min(ph), max(ph)], along=[min(al), max(al)], worst_level_error_in_margins=worst, series_resistance_ohm=rs, noise_mV=nz)
                    out.append(e)
                    s += " %.0f: %.3f, %6.1f | %6.1f %6.1f | %.3f %.3f | %.3f | %.2f ||" % (r, abs(m), math.degrees(a), min(ph), max(ph), min(al), max(al), worst, nz)
                print(s)
json.dump(out, open(os.path.join(HERE, "p2_line.json"), "w"), indent=1)
print("written %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
