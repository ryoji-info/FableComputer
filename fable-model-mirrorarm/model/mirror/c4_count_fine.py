import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw
from par import *
np.seterr(all="ignore")
W4 = 2 * math.pi * F0 * 4.0
re, im = np.linspace(1e-6, 3.0, 240), np.linspace(-0.02, W4, 600)
path = np.concatenate([re + 1j * im[0], 3.0 + 1j * im[1:], re[::-1][1:] + 1j * W4, 1e-6 + 1j * im[::-1][1:]])
for law, fric in (("gal", "p"), ("dirac", "p"), ("dirac", "v")):
    for R in (0.0, 57.2, 150.0):
        D = dlaw.Drift(law, 0.05975, 0.4, fric, dx=0.0006)
        f = D.shoot(path, R / ZU)[0][0]
        a = np.angle(f[1:] / f[:-1])
        print("level +0.4 drift 0.05975, finer step 0.0006:", law, fric, R, "growing waves", int(round(a.sum() / (2 * math.pi))), "phase step at most %.2f" % np.abs(a).max())
