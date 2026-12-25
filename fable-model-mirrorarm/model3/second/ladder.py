# -*- coding: utf-8 -*-
"""The ladder read of PLAN3.md, 1.1, with the amendments A1 (one read end, 42.864) and A2 (thresholds from the single arms).  Written from the plan's text; needs numpy only, no card, no model code.

Data of a set: arrays over groups g, arms i, slots k (all slots of a row; COUNTED = which of them count):
    Y[g, i, k]   complex output y of an arm (one read end; plan 2, section 1.5; strip read for A85S)          B[g, i, k]   its bit
    ok[g, k]     the slot was read before any arm of the group was lost
The read of a slot is Z[g, k] = sum over i of w_i Y[g, i, k], w_i = W_i / W0; on an axis theta v = Re(Z exp(-i theta)).

    r = rule_A2(Y, B, n)       from the noise-free tuning rows: theta (scan 0.5 deg), L_j, U_j, c_j, m_j  (n equal arms)
    r = rule_11(Z, lev, n)     the rule of 1.1 from the levels that occurred; None if a level is missing
    decode(v, c)               number of thresholds below v
    spread(v, v0, ok)          root mean square of v - v0
    lowest_right(v, lev, c, m) smallest distance of a right decision from its nearest threshold, in units of that threshold's margin
    history(B)                 number that names the bit of a slot and the two bits before it (drive4.py uses it with the reference rows for the noise-free v of a test slot)
Subagent "second" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import math

import numpy as np

THETA = np.arange(0.0, 360.0, 0.5)
ENDS = (38.864, 42.864, 46.864)                                             # the read ends that every row stores; 42.864 decides (A1)
MAIN = 42.864
SLOT = 58.581193853837874


def turn(z, theta_deg):
    return (z * np.exp(-1j * math.radians(theta_deg))).real


def single(Y, B, theta_deg):
    """smallest and largest projection of the single arms' slots with bit 0 and with bit 1: a0_min, a0_max, a1_min, a1_max.  Y, B: arrays of the same shape (counted slots only)"""
    v = turn(Y, theta_deg); a, b = v[B == 0], v[B == 1]; return float(a.min()), float(a.max()), float(b.min()), float(b.max())


def ladder(a, n):
    """bounds of the levels, thresholds and margins of n equal arms from the four numbers of `single` (A2)"""
    a0, a0x, a1, a1x = a; j = np.arange(n + 1); L = j * a1 + (n - j) * a0; U = j * a1x + (n - j) * a0x; return L, U, 0.5 * (U[:-1] + L[1:]), 0.5 * (L[1:] - U[:-1])


def rule_A2(Y, B, n):
    """scan of theta for the largest smallest margin; Y, B: the counted slots of all arm rows of the noise-free tuning groups"""
    best = None
    for t in THETA:
        L, U, c, m = ladder(single(Y, B, t), n)
        if best is None or m.min() > best["margins"].min():
            best = dict(theta_deg=float(t), single=single(Y, B, t), L=L, U=U, thresholds=c, margins=m)
    return best


def rule_11(Z, lev, n):
    """the rule of 1.1: thresholds in the middle of the gaps between the levels that occurred; Z, lev: counted noise-free tuning slots.  None if one of the levels 0 ... n did not occur"""
    if len(np.unique(lev)) != n + 1:
        return None
    best = None
    for t in THETA:
        v = turn(Z, t); lo = np.array([v[lev == j].min() for j in range(n + 1)]); hi = np.array([v[lev == j].max() for j in range(n + 1)]); m = 0.5 * (lo[1:] - hi[:-1])
        if best is None or m.min() > best["margins"].min():
            best = dict(theta_deg=float(t), thresholds=0.5 * (lo[1:] + hi[:-1]), margins=m)
    return best


def decode(v, c):
    """level of a slot: the number of thresholds below its v"""
    return (np.asarray(v)[..., None] > np.asarray(c)).sum(-1)


def spread(v, v0, ok):
    d = (v - v0)[ok]; return float(np.sqrt(np.mean(d ** 2))) if d.size else None


def lowest_right(v, lev, c, m, ok):
    """smallest |v - c_j| / m_j over the slots whose decoded level is the true one, c_j the threshold nearest to v"""
    good = ok & (decode(v, c) == lev)
    if not good.any():
        return None
    x = np.abs(np.asarray(v)[good][..., None] - np.asarray(c)); j = x.argmin(-1); return float((x[np.arange(len(j)), j] / np.asarray(m)[j]).min())


def history(B, depth=2):
    """number that names the bit of a slot and the `depth` bits before it (slots before slot 0: the bit of slot 0, because a row starts from rest at the levels of slot 0); shape of B"""
    h = np.zeros(B.shape, int)
    for d in range(depth + 1):
        b = np.concatenate([np.repeat(B[..., :1], d, -1), B[..., :B.shape[-1] - d]], -1); h += b << d
    return h
