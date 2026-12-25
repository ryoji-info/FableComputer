# -*- coding: utf-8 -*-
"""Half-adder reader of the recount (round 2, second code).  Written by the subagent "recount_second" (Claude Opus 5.6), 24 December 2026, from the TEXT of Part VI
(Section 6.1: order of the input pairs; Section 6.2 and Appendix C, rules 1 to 8) and of PLAN2.md, 1.5 and 1.6.  Nothing is imported or copied from the driver's folder.

All phasors are complex numbers.  An "arm row" is an array [slot 0 ... 16][read end 0 ... 4]; a batch of pairs is [pair][slot][read end].  Slot 0 warms up and is not counted."""
import math

import numpy as np

INPUTS = "00 00 01 00 10 00 11 01 01 10 01 11 10 10 11 11 00".split()           # Section 6.1: (a,b) of the slots 0 to 16
BIT_A = np.array([int(x[0]) for x in INPUTS]); BIT_B = np.array([int(x[1]) for x in INPUTS])
A, B = BIT_A[1:], BIT_B[1:]                                                     # the 16 counted slots
IS = {"SUM": A != B, "CARRY": (A & B) == 1, "OR": (A | B) == 1}                 # the truth
NAMES = ("SUM", "CARRY", "OR")
ENDS = (38.864, 42.864, 46.864, 50.864, 54.864)
STEPS = np.arange(0.0, 360.0, 0.5)                                              # rule 4: scan in steps of 0.5 degrees


def turn(Z, degrees):
    """projection of Z on the axis at that angle: Re(Z exp(-i theta))"""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)); return Z.real * c + Z.imag * s


def frozen(yA, yB):
    """rules 2 to 5 for a noise-free pair at one read end, yA, yB [17] -> {output: dict(axis, threshold, margin)} and the noise-free projections"""
    D, S = (yA - yB)[1:], (yA + yB)[1:]; out = {}
    if not (np.isfinite(D).all() and np.isfinite(S).all()):
        return None, None
    th = math.degrees(math.atan2(*(lambda m: (m.imag, m.real))(D[(A == 1) & (B == 0)].mean()))); x = np.abs(turn(D, th)); low, high = x[IS["SUM"]].min(), x[~IS["SUM"]].max()
    out["SUM"] = dict(axis=th, threshold=(low + high) / 2, margin=(low - high) / 2)
    P = np.stack([turn(S, t) for t in STEPS])                                   # [angle][slot]
    for n in ("CARRY", "OR"):
        low, high = P[:, IS[n]].min(1), P[:, ~IS[n]].max(1); i = int(np.argmax(low - high)); out[n] = dict(axis=float(STEPS[i]), threshold=float(low[i] + high[i]) / 2, margin=float(low[i] - high[i]) / 2)
    return out, project(yA, yB, out)


def project(yA, yB, fr):
    """v of rules 3 to 5 for the counted slots: {output: [..., 16]}"""
    D, S = (yA - yB)[..., 1:], (yA + yB)[..., 1:]; return {"SUM": turn(D, fr["SUM"]["axis"]), "CARRY": turn(S, fr["CARRY"]["axis"]), "OR": turn(S, fr["OR"]["axis"])}


def held_against(n, v):
    """what is compared with the threshold: the size for SUM, the value itself for CARRY and OR"""
    return np.abs(v) if n == "SUM" else v


def says(n, v, fr):
    return held_against(n, v) > fr[n]["threshold"]


def wrong_without_noise(v0, fr):
    """rule 6: number of wrong slots of the noise-free pair; a margin of zero or less counts as at least one"""
    return {n: max(int((says(n, v0[n], fr) != IS[n]).sum()), 0 if fr[n]["margin"] > 0 else 1) for n in NAMES}


def with_noise(yA, yB, read, fr, v0):
    """rule 7.  yA, yB [pair][17] at one read end, read [pair][16] True where the slot of that pair may be read, fr, v0: frozen axes and noise-free projections.
    -> {output: wrong, spread, F, lowest_right, ...}"""
    v = project(yA, yB, fr); r = {}
    assert np.isfinite(v["SUM"][read]).all() and np.isfinite(v["CARRY"][read]).all()
    for n in NAMES:
        d = says(n, v[n], fr); bad = (d != IS[n]) & read; good = (d == IS[n]) & read; e = (v[n] - v0[n])[read]; m, c = fr[n]["margin"], fr[n]["threshold"]
        s = math.sqrt(float(np.mean(e * e))) if e.size else None; dist = np.where(IS[n], held_against(n, v[n]) - c, c - held_against(n, v[n])) / m
        r[n] = dict(wrong=int(bad.sum()), wrong_one_read_as_zero=int((bad & IS[n]).sum()), spread=s, F=None if not s else m / s, lowest_right=float(dist[good].min()) if good.any() else None,
                    mean_shift=float(e.mean()) if e.size else None, where=[[int(p), int(k) + 1] for p, k in np.argwhere(bad)])
    return r


def smaller(r):
    """the smaller F of SUM and CARRY (rules 8 and 9)"""
    f = [r["SUM"]["F"], r["CARRY"]["F"]]; return -math.inf if None in f else min(f)


def sizes(yA, yB):
    """not defined by Appendix C.  First: arm B's mean phasor over its counted slots with bit 0 and with bit 1 (Table 5 of Part VI: "means over the counted slots without noise").
    Second: the slots of both arms together."""
    def two(z, b):
        z0, z1 = z[b == 0].mean(), z[b == 1].mean(); q = z1 * np.conj(z0); return dict(size0=float(abs(z0)), size1=float(abs(z1)), angle_deg=float(math.degrees(math.atan2(q.imag, q.real))), wave_unequal=float(abs(z1 - z0)))
    return two(yB[1:], B), two(np.concatenate([yA[1:], yB[1:]]), np.concatenate([A, B]))


# ------------------------------------------------------------------------------------------------ the same rules a second time, number by number, as a test of the functions above
def plain(yA, yB, NA, NB, READ):
    """lists: yA, yB [17] noise-free, NA, NB [pair][17], READ [pair][16].  Returns {output: (axis, threshold, margin, wrong, spread, F, lowest right)}"""
    pi, res = math.pi, {}
    def re(z, t):
        return z.real * math.cos(t * pi / 180) + z.imag * math.sin(t * pi / 180)
    for n in NAMES:
        true = [((a != b) if n == "SUM" else (a == b == 1) if n == "CARRY" else (a == 1 or b == 1)) for a, b in ((int(x[0]), int(x[1])) for x in INPUTS)]
        port = (lambda p, q: p - q) if n == "SUM" else (lambda p, q: p + q); z0 = [port(yA[k], yB[k]) for k in range(17)]
        if n == "SUM":
            s = 0j; c = 0
            for k in range(1, 17):
                if INPUTS[k] == "10":
                    s += z0[k]; c += 1
            t = math.atan2((s / c).imag, (s / c).real) * 180 / pi; f = lambda z: abs(re(z, t)); lo = min(f(z0[k]) for k in range(1, 17) if true[k]); hi = max(f(z0[k]) for k in range(1, 17) if not true[k])
        else:
            best = None
            for i in range(720):
                w = [re(z, i / 2) for z in z0]; a = min(w[k] for k in range(1, 17) if true[k]); b = max(w[k] for k in range(1, 17) if not true[k])
                if best is None or a - b > best[0]:
                    best = (a - b, i / 2, a, b)
            _, t, lo, hi = best; f = lambda z, t=t: re(z, t)
        c, m = (lo + hi) / 2, (lo - hi) / 2; bad, sq, cnt, low = 0, 0.0, 0, None
        for p in range(len(NA)):
            for k in range(1, 17):
                if not READ[p][k - 1]:
                    continue
                z = port(NA[p][k], NB[p][k]); sq += (re(z, t) - re(z0[k], t)) ** 2; cnt += 1
                if (f(z) > c) != true[k]:
                    bad += 1
                else:
                    q = (f(z) - c if true[k] else c - f(z)) / m; low = q if low is None or q < low else low
        s = math.sqrt(sq / cnt) if cnt else None; res[n] = (t, c, m, bad, s, m / s if s else None, low)
    return res
