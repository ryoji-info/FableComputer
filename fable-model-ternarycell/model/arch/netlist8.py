# -*- coding: utf-8 -*-
"""netlist8.py: what is left for the electronics after the reads, as an adder netlist that is run (lane arch).
For one activation block of 32 products (8-bit activation, ternary weight) every version hands a set of bits with place weights to an adder tree of full adders (3:2 counters) and
one ripple adder at the end.  Counted: full adders; checked: the sum is exact on random blocks.  Greedy reduction as in Part III (columns three at a time); a netlist check, not physics.
How the bits come about (sign input, odd activations q' = 2a - 255, parity known): the read of a row gives j = (n - c)/2, the number of cells that count -1, 0 <= j <= K, so
    block sum U' = 255 * n - 2 * sum over rows and slots of 2^m * j,     n = number of weights of the block that are not zero (a constant of the held weights).
Two kinds of reader: "binary" gives j as a binary number (ceil(log2(K + 1)) bits), "flash" gives K threshold bits of equal weight.
D1 (bursts on or off, three levels): two threshold bits per read, sum(t b) = t1 + t2 - 1.
usage: PY_VENV -B -X utf8 netlist8.py out\\netlist8.json"""
import json
import math
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import unit8 as U

N = 20000


def fa(a, b, c):
    return a ^ b ^ c, (a & b) | (a & c) | (b & c)


def add_tree(cols):
    """cols: {place: list of bit arrays}.  Returns (sum as int64, number of full adders in the tree, stages, full adders of the last ripple adder)."""
    n_fa, stages = 0, 0
    cols = {c: list(v) for c, v in cols.items() if v}
    while max(len(v) for v in cols.values()) > 2:
        stages += 1
        nxt = {}
        for c in sorted(cols):
            v = cols[c]
            k = len(v) // 3
            for i in range(k):
                s, co = fa(v[3 * i], v[3 * i + 1], v[3 * i + 2])
                nxt.setdefault(c, []).append(s)
                nxt.setdefault(c + 1, []).append(co)
            nxt.setdefault(c, []).extend(v[3 * k:])
        n_fa += sum(len(v) // 3 for v in cols.values())
        cols = nxt
    lo, hi = min(cols), max(cols)
    zero = np.zeros_like(next(iter(cols.values()))[0])
    out = np.zeros(zero.shape, np.int64)
    carry, ripple = zero, 0
    for c in range(lo, hi + 1):
        v = cols.get(c, [])
        a = v[0] if len(v) > 0 else zero
        b = v[1] if len(v) > 1 else zero
        s, carry = fa(a, b, carry)
        ripple += 1
        out += s.astype(np.int64) << c
    out += carry.astype(np.int64) << (hi + 1)
    return out, n_fa, stages, ripple


rng = np.random.default_rng(20261227_4)
t = rng.integers(-1, 2, (N, 32)).astype(np.int8)
a = rng.integers(0, 256, (N, 32)).astype(np.int32)
a[:, :2] = np.where(rng.random((N, 2)) < 0.3, 255, a[:, :2])                        # the ends of the range as well
qo = 2 * a - 255
ref_odd = (t.astype(np.int64) * qo).sum(1)
nz = (t != 0).sum(1)
R = dict(made_by="lane arch, netlist8.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program); a netlist check, not physics", blocks=N, rows=[])


def note(name, reads, bits, res, exact):
    s, n_fa, st, rip = res
    R["rows"].append(dict(version=name, reads=reads, bits_into_the_tree=bits, full_adders_tree=n_fa, stages=st, ripple=rip, full_adders=n_fa + rip, exact=bool(exact)))
    print("%-34s reads %3d  bits %3d  tree %3d full adders in %2d stages + ripple %2d = %3d   exact on %d blocks: %s" % (name, reads, bits, n_fa, st, rip, n_fa + rip, N, exact), flush=True)


# Part III's own lane: select identity, 32 x 8 bits, sign bit inverted: must give 236 full adders in 8 stages and a 12-bit ripple adder
q = a - 128
q = np.where(q == -128, -127, q)
u8 = (q & 0xFF).astype(np.int64)
p, m = (t == 1).astype(np.uint8), (t == -1).astype(np.uint8)
cols = {}
for b in range(8):
    bit = ((u8 >> b) & 1).astype(np.uint8)
    x = (p & bit) | (m & (1 - bit))
    if b == 7:
        x = 1 - x
    cols[b] = [x[:, i] for i in range(32)]
res = add_tree(cols)
U_ = res[0] + (t == -1).sum(1) - 32 * 128
note("direct tree (Part III's lane)", 0, 256, res, np.array_equal(U_, (t.astype(np.int64) * q).sum(1)))
R["part_III_check"] = dict(full_adders=res[1], stages=res[2], ripple=res[3], part_III=dict(full_adders=236, stages=8, ripple=12), passed=(res[1], res[2], res[3]) == (236, 8, 12))
print("Part III prints 236 full adders in 8 stages and a 12-bit ripple adder:", R["part_III_check"]["passed"])

# D1: three levels per read, bursts on or off, two's complement
cols = {}
for b in range(8):
    bit = ((u8 >> b) & 1).astype(np.int8)
    c = t * bit
    if b == 7:
        c = -c                                                                      # the top place counts negative: thresholds exchanged
    cols[b] = [(c[:, i] > -1).astype(np.uint8) for i in range(32)] + [(c[:, i] > 0).astype(np.uint8) for i in range(32)]
res = add_tree(cols)
note("D1, two thresholds per read", 256, 512, res, np.array_equal(res[0] - 32 * 255, (t.astype(np.int64) * q).sum(1)))

dg = U.digits(qo, "SG1")                                                            # [block, input, slot], +1 or -1
for K in (2, 4, 8, 16, 32):
    c = (t[:, :, None].astype(np.int32) * dg).reshape(N, 32 // K, K, 8).sum(2)
    n = (t != 0).reshape(N, 32 // K, K).sum(2)
    j = (n[:, :, None] - c) // 2
    assert ((n[:, :, None] - c) % 2 == 0).all() and j.min() >= 0 and j.max() <= K
    nb = math.ceil(math.log2(K + 1))
    for kind in ("binary", "flash"):
        cols = {}
        for s in range(8):
            for r in range(32 // K):
                if kind == "binary":
                    for b in range(nb):
                        cols.setdefault(s + b, []).append(((j[:, r, s] >> b) & 1).astype(np.uint8))
                else:
                    for h in range(K):
                        cols.setdefault(s, []).append((j[:, r, s] > h).astype(np.uint8))
        res = add_tree(cols)
        bits = sum(len(v) for v in cols.values())
        note("D%d, sign input, %s reader" % (K, kind), 8 * 32 // K, bits, res, np.array_equal(255 * nz - 2 * res[0], ref_odd))
# A2: digits -3 -1 1 3, K = 16: c = sum t d has the parity of n; j = (3 n - c)/2, 0 <= j <= 3 K
dg = U.digits(qo, "SG2")
for K in (4, 16):
    c = (t[:, :, None].astype(np.int32) * dg).reshape(N, 32 // K, K, 4).sum(2)
    n = (t != 0).reshape(N, 32 // K, K).sum(2)
    j = (3 * n[:, :, None] - c) // 2
    nb = math.ceil(math.log2(3 * K + 1))
    cols = {}
    for s in range(4):
        for r in range(32 // K):
            for b in range(nb):
                cols.setdefault(2 * s + b, []).append(((j[:, r, s] >> b) & 1).astype(np.uint8))
    res = add_tree(cols)
    note("A2, K = %d, binary reader" % K, 4 * 32 // K, sum(len(v) for v in cols.values()), res, np.array_equal(255 * nz - 2 * res[0], ref_odd))
d = R["rows"][0]["full_adders"]
for r in R["rows"]:
    r["share_of_the_direct_tree"] = r["full_adders"] / d
print("share of the direct tree's adders: " + "; ".join("%s %.0f %%" % (r["version"], 100 * r["share_of_the_direct_tree"]) for r in R["rows"][1:]))
R["all_exact"] = all(r["exact"] for r in R["rows"])
json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
