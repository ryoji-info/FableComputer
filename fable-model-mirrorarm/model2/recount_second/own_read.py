# -*- coding: utf-8 -*-
"""Step 4, the step from the wall to the phasor: the wall records that the reruns saved (rerun_<job>_record.npz: means over the samples after 8, 16, 24, 32 steps of a = h - h_ref and of P at the
right and at the left wall, taken half a step later) are read here with an own fit and the plan's formula 1.5, and compared with the phasors that the driver stored in its row files.
Own here: the times of the samples, the fit (exact means of the basis functions), h_s, m, K at the wall, the swing of h_ref with the clock's window, the formula.  Nothing of cell3.py is imported.
    own_read.py  -> own_read.json, printed log"""
import glob, json, math, os, time
import numpy as np
from second_reading import everything, READ_ENDS, PAIRS_AB, HERE, BASE
from own_model import Kf, step_, KS1, NU0, TEE, W0, T0, SLOT, G10, LU, ARM, envelope

D = everything("rows"); D.update(everything("b_rows")); out = {}


def basis(t, harmonics):
    return [np.ones_like(t)] + [f(j * W0 * t) for j in range(1, harmonics + 1) for f in (np.sin, np.cos)]


def fit(te, dt, x, a, b, harmonics):
    """x: means over 4 samples 8 steps apart, the last one half a step after the end of the block te.  Window: the driver's rule for the ends (block ends moved to the middle of the samples)"""
    s = te[:, None] - 8 * dt * np.array([3, 2, 1, 0])[None] + 0.5 * dt; mid = s.mean(1); k = (mid >= a) & (mid < b); A = np.stack([f.mean(1) for f in basis(s[k], harmonics)], 1); c = np.linalg.lstsq(A, x[k], rcond=None)[0]; return c[1] + 1j * c[2]


for f in sorted(glob.glob(os.path.join(HERE, "rerun_*_record.npz"))):
    z = np.load(f, allow_pickle=False); job = os.path.basename(f)[6:-11]; t, dt = z["t"], float(z["dt"]); labels = [str(x) for x in z["labels"]]; quarter = job[0] == "Q"; d2, d3, dm, dw, ds, n = [], [], [], [], [], 0
    for i, lab in enumerate(labels):
        name, change = lab.split(" | "); w = name.split()
        if change or (job.endswith("R") and w[1] == "bridge1"): continue                # controls are left out
        name, what, scale, clock, pair, arm = w[0], w[1], float(w[2][1:]), float(w[3]), int(w[5]), w[6]; r = D[name, what, scale, clock, pair, arm]; ns = z["y_module"].shape[1]; ns = min(ns, int((t[-1] + 0.6) // SLOT)); sharp = job.endswith("R")
        for s in range(ns):
            b = PAIRS_AB[s]["AB".index(arm)]
            for e in range(5):
                end = s * SLOT + READ_ENDS[e]
                if r["lost"] and end >= r["lost_at"] - 0.5: continue
                for side in ((0,) if quarter else (0, 1)):                              # right, left
                    if quarter:
                        hs = 1.0; m = 1.0; K = float(Kf(hs, 2.5)); aw = clock      # drain side: no level; form P: phi_ref = m K x clock, so h_ref swings by the clock itself
                    else:
                        A = ARM[{"A40": "A85"}.get(name.split("-")[0], name.split("-")[0])]; lv = A["levels"]["bit%d" % b]; L = sum(A["lengths_nm"][q] for q in ("inner_S", "gap", "outer_S")); hs = 1 + (lv["SoR"] if side == 0 else lv["SoL"]); m = math.sqrt(hs); K = float(Kf(hs, 2.5)); aw = (clock if side == 0 else -clock) * KS1 / (m * K)
                    tt = np.linspace(end - T0, end, 4001)[:-1]; sw = aw * np.array([envelope(x - s * SLOT) * math.sin(W0 * x) for x in tt]); a_ = 2j * np.mean(sw * np.exp(-1j * W0 * tt)); q = 1j * W0; nus = NU0 * q / (1 + q * TEE)
                    get = lambda h: (m * K * fit(t, dt, z["ar" if side == 0 else "al"][:, i], end - T0, end, h) - m / hs * fit(t, dt, z["br" if side == 0 else "bl"][:, i], end - T0, end, h) - m / hs * nus * a_) / (m * K + m / hs * nus)
                    y2, y3 = get(2), get(3); st = r["Z_ends"]["right" if side == 0 else "left"][s][e]; st = complex(*st); d2.append(abs(y2 - st)); d3.append(abs(y3 - st)); dm.append(abs(y2 - z["y_module"][i, s, e, side])); n += 1
                    dw.append(max(abs(hs - z["hw"][i, s, side]), abs(K - z["kw"][i, s, side])))
        # swing of h_ref per unit of its time function
    out[job] = dict(phasors=n, largest_to_stored=max(d2), rms_to_stored=float(np.sqrt(np.mean(np.square(d2)))), largest_with_third_harmonic=max(d3), rms_with_third_harmonic=float(np.sqrt(np.mean(np.square(d3)))), wall_values_differ=max(dw)); print("%-9s %5d phasors: own read against the stored ones, largest %.1e, rms %.1e; with a third harmonic in the fit %.1e, %.1e; h_s and K at the walls differ by %.1e" % (job, n, *list(out[job].values())[1:]))
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "own_read.json"), "w", encoding="utf-8"), indent=1); print(out["written"])
