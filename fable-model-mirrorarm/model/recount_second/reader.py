# -*- coding: utf-8 -*-
"""Reader of the half adder, written by the recount subagent (Claude Opus 5.6) on 23 December 2026 from the TEXT of
Part VI: Section 6.1 (order of the input pairs), Section 6.2 and Appendix C, rules 1 to 9, and from PLAN.md, sections 2 and 5
and the added part (A: which phasor, B: fluid speed in rule 9).
It imports nothing of the lane's folder and nothing of the package.

Input of every function: Z[arm A or B][slot 0..16] complex phasors at ONE read end.  Slot 0 is the warm-up, slots 1 to 16 are counted."""
import math

import numpy as np

# Section 6.1: "(a,b), slot 0 to 16"
PAIRS = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]
NSLOT = len(PAIRS)
A = np.array([p[0] for p in PAIRS]); B = np.array([p[1] for p in PAIRS])
COUNTED = np.arange(1, NSLOT)
a, b = A[COUNTED], B[COUNTED]
TRUTH = dict(SUM=(a != b), CARRY=(a == 1) & (b == 1), OR=(a == 1) | (b == 1))
OUT = ("SUM", "CARRY", "OR")
READ_ENDS = (38.864, 42.864, 46.864, 50.864, 54.864)
SCAN = np.arange(720) * 0.5                                                 # rule 4: steps of 0.5 degrees


def ports(ZA, ZB):
    """rule 2, counted slots only; ZA, ZB [..., 17]"""
    return ZA[..., 1:] - ZB[..., 1:], ZA[..., 1:] + ZB[..., 1:]


def project(Z, deg):
    return (Z * np.exp(-1j * math.radians(deg))).real


def axes(ZA, ZB):
    """rules 3, 4, 5 on the noise-free pair at one read end -> {output: (axis in degrees, threshold, margin)}"""
    D, P = ports(np.asarray(ZA), np.asarray(ZB)); out = {}
    th = math.degrees(np.angle(D[(a == 1) & (b == 0)].mean()))
    v = np.abs(project(D, th)); lo, hi = v[a != b].min(), v[a == b].max()
    out["SUM"] = (th, 0.5 * (lo + hi), 0.5 * (lo - hi))
    for name, one in (("CARRY", TRUTH["CARRY"]), ("OR", TRUTH["OR"])):
        best = None
        for t in SCAN:
            v = project(P, t); lo, hi = v[one].min(), v[~one].max()
            if best is None or lo - hi > best[0]:
                best = (lo - hi, t, lo, hi)
        out[name] = (float(best[1]), 0.5 * (best[2] + best[3]), 0.5 * best[0])
    return out


def values(ZA, ZB, ax):
    """signed projections {output: [..., 16]}"""
    D, P = ports(ZA, ZB)
    return dict(SUM=project(D, ax["SUM"][0]), CARRY=project(P, ax["CARRY"][0]), OR=project(P, ax["OR"][0]))


def level(name, v):
    """the number that is held against the threshold: |v| for SUM (rule 3), v for CARRY and OR (rules 4, 5)"""
    return np.abs(v) if name == "SUM" else v


def batch(ZA, ZB, ax, free):
    """rule 7.  ZA, ZB [pair][17] with noise (nan where a phasor does not exist), ax and free = values() of the noise-free pair, frozen.
    A slot is decided if both phasors exist; what is done with the others is the caller's matter."""
    v = values(ZA, ZB, ax); have = np.isfinite(ZA[:, 1:]) & np.isfinite(ZB[:, 1:]); r = dict(slots=int(have.size), decided=int(have.sum()), undecided=int((~have).sum()))
    for n in OUT:
        th, c, m = ax[n]; x = level(n, v[n]); says = x > c; right = (says == TRUTH[n]) & have; wrong = (says != TRUTH[n]) & have
        d = (v[n] - free[n])[have]; s = float(np.sqrt(np.mean(d * d))) if d.size else None
        side = np.where(TRUTH[n], x - c, c - x) / m
        r[n] = dict(wrong=int(wrong.sum()), wrong_ones=int((wrong & TRUTH[n]).sum()), wrong_zeros=int((wrong & ~TRUTH[n]).sum()), spread=s, F=(m / s) if s else None,
                    lowest_right=float(side[right].min()) if right.any() else None, mean_shift=float(d.mean()) if d.size else None,
                    where=[(int(i), int(k) + 1) for i, k in zip(*np.nonzero(wrong))])
    return r


def noise_free(ZA, ZB, ax):
    """rule 6: decisions of the noise-free pair with its own axes and thresholds"""
    v = values(ZA, ZB, ax); w = {n: int(((level(n, v[n]) > ax[n][1]) != TRUTH[n]).sum()) for n in OUT}
    return v, w, all(ax[n][2] > 0 for n in OUT)


def smaller_F(r):
    """rules 8 and 9: the smaller F of SUM and CARRY; -inf if there is none"""
    f = [r[n]["F"] for n in ("SUM", "CARRY")]
    return min(f) if all(x is not None and math.isfinite(x) for x in f) else -math.inf


def tune(FA, FB, NA, NB):
    """FA, FB [17][5] noise-free pair, NA, NB [pair][17][5] tuning pairs with noise -> per read end a dict, and the index of the read end that rule 8 takes"""
    ends = []
    for j in range(len(READ_ENDS)):
        ax = axes(FA[:, j], FB[:, j]); free, w0, positive = noise_free(FA[:, j], FB[:, j], ax); r = batch(NA[:, :, j], NB[:, :, j], ax, free)
        ends.append(dict(j=j, read_end=READ_ENDS[j], ax=ax, free=free, wrong_free=w0, positive=positive, noisy=r, minF=smaller_F(r)))
    return ends, max(range(len(ends)), key=lambda j: ends[j]["minF"])


# ------------------------------------------------------------------ the four numbers that Appendix C does not define
def sizes(ZA, ZB):
    """noise-free pair at one read end.  "armB": mean phasor of arm B over the counted slots with bit 0 and with bit 1, their sizes, the angle between them and the size
    of their difference (the way Part VI's Table 5 and the contact test's drivers take it, contact/recount_second/REPORT.md).  "both": the same with the slots of both arms.
    "slots": mean over the slots of |Z| and of |Z_A - Z_B| (the contact test's recount)."""
    def four(z0, z1):
        return dict(size0=float(abs(z0)), size1=float(abs(z1)), angle_deg=float(math.degrees(np.angle(z1 / z0))), wave_unequal=float(abs(z1 - z0)))
    za, zb = ZA[1:], ZB[1:]; zz, bb = np.concatenate([za, zb]), np.concatenate([a, b])
    s = four(zz[bb == 0].mean(), zz[bb == 1].mean())
    return dict(armB=four(zb[b == 0].mean(), zb[b == 1].mean()), both=s,
                slots=dict(size0=float(np.abs(zz[bb == 0]).mean()), size1=float(np.abs(zz[bb == 1]).mean()), angle_deg=s["angle_deg"], wave_unequal=float(np.abs(za - zb)[a != b].mean())))


# ------------------------------------------------------------------ the same rules once more, slot by slot in plain Python, for the test of this file
def plain(FA, FB, NA, NB):
    """lists of complex numbers: FA, FB [17], NA, NB [pair][17]; returns the axes and the counts"""
    import cmath
    c10 = [FA[k] - FB[k] for k in range(1, 17) if PAIRS[k] == (1, 0)]
    ts = cmath.phase(sum(c10) / len(c10)); vs = lambda za, zb: ((za - zb) * cmath.exp(-1j * ts)).real
    un = min(abs(vs(FA[k], FB[k])) for k in range(1, 17) if PAIRS[k][0] != PAIRS[k][1]); eq = max(abs(vs(FA[k], FB[k])) for k in range(1, 17) if PAIRS[k][0] == PAIRS[k][1])
    res = {"SUM": [math.degrees(ts), (un + eq) / 2, (un - eq) / 2]}
    for name, is1 in (("CARRY", lambda p: p == (1, 1)), ("OR", lambda p: p != (0, 0))):
        g = None
        for i in range(720):
            e = cmath.exp(-1j * math.radians(i / 2)); x = {k: ((FA[k] + FB[k]) * e).real for k in range(1, 17)}
            lo = min(x[k] for k in x if is1(PAIRS[k])); hi = max(x[k] for k in x if not is1(PAIRS[k]))
            if g is None or lo - hi > g[0]:
                g = (lo - hi, i / 2, (lo + hi) / 2)
        res[name] = [g[1], g[2], g[0] / 2]
    cnt = {n: dict(wrong=0, sq=0.0, n=0, low=None) for n in OUT}
    for za, zb in zip(NA, NB):
        for k in range(1, 17):
            if any(z != z for z in (za[k], zb[k])):
                continue
            p = PAIRS[k]; t = dict(SUM=p[0] != p[1], CARRY=p == (1, 1), OR=p != (0, 0))
            for n in OUT:
                th, c, m = res[n]; e = cmath.exp(-1j * math.radians(th)); pr = (lambda x, y: ((x - y) * e).real) if n == "SUM" else (lambda x, y: ((x + y) * e).real)
                v, v0 = pr(za[k], zb[k]), pr(FA[k], FB[k]); x = abs(v) if n == "SUM" else v; cnt[n]["sq"] += (v - v0) ** 2; cnt[n]["n"] += 1
                if (x > c) != t[n]:
                    cnt[n]["wrong"] += 1
                else:
                    q = ((x - c) if t[n] else (c - x)) / m; cnt[n]["low"] = q if cnt[n]["low"] is None else min(q, cnt[n]["low"])
    for n in OUT:
        s = math.sqrt(cnt[n]["sq"] / cnt[n]["n"]); cnt[n].update(spread=s, F=res[n][2] / s)
    return res, cnt
