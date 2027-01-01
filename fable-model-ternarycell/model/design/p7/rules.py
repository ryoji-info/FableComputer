# -*- coding: utf-8 -*-
"""Read rules 1 to 9 of Part VI's Appendix C, written from its text, and rows of 17 slots for designs of a mirrored arm or for the quarter cell (lane C)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import SEQ, READS

AB = np.array(SEQ[1:])
a_, b_ = AB[:, 0] == 1, AB[:, 1] == 1
SUM, CAR, ORR = a_ != b_, a_ & b_, a_ | b_
TH = np.radians(np.arange(0, 360, 0.5))


def axes(ZA, ZB):
    """from the noise-free pair, counted slots 1..16, one read end: axis, threshold, margin of SUM, CARRY, OR and the noise-free projections"""
    D, P = ZA - ZB, ZA + ZB
    t = np.angle(D[a_ & ~b_].mean())
    v = (D * np.exp(-1j * t)).real
    lo, hi = np.abs(v[SUM]).min(), np.abs(v[~SUM]).max()
    out = {"SUM": dict(axis=t, c=(lo + hi) / 2, m=(lo - hi) / 2, v=v)}
    pr = (P[None] * np.exp(-1j * TH)[:, None]).real
    for k, one in (("CARRY", CAR), ("OR", ORR)):
        gap = pr[:, one].min(1) - pr[:, ~one].max(1)
        i = int(np.argmax(gap))
        out[k] = dict(axis=TH[i], c=(pr[i, one].min() + pr[i, ~one].max()) / 2, m=gap[i] / 2, v=pr[i])
    return out


def decide(ax, ZA, ZB):
    """noisy pairs [pairs, 16] with frozen axes: wrong outputs, spread, F, lowest right level"""
    D, P = ZA - ZB, ZA + ZB
    out = {}
    for k, one, Z in (("SUM", SUM, D), ("CARRY", CAR, P), ("OR", ORR, P)):
        x = ax[k]
        v = (Z * np.exp(-1j * x["axis"])).real
        lev = np.abs(v) - x["c"] if k == "SUM" else v - x["c"]
        right = np.where(one, lev, -lev)
        spread = math.sqrt(((v - x["v"][None]) ** 2).mean())
        ok = right > 0
        out[k] = dict(wrong=int((~ok).sum()), spread=spread, F=x["m"] / spread if spread > 0 else float("inf"), lowest=float(right[ok].min() / x["m"]) if ok.any() and x["m"] > 0 else float("nan"))
    return out


def quiet(ZA, ZB):
    """noise-free pair [17, reads]: per read end the margins and whether an output is wrong"""
    res = []
    for j in range(ZA.shape[1]):
        ax = axes(ZA[1:, j], ZB[1:, j])
        res.append({k: ax[k]["m"] for k in ax})
    return res


def levels(pair, arm):
    """level per slot of an arm (0 = A, 1 = B) for (bit 0, bit 1)"""
    return [pair[ab[arm]] for ab in SEQ]


def rows_of(base, arm):
    """base: a row of des.row_of (levels as pairs)"""
    r = dict(base)
    for k in ("Si", "SoL", "SoR", "So"):
        if k in r and isinstance(r[k], (tuple, list)):
            r[k] = levels(r[k], arm)
    return r
