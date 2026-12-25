# -*- coding: utf-8 -*-
"""Claim 3 (second sitting): the row of arms as a chain of my own measured numbers: answer X(lambda) of the arm (c3_graded_N48.json, 11 levels, straight cubic interpolation), Gaussian read noise 1/F, stage noise s/F.
All in units of M around the middle of the bits.   lambda' = 0.5 +- g (X(lambda) + noise + stage noise)/2, cut to 0 ... 1.
usage: s2_chain.py [F at 0.85 ps] [F at 0.40 ps] [slots]"""
import json
import math
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
F85, F40 = float(sys.argv[1]) if len(sys.argv) > 1 else 54.0, float(sys.argv[2]) if len(sys.argv) > 2 else 35.0
NS = int(sys.argv[3]) if len(sys.argv) > 3 else 400000
data = json.load(open(os.path.join(HERE, "c3_graded_N48.json")))
rng = np.random.default_rng(5)
out = {}


def row(X, F, g, s, kind, arms, n, mid=0.0):
    """share of wrong bits at the read of the last arm, and the mean distance on the right side"""
    want = rng.integers(0, 2, n).astype(bool)
    lam = want.astype(float)
    for a in range(arms):
        x = X(lam) + rng.standard_normal(n) / F
        d = np.where(want, x, -x)
        if a < arms - 1:
            y = x - (mid if kind == "centre" else 0.0) + s * rng.standard_normal(n) / F
            sg = -1.0 if kind == "not" else 1.0
            lam = np.clip(0.5 + sg * g * y / 2, 0, 1)
            if kind == "not":
                want = ~want
    return float((d <= 0).mean()), float(d.mean())


for q, F, name in ((data[0], F85, "0.85 ps, clock 0.185"), (data[1], F40, "0.40 ps, clock 0.255")):
    l = np.linspace(0, 1, 11)
    X = PchipInterpolator(l, 2 * np.array(q["along"]) - 1)
    mid = float(X(0.5))
    print("%s: X(0.5) = %+.3f, slope at 0.5 %.3f, F %.1f; %d slots per case" % (name, mid, float(X(0.5, 1)) / 2, F, NS))
    # endless row without noise: a bit stays if the map has a fixed point on its side
    gg = np.arange(0.5, 1.301, 0.005)
    def stays(g, kind):
        lam = np.array([1.0, 0.0])
        sg = np.array([1.0, -1.0])
        for a in range(4000):
            x = X(lam) - (mid if kind == "centre" else 0.0)
            lam = np.clip(0.5 + (-1.0 if kind == "not" else 1.0) * g * x / 2, 0, 1)
            if kind == "not":
                sg = -sg
        return bool(((X(lam)) * sg > 0.02).all())
    end = {k: next((float(g) for g in gg if stays(g, k)), None) for k in ("plain", "not", "centre")}
    print("   endless row without noise, smallest g: plain %s, NOT %s, centred %s" % (end["plain"], end["not"], end["centre"]))
    res = dict(endless=end)
    for arms in (8, 64):
        for kind in ("plain", "not", "centre"):
            line = []
            for s in (0, 1, 3, 5):
                best = None
                for g in np.arange(0.55, 1.51, 0.05):
                    e, d = row(X, F, g, s, kind, arms, NS if arms == 8 else NS // 4, mid)
                    if e * 1024 < 0.5:
                        best = float(g)
                        break
                line.append(best)
            res["%d arms %s" % (arms, kind)] = line
            print("   %2d arms, %-6s: smallest g (steps of 0.05) with less than half a wrong bit in 1,024 slots at the end, stage noise 0 / 1 / 3 / 5 read noises: %s" % (arms, kind, " / ".join("%.2f" % v if v else "none to 1.5" for v in line)), flush=True)
    for g in (1.0, 1.2, 1.5, 3.0):
        big = 0
        for s in range(1, 25):
            e, d = row(X, F, g, s, "plain", 8, NS, mid)
            if e * 1024 < 0.5:
                big = s
            else:
                break
        res["largest stage noise, 8 arms plain, g %g" % g] = big
        print("   8 arms, plain, g %.1f: largest stage noise %d read noises (%.3f M)" % (g, big, big / F), flush=True)
    for g, s, kind in ((0.80, 0, "plain"), (0.80, 1, "plain"), (0.85, 1, "plain"), (0.90, 3, "plain"), (1.0, 5, "plain"), (1.5, 9, "plain"), (0.60, 1, "not"), (0.65, 1, "not"), (0.70, 1, "not"), (0.80, 3, "not"), (0.75, 1, "not"), (0.70, 1, "centre")):
        e = [row(X, F, g, s, kind, a, NS, mid) for a in (1, 2, 4, 8)]
        res["%g:%g:%s" % (g, s, kind)] = dict(wrong_in_1024=e[-1][0] * 1024, distance=[v[1] for v in e])
        print("   g %.2f, stage noise %d, %-6s: %.3g wrong bits expected in 1,024 slots; mean distance after arms 1, 2, 4, 8: %s" % (g, s, kind, e[-1][0] * 1024, ", ".join("%.2f" % v[1] for v in e)))
    out[name] = res
json.dump(out, open(os.path.join(HERE, "s2_chain.json"), "w"), indent=1)
