# -*- coding: utf-8 -*-
"""check_cloud8.py: every number of the cloud record's counts.out and of its notes on swapped weights and tiers, worked out again (lane arch).
The record's program was read, not run; the values in brackets are typed from its outputs with the line they stand in.  Own arithmetic from the sources.
usage: PY_VENV -B -X utf8 check_cloud8.py out\\check_cloud8.json"""
import json
import math
import sys
import time
from statistics import NormalDist

two_q = lambda F: math.erfc(F / math.sqrt(2))
M = [(10240, 5120, 48), (6144, 5120, 48), (5120, 6144, 48), (12288, 5120, 16), (1024, 5120, 16), (1024, 5120, 16), (5120, 6144, 16), (17408, 5120, 64), (17408, 5120, 64), (5120, 17408, 64), (248320, 5120, 1)]
macs = sum(a * b * c for a, b, c in M)
rows = []


def ck(what, here, record, verdict, tol=0.012, note=""):
    ok = None
    if isinstance(here, (int, float)) and isinstance(record, (int, float)):
        ok = abs(here - record) <= tol * abs(record)
    rows.append(dict(what=what, here=here, record=record, same=ok, verdict=verdict if ok is not False or verdict.startswith("differs") else "DIFFERS: " + verdict, note=note))
    print("%-88s %14s  record %14s  %s %s" % (what, "%.5g" % here if isinstance(here, float) else here, record, rows[-1]["verdict"], ("| " + note) if note else ""))


ck("ternary products per token = cells", macs, 25598361600, "confirmed", 0)
ck("input values per token, one vector per use of a matrix", sum(b * c for a, b, c in M), 2905088, "confirmed", 0, "only 2,167,808 are different values: q, k, v and gate share one input, and so do FFN gate and up")
ck("output values per token", sum(a * c for a, b, c in M), 4147712, "confirmed", 0)
ck("weight groups of 128", macs // 128, 199987200, "confirmed", 0)
ck("sheet alone, cm2", 2 * macs * 0.585 * 0.686e-8, 205, "confirmed")
ck("sheet with 200 nm between arms, cm2", 2 * macs * 0.585 * 0.886e-8, 265, "confirmed", note="no space along the arms; with 200 nm there too it is 356 cm2")
ck("held nodes", 2 * macs, 5.12e10, "confirmed for the inner S gates alone", note="the level sets of the cell move the outer S gates too: 1.02e11 nodes if both are held")
ck("bits per weight in the file", 28 * 8 / 128, 1.76, "confirmed (1.75 for the packing, 1.76 for the file)")
for K, F in ((1, 4.70), (2, 4.56), (4, 4.41), (8, 4.26), (16, 4.10), (32, 3.94), (64, 3.77), (128, 3.59)):
    p = (2 / 3) / 12 * K / 21845
    ck("F needed at K = %d" % K, NormalDist().inv_cdf(1 - p / 2), F, "confirmed", 0.002, "" if K <= 32 else "but a read cannot cover more than 32 cells while each block of 32 activations has its own scale")
for ps, F2, a, b, c in ((0.85, 24, 21.5, 15.5, 20.2), (0.40, 16, 18.0, 12.0, 16.7)):
    s = 0.5 / F2
    q = math.sqrt(10 ** 4.25 / 12)                                            # activation size that gives 42.5 dB, in steps of the 8-bit block
    ck("unrounded sum, signed clock, %.2f ps, dB" % ps, 10 * math.log10((2 / 3) * (q / 127) ** 2 / s ** 2), a, "confirmed", 0.005)
    ck("unrounded sum, clock from 0 to 1, %.2f ps, dB" % ps, 10 * math.log10((2 / 3) * (q / 254) ** 2 / s ** 2), b, "confirmed", 0.006)
    ck("unrounded bit planes, %.2f ps, dB" % ps, 10 * math.log10((2 / 3) * q * q / (s * s * 21845)), c, "confirmed", 0.005)
for ps, e_rec, e_clk, rec in ((0.85, 0.81e-15, 0.48e-15, 0.08), (0.40, 1.13e-15, 0.80e-15, 0.12)):
    ck("clock energy per token, bursts on or off, %.2f ps, mJ" % ps, macs * 8 * 0.5 * e_clk * 1e3, rec, "too high in the record", 0.012,
       "the record takes %.2f fJ, which holds 0.33 fJ of S-gate charging that a held weight does not need; the clock alone is %.2f fJ" % (e_rec * 1e15, e_clk * 1e15))
for K, lo, hi in ((1, 4.51, 7.78), (16, 0.282, 0.486), (128, 0.0352, 0.0608)):
    r = macs / K * 8
    ck("reads at K = %d with 22 pJ, J per token" % K, r * 22e-12, lo, "arithmetic confirmed", 0.01, "" if K == 1 else ("a read of a row of 16 with the same parts takes 14 to 32 slots, not one: 2.6 to 5.9 J (machine8.json)" if K == 16 else "a row of 128 spans four activation scales"))
ck("weights from memory, J per token", 5.669e9 * 8 * 4e-12, 0.18, "confirmed", 0.02)
ck("memory traffic at 32 k with streamed weights, GB", 5.669 + 0.3138 + 2.1475, 8.13, "confirmed", 0.001)
ck("memory traffic at 32 k with held weights, GB", 0.3138 + 2.1475, 2.46, "confirmed", 0.001)
ck("sums that leave unscaled at 16 bits, GB per token", macs / 32 * 2 / 1e9, 0.40, "four times the record's", 0.01, "the record sends one sum per weight group of 128; with activation blocks of 32 it is one per block, 800 M")
ck("activations out if scaled and added beside the array, MB", 4147712 * 2 / 1e6, 8.3, "confirmed", 0.01)
for ps, a, b, line, tile, n in ((0.85, 16.7, 24.9, 0.67, 10.8, 48), (0.40, 23.9, 44.8, 1.10, 17.7, 29)):
    ck("cell with its clock on, %.2f ps, uW" % ps, a + b, 42 if ps == 0.85 else 69, "confirmed", 0.02)
    ck("unit of 256 cells, %.2f ps, mW" % ps, 256 * (a + b) / 1e3, tile, "confirmed", 0.02)
    ck("cells that 2 mW feed, %.2f ps" % ps, 2000 / (a + b), n, "confirmed", 0.02)
ck("FFN gate matrix at once, 0.85 ps, kW", 17408 * 5120 * 41.6e-6 / 1e3, 3.7, "confirmed", 0.02, "FFN gate and up have the same input and run together: 7.4 kW")
ck("FFN gate matrix at once, 0.40 ps, kW", 17408 * 5120 * 68.7e-6 / 1e3, 6.1, "confirmed", 0.02)
ck("tokens per second of one unit", 32 * 69e9 / macs, 86.27, "confirmed", 0.001)
ck("gate data of a unit, Tbit/s", 512 / (8 * 14.49e-12) / 1e12, 4.42, "confirmed", 0.002)
ck("cells of one tier, one block per tier, M", (macs - 248320 * 5120) / 64 / 1e6, 400, "differs a little", 0.012, "400 M is all cells over 64; the LM head (1.27 G) needs 3 to 4 tiers of its own, so 68 tiers of 372 to 383 M cells")
ck("a 5,120 x 5,120 matrix, cm2 with gaps", 5120 * 5120 * 2 * 0.585 * 0.886e-8, 0.27, "confirmed", 0.01)
ck("what moves between tiers, MB per token at 16 bits", 64 * 5120 * 2 / 1e6, 8.3, "differs", 0.01, "8.3 MB is every output of every matrix; from tier to tier only the 5,120 values between two blocks climb, 0.66 MB")
rows.append(dict(what="readers and burst switches sit in the two edge columns of a tier", here="not possible", record="stated", same=False, verdict="DIFFERS",
                 note="rows are 16 cells (28 um) long, so every unit needs its own readers; a 1-THz burst loses 1.1 to 8.6 dB per mm (Part VII, Table 15) and a tier is 20 mm wide, 22 to 171 dB. Only digital data can cross a tier."))
print(rows[-1]["what"], "|", rows[-1]["note"])
n_same = sum(r["same"] is True for r in rows)
print("%d of %d numbers the same within the stated tolerance" % (n_same, len(rows)))
json.dump(dict(made_by="lane arch, check_cloud8.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program); check of the cloud record", same=n_same, checked=len(rows), rows=rows), open(sys.argv[1], "w", encoding="utf-8"), indent=1)
