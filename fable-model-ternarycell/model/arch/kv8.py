# -*- coding: utf-8 -*-
"""kv8.py: products of a query with cached keys that stand in the gates of units (lane arch, PLAN8.md, Section 6, point 1).
Shape: one key-value head of the model: T cached keys of 256 values, one query; the score of a token is a dot product of 256 products of two 8-bit numbers.
A  a cached 8-bit value as 6 trits in 6 cells (balanced ternary), query on the clock as 8 signed bits, rows of 16, parity: is the score exact? with the arms' noise? with a second read?
B  a cached value as ONE held level between the bits (a real weight between -1 and +1), nothing rounded: what is left of the score in dB
C  the values: the same with attention weights as input (8 bits, sizes from zero) over the cached tokens
Label: design arithmetic (one program); random keys and queries (normal numbers), not the model's.
usage: PY_VENV -B -X utf8 kv8.py out\\kv8.json"""
import json
import math
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import unit8 as U

rng = np.random.default_rng(20261227_5)
T, D, QN = 4096, 256, 6
SIG = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}                                        # hot arms, Part VII 11.3
R = dict(made_by="lane arch, kv8.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program)", tokens=T, head_dimension=D, queries=QN)


def q8(x):
    d = np.abs(x).max(-1, keepdims=True) / 127.0
    return np.rint(x / d).astype(np.int64), d


def odd(x):
    d = np.abs(x).max(-1, keepdims=True) / 255.0
    return np.clip(2 * np.rint((x / d + 255) / 2) - 255, -255, 255).astype(np.int64), d


def trits(k, n=6):
    """balanced ternary digits, lowest first"""
    out = []
    k = k.copy()
    for _ in range(n):
        r = ((k + 1) % 3) - 1
        out.append(r)
        k = (k - r) // 3
    assert (k == 0).all()
    return np.stack(out, -1)


K_, dk = q8(rng.normal(0, 1, (T, D)))
Q_, dq = odd(rng.normal(0, 1, (QN, D)))
ref = Q_ @ K_.T                                                                   # [query, token], integers
tr = trits(K_).astype(np.int32)                                                   # [token, dim, 6]
bits = U.digits(Q_.astype(np.int32), "SG1").astype(np.int32)                      # [query, dim, 8]
pl3, pl2 = 3 ** np.arange(6), 2 ** np.arange(8)
nz = (tr != 0).reshape(T, D // 16, 16, 6).sum(2)                                  # [token, row, trit place]


def scores(sigma, r):
    out = np.zeros((QN, T), np.int64)
    wrong = reads = 0
    for i in range(QN):
        p = tr[:, :, :, None] * bits[i][None, :, None, :]                         # [token, dim, trit, bit]
        c = p.reshape(T, D // 16, 16, 6, 8).sum(2)                                # [token, row, trit, bit]
        if sigma:
            v = c + r.normal(0, sigma * 4, c.shape)
            n = nz[:, :, :, None]
            d = n - 2 * np.rint((n - v) / 2)
            wrong += int((d != c).sum())
            c = d.astype(np.int64)
        reads += c.size
        out[i] = (c.sum(1) * pl3[:, None] * pl2[None, :]).sum((1, 2))
    return out, wrong, reads


s0, _, reads = scores(0, None)
R["A"] = dict(exact=bool(np.array_equal(s0, ref)), scores=int(ref.size), products=int(ref.size * D), reads=reads, reads_per_16_products=48, cells_per_value=6)
print("A. scores from held trits equal the integer result: %s (%d scores, %d reads, 6 cells per value, 48 reads per 16 products)" % (R["A"]["exact"], ref.size, reads))
for ps, s in SIG.items():
    s1, w, n = scores(s, np.random.default_rng(9))
    R["A"]["noise_%s" % ps] = dict(wrong_reads=w, reads=n, equal_scores=bool(np.array_equal(s1, ref)))
    print("   %s ps, noise of hot arms, parity: %d wrong of %d reads" % (ps, w, n))
R["B"] = []
for ps, s in SIG.items():
    for nm, x, y in (("8-bit query in one slot", Q_ / 255.0, K_ / 127.0), ("8-bit query in 8 slots, sums of the planes not rounded", None, K_ / 127.0)):
        r = np.random.default_rng(10)
        if x is not None:
            v = x @ y.T + r.normal(0, s * math.sqrt(D), (QN, T))
            e = (v - x @ y.T) * 255 * 127
        else:
            v = np.zeros((QN, T))
            for m in range(8):
                v += 2 ** m * r.normal(0, s * math.sqrt(D), (QN, T))
            e = v * 127
        db = 10 * math.log10(np.mean(ref.astype(float) ** 2) / np.mean(e ** 2))
        R["B"].append(dict(friction_ps=float(ps), how=nm, noise_steps=s, dB=db))
        print("B. %s ps, a cached value as one held level, %s: %.1f dB" % (ps, nm, db))
q = np.sqrt(np.mean((Q_ / 255.0) ** 2)); k = np.sqrt(np.mean((K_ / 127.0) ** 2))
e8 = 10 * math.log10(np.mean(ref.astype(float) ** 2) / np.mean(((Q_ * dq) @ ((K_ * dk) / dk).T / dq - ref) ** 2 + 1e-300)) if False else None
R["sizes"] = dict(query_rms_of_full_scale=float(q), key_rms_of_full_scale=float(k))
# 4 bits: what rounding the cached values to 15 levels costs, for scale
K4 = np.rint(K_ / 127.0 * 7)
db4 = 10 * math.log10(np.mean(ref.astype(float) ** 2) / np.mean((Q_ @ (K4 / 7 * 127).T - ref) ** 2))
R["four_bit_cache_dB"] = db4
print("   for scale: keys rounded to 15 levels (4 bits, one scale per key) keep %.1f dB of the 8-bit scores" % db4)
json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
