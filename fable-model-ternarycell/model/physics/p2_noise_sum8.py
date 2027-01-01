# -*- coding: utf-8 -*-
"""p2_noise_sum8.py: puts the seeds of p2_noise8.py together (hot arms; arms held at 353 K) and sets them beside Part VII's arithmetic and lane design's numbers for cold arms.
Hot: Part VII took the noise of the fluid's arm at 353 K (0.00623 / 0.00612 in units of the rest density) times the root of T / 353 K: 0.00808 / 0.00847, so F of two hot arms 24.3 / 15.6.
written: p2_noise_summary.json (only if hot runs exist for both friction times), p2_noise_sum8.out by the call"""
import glob
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P7 = {"0.85": dict(hot=0.00808, cold=0.00623, F=24.3), "0.40": dict(hot=0.00847, cold=0.00612, F=15.6)}
DES = {"0.85": dict(F1=34.05, F3=1.458), "0.40": dict(F1=24.88, F3=1.577)}     # lane design, own rows and gain of a read over three periods (cold arms, fluid)


def load(mode, t2):
    dev = {"H": [], "L": []}
    st, T, files = [], [], []
    for f in sorted(glob.glob(os.path.join(HERE, "p2_noise8_%s_%s_[0-9].json" % (t2, mode)))):
        d = json.load(open(f))
        files.append(os.path.basename(f))
        for k in dev:
            a = np.array(d["dev"][k])
            dev[k].append(a[..., 0] + 1j * a[..., 1])
        st.append(np.abs(np.array(d["step"]) @ [1, 1j]))
        T.append([v[-1] for v in d["T_twins"]])
    if not files:
        return None
    return {k: np.concatenate(v, 0) for k, v in dev.items()}, np.mean(st), np.mean(T, 0), files


def rms(d, m):
    k = d.shape[1] // m
    q = d[:, :k * m].reshape(d.shape[0], k, m).mean(2)
    a = (q.real ** 2).mean(1)
    b = (q.imag ** 2).mean(1)
    return math.sqrt(a.mean()), 0.5 * a.std(ddof=1) / math.sqrt(len(a)) / a.mean(), math.sqrt(b.mean()), float(q.real.mean()), float(q.real.mean(1).std(ddof=1) / math.sqrt(len(a)))


out = {}
for t, t2 in (("0.85", "85"), ("0.40", "40")):
    for mode in ("hot", "iso"):
        r = load(mode, t2)
        if r is None:
            continue
        dev, step, T, files = r
        e = dict(files=files, rows_per_level=int(dev["H"].shape[0]), reads_per_row=int(dev["H"].shape[1]), step=float(step), T_H_L=[float(v) for v in T])
        print("%s ps, %s: %s ; %d rows per level x %d reads ; step %.4f ; T of H and L %.0f, %.0f K" % (t, mode, ", ".join(files), e["rows_per_level"], e["reads_per_row"], step, *T))
        for m in (1, 3):
            h, l = rms(dev["H"], m), rms(dev["L"], m)
            c = math.hypot(h[0], l[0])
            er = math.sqrt((h[0] ** 2 * h[1]) ** 2 + (l[0] ** 2 * l[1]) ** 2) / c ** 2
            nm = "1_period" if m == 1 else "3_periods"
            e["cell_spread_" + nm], e["relative_error_" + nm] = c, er
            e["F_plain_cell_" + nm] = 0.5 / c
            e["arm_spread_density_" + nm] = dict(H=h[0] * step, L=l[0] * step)
            print("   read over %d period(s): H %.4f +- %.0f %%, L %.4f +- %.0f %% steps along the axis (across %.4f, %.4f) ; mean shift %+.4f +- %.4f, %+.4f +- %.4f ; cell %.4f +- %.0f %%: F_plain %.1f ; in units of density %.5f, %.5f" % (
                m, h[0], 100 * h[1], l[0], 100 * l[1], h[2], l[2], h[3], h[4], l[3], l[4], c, 100 * er, 0.5 / c, h[0] * step, l[0] * step))
        g = e["cell_spread_1_period"] / e["cell_spread_3_periods"]
        ar = math.sqrt((e["arm_spread_density_1_period"]["H"] ** 2 + e["arm_spread_density_1_period"]["L"] ** 2) / 2)
        print("   three periods help by %.2f (lane design, cold fluid: %.2f) ; one arm %.5f in units of density ; Part VII's %s number %.5f: ratio %.3f" % (g, DES[t]["F3"], ar, "hot (arithmetic)" if mode == "hot" else "cold (fluid, linear)", P7[t]["hot" if mode == "hot" else "cold"], ar / P7[t]["hot" if mode == "hot" else "cold"]))
        e["arm_rms_density"], e["ratio_to_part7"] = ar, ar / P7[t]["hot" if mode == "hot" else "cold"]
        # Part VII's number is for the arm as modelled; the arm of the run is shorter by the length factor, so it holds fewer electrons: noise x 1 / root of the factor
        sc = json.load(open(os.path.join(HERE, files[0])))["scale"]
        e["length_factor"], e["ratio_after_the_length"] = sc, e["ratio_to_part7"] * math.sqrt(sc)
        print("   the arm of the run is %.2f times as long as the modelled one: that alone makes the noise 1 / root(%.2f) = %.3f times as large ; left over: %.3f" % (sc, sc, 1 / math.sqrt(sc), e["ratio_after_the_length"]))
        if mode == "hot":
            out[t] = e
        else:
            out[t + "_353K"] = e
if "0.85" in out and "0.40" in out:
    out["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["label"] = "in-model, one program (kinetic), with noise"
    json.dump(out, open(os.path.join(HERE, "p2_noise_summary.json"), "w"), indent=1)
    print("written p2_noise_summary.json")
