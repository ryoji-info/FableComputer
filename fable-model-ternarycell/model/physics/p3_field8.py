# -*- coding: utf-8 -*-
"""p3_field8.py (lane physics, Part VIII): K ternary cells (2 K arms A85S as to be built) on one strip pair.  FIELD CALCULATION with Part VII's p5_strip.capacitance (copy in p7, not changed; grid 1 nm) and p2_field.strips.
Cross-section along an arm (per metre of width): back gate, S gates 5 nm under the sheet, sheet, strip 5 nm above its last 46 nm, slit 8 nm, clock gate half.
 1. mV per count on ONE strip (peak, 1 THz), K = 1 ... 32, arms side by side and with 200 nm between them, reader's capacitance 0 ... 30 fF.
    One count = one cell of weight +1 = the arm at bit 1 minus the arm at bit 0 (the N arm counts with the opposite sign): hot step 0.5556 (0.85 ps), 0.3747 (0.40 ps) per arm pair, kinetic program.
    WITHOUT the strip's action on the arms here (that factor comes from the kinetic runs k2).
 2. what a strip picks up from the clock: P and N arms have exchanged clock halves, so equal arms cancel exactly; what is left when the slit of one arm is off by 1 or 2 nm, or one arm is 1 or 2 % wider.
 3. the slow step when a weight changes: strip against the outer and the inner S gate; per trit change; with Part VII's levels and with the weight on the inner gate alone.
 4. a strip with a wide head (T shape) for a long row: its capacitance and its share of the sheet's charge.
written: p3_field8.json ; printed: p3_field8.out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(HERE, "p7")
sys.path.insert(0, P7)
import p5_strip as p5

E, W = 1.602176634e-19, 0.686e-6
w1 = 2 * math.pi * 1e12
STEP = {"0.85": 0.5556, "0.40": 0.3747}
CLK = {"0.85": 104.4, "0.40": 150.6}                                          # mV peak on each gate half (part7 outer_components3)
T0 = time.time()
out = {}


def section(l1=46, slit=8, so=65, gap=46, over=230, air=20.0, t=10, head=None):
    """cross-section with outer and inner S gate as separate electrodes (as in Part VII's p2_slow.section); head = (width nm, bottom z nm, thickness nm): a wide head on the strip, joined to it by a stem 46 nm wide"""
    Lx = l1 + slit + over
    conds = [("bottom", -Lx, 60, -15, -10), ("So", -so, 0, -6, -5), ("Si", -Lx, -so - gap, -6, -5), ("sheet1", -l1, 0, 0, 0), ("sheet2", -so, -l1 - 1, 0, 0), ("rest", -Lx, -so - 1, 0, 0),
             ("strip", -l1, 5, 5, 5 + t), ("clock", -Lx, -l1 - slit, 5, 5 + t)]
    top = 200
    if head:
        w, zb, th = head
        conds.insert(6, ("stem", -l1, 5, 5 + t, zb))
        c = (-l1 + 5) // 2
        conds.insert(7, ("head", c - w // 2, c + w // 2, zb, zb + th))
        top = 400
    na, A = p5.capacitance(conds, -Lx, 260, -60, top, eps_air_above=air if not head else None)
    if head:                                                                  # one conductor: add rows and columns
        i, js = na.index("strip"), [na.index("stem"), na.index("head")]
        A = A.copy()
        for j in js:
            A[i, :] += A[j, :]
        for j in js:
            A[:, i] += A[:, j]
        keep = [k for k in range(len(na)) if k not in js]
        na, A = [na[k] for k in keep], A[np.ix_(keep, keep)]
    return {n: k for k, n in enumerate(na)}, A


def reduce_(ix, A):
    """numbers of one arm per metre of width: the sheet under the strip carries a given charge (the wave), the rest is held"""
    s, h = ix["strip"], ix["sheet1"]
    d = dict(ss=A[s, s], sh=A[s, h], hh=A[h, h], sc=A[s, ix["clock"]], hc=A[h, ix["clock"]])
    d["beta"] = d["sh"] / d["hh"]
    d["Cs"] = d["ss"] - d["sh"] ** 2 / d["hh"]
    d["kc"] = -(d["sc"] - d["sh"] * d["hc"] / d["hh"])                       # charge per volt of the clock gate that goes onto the strip
    return d


def gap_section(l1=46, slit=8, air=20.0, over=230, t=10):
    L = l1 + slit + over
    conds = [("bottom", -L, 60, -15, -10), ("strip", -l1, 5, 5, 5 + t), ("clock", -L, -l1 - slit, 5, 5 + t)]
    na, A = p5.capacitance(conds, -L, 260, -60, 200, eps_air_above=air)
    i = {n: k for k, n in enumerate(na)}
    return dict(ss=A[i["strip"], i["strip"]], sc=A[i["strip"], i["clock"]])


ix, A = section()
m = reduce_(ix, A)
gp = gap_section()
q1 = -E * 1e16 * 46e-9                                                        # charge of the sheet under the strip per unit of density and metre of width
one = abs(W * m["beta"] * q1 / (W * m["Cs"])) * 1e3
P7F = [r for r in json.load(open(os.path.join(P7, "p2_field.json"))) if r["strip_nm"] == 46 and r["n"] == 1 and r["gap_nm"] == 0 and r["load_fF"] == 0][0]
print("test: one arm, no load: %.2f mV per unit of density, source %.4f fF, clock share %.4f ; Part VII: %.2f mV, %.4f fF, %.4f" % (one, W * m["Cs"] * 1e15, m["kc"] / m["Cs"], P7F["mV_per_unit_of_the_sum"], P7F["source_fF"], abs(P7F["clock_share"])))
out["test_one_arm"] = dict(mV_per_unit=one, source_fF=W * m["Cs"] * 1e15, clock_share=m["kc"] / m["Cs"], part7=[P7F["mV_per_unit_of_the_sum"], P7F["source_fF"], abs(P7F["clock_share"])])
Csrc = W * m["Cs"]
Cg = 200e-9 * gp["ss"]
print("source capacitance of an arm %.4f fF ; 200 nm of space between two arms adds %.4f fF of strip capacitance" % (Csrc * 1e15, Cg * 1e15))
out["arm_source_fF"], out["space_200nm_fF"] = Csrc * 1e15, Cg * 1e15

print("\n1. one strip, mV peak per count at 1 THz, without the strip's action on the arms (0.85 ps | 0.40 ps)")
Q = abs(W * m["beta"] * q1)
rows = []
for g in (0, 1):
    print("  arms %s" % ("side by side" if not g else "200 nm apart"))
    for K in (1, 2, 4, 8, 16, 32):
        n = 2 * K
        s = "   K %2d (%4.1f um long):" % (K, n * 0.686 + (n - 1) * 0.2 * g)
        for CL in (0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0):
            tot = n * Csrc + (n - 1) * Cg * g + CL * 1e-15
            v = {t: Q / tot * STEP[t] * 1e3 for t in STEP}
            rows.append(dict(K=K, space_nm=200 * g, load_fF=CL, mV_per_count=v, own_fF=(tot - CL * 1e-15) * 1e15, share_of_the_free_voltage=(tot - CL * 1e-15) / tot, source_ohm=1 / (w1 * (tot - CL * 1e-15))))
            s += "  %4.1f fF %.3f | %.3f" % (CL, v["0.85"], v["0.40"])
        print(s + "  ; own capacitance %.2f fF, %.0f ohm at 1 THz" % (rows[-1]["own_fF"], rows[-1]["source_ohm"]))
out["mV_per_count"] = rows
Ih = Q * w1 * 1e6
print("  strip held at a fixed voltage: %.2f | %.2f uA peak per count, the same for every K" % (Ih * STEP["0.85"], Ih * STEP["0.40"]))
out["held_current_uA_per_count"] = {t: Ih * STEP[t] for t in STEP}

print("\n2. clock that the strip picks up directly.  A single arm without load: %.4f of the gate half's voltage (%.1f | %.1f mV).  In a cell the two arms have opposite clock halves." % (m["kc"] / m["Cs"], CLK["0.85"] * m["kc"] / m["Cs"], CLK["0.40"] * m["kc"] / m["Cs"]))
kc0 = W * m["kc"]
mis = []
for nm, kcN in (("equal arms", kc0), ("slit of one arm 7 nm in place of 8", W * reduce_(*section(slit=7))["kc"]), ("slit of one arm 9 nm in place of 8", W * reduce_(*section(slit=9))["kc"]), ("one arm 1 % wider", kc0 * 1.01), ("one arm 2 % wider", kc0 * 1.02)):
    dq = kcN - kc0                                                            # charge per volt left over in one cell
    e = dict(case=nm, left_over_of_one_arms_share=dq / kc0, per_cell={})
    for t in ("0.85", "0.40"):
        steps = abs(dq) * CLK[t] * 1e-3 / (Q * STEP[t])                       # in steps of the read (both are charges on the same strip, so load and K drop out)
        e["per_cell"][t] = dict(steps_of_the_read=steps, rms_row_of_16_if_random_sign=steps * 4)
    mis.append(e)
    print("   %-36s: %+.4f of one arm's share left ; in steps of the read, one cell: %.4f | %.4f ; a row of 16 with random signs: %.3f | %.3f" % (nm, e["left_over_of_one_arms_share"], e["per_cell"]["0.85"]["steps_of_the_read"], e["per_cell"]["0.40"]["steps_of_the_read"], 4 * e["per_cell"]["0.85"]["steps_of_the_read"], 4 * e["per_cell"]["0.40"]["steps_of_the_read"]))
s1 = {t: kc0 * CLK[t] * 1e-3 / (Q * STEP[t]) for t in STEP}
print("   without the exchange every arm would add %.2f | %.2f steps of clock ; 32 arms %.0f | %.0f steps (peak, on one strip)" % (s1["0.85"], s1["0.40"], 32 * s1["0.85"], 32 * s1["0.40"]))
out["clock_pickup"] = dict(share_one_arm_no_load=m["kc"] / m["Cs"], steps_per_arm_without_exchange=s1, mismatch=mis)

print("\n3. slow step when a weight changes (S gates move, the sheet's potential follows its side contacts; as Part VII's p2_slow, calculation A, 353 K)")
sys.path.insert(0, P7)
import kin_arm as ka
EF1 = ka.HBAR * 1e6 * math.sqrt(math.pi * 1e16) / E
mu = lambda n, T: ka.mu_of(n, T) * EF1 * math.sqrt(n)
s, h, h2, So, Si, rest = [ix[k] for k in ("strip", "sheet1", "sheet2", "So", "Si", "rest")]
dphi_o = mu(1.2, 353.0) - mu(2.0, 353.0)                                      # outer region, bit 0 -> bit 1 (L -> H)
dphi_i = mu(2.0, 353.0) - mu(0.8, 353.0)                                      # inner region
QA_o = -W * ((A[s, h] + A[s, h2]) * dphi_o + A[s, So] * -0.298)               # charge the strip would take if held (V x F)
QA_i = -W * (A[s, rest] * dphi_i + A[s, Si] * 0.459)
print("   direct capacitance of the strip to: sheet under it %.4f, rest of the sheet over the outer gate %.4f, inner part of the sheet %.5f, outer S gate %.5f, inner S gate %.6f fF per um of width" % tuple(abs(A[s, k]) * 1e9 for k in (h, h2, rest, So, Si)))
sl = dict(sheet_step_outer_mV=dphi_o * 1e3, sheet_step_inner_mV=dphi_i * 1e3, per_load=[])
for K, CL in ((1, 0.5), (16, 0.0), (16, 2.0), (16, 6.0), (16, 30.0)):
    tot = 2 * K * W * m["ss"] + CL * 1e-15                                     # as p2_slow: the sheet held at the potential of its contacts
    wv = {t: Q / (2 * K * Csrc + CL * 1e-15) * STEP[t] * 1e3 for t in STEP}
    e = dict(K=K, load_fF=CL, one_arm_changes_mV=QA_o / tot * 1e3, zero_high_to_zero_low_mV=-2 * QA_o / tot * 1e3, plus_to_minus_mV=0.0, inner_gate_alone_one_arm_mV=QA_i / tot * 1e3, wave_step_mV=wv)
    # new random trits in the whole row: the sum of the outer levels per cell is 1.2 (+1, -1), 0.4 (zero-high), 2.0 (zero-low), zero cells in turn
    # a zero cell differs from a cell of weight +-1 by one arm's step, + for zero-high and - for zero-low ; expected square per cell of the change between two random draws: 2 x (1/3) x 1
    e["rms_new_random_row_mV"] = math.sqrt(2 * K / 3) * abs(QA_o) / tot * 1e3
    e["rms_new_random_row_inner_gate_alone_mV"] = math.sqrt(2 * K / 3) * abs(QA_i) / tot * 1e3
    sl["per_load"].append(e)
    print("   K %2d, %4.1f fF: one arm changes its levels %+.3f mV on each strip (the same sign at both ends) ; +1 to -1: 0 ; a new random row %.2f mV rms ; weight on the inner gate alone: one arm %+.4f mV, new random row %.4f mV rms ; the wave's step %.3f | %.3f mV" % (K, CL, e["one_arm_changes_mV"], e["rms_new_random_row_mV"], e["inner_gate_alone_one_arm_mV"], e["rms_new_random_row_inner_gate_alone_mV"], wv["0.85"], wv["0.40"]))
out["slow_step"] = sl

print("\n4. a strip with a wide head for a long row (all hBN up to the head's top; the head stands over the clock gate and over the space beyond the end)")
heads = []
for w_, zb, th in ((200, 55, 100), (300, 75, 150), (200, 105, 100)):
    ih, Ah = section(head=(w_, zb, th))
    mh = reduce_(ih, Ah)
    e = dict(head_nm=w_, head_bottom_nm=zb, head_thickness_nm=th, source_fF_per_arm=W * mh["Cs"] * 1e15, extra_fF_per_um=(mh["Cs"] - m["Cs"]) * 1e9, beta=abs(mh["beta"]), beta_plain=abs(m["beta"]), clock_share=mh["kc"] / mh["Cs"], capacitance_to_the_clock_gate_fF_per_um=abs(Ah[ih["strip"], ih["clock"]]) * 1e9, ohm_per_um_at_4e8=4e-8 / (w_ * th * 1e-18) * 1e-6)
    heads.append(e)
    print("   head %d nm wide, %d nm thick, its bottom %d nm above the sheet: source %.3f fF per arm (%.3f fF per um more than the plain strip), share of the sheet's charge %.3f (plain %.3f), clock share %.3f ; to the clock gate %.3f fF per um ; metal %.1f ohm per um at 4e-8 ohm m" % (w_, th, zb, e["source_fF_per_arm"], e["extra_fF_per_um"], e["beta"], e["beta_plain"], e["clock_share"], e["capacitance_to_the_clock_gate_fF_per_um"], e["ohm_per_um_at_4e8"]))
out["strip_with_head"] = heads
out["reduced"] = {k: float(v) for k, v in m.items()}
json.dump(out, open(os.path.join(HERE, "p3_field8.json"), "w"), indent=1)
print("time %.0f s, written %s" % (time.time() - T0, time.strftime("%Y-%m-%d %H:%M:%S")))
