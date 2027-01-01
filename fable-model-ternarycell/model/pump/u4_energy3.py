# -*- coding: utf-8 -*-
"""u4_energy3.py (lane pump, U4): the energy per token with Part IV's pumped pairs in place of the mixers, their oscillators, the amplifiers, the converters and the 1-THz source.  THIRD FORM, the one that counts.
DESIGN ARITHMETIC (one program) on in-model numbers of this lane (one program).
What changed against u4_energy2.py: the strips hang at the far end of the pair's stub (u4_points3.py) ; the pair's and the arms' noise: the smaller F of two methods, the linear noise at the time of the read (u3_linear3.py; it agrees with two counts at the true noise) and the lower end of the 95 % interval of counts at raised noise (u3_raised.py) ;
  the line pairs are those that reach the wanted voltage with kinetic arms on their line (u4_line_pump3.py: 25 % pump and three cells at 0.85 ps, 30 % and two cells at 0.40 ps).
Unit, token, latch, memory, host, efficiencies: as in u4_energy.py.
  reader   one pair per tap (m 1 on 4 cells, m 2 on 2 cells), the K thresholds one after another ; a decision may be taken 1, 3 or 5 times, majority
  room     what the pair's tank leaves (its metal, u4_points3.json) must carry the latch and the wires.  The record's latch takes 190 mV through 0.3 fF onto its node of 1.12 fF, a swing of 40 mV there ; at another level the coupling is chosen for the same swing (inferred).
           At least 0.15 fF must be left for wires on each side (about one micrometre of wire: assumed).  The latch hangs at the tank, where the level is lower than on the strip (stub)
  errors   normal law ; F of a decision = one count / root( (pair and arms, counted)^2 + fixed^2 ), fixed error = lane design's middle budget for a tap ; less than one wrong read per token
  pump     real power per pair = reactive power / Q of its feed (7.2; ends 10 and 5: Part IV, 11.6) + what the pair takes ; on for the whole read
written: u4_energy3.json, printed: u4_energy3.out"""
import hashlib
import json
import math
import os
import time

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
ARCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arch2", "result_arch2.json")
A2 = json.load(open(ARCH, encoding="utf-8"))
PT, LINE, LP = L("u4_points3.json"), L("u2_load2.json"), L("u4_line_pump3.json")
CN = L("u3_raised_scan_85.json")["rows"] + L("u3_raised_scan_40.json")["rows"]
LI = {(r["friction_ps"], r["K"], r["pump"], r["slots"]): r for r in L("u3_linear3_85.json")["rows"] + L("u3_linear3_40.json")["rows"]}
W, BITS, SLOT = 25598361600, 8, 14.49e-12
IC = {"0.85": 80.38176798418706, "0.40": 54.20995043857972}
HOT = {"0.85": 0.02775637324973968, "0.40": 0.04134127305265749}
FIX = {True: {"0.85": 0.067, "0.40": 0.077}, False: {"0.85": 0.177, "0.40": 0.205}}
CARD, LAT_W, LAT_T = 1.95, 6.6e-3, 10.87e-12
ETA_LASER, ETA_BEST_1THZ, P_CHIP = 0.8e-6, 0.002, 0.6e-6
Q0, QLO, QHI, P0, LEVEL = 7.2, 5.0, 10.0, 1 / 3, 110.0
CX, SWING, WIRE = 1.12, 190.0 * 0.3 / 1.42, 0.15                               # fF of the latch's node (record), mV that it needs there, fF left for wires at least (assumed)
LS, RK, WC = 100.0e-3 * 2.0 / 150.0, 0.001, 2 * math.pi * 1.076                 # the stub: nH, kohm ; carrier, rad/ps
MK = {4: 1.0, 2: 2.0}
MEM, HOST, ADD = dict(held=0.079, shared=0.090, swapped=0.260), 0.005, {4: 0.00013, 2: 0.00017}
FS = ("0.85", "0.40")


def n1(K):
    return sum(math.comb(K, n) * (1 - P0) ** n * P0 ** (K - n) * (2 - 2.0 ** (1 - n)) for n in range(1, K + 1))


def cell(f, K):
    return PT["cells"]["%s, %d cells" % (f, K)]


def pt(f, K, p, N):
    """operating point with its counted F"""
    q = [q for q in PT["points"] if q["friction_ps"] == f and q["K"] == K and abs(q["pump"] - p) < 1e-9 and q["slots"] == N][0]
    c = [r for r in CN if r["friction_ps"] == f and r["K"] == K and abs(r["pump"] - p) < 1e-9 and r["slots"] == N]
    k = cell(f, K)
    t = abs(1 + (RK + 1j * WC * LS) * (k["GL_mS"] + 1j * WC * k["C_there_fF"]))
    li = LI[(f, K, q["pump"], N)]["F_linear_at_the_read"] if c else None
    return dict(q, F_counted=c[0]["F"] if c else None, F_low=c[0]["F_low"] if c else None, F_linear=li, F_use=min(c[0]["F_low"], li) if c else None, counted=c[0] if c else None, tank_over_strip=t, latch_level_mV=q["level_mV"] * t)


def room(f, K, q):
    """fF per side: coupling to the latch, what the pair carries of it, what is left for wires"""
    s = SWING / q["latch_level_mV"]
    return CX * s / (1 - s), CX * s, cell(f, K)["for_latch_and_wires_fF"] - CX * s


def errors(f, K, F_rand, trim, votes):
    fx, pr = FIX[trim][f] * math.sqrt(K / 16), 1 / F_rand
    x, w = np.polynomial.hermite_e.hermegauss(60)
    w = w / w.sum()
    q = norm.sf((1 - fx * x) / pr)
    q = {1: q, 3: 3 * q ** 2 - 2 * q ** 3, 5: 10 * q ** 3 - 15 * q ** 4 + 6 * q ** 5}[votes]
    return 1 / math.hypot(pr, fx), float((w * q).sum())


def line(f):
    """the line pair that reaches the wanted voltage in the kinetic run"""
    r = max((q for q in LINE["rows"] if q["friction_ps"] == f and q.get("works")), key=lambda q: q["cells"])
    u = max((q for q in LP["line"] if q["friction_ps"] == f), key=lambda q: q["kinetic_line_mV"])
    return dict(r, supply_mW=u["kinetic_supply_mW"], efficiency=u["kinetic_efficiency"], pump=u["pump"], pump_mVA=u["pump_mVA"], pump_real_mW=u["pump_real_mW"], line_mV=u["kinetic_line_mV"], to_the_cells_uW=u["kinetic_uW_per_cell"] * u["cells"], fixed_load=dict(supply_mW=r["supply_mW"], efficiency=r["efficiency"]))


def unit(f, K, p, N, votes, trim, form="held", Q=Q0, F_rand=None):
    d, ln, m = pt(f, K, p, N), line(f), MK[K]
    F, share = errors(f, K, F_rand or d["F_use"], trim, votes)
    reads, slots = W * BITS / K, K * N * votes
    T = slots * SLOT
    per_line = math.ceil(16 / ln["cells"])
    e_read, e_line = reads * K * votes * d["energy_fJ"] * 1e-15 / m, W * BITS / 16 * per_line * ln["supply_mW"] * 1e-3 * T
    e_latch = reads * K * votes * LAT_W * LAT_T
    pr = (d["pump_mVA"] / Q + max(0.0, d["pump_real_mW"])) * 1e-3 / m
    pl = (ln["pump_mVA"] / Q + max(0.0, ln["pump_real_mW"])) * 1e-3
    pu_r, pu_l = reads * pr * T, W * BITS / 16 * per_line * pl * T
    base = e_read + e_line + e_latch + ADD[K] + MEM[form] + HOST
    pump = pu_r + pu_l
    nr, nl = 256 // K, 16 * per_line
    direct = nr * d["energy_fJ"] * 1e-15 / m / (N * SLOT) + nl * ln["supply_mW"] * 1e-3
    a = [(20 / 4.7778) ** 2, 2500 / 4.7778]
    rm = room(f, K, d)
    return dict(friction_ps=f, cells_per_tap=K, m=m, V=d["V"], pump=p, slots_per_decision=N, votes=votes, trimmed=trim, form=form, level_mV=d["level_mV"], latch_level_mV=d["latch_level_mV"], F_random=F_rand or d["F_use"], F_counted=d["F_counted"], F_counted_low=d["F_low"], F_linear=d["F_linear"], F_of_a_decision=F, wrong_per_one_count_decision=share, wrong_reads_per_token=reads * n1(K) * share, slots_per_read=slots, read_time_ps=T * 1e12,
                sign_rate_on_a_line_GBd=1e-9 / T, pairs_per_line=per_line, cells_per_line_pair=ln["cells"], beside_the_strip_fF=cell(f, K)["for_latch_and_wires_fF"], latch_coupling_fF=rm[0], left_for_wires_fF=rm[2], J=dict(reader_pairs=e_read, line_pairs=e_line, latches=e_latch, adders=ADD[K], memory=MEM[form], host=HOST), pump_J_at_2THz=dict(readers=pu_r, lines=pu_l, all=pump),
                pump_mW_per_pair=dict(reader=pr * 1e3, line=pl * 1e3), J_without_pump=base, J_ideal_pump=base + pump, J_laser_source=base + pump / ETA_LASER, J_if_0p2_percent=base + pump / ETA_BEST_1THZ, efficiency_for_the_card=pump / (CARD - base) if base < CARD else None,
                unit=dict(reader_pairs=nr, line_pairs=nl, direct_W=direct, pump_mW=1e3 * (nr * pr + nl * pl), sources_of_0p6_uW=(nr * pr + nl * pl) / P_CHIP), held_machine=dict(pairs=W / K + W / 16 * per_line, area_cm2=[(W / K + W / 16 * per_line) * x * 1e-8 for x in a]),
                tokens_per_s_at_253_W=dict(ideal=253 / (base + pump), laser=253 / (base + pump / ETA_LASER)))


def choose(f, K, trim, form="held", target=1.0, key="efficiency_for_the_card", all_=False):
    best, seen = None, []
    for r in CN:
        if r["friction_ps"] != f or r["K"] != K:
            continue
        q = pt(f, K, r["pump"], r["slots"])
        if q["level_mV"] < LEVEL or room(f, K, q)[2] < WIRE:
            continue
        for v in (1, 3, 5):
            o = unit(f, K, r["pump"], r["slots"], v, trim, form)
            if o["wrong_reads_per_token"] < target and o[key] is not None:
                seen.append(o)
                if best is None or o[key] < best[key]:
                    best = o
    return (best, seen) if all_ else best


if __name__ == "__main__":
    out = dict(what=__doc__.split("\n")[0], label="design arithmetic (one program) on in-model numbers (one program) and on published values as Part IV quotes them", arch2_sha256=hashlib.sha256(open(ARCH, "rb").read()).hexdigest(), chosen=[], allowed=[])
    for f in FS:
        ln = line(f)
        print("%s ps, line pair: %d cells, %.0f %% pump, line %.0f mV, %.2f mW direct, %.2f %% ; pump %.3f mW" % (f, ln["cells"], 100 * ln["pump"], ln["line_mV"], ln["supply_mW"], 100 * ln["efficiency"], ln["pump_mVA"] / Q0 + max(0, ln["pump_real_mW"])))
    for K in (4, 2):
        for trim in (True, False):
            for f in FS:
                o, seen = choose(f, K, trim, all_=True)
                if o is None:
                    print("%s ps, taps of %d, %s: no point" % (f, K, "trimmed" if trim else "no trim"))
                    continue
                out["chosen"].append(o)
                seen.sort(key=lambda q: q["efficiency_for_the_card"])
                out["allowed"].append(dict(friction_ps=f, K=K, trimmed=trim, points=[{k: q[k] for k in ("pump", "slots_per_decision", "votes", "F_of_a_decision", "wrong_reads_per_token", "slots_per_read", "J_without_pump", "efficiency_for_the_card", "J_laser_source", "level_mV", "left_for_wires_fF")} for q in seen]))
                print("%s ps, taps of %d, %-8s: pump %.0f %%, %d slot(s), vote of %d (%.0f mV on the strip, %.0f at the latch, %.2f fF left for wires): F %.2f, %.2g wrong reads per token ; %d slots per read ; %.3f J without the pump, %.2f mJ of pump, card at %.4f %%, laser %.0f J" % (
                    f, K, "trimmed" if trim else "no trim", 100 * o["pump"], o["slots_per_decision"], o["votes"], o["level_mV"], o["latch_level_mV"], o["left_for_wires_fF"], o["F_of_a_decision"], o["wrong_reads_per_token"], o["slots_per_read"], o["J_without_pump"], 1e3 * o["pump_J_at_2THz"]["all"], 100 * o["efficiency_for_the_card"], o["J_laser_source"]))
                for q in seen[1:4]:
                    print("        next: %.0f %%, %d slot(s), vote %d: %d slots, %.3f J, card at %.4f %%, F %.2f" % (100 * q["pump"], q["slots_per_decision"], q["votes"], q["slots_per_read"], q["J_without_pump"], 100 * q["efficiency_for_the_card"], q["F_of_a_decision"]))
    json.dump(out, open(os.path.join(HERE, "u4_energy3.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
