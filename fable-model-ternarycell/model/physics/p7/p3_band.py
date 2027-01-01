# -*- coding: utf-8 -*-
"""P3 (physics check of round 3): the model reads one period of the wave (the last before 10.6 ps).  A mixer with a finite bandwidth B behind it averages over about 1/(2 pi B): its output at the end of the read is
      Y_B = sum over the periods k of w_k y_k ,   w_k ~ exp(-(t_end - t_k)/T_B) (one pole, T_B = 1/(2 pi B)), the wave before the slot's clock counted as zero.
How large is the step between the bits then, how far does its direction turn, and how much of the slot before is still in the reader when the next slot is read?  Hot arms, own heat (stored runs, wave by period).
The amplifier's noise for the same bandwidth: 50 ohm, noise figure 10 dB, 290 K (round 2, Q6).
usage: python p3_band.py      printed: p3_band.out ; written: p3_band.json"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
deg = lambda z: float(np.degrees(np.angle(z)))
out = []
for f, key, nm in (("lev_076_85_p1", "Y", "A85, 0.85 ps, wall read"), ("runs_a85s_076_85_p1", "S", "A85S, 0.85 ps, strip read"), ("lev_076_40_p1", "Y", "A85, 0.40 ps, wall read"), ("runs_a85s_076_40_p1", "S", "A85S, 0.40 ps, strip read")):
    r = json.load(open(os.path.join(HERE, f + ".json")))
    for tc in (2.5,):
        q = {v["lam"]: np.array([complex(*z) for z in v[key]]) for v in r["rows"] if abs(v["tc"] - tc) < 1e-9}
        p0, p1 = q[0.0], q[1.0]
        n = len(p0)
        t = np.array(r["t_end"]) - 0.5                                        # middle of each period, ps
        D = p1 - p0
        print("=== %s, cooling %.1f ps, lengths x %.2f" % (nm, tc, r["s"]))
        print("   step between the bits by period: size " + " ".join("%.3f" % abs(v) for v in D) + " ; direction " + " ".join("%.0f" % deg(v) for v in D))
        for B in (35.0, 70.0, 100.0, 150.0, 240.0, 1000.0):
            TB = 1e3 / (2 * math.pi * B)                                      # ps
            e1 = np.exp(-(r["t_end"][-1] - np.array(r["t_end"])) / TB)
            w = e1 * (1 - math.exp(-1.0 / TB))
            a0, a1 = (w * p0).sum(), (w * p1).sum()
            d = a1 - a0
            th = np.angle(d)
            noise = math.sqrt(4 * 1.380649e-23 * 290 * 50 * 10 * B * 1e9) * 1e3
            mem = math.exp(-14.49 / TB)
            e = dict(run=f, read=nm, tc=tc, bandwidth_GHz=B, time_constant_ps=TB, step=abs(d), step_over_last_period=abs(d) / abs(D[-1]), direction_minus_last_period_deg=deg(d / D[-1]), common_across=float(((a0 + a1) / 2 * np.exp(-1j * th)).imag), rest_of_the_slot_before=mem, amplifier_noise_mV=noise)
            out.append(e)
            print("   %4.0f GHz (time constant %.2f ps): step %.4f = %.3f of the last period's, turned by %+.1f deg ; common part across the axis %.3f ; left of the slot before %.1e ; amplifier noise %.2f mV" % (B, TB, abs(d), abs(d) / abs(D[-1]), deg(d / D[-1]), e["common_across"], mem, noise))
json.dump(out, open(os.path.join(HERE, "p3_band.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
