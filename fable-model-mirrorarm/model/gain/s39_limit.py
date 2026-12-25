# -*- coding: utf-8 -*-
"""Second sitting, arithmetic only: how much gain can the pump itself give when the middle of the cell is passive?
A density that swings at twice the bit frequency f by s, the same everywhere in the cell, adds (pi/2) s f per ps to the rate of the bit wave (f in THz; resonant part of the coupling (1/4) d ln h/dt).
A quarter-wave half cell has the length c/(4 f).  The charge for the swing runs through the middle at the speed pi c s.  With the largest allowed speed U:  gain = U y / 2 per ps with y = f/c.
Losses: friction 1/(2 tau) per ps, viscosity a y^2 per ps; a from the passive cells of d2_plan_cells_m3.json (no pump, no contact).   usage: s39_limit.py"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
F0, V0 = 0.247350, 2.3312e6
LEN = {"5/5/5": 136.056 + 85.290 + 136.056, "2/2/2": 109.967 + 68.936 + 109.967}
FREQ = {"5/5/5": 1.007, "2/2/2": 1.014}                              # odd resonance, d0_free.json
d = json.load(open(os.path.join(HERE, "d2_plan_cells_m3.json")))
out, aa = {}, []
for s in LEN:
    rate = next(r["rate"] for r in d if (r["stack"], r["tau_ps"], r["contact"], r["form"], r["p"]) == (s, 0.85, "none", "V", 0.0))
    f, c = FREQ[s], 4 * LEN[s] * 1e-9 * FREQ[s] * 1e12 / V0
    y, visc = f / c, -rate - 1 / 1.70
    aa.append(visc / y ** 2)
    need = -rate / (math.pi / 2 * f)
    out[s] = dict(rate_without_pump=rate, wave_speed=c, viscous_loss_per_ps=visc, a=aa[-1], swing_needed=need, speed_needed=math.pi * c * need)
    print("%s: rate without pump %.3f per ps, wave speed %.4f, viscosity takes %.3f per ps (a = %.4f); needed swing %.3f, needed speed at the middle %.2f" % (s, rate, c, visc, aa[-1], need, math.pi * c * need))
    for U in (0.429, 0.386, 0.36):
        sw, g = U / (math.pi * c), U * y / 2
        out[s]["U%.3f" % U] = dict(swing=sw, gain_per_ps=g, best_rate=rate + g, friction_time_needed_ps=1 / (2 * (g - visc)) if g > visc else None)
        print("    speed limit %.3f: swing %.3f, gain %.3f per ps, best rate %.3f, needed friction time %s ps" % (U, sw, g, rate + g, "%.2f" % (1 / (2 * (g - visc))) if g > visc else "none"))
a = sum(aa) / 2
out["any_stack_and_frequency"] = {}
for U in (0.429, 0.386, 0.36):
    y, g = U / (4 * a), U ** 2 / (16 * a)
    out["any_stack_and_frequency"]["U%.3f" % U] = dict(best_f_over_c=y, gain_minus_viscosity=g, best_rate_085=g - 1 / 1.70, best_rate_040=g - 1.25, friction_time_needed_ps=1 / (2 * g))
    print("any stack, any bit frequency, speed limit %.3f: best f/c %.2f (THz per 2.3312e6 m/s; f = %.2f THz on 5/5/5, %.2f on 2/2/2), best rate %.3f per ps at 0.85 ps, %.3f at 0.40 ps, needed friction time %.2f ps" % (U, y, y * out["5/5/5"]["wave_speed"], y * out["2/2/2"]["wave_speed"], g - 1 / 1.70, g - 1.25, 1 / (2 * g)))
print("an end that keeps the density adds about 4 u/c per period, the swing of the density (pi/2) s = u/(2 c): the end is 8 times more effective per speed of the flow")
json.dump(out, open(os.path.join(HERE, "s39_limit.json"), "w"), indent=1)
