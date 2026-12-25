# -*- coding: utf-8 -*-
"""A reader of half-adder rows, written from the text of Part VI only: Appendix C, rules 1 to 9, and Sections 6.1 and 6.2.
No line of it is taken from another reader.  The number of the rule stands at each step.

A "pair" is one half-adder row: ZA[k][j] and ZB[k][j], the drain phasors of arm A and arm B in slot k = 0 ... 16 at read end j = 0 ... 4.

Subagent "recount_second" of the contact test, 23 December 2026 (Claude Opus 5.6)."""
import cmath
import math

import numpy as np

# Section 6.1: "(a,b), slot 0 to 16: (0,0) (0,0) (0,1) (0,0) (1,0) (0,0) (1,1) (0,1) (0,1) (1,0) (0,1) (1,1) (1,0) (1,0) (1,1) (1,1) (0,0)"
PAIRS = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]
COUNTED = list(range(1, 17))                                    # rule 2: the counted slots k = 1 ... 16
INPUTS = [PAIRS[k] for k in COUNTED]                            # the input pair of each counted slot
TRUTH = {"SUM": np.array([a != b for a, b in INPUTS]),          # exclusive OR
         "CARRY": np.array([a == 1 and b == 1 for a, b in INPUTS]),
         "OR": np.array([a == 1 or b == 1 for a, b in INPUTS])}
OUTPUTS = ("SUM", "CARRY", "OR")
STEP_DEG = 0.5                                                  # rule 4: theta scanned in steps of 0.5 degrees
SPEED_LIMIT = 0.386                                             # rule 9
SLOWEST_LIMIT = 0.429                                           # rule 9
READ_ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]            # Appendix A.4


def ports(ZA, ZB):
    """rule 2; ZA, ZB: [slot 0 ... 16] at one read end -> Z_D, Z_P over the 16 counted slots"""
    ZA, ZB = np.asarray(ZA)[COUNTED], np.asarray(ZB)[COUNTED]
    return ZA - ZB, ZA + ZB


def axis_sum(ZD):
    """rule 3: axis, threshold and margin of SUM from the noise-free difference port"""
    ten = np.array([p == (1, 0) for p in INPUTS])
    theta = cmath.phase(complex(np.mean(ZD[ten])))
    size = np.abs((ZD * cmath.exp(-1j * theta)).real)
    low_one, high_zero = size[TRUTH["SUM"]].min(), size[~TRUTH["SUM"]].max()
    return dict(theta=theta, c=(low_one + high_zero) / 2, m=(low_one - high_zero) / 2)


def axis_sum_port(ZP, ones):
    """rules 4 and 5: the angle, in steps of 0.5 degrees, with the largest gap between the smallest v of the slots "ones" and the largest v of the others"""
    best = None
    for i in range(int(round(360 / STEP_DEG))):
        theta = math.radians(i * STEP_DEG)
        v = (ZP * cmath.exp(-1j * theta)).real
        lo, hi = v[ones].min(), v[~ones].max()
        if best is None or lo - hi > best[0]:
            best = (lo - hi, theta, lo, hi)
    gap, theta, lo, hi = best
    return dict(theta=theta, c=(lo + hi) / 2, m=gap / 2)


def axes(ZA0, ZB0):
    """axes, thresholds and margins of the three outputs from the noise-free pair at one read end"""
    ZD, ZP = ports(ZA0, ZB0)
    return {"SUM": axis_sum(ZD), "CARRY": axis_sum_port(ZP, TRUTH["CARRY"]), "OR": axis_sum_port(ZP, TRUTH["OR"])}


def project(ax, ZA, ZB):
    """v_S, v_C, v_O of the 16 counted slots on the frozen axes"""
    ZD, ZP = ports(ZA, ZB)
    return {o: ((ZD if o == "SUM" else ZP) * cmath.exp(-1j * ax[o]["theta"])).real for o in OUTPUTS}


def level(o, v):
    """the number that is held against the threshold: |v_S| for SUM, v for CARRY and OR"""
    return np.abs(v) if o == "SUM" else v


def decide(ax, v):
    """rules 3 to 5: SUM = 1 if |v_S| > c_S, CARRY = 1 if v_C > c_C, OR = 1 if v_O > c_O"""
    return {o: level(o, v[o]) > ax[o]["c"] for o in OUTPUTS}


def wrong_without_noise(ax, ZA0, ZB0):
    """number of counted slots of the noise-free pair that its own thresholds decide wrongly; rule 6: with a margin of zero or less there is at least one"""
    v = project(ax, ZA0, ZB0); d = decide(ax, v)
    n = {o: int((d[o] != TRUTH[o]).sum()) for o in OUTPUTS}
    for o in OUTPUTS:
        assert (ax[o]["m"] <= 0) == (n[o] > 0), (o, ax[o], n[o])        # rule 6 and the decisions say the same
    return n


def read_level(ax, noise_free, pairs):
    """rule 7: all rows of one noise level against the frozen axes.  noise_free = (ZA0, ZB0), pairs = [(ZA, ZB), ...], all at one read end"""
    v0 = project(ax, *noise_free)
    wrong = dict.fromkeys(OUTPUTS, 0); square = dict.fromkeys(OUTPUTS, 0.0); lowest = dict.fromkeys(OUTPUTS, None); where = []; slots = 0
    for i, (ZA, ZB) in enumerate(pairs):
        v = project(ax, ZA, ZB); d = decide(ax, v); slots += len(COUNTED)
        for o in OUTPUTS:
            right = d[o] == TRUTH[o]
            wrong[o] += int((~right).sum())
            square[o] += float(((v[o] - v0[o]) ** 2).sum())             # spread: noisy v minus noise-free v in the same slot
            if ax[o]["m"] > 0:
                dist = np.abs(level(o, v[o]) - ax[o]["c"]) / ax[o]["m"]
                if right.any():
                    x = float(dist[right].min())
                    lowest[o] = x if lowest[o] is None else min(lowest[o], x)
                for k in np.nonzero(~right)[0]:
                    where.append(dict(row=i, slot=COUNTED[k], inputs=list(INPUTS[k]), output=o, beyond=float(dist[k])))
    spread = {o: math.sqrt(square[o] / slots) for o in OUTPUTS}
    return dict(slots=slots, wrong=wrong, spread=spread, F={o: ax[o]["m"] / spread[o] for o in OUTPUTS}, lowest=lowest, where=where)


def waves(ZA0, ZB0):
    """sizes of the two bit states, angle between them and the wave for unequal bits: means over the counted slots without noise (caption of Table 5).
    size: mean of |Z| over the counted slots of both arms with that bit.  angle: phase of (mean Z of bit 1) against (mean Z of bit 0).
    wave for unequal bits: mean of |Z_D| over the slots with a != b."""
    ZA, ZB = np.asarray(ZA0)[COUNTED], np.asarray(ZB0)[COUNTED]
    a = np.array([p[0] for p in INPUTS]); b = np.array([p[1] for p in INPUTS])
    Z = np.concatenate([ZA, ZB]); bit = np.concatenate([a, b])
    z0, z1 = Z[bit == 0], Z[bit == 1]
    un = np.abs((ZA - ZB)[a != b])
    ph = lambda z, ref: np.degrees(np.angle(z / ref))
    m0, m1 = z0.mean(), z1.mean()
    # other ways to take the same quantities, kept beside the first ones
    other = dict(size0_of_mean=float(abs(m0)), size1_of_mean=float(abs(m1)), wave_of_mean=float(abs(m1 - m0)),
                 angle_mean_of_phases=float(ph(z1, m0).mean() - ph(z0, m0).mean()),
                 residue_equal_bits=float(np.abs((ZA - ZB)[a == b]).max()))
    return dict(size0=float(np.abs(z0).mean()), size1=float(np.abs(z1).mean()), angle_deg=float(ph(m1, m0)), wave_unequal=float(un.mean()), other=other)


def choose_read_end(per_end):
    """rule 8: per_end = [reading of the thermal tuning rows at each read end] -> index of the one with the largest min(F_S, F_C)"""
    f = [min(r["F"]["SUM"], r["F"]["CARRY"]) for r in per_end]
    return int(np.argmax(f)), f


# ---------------------------------------------------------------- the slowest wave against the drift, rule 9
K_OVER_S, K_OVER_GAP = 0.361032, 0.430922                       # Table A2
G0_S, G0_GAP = 2.33589, 3.11452                                 # MODEL.md, section 3: g(n0) of Part I's Eq. (1) over an S stretch and over the gap
LENGTHS_NM = (136.056, 85.290, 136.056)                         # Table A2
EDGE_NM = 10.0                                                  # Appendix A.1: edges of 10 nm, 10 to 90 %


def slowest_wave(sigma, J, n=20000):
    """smallest value along the cell of sqrt(K h_s) - J / h_s with the source-side S gate at sigma, the drain-side one at 0 (static, briefs/BRIEF3.md 4.8)"""
    L = sum(LENGTHS_NM); b0, b1 = LENGTHS_NM[0], LENGTHS_NM[0] + LENGTHS_NM[1]
    w = EDGE_NM / (2 * math.atanh(0.8))                         # 0.5 (1 - tanh(x/w)) goes from 0.9 to 0.1 over 2 w atanh(0.8)
    x = (np.arange(n) + 0.5) / n * L
    h = 1 + sigma * 0.5 * (1 - np.tanh((x - b0) / w))
    s = lambda g: (1 + g) / np.sqrt(1 + 2 * g)                  # Part I's Eq. (1), over vF
    gap = (x > b0) & (x < b1)
    g0 = np.where(gap, G0_GAP, G0_S); K0 = np.where(gap, K_OVER_GAP, K_OVER_S)
    c = np.sqrt(K0) * s(g0 * np.sqrt(h)) / s(g0)                # sqrt(K h_s), K = K0 [s(h)/s(1)]^2 / h
    return float((c - J / h).min())
