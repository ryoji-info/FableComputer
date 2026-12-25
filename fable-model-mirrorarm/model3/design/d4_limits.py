# -*- coding: utf-8 -*-
"""d4_limits.py (lane C, round 3): one read of n equal arms A85, n = 2 ... 15.  Arm rows: d3_pool.npz (leapfrog, 100 cells per half, 96 rows with noise per friction time and noise scale) and round 2's stored rows of the design lane (n_A85.npz, n_A85_2.npz:
Runge-Kutta, 100 cells per half, 32 rows with noise at the nominal clock).  Arms do not act on each other, so rows are added; within a deal no arm row is used twice, 40 deals are averaged.
Then plain arithmetic from the noise-free outputs of the two bits (d1_pairs_85.json, d1_pairs_40.json: 200 cells per half): exactness of thresholds, phase and size of the reference, range of the reader."""
import json
import math
import os
import sys
import time

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from core3 import ladder
from d3_pool import load, pick, noise_free, deal
import rules
R2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "design")
RE = (38.864, 42.864, 46.864)
NS = (2, 3, 4, 5, 7, 9, 11, 15)
rng = np.random.default_rng(404)


def arm_rows(z, ps, sc):
    """noisy arm rows and their noise-free partners [row, 16, read], bits"""
    p0, p = pick(z, "A85", ps, 0), pick(z, "A85", ps, sc)
    of = {int(s): i for i, s in enumerate(p0["seq"])}
    y, nf, b = [p["y"]], [p0["y"][[of[int(s)] for s in p["seq"]]]], [p["b"]]
    f, c = (("n_A85.npz", 3), ("n_A85_2.npz", 0))[sc - 1]
    q = np.load(os.path.join(R2, f))[{0.85: "A85-G-85", 0.40: "A40-G-40"}[ps] + "_Z"][34 * c:34 * c + 34][:, 1:, :3]
    for arm in (0, 1):
        y.append(q[2 + arm::2])
        nf.append(np.repeat(q[arm][None], 16, 0))
        b.append(np.repeat(rules.AB[None, :, arm], 16, 0))
    return np.concatenate(y), np.concatenate(nf), np.concatenate(b)


def noise_free_all(p0, n, rng):
    """noise-free reads [point, read end] and levels: the random groups of d3_pool.py (for n up to 7) and, for every level k from 0 to n, 200 sums of k single-arm reads at bit 1 and n - k at bit 0 taken at random (each read has its own history), so that no level is missing"""
    R = p0["y"].shape[-1]
    y, b = p0["y"].reshape(-1, R), p0["b"].ravel()
    i0, i1 = np.nonzero(b == 0)[0], np.nonzero(b == 1)[0]
    V, L = [], []
    for k in range(n + 1):
        V.append(y[rng.choice(i0, (200, n - k))].sum(1) + y[rng.choice(i1, (200, k))].sum(1))
        L.append(np.full(200, k))
    if n <= 7:
        a, c = noise_free(p0, n, rng)
        V.append(a.reshape(-1, R))
        L.append(c.ravel())
    return np.concatenate(V), np.concatenate(L)


def exactness(P0, P1, n):
    """largest error of the phase (degrees) and of the size (share) of the reference that leaves at least half of every margin, thresholds and axis as set for no error; levels k = 0..n, no memory"""
    k = np.arange(n + 1)
    Z = n * P0 + k * (P1 - P0)
    e = np.exp(-1j * np.angle(P1 - P0))
    v = (Z * e).real
    M = abs(P1 - P0) / 2
    c = 0.5 * (v[1:] + v[:-1])

    def left(w):
        return min((w[1:] - c).min(), (c - w[:-1]).min()) / M
    out = {}
    for nm, f in (("phase", lambda q: (Z * e * np.exp(1j * np.radians(q))).real), ("size", lambda q: v * (1 + q))):
        lim = []
        for sg in (1, -1):
            lo, hi = 0.0, 90.0 if nm == "phase" else 1.0
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                # the first place where the smallest margin falls under one half (margins fall at first as the error grows)
                ok = all(left(f(sg * q)) >= 0.5 for q in np.linspace(0, mid, 40))
                lo, hi = (mid, hi) if ok else (lo, mid)
            lim.append(lo)
        out[nm] = min(lim)
    return out


if __name__ == "__main__":
    z = load()
    res = dict(status="READY", made_by="d4_limits.py (design, lane C)", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", what="one read of n equal arms A85, law G, nominal clocks", friction={})
    for ps in (0.85, 0.40):
        P = [r for r in json.load(open(os.path.join(H, {0.85: "d1_pairs_85.json", 0.40: "d1_pairs_40.json"}[ps]), encoding="utf-8"))["results"] if r["arm"] == "A85"][0]["read_ends"][1]
        P0, P1 = complex(*P["P0"]), complex(*P["P1"])
        rows = {sc: arm_rows(z, ps, sc) for sc in (1, 2)}
        p0 = pick(z, "A85", ps, 0)
        d1 = {sc: ((rows[sc][0] - rows[sc][1])[..., 1] * np.exp(-1j * np.angle(P1 - P0))).real for sc in (1, 2)}
        s1 = {sc: float(np.sqrt((d1[sc] ** 2).mean())) for sc in (1, 2)}
        M, mean = abs(P1 - P0) / 2, (P0 + P1) / 2
        e = np.exp(-1j * np.angle(P1 - P0))
        along, across = (mean * e).real, (mean * e).imag
        fr = dict(clock=P and {0.85: 0.185, 0.40: 0.255}[ps], outputs_200_cells=dict(P0=[P0.real, P0.imag], P1=[P1.real, P1.imag], half_distance_M=M, mean_size=abs(mean), mean_along_the_axis=along, mean_across_the_axis=across), one_arm_spread_scale_1=s1[1], one_arm_spread_scale_2=s1[2], arm_rows=dict(scale_1=len(rows[1][0]), scale_2=len(rows[2][0])), n={})
        for n in NS:
            V0, lv = noise_free_all(p0, n, rng)
            best = None
            for j, r in enumerate(RE):
                L = ladder(V0[..., j], lv)
                a = np.exp(-1j * L["theta"])
                w = {}
                for sc in (1, 2):
                    y, nf, b = rows[sc]
                    D = deal(dict(y=y), n, rng)
                    v, v0, lev = (y[..., j][D].sum(2) * a).real, (nf[..., j][D].sum(2) * a).real, b[D].sum(2)
                    dec = (v[..., None] > L["c"]).sum(-1)
                    sp = float(np.sqrt(((v - v0) ** 2).mean()))
                    w[sc] = dict(spread=sp, F_min=float(L["m"].min() / sp), wrong_levels_per_deal=float((dec != lev).sum() / len(D)), slots=int(D.shape[1] * 16), groups=int(D.shape[1]))
                rec = dict(read_end=r, theta_deg=float(np.degrees(L["theta"])), margin_smallest=float(L["m"].min()), margin_largest=float(L["m"].max()), scale_1=w[1], scale_2=w[2])
                if best is None or w[1]["F_min"] > best["scale_1"]["F_min"]:
                    best = rec
            x = exactness(P0, P1, n)
            xc = exactness(P0 - mean, P1 - mean, n)
            m = best["margin_smallest"]
            q = math.erfc
            chance = lambda F: q(F / math.sqrt(2))                                    # of a wrong level in one slot, two thresholds beside a level
            best.update(F_from_one_arm=dict(scale_1=M / (math.sqrt(n) * s1[1]), scale_2=M / (math.sqrt(n) * s1[2])),
                        chance_of_a_wrong_level_per_slot=dict(scale_1=chance(best["scale_1"]["F_min"]), scale_2=chance(best["scale_2"]["F_min"]), scale_1_half_of_the_margin_used_up=chance(best["scale_1"]["F_min"] / 2), scale_2_half_of_the_margin_used_up=chance(best["scale_2"]["F_min"] / 2)),
                        threshold=dict(allowed_error_in_v=M / 2, share_of_the_distance_between_levels=0.25, share_of_the_range_from_level_0_to_n=1 / (4 * n)),
                        reference=dict(phase_error_deg=x["phase"], phase_error_fs_at_1_THz=x["phase"] / 360 * 1000, size_error_share=x["size"], phase_by_formula_deg=math.degrees(M / (2 * n * abs(across)))),
                        reference_if_a_constant_wave_takes_the_common_part_away=dict(phase_error_deg=xc["phase"], size_error_share=xc["size"]),
                        range_of_the_reader=dict(largest_size_of_Z=n * max(abs(P0), abs(P1)), common_part=n * abs(mean), common_part_over_distance_of_levels=n * abs(mean) / (2 * M), largest_size_over_allowed_error=n * max(abs(P0), abs(P1)) / (M / 2), bits=math.log2(2 * n * max(abs(P0), abs(P1)) / (M / 2))))
            fr["n"][str(n)] = best
            print("%.2f ps n %2d: read end %.3f margin %.4f; scale 1: F %.2f (from one arm %.2f), %.2f wrong of %d; scale 2: F %.2f, %.2f wrong of %d; phase %.2f deg (%.1f fs; formula %.2f), size %.1f %%, threshold 1/%d of the range, common part %.2f = %.2f level distances, largest size over allowed error %.0f" % (
                ps, n, best["read_end"], m, best["scale_1"]["F_min"], best["F_from_one_arm"]["scale_1"], best["scale_1"]["wrong_levels_per_deal"], best["scale_1"]["slots"], best["scale_2"]["F_min"], best["scale_2"]["wrong_levels_per_deal"], best["scale_2"]["slots"],
                x["phase"], x["phase"] / 0.36, best["reference"]["phase_by_formula_deg"], 100 * x["size"], 4 * n, n * abs(mean), n * abs(mean) / (2 * M), best["range_of_the_reader"]["largest_size_over_allowed_error"]))
        # how many arms one read can take if F has to stay at least 7 (a wrong level about once in 4e11 decisions) or 5 (once in 1.7e6): F = share x M / (sqrt(n) x spread of one arm)
        fr["largest_n"] = {"F at least %g, %s, noise scale %d" % (need, txt, sc): int((share * M / (need * s1[sc])) ** 2) for need in (7.0, 5.0) for share, txt in ((1.0, "exact settings"), (0.5, "settings use up half of the margin")) for sc in (1, 2)}
        print("%.2f ps largest n:" % ps, json.dumps(fr["largest_n"]))
        res["friction"]["%.2f" % ps] = fr
    res["how"] = {"rows": "see the program's text; F = smallest margin / root mean square of (v with noise - v without noise); margins from noise-free rows on the same grid (100 cells per half)", "allowed error": "a wrong setting may use up at most half of the margin: every level keeps at least half of its margin when thresholds and axis stay as they were set",
                  "reference": "v = Re(Z exp(-i theta)); a phase error d turns Z, a size error (1 + q) multiplies it; limits found numerically for levels 0 to n without memory; formula: M / (2 n |part of the mean output across the axis|)", "constant wave": "a wave of size n |P0 + P1| / 2 and of the opposite phase of the common part, added on the same strip; reference_if_... holds for an error of the reader's reference alone. An error of the constant wave itself enters v as an error of the threshold: allowed M / 2 as for a threshold, that is the same phase error as without it. Arithmetic, no run", "status_of_numbers": "margins, spread, F, counts: runs of the design program, rows added; all under threshold, reference, range: arithmetic from noise-free runs (200 cells per half)"}
    p = os.path.join(H, sys.argv[1])
    assert not os.path.exists(p), "written once"
    json.dump(res, open(p, "w", encoding="utf-8"), indent=1, allow_nan=False)
    print("written", p, time.strftime("%H:%M:%S"))
