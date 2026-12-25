# -*- coding: utf-8 -*-
"""C4: gains with 150 ohm um under graphene's law, friction p, at 0.7 of the drift at which the first growing wave appears there (c4_late.json), three levels (lane C)"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw, lin
from par import *            # noqa
H = os.path.dirname(os.path.abspath(__file__))
late = json.load(open(os.path.join(H, "c4_late.json")))
th = {(r["friction"], r["level"]): 0.5 * sum(r["first_growing_wave_between"]) for r in late}
out = []
for fric in ("p", "v"):
    for sig in (0.0, -0.2, 0.4):
        for tag, J in (("0.7 of the threshold at level 0", 0.7 * th[(fric, 0.0)]), ("0.7 of this level's own threshold", 0.7 * th[(fric, sig)] if (fric, sig) in th else None)):
            if J is None:
                continue
            c = lin.Half(sig, 0.0, clock=dict(T=1.0), form="P", half_top=False)
            still = abs(complex(c.answer(np.array([1j * W0]), "contact", 150 / ZU, "dens")["y"][0]))
            D = dlaw.Drift("dirac", J, sig, fric, dx=0.0008)
            y = abs(complex(D.answer(np.array([1j * W0]), 150 / ZU)[0]))
            out.append(dict(friction=fric, level=sig, point=tag, J=J, gain_dB=20 * math.log10(y / still), answer=y, largest_rest_speed_over_vF=D.umax / dlaw.VFM))
            print("graphene, friction %s, 150 ohm um, level %+.1f, %s: J %.4f, gain %+.2f dB, fastest rest speed %.3f vF" % (fric, sig, tag, J, out[-1]["gain_dB"], out[-1]["largest_rest_speed_over_vF"]))
json.dump(out, open(os.path.join(H, "c4_fill.json"), "w"), indent=1)
