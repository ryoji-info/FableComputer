# -*- coding: utf-8 -*-
"""C4, second sitting: thresholds and small-signal gains of Part VI's quarter cell under the model's drift law and under graphene's (linear, dlaw.py), ideal source end and 150 ohm um, three levels (lane C).
usage: c4_run.py <out.json> [dx]"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw, lin
from par import *            # noqa

dx = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0008
JB = 0.05975
s1 = np.array([1j * W0])
FS = np.linspace(0.70, 1.30, 61)
t0, out = time.time(), []
dB = lambda a, b: 20 * math.log10(a / b)


def peak(law, J, sig, fric, Zs):
    """largest answer over the frequency 0.70 to 1.30 THz at a fixed clock amplitude"""
    y = np.abs(dlaw.Drift(law, J, sig, fric, dx=dx).answer(1j * W0 * FS, Zs))
    i = int(np.argmax(y))
    return float(y[i]), float(FS[i])


for law, fric in (("gal", "p"), ("dirac", "p"), ("dirac", "v")):
    for R in (0.0, 150.0):
        for sig in (0.0, -0.2, 0.4):
            Zs = R / ZU
            c = lin.Half(sig, 0.0, clock=dict(T=1.0), form="P", half_top=False)
            still = {f: complex(c.answer(s1, "contact", Zs, f)["y"][0]) for f in ("dens", "pres")}
            th, hist = dlaw.threshold(law, sig, fric, Zs, dx=dx)
            r = dict(law=law, friction=fric, R_ohm_um=R, level=sig, still_density_form=abs(still["dens"]), still_pressure_form=abs(still["pres"]), threshold=th, threshold_over_vF=None if th is None else th / dlaw.VFM,
                     largest_rest_speed_at_threshold_over_vF=hist[-1][3], threshold_frequency_THz=hist[-1][2], walk=[[float(v) for v in h] for h in hist])
            for tag, J in (("bias 0.05975", JB), ("0.7 of its own threshold", None if th is None else 0.7 * th)):
                if J is None:
                    r[tag] = None
                    continue
                y = complex(dlaw.Drift(law, J, sig, fric, dx=dx).answer(s1, Zs)[0])
                p = peak(law, J, sig, fric, Zs)
                r[tag] = dict(J=J, J_over_vF=J / dlaw.VFM, answer=abs(y), phase_deg=math.degrees(math.atan2(y.imag, y.real)), gain_dB=dB(abs(y), abs(still["dens"])), gain_dB_over_pressure_form=dB(abs(y), abs(still["pres"])), largest_answer_over_frequency=p[0], at_THz=p[1])
            out.append(r)
            b, g = r["bias 0.05975"], r["0.7 of its own threshold"]
            print("%-5s %s R %5.1f level %+.1f: threshold %s (%s vF, fastest rest speed %.3f vF, %.3f THz) | still %.4f (%.4f) | bias: answer %.4f gain %.2f dB (peak %.3f at %.2f THz) | 0.7 th: %s   %.0f s" % (
                law, fric, R, sig, "none" if th is None else "%.5f" % th, "-" if th is None else "%.4f" % (th / dlaw.VFM), hist[-1][3], hist[-1][2], abs(still["dens"]), abs(still["pres"]), b["answer"], b["gain_dB"], b["largest_answer_over_frequency"], b["at_THz"],
                "-" if g is None else "J %.5f answer %.4f gain %.2f dB (peak %.3f at %.2f THz)" % (g["J"], g["answer"], g["gain_dB"], g["largest_answer_over_frequency"], g["at_THz"]), time.time() - t0), flush=True)
            json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), dx=dx, rows=out), open(sys.argv[1], "w"), indent=1)
