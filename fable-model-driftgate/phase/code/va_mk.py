# -*- coding: utf-8 -*-
"""VA: writes the configurations cfg_va_*.json (all fixed here before any circuit output of VA was looked at, except
where a line says 'added after ...'). Netlists as TASK.md; TRUE = +1, FALSE = -1 (clamp bits); every input and constant
source driven in every slot; every link 10 dB, phase 270 unless named; NOT = link phase 450."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ATH = 0.00384
BASE = dict(sch="RM", nc=240, P0=4.6428, axis=75.6, a_in=0.0197)
PH = 270.0; NOT = 450.0
REFB = [1, -1, -1, 1, -1, 1, 1, -1]
B01 = lambda x: 1 if x else -1
# A: 16 slots, (a, b) in this order, twice
ABSEQ = [(1, 1), (1, 0), (0, 1), (0, 0), (1, 0), (0, 1), (0, 0), (1, 1)] * 2
# B: P alternates T / F every slot; (a, b) changes every second slot (each set meets both programs)
BSETS = [(1, 1), (1, 0), (0, 1), (0, 0), (1, 0), (0, 1), (0, 0), (1, 1)]
BSEQ = [(a, b, 1 - (k % 2)) for (a, b) in BSETS for k in range(2)]
# C: b over 24 slots
CB = [0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0]


def ref_row(p, label, nsl, noise=0, seed0=0):
    bits = (REFB * ((nsl + 7) // 8))[:nsl]
    cells = [dict(name="s", level=0, bits=bits)]
    prev = "s"
    for k in range(1, 5):
        cells.append(dict(name="c%d" % k, level=k, ins=[[prev, 10.0, PH]])); prev = "c%d" % k
    return dict(label=label, p=p, noise=noise, seed0=seed0, cells=cells, kind="ref")


def half_adder(p, label, noise=0, seed0=0):
    n = len(ABSEQ)
    cells = [dict(name="a", level=0, bits=[B01(a) for a, b in ABSEQ]), dict(name="b", level=0, bits=[B01(b) for a, b in ABSEQ]),
             dict(name="T", level=0, bits=[1] * n), dict(name="F", level=0, bits=[-1] * n),
             dict(name="AND", level=1, ins=[["a", 10.0, PH], ["b", 10.0, PH], ["F", 10.0, PH]]),
             dict(name="OR", level=1, ins=[["a", 10.0, PH], ["b", 10.0, PH], ["T", 10.0, PH]]),
             dict(name="F2", level=1, bits=[-1] * n),
             dict(name="XOR", level=2, ins=[["OR", 10.0, PH], ["AND", 10.0, NOT], ["F2", 10.0, PH]]),
             dict(name="c2", level=2, ins=[["AND", 10.0, PH]]), dict(name="c3", level=3, ins=[["c2", 10.0, PH]]),
             dict(name="s3", level=3, ins=[["XOR", 10.0, PH]]), dict(name="s4", level=4, ins=[["s3", 10.0, PH]])]
    return dict(label=label, p=p, noise=noise, seed0=seed0, cells=cells, kind="HA")


def prog_gate(p, label, noise=0, seed0=0):
    cells = [dict(name="a", level=0, bits=[B01(x[0]) for x in BSEQ]), dict(name="b", level=0, bits=[B01(x[1]) for x in BSEQ]),
             dict(name="P", level=0, bits=[B01(x[2]) for x in BSEQ]),
             dict(name="G", level=1, ins=[["a", 10.0, PH], ["b", 10.0, PH], ["P", 10.0, PH]]),
             dict(name="f2", level=2, ins=[["G", 10.0, PH]]), dict(name="f3", level=3, ins=[["f2", 10.0, PH]])]
    return dict(label=label, p=p, noise=noise, seed0=seed0, cells=cells, kind="PG")


def accum(p, label, bseq, a0=1, noise=0, seed0=0, pL=0.1555, write=True):
    n = len(bseq)
    L = dict(name="L", level=0, cw=True, p=pL, bits=[B01(a0)] + [0] * (n - 1))
    if write:
        L["ins"] = [["XOR", 4.0, PH]]
    cells = [L, dict(name="b", level=0, bits=[B01(x) for x in bseq]),
             dict(name="T", level=0, bits=[1] * n), dict(name="F", level=0, bits=[-1] * n),
             dict(name="AND", level=1, ins=[["L", 8.5, PH], ["b", 10.0, PH], ["F", 10.0, PH]]),
             dict(name="OR", level=1, ins=[["L", 8.5, PH], ["b", 10.0, PH], ["T", 10.0, PH]]),
             dict(name="F2", level=1, bits=[-1] * n),
             dict(name="XOR", level=2, ins=[["OR", 10.0, PH], ["AND", 10.0, NOT], ["F2", 10.0, PH]]),
             dict(name="x3", level=3, ins=[["XOR", 10.0, PH]])]
    return dict(label=label, p=p, noise=noise, seed0=seed0, cells=cells, kind="ACC", a0=a0, bseq=bseq, write=write)


def latch_alone(p, label, n, a0=1, noise=0, seed0=0, pL=0.1555):
    return dict(label=label, p=p, noise=noise, seed0=seed0, kind="LATCH", a0=a0,
                cells=[dict(name="L", level=0, cw=True, p=pL, bits=[B01(a0)] + [0] * (n - 1))])


def dump(tag, circuits, nslots=16, **kw):
    c = dict(BASE, tag=tag, nslots=nslots, circuits=circuits); c.update(kw)
    json.dump(c, open(os.path.join(HERE, "cfg_va_%s.json" % tag), "w"))
    print(tag, "circuits", len(circuits), "rows", sum(len(x["cells"]) for x in circuits))


DEPTHS = [0.1259, 0.1407, 0.1555]
# ---- item 2: A without noise, three depths (+ the plain reference row that fixes the read axis at that depth)
for p in DEPTHS:
    dump("A_n0_p%.4f" % p, [ref_row(p, "ref_p%.4f" % p, 16), half_adder(p, "HA_n0_p%.4f" % p)])


def seed(p, mult, k, base=0):
    return base + 10000000 * mult + int(round(p * 1e4)) * 20000 + 10000 * k


# ---- item 3: A with thermal noise (0.1407: 20 rows in two configs of 10; 0.1259, 0.1555: 8) and twice thermal
dump("A_th_p0.1407_a", [half_adder(0.1407, "HA_th_p0.1407_s%d" % k, ATH, seed(0.1407, 1, k)) for k in range(10)])
dump("A_th_p0.1407_b", [half_adder(0.1407, "HA_th_p0.1407_s%d" % k, ATH, seed(0.1407, 1, k)) for k in range(10, 20)])
for p in (0.1259, 0.1555):
    dump("A_th_p%.4f" % p, [half_adder(p, "HA_th_p%.4f_s%d" % (p, k), ATH, seed(p, 1, k)) for k in range(8)])
dump("A_2th_p0.1407_a", [half_adder(0.1407, "HA_2th_p0.1407_s%d" % k, 2 * ATH, seed(0.1407, 2, k)) for k in range(10)])
dump("A_2th_p0.1407_b", [half_adder(0.1407, "HA_2th_p0.1407_s%d" % k, 2 * ATH, seed(0.1407, 2, k)) for k in range(10, 20)])
dump("A_2th_p0.1555", [half_adder(0.1555, "HA_2th_p0.1555_s%d" % k, 2 * ATH, seed(0.1555, 2, k)) for k in range(8)])
# ---- item 4: B (programmable gate) at 0.1407: no noise, thermal (8), twice thermal (8)
dump("B_p0.1407", [prog_gate(0.1407, "PG_n0")] + [prog_gate(0.1407, "PG_th_s%d" % k, ATH, seed(0.1407, 1, k, 300000000)) for k in range(8)]
     + [prog_gate(0.1407, "PG_2th_s%d" % k, 2 * ATH, seed(0.1407, 2, k, 300000000)) for k in range(8)])
# ---- item 6: C (accumulator): latch L at 0.1555 continuous; gated cells at 0.1407 (the headline depth)
PC = 0.1407
dump("C_n0", [ref_row(PC, "ref_p%.4f" % PC, 24), accum(PC, "ACC_n0_a1", CB, 1), accum(PC, "ACC_n0_a0", CB, 0),
              accum(PC, "HOLD_n0_a1", [0] * 24, 1), accum(PC, "HOLD_n0_a0", [0] * 24, 0),
              latch_alone(PC, "LALONE_n0_a1", 24, 1), latch_alone(PC, "LALONE_n0_a0", 24, 0)], nslots=24)
dump("C_th", [accum(PC, "ACC_th_a1_s%d" % k, CB, 1, ATH, seed(PC, 1, k, 400000000)) for k in range(8)]
     + [accum(PC, "HOLD_th_a1_s%d" % k, [0] * 24, 1, ATH, seed(PC, 1, k, 500000000)) for k in range(2)], nslots=24)
dump("C_2th", [accum(PC, "ACC_2th_a1_s%d" % k, CB, 1, 2 * ATH, seed(PC, 2, k, 400000000)) for k in range(8)]
     + [accum(PC, "HOLD_2th_a1_s%d" % k, [0] * 24, 1, 2 * ATH, seed(PC, 2, k, 500000000)) for k in range(2)], nslots=24)
dump("C_hold96_n0", [accum(PC, "HOLD96_n0_a1", [0] * 96, 1), latch_alone(PC, "LALONE96_n0_a1", 96, 1)], nslots=96)
# ---- item 7: A at 0.1407 on RM360
dump("A_n0_p0.1407_RM360", [ref_row(0.1407, "ref_p0.1407", 16), half_adder(0.1407, "HA_n0_p0.1407")], nc=360)
dump("A_th_p0.1407_RM360", [half_adder(0.1407, "HA_th_p0.1407_s%d" % k, ATH, seed(0.1407, 1, k)) for k in range(4)], nc=360)
# ---- item 5: D (single layer): depths given (absolute) + 0.85 / 0.90 / 0.95 x VA's onset for this cell (argument:
# VA's onset from va_cw_D_onset_single_RM240.json, VB's method; written 06:26 UTC before any D circuit output)
if len(sys.argv) > 1:
    on = float(sys.argv[1])
    DA = [0.109086, 0.115503, 0.121919]
    DO = [round(f * on, 6) for f in (0.85, 0.90, 0.95)]
    dump("D_n0_abs", sum([[ref_row(p, "ref_p%.6f" % p, 16), half_adder(p, "HA_n0_p%.6f" % p)] for p in DA], []), cell="single")
    if any(abs(e / d - 1) > 0.02 for e, d in zip(DO, DA)):
        dump("D_n0_on", sum([[ref_row(p, "ref_p%.6f" % p, 16), half_adder(p, "HA_n0_p%.6f" % p)] for p in DO], []), cell="single")
    for p in DA + DO:
        dump("D_th_p%.6f" % p, [half_adder(p, "HA_th_p%.6f_s%d" % (p, k), ATH, seed(p, 1, k, 600000000)) for k in range(8)], cell="single")
        dump("D_th4_p%.6f" % p, [half_adder(p, "HA_th_p%.6f_s%d" % (p, k), ATH, seed(p, 1, k, 600000000)) for k in range(4)], cell="single")
# reduced accumulator noise set (time): 2 rows thermal + 2 rows twice thermal
dump("C_th4", [accum(PC, "ACC_th_a1_s%d" % k, CB, 1, ATH, seed(PC, 1, k, 400000000)) for k in range(2)]
     + [accum(PC, "ACC_2th_a1_s%d" % k, CB, 1, 2 * ATH, seed(PC, 2, k, 400000000)) for k in range(2)], nslots=24)
