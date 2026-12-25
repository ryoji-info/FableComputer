# -*- coding: utf-8 -*-
"""C4, second sitting: thresholds and small-signal gains of Part VI's quarter cell under the model's drift law and under graphene's (linear, dlaw.py), ideal source end and 150 ohm um, three levels (lane C).
The free wave is followed from a small drift upwards (the search in dlaw.threshold starts at 0.1 with a fixed guess and lost the wave at the level +0.40).
usage: c4_run3.py <out.json> <dx> <R,R,...> <gal-p,dirac-p,dirac-v>
(copy of c4_run2.py, which stopped when the rest speed passed the Fermi velocity at a trial drift; here such a drift counts as beyond the ceiling)"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw, lin
from par import *            # noqa

dx = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0008
RS = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.0, 150.0]
JB, TOP = 0.05975, 0.97
s1 = np.array([1j * W0])
FS = np.linspace(0.60, 1.40, 81)
t0, out = time.time(), []
dB = lambda a, b: 20 * math.log10(a / b)
np.seterr(all="ignore")
LAWS = [tuple(v.split("-")) for v in sys.argv[4].split(",")]


def make(law, J, sig, fric):
    """rest state and coefficients; None beyond the ceiling"""
    try:
        D = dlaw.Drift(law, J, sig, fric, dx=dx)
    except (TypeError, ValueError, OverflowError, ZeroDivisionError):
        return None
    return D if isinstance(D.umax, float) and np.isfinite(D.umax) and D.umax / dlaw.VFM <= TOP else None


def free(D, Zs, s0, lim=0.05):
    """free wave next to s0 (zero of the current at x = L); None if the search leaves the neighbourhood"""
    f = lambda s: complex(D.shoot(s, Zs)[0][0][0])
    a, b = s0, s0 + complex(0.002, 0.003)
    fa, fb = f(a), f(b)
    for _ in range(60):
        if not (np.isfinite(fa) and np.isfinite(fb)) or fa == fb:
            return None
        c = b - fb * (b - a) / (fb - fa)
        if abs(c - b) > lim:
            c = b + lim * (c - b) / abs(c - b)
        a, fa, b = b, fb, c
        if abs(b - a) < 1e-10 * abs(b):
            return b
        fb = f(b)
    return None


def start(law, sig, fric, Zs, J):
    """first guess from the answer over the frequency at a small drift"""
    D = dlaw.Drift(law, J, sig, fric, dx=dx)
    w = 2 * math.pi * F0 * np.linspace(0.3, 2.0, 341)
    y = np.abs(D.answer(1j * w, Zs))
    i = int(np.argmax(y))
    half = w[y > y[i] / math.sqrt(2)]
    g = 0.5 * (half[(half > w[i] - 1.0) & (half < w[i] + 1.0)].max() - half[(half > w[i] - 1.0) & (half < w[i] + 1.0)].min())
    return free(D, Zs, complex(-g, w[i]), 0.1)


def follow(law, sig, fric, Zs):
    """growth against the drift, and its zero"""
    J = 0.04
    s = start(law, sig, fric, Zs, J)
    walk, step, old = [], 0.01, None
    if s is None:
        return None, walk, "free wave not found at the start"
    D = dlaw.Drift(law, J, sig, fric, dx=dx)
    walk.append((J, s.real, s.imag / (2 * math.pi * F0), D.umax / dlaw.VFM))
    while True:
        Jn = J + step
        D = make(law, Jn, sig, fric)
        if D is None:
            if step > 0.0012:
                step /= 2
                continue
            return None, walk, "none up to a rest speed of %.3f vF" % walk[-1][3]
        g = s if old is None else s + (s - old[1]) * step / (J - old[0])
        sn = free(D, Zs, g)
        if sn is None:
            if step > 0.0012:
                step /= 2
                continue
            return None, walk, "free wave lost at J %.4f" % Jn
        old, J, s = (J, s), Jn, sn
        walk.append((J, s.real, s.imag / (2 * math.pi * F0), D.umax / dlaw.VFM))
        if s.real > 0:
            break
    a, ga, b, gb, sb = old[0], old[1].real, J, s.real, s
    for _ in range(30):
        c = b - gb * (b - a) / (gb - ga)
        D = dlaw.Drift(law, c, sig, fric, dx=dx)
        sn = free(D, Zs, sb)
        a, ga, b, gb, sb = b, gb, c, sn.real, sn
        if abs(gb) < 1e-9:
            break
    walk.append((b, gb, sb.imag / (2 * math.pi * F0), D.umax / dlaw.VFM))
    return b, walk, "found"


def at(law, J, sig, fric, Zs, still):
    D = dlaw.Drift(law, J, sig, fric, dx=dx)
    y = complex(D.answer(s1, Zs)[0])
    p = np.abs(D.answer(1j * W0 * FS, Zs))
    i = int(np.argmax(p))
    return dict(J=J, J_over_vF=J / dlaw.VFM, answer=abs(y), phase_deg=math.degrees(math.atan2(y.imag, y.real)), gain_dB=dB(abs(y), abs(still["dens"])), gain_dB_over_pressure_form=dB(abs(y), abs(still["pres"])),
                largest_answer_over_frequency=float(p[i]), at_THz=float(FS[i]), largest_rest_speed_over_vF=D.umax / dlaw.VFM)


for law, fric in LAWS:
    ideal0 = None
    for R in RS:
        th0 = None
        for sig in (0.0, -0.2, 0.4):
            Zs = R / ZU
            c = lin.Half(sig, 0.0, clock=dict(T=1.0), form="P", half_top=False)
            still = {f: complex(c.answer(s1, "contact", Zs, f)["y"][0]) for f in ("dens", "pres")}
            th, walk, how = follow(law, sig, fric, Zs)
            if sig == 0.0:
                th0 = th
                if R == 0:
                    ideal0 = th
            r = dict(law=law, friction=fric, R_ohm_um=R, level=sig, still_density_form=abs(still["dens"]), still_pressure_form=abs(still["pres"]), threshold=th, threshold_over_vF=None if th is None else th / dlaw.VFM, how=how,
                     largest_rest_speed_at_the_end_of_the_walk_over_vF=walk[-1][3] if walk else None, frequency_there_THz=walk[-1][2] if walk else None, growth_there=walk[-1][1] if walk else None, walk=walk)
            pts = [("bias 0.05975", JB)]
            if th is not None:
                pts.append(("0.7 of this level's own threshold", 0.7 * th))
            if th0 is not None:
                pts.append(("0.7 of the threshold at level 0", 0.7 * th0))
            if R > 0 and ideal0 is not None:
                pts.append(("0.7 of the threshold with the ideal end, level 0", 0.7 * ideal0))
            pts = [(t, J) for t, J in pts if make(law, J, sig, fric) is not None]
            for tag, J in pts:
                r[tag] = at(law, J, sig, fric, Zs, still)
            out.append(r)
            print("%-5s %s R %5.1f level %+.1f: threshold %s (%s vF; %s; end of the walk: fastest rest speed %.3f vF, %.3f THz, growth %+.4f) | still %.4f (%.4f)   %.0f s" % (
                law, fric, R, sig, "none" if th is None else "%.5f" % th, "-" if th is None else "%.4f" % (th / dlaw.VFM), how, walk[-1][3], walk[-1][2], walk[-1][1], abs(still["dens"]), abs(still["pres"]), time.time() - t0), flush=True)
            for tag, J in pts:
                q = r[tag]
                print("        %-50s J %.5f answer %8.4f gain %6.2f dB (over the pressure form %6.2f) largest over frequency %.3f at %.2f THz, fastest rest speed %.3f vF" % (tag, q["J"], q["answer"], q["gain_dB"], q["gain_dB_over_pressure_form"], q["largest_answer_over_frequency"], q["at_THz"], q["largest_rest_speed_over_vF"]), flush=True)
            json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), dx=dx, rows=out), open(sys.argv[1], "w"), indent=1)
print("end %.0f s" % (time.time() - t0))
