# -*- coding: utf-8 -*-
"""u1_unit.py (ternary unit, 26 December 2026): the unit's arithmetic on a dot product of Bonsai's shape, with the read errors that the arm models give.  Plain numpy, no package program.
A dot product of 5,120 ternary weights with activations in llama.cpp's Q8_0 form (blocks of 32 int8 values with one scale; Part III 5.1: Student-t activations, 4 degrees of freedom, give 42.5 dB).
The unit takes the activations bit plane by bit plane (8 slots, two's complement, lowest plane first).  A read is the count of K cells: sum of weight x input, rounded to a whole count by the reader.
Two ways to put an input bit on the clock:
  on-off : burst present for bit 1, absent for bit 0; the count is sum w b.
  sign   : burst in every slot, plus for bit 1, minus for bit 0; the count is sum w s (s = +-1); sum w b = (count + sum of the group's weights) / 2.  The sum of the group's weights is taken as known
           ("known"), or read by the unit itself in a ninth slot with every burst plus ("read").  Valid counts lie 2 apart (their parity is that of the number of nonzero weights); "parity" uses this.
Errors of a read, all in steps of one cell:
  sigma  thermal noise of one cell (two arms); a read of K cells has sigma sqrt(K)
  mis    each cell's own fixed offset when its burst is on (unequal arms after the trim), normal with this rms
  heat   on-off only: the step of a cell whose burst was also on in the slot before is larger by this share (kinetic program, k1)
Printed: the Q8_0 error alone (the yardstick), the unit's own error against the exact integer result, share of wrong reads, and whether the unit's error power stays below Q8_0's (Part III's rule).
usage: python u1_unit.py [trials] [out.json]"""
import json
import sys

import numpy as np

N, BLK = 5120, 32
PW = np.array([1, 2, 4, 8, 16, 32, 64, -128], float)


def data(trials, rng):
    w = rng.integers(-1, 2, (trials, N)).astype(np.int8)                    # ternary weights, a third each
    x = rng.standard_t(4, (trials, N))
    d = np.abs(x).reshape(trials, -1, BLK).max(2) / 127.0                   # Q8_0: one scale per block of 32
    q = np.rint(x.reshape(trials, -1, BLK) / d[:, :, None]).astype(np.int16)
    return w, x, d, q.reshape(trials, N)


def unit(w, q, K, mode, sigma, mis, heat, rng, ref="known", parity=False):
    """returns the block sums [trial, block] that the unit gives, and the share of reads that were wrong"""
    t = w.shape[0]
    u = (q.astype(np.int16) & 0xFF).astype(np.uint8)
    bits = ((u[:, :, None] >> np.arange(8)) & 1).astype(np.int8)            # [trial, input, plane]
    off = rng.normal(0, mis, (1, N)) if mis else 0.0
    wg = w.reshape(t, N // K, K).astype(float)
    tot = np.zeros((t, N // BLK))
    wrong, reads = 0, 0
    prev = np.zeros((t, N), np.int8)
    if mode == "sign":
        W = wg.sum(2)
        nz = (wg != 0).sum(2)
        if ref == "read":                                                   # ninth slot: every burst plus
            r = W + rng.normal(0, sigma * np.sqrt(K), W.shape) + (np.broadcast_to(off, w.shape).reshape(t, N // K, K).sum(2) if mis else 0.0)
            Wr = 2 * np.rint((r - nz) / 2) + nz if parity else np.rint(r)
            wrong += int((Wr != W).sum())
            reads += W.size
        else:
            Wr = W
    for p in range(8):
        b = bits[:, :, p].astype(float)
        s = 2 * b - 1 if mode == "sign" else b
        cell = w * s
        true = cell.reshape(t, N // K, K).sum(2)
        a = cell.copy()
        if heat and mode == "onoff":
            a = a * (1 + heat * prev)
        if mis:
            a = a + off * s
        r = a.reshape(t, N // K, K).sum(2) + rng.normal(0, sigma * np.sqrt(K), true.shape)
        if mode == "sign" and parity:
            c = 2 * np.rint((r - nz) / 2) + nz
        else:
            c = np.rint(r)
        wrong += int((c != true).sum())
        reads += true.size
        if mode == "sign":
            c = (c + Wr) / 2
        tot += PW[p] * c.reshape(t, N // BLK, BLK // K).sum(2)
        prev = bits[:, :, p]
    return tot, wrong / reads


if __name__ == "__main__":
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    rng = np.random.default_rng(20261227)
    w, x, d, q = data(trials, rng)
    y = (w * x).sum(1)
    exact = (w.astype(float) * q).reshape(trials, -1, BLK).sum(2)           # the exact block sums of the quantised activations
    yq = (exact * d).sum(1)
    Py, Pq = (y ** 2).mean(), ((yq - y) ** 2).mean()
    print("%d dot products of %d ternary weights, Student-t activations in Q8_0 blocks of %d" % (trials, N, BLK))
    print("Q8_0's own error: %.1f dB (Part III 5.1: 42.5 dB)" % (10 * np.log10(Py / Pq)))
    out = []
    # sigma of one cell from the fluid model's rows of 16 (s2_read): 0.0618 / 4 and 0.0859 / 4; hot arms by Part VII's F for one cell (24, 16): 0.5 / F ... see the cases
    CASES = []
    for name, sig in (("0.85 ps, cold electrons (fluid model)", 0.0618 / 4), ("0.40 ps, cold electrons (fluid model)", 0.0859 / 4), ("0.85 ps, hot arms (Part VII's F 24 for a cell)", 0.5 / 24), ("0.40 ps, hot arms (Part VII's F 16 for a cell)", 0.5 / 16)):
        for K in (8, 16, 32):
            CASES.append((name, K, "onoff", sig, 0.0, 0.0, "known", False))
        CASES.append((name, 16, "sign", sig, 0.0, 0.0, "known", False))
        CASES.append((name, 16, "sign", sig, 0.0, 0.0, "known", True))
        CASES.append((name, 16, "sign", sig, 0.0, 0.0, "read", True))
        CASES.append((name, 32, "sign", sig, 0.0, 0.0, "known", True))
    extra = json.loads(sys.argv[3]) if len(sys.argv) > 3 else []
    for name, sig in (("0.85 ps, hot arms", 0.5 / 24), ("0.40 ps, hot arms", 0.5 / 16)):
        for mis in (0.01, 0.03):
            CASES.append((name, 16, "onoff", sig, mis, 0.0, "known", False))
            CASES.append((name, 16, "sign", sig, mis, 0.0, "known", True))
        for h in extra:
            CASES.append((name, 16, "onoff", sig, 0.0, h, "known", False))
            CASES.append((name, 8, "onoff", sig, 0.0, h, "known", False))
    for name, K, mode, sig, mis, heat, ref, par in CASES:
        tot, wr = unit(w, q, K, mode, sig, mis, heat, np.random.default_rng(7), ref, par)
        yu = (tot * d).sum(1)
        Pu = ((yu - yq) ** 2).mean()
        db = 10 * np.log10(Py / Pu) if Pu > 0 else float("inf")
        both = 10 * np.log10(Py / ((yu - y) ** 2).mean())
        label = "%s, K %d, %s%s%s%s%s" % (name, K, "burst on or off" if mode == "onoff" else "sign of the burst", ", parity used" if par else "", ", offset read in a ninth slot" if ref == "read" else "",
                                          ", fixed offsets %.2f" % mis if mis else "", ", heat %+.3f" % heat if heat else "")
        print("  %-110s wrong reads %.2e ; unit's error %s dB ; with Q8_0's %.1f dB ; %s" % (label, wr, "none" if Pu == 0 else "%.1f" % db, both, "passes" if Pu <= Pq else "FAILS"))
        out.append(dict(case=name, K=K, mode=mode, sigma=sig, mis=mis, heat=heat, ref=ref, parity=par, wrong=wr, unit_dB=None if Pu == 0 else db, total_dB=both, passes=bool(Pu <= Pq)))
    if len(sys.argv) > 2:
        json.dump(dict(trials=trials, q8_dB=10 * np.log10(Py / Pq), cases=out), open(sys.argv[2], "w"), indent=1)
