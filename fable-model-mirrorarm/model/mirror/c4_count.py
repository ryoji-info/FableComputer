# -*- coding: utf-8 -*-
"""C4, second sitting: is there any growing wave at all where c4_run2/3 found no threshold?  Number of zeros of q'(L) of the free wave in the region 0 < growth < 3, 0 to 4 THz (argument principle; the function has no poles) (lane C).
usage: c4_count.py <out.json>"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw
from par import *            # noqa
np.seterr(all="ignore")
W4 = 2 * math.pi * F0 * 4.0
n1, n2 = 240, 600
re = np.linspace(1e-6, 3.0, n1)
im = np.linspace(-0.02, W4, n2)
path = np.concatenate([re + 1j * im[0], 3.0 + 1j * im[1:], re[::-1][1:] + 1j * W4, 1e-6 + 1j * im[::-1][1:]])
out, t0 = [], time.time()
for law, fric in (("gal", "p"), ("dirac", "p"), ("dirac", "v")):
    for R in (0.0, 57.2, 150.0):
        for sig in (0.0, -0.2, 0.4):
            r = []
            for J in (0.05975, 0.09, 0.12, 0.15, 0.18, 0.21, 0.24, 0.27, 0.30, 0.33, 0.36, 0.39, 0.41):
                try:
                    D = dlaw.Drift(law, J, sig, fric, dx=0.0016)
                    if not (isinstance(D.umax, float) and D.umax / dlaw.VFM < 0.97):
                        break
                except (TypeError, ValueError, OverflowError, ZeroDivisionError):
                    break
                f = D.shoot(path, R / ZU)[0][0]
                a = np.angle(f[1:] / f[:-1])
                r.append((J, D.umax / dlaw.VFM, int(round(a.sum() / (2 * math.pi))), float(np.abs(a).max()), bool(np.isfinite(f).all())))
            out.append(dict(law=law, friction=fric, R=R, level=sig, columns=["drift", "largest rest speed over vF", "growing waves", "largest phase step on the path", "finite"], rows=r))
            print("%-5s %s R %5.1f level %+.1f: growing waves at the drifts %s (phase step at most %.2f)" % (law, fric, R, sig, " ".join("%.3f:%d" % (v[0], v[2]) for v in r), max(v[3] for v in r)), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(sys.argv[1], "w"), indent=1)
print("%.0f s" % (time.time() - t0))
