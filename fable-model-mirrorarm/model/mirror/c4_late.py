# -*- coding: utf-8 -*-
"""C4: where does the first growing wave appear with 150 ohm um under graphene's law? count of growing waves on a fine row of drifts (lane C)"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw
from par import *            # noqa
np.seterr(all="ignore")
W4 = 2 * math.pi * F0 * 4.0
re, im = np.linspace(1e-6, 3.0, 200), np.linspace(-0.02, W4, 500)
path = np.concatenate([re + 1j * im[0], 3.0 + 1j * im[1:], re[::-1][1:] + 1j * W4, 1e-6 + 1j * im[::-1][1:]])


def count(fric, R, sig, J):
    try:
        D = dlaw.Drift("dirac", J, sig, fric, dx=0.0016)
    except (TypeError, ValueError, OverflowError, ZeroDivisionError):
        return None, None
    if not isinstance(D.umax, float) or D.umax / dlaw.VFM > 0.985:
        return None, None
    f = D.shoot(path, R / ZU)[0][0]
    return int(round(np.angle(f[1:] / f[:-1]).sum() / (2 * math.pi))), D.umax / dlaw.VFM


out = []
for fric, R, sig, lo, hi in (("p", 150.0, 0.0, 0.36, 0.39), ("p", 150.0, -0.2, 0.30, 0.33), ("v", 150.0, 0.0, 0.33, 0.36), ("v", 150.0, -0.2, 0.27, 0.30)):
    for _ in range(5):
        mid = 0.5 * (lo + hi)
        n, u = count(fric, R, sig, mid)
        if n:
            hi = mid
        else:
            lo = mid
    n, u = count(fric, R, sig, hi)
    out.append(dict(law="dirac", friction=fric, R=R, level=sig, first_growing_wave_between=[lo, hi], over_vF=[lo / dlaw.VFM, hi / dlaw.VFM], largest_rest_speed_over_vF=u, waves_there=n))
    print("graphene, friction %s, R %g, level %+.1f: first growing wave between the drifts %.4f and %.4f (%.3f to %.3f vF; fastest rest speed there %s vF), number %s" % (fric, R, sig, lo, hi, lo / dlaw.VFM, hi / dlaw.VFM, "%.3f" % u if u else "-", n), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "c4_late.json"), "w"), indent=1)
