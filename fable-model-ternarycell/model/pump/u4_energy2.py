# -*- coding: utf-8 -*-
"""u4_energy2.py (lane pump, U4): the energy per token with Part IV's pumped pairs in place of the mixers, their oscillators, the amplifiers, the converters and the 1-THz source.  SECOND FORM, the one that counts.
DESIGN ARITHMETIC (one program) on in-model numbers of this lane (one program).
What changed against u4_energy.py: the reader pair is cut for the arms that hang on it and leaves room for wires (u4_points.py: m 1 on a tap of 4 cells, m 2 on a tap of 2) ; the line pair's pump is that of the loaded pair ; the pump's reactive power is corrected for the step of my integrator (6.260 / 6.505).
Unit, token, errors, latch, memory, host, efficiencies: as in u4_energy.py.
  reader   one pair per tap, the K thresholds one after another ; a decision may be taken 1, 3 or 5 times, majority ; one count at the read must stand at 110 mV or more
  room     what the pair's tank leaves beside the strip (u4_points.json) must carry the latch and the wires.  The record's latch takes 190 mV through 0.3 fF onto its node of 1.12 fF, a swing of 40 mV there ; at another level the coupling is chosen for the same swing (inferred), and the pair then carries (40 mV / level) x 1.12 fF.
           At least 0.15 fF must be left for wires on each strip (about one micrometre of wire: assumed)
  errors   normal law ; F of a decision = one count / root( pair^2 / m + hot arms^2 + fixed^2 ), fixed error = lane design's middle budget for a tap ; less than one wrong read per token
  pump     real power per pair = reactive power / Q of its feed (7.2; ends 10 and 5: Part IV, 11.6) + what the pair takes ; on for the whole read
written: u4_energy2.json, printed: u4_energy2.out"""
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
PT, LINE, LP = L("u4_points.json"), L("u2_load2.json"), L("u4_line_pump.json")
W, BITS, SLOT = 25598361600, 8, 14.49e-12
IC = {"0.85": 80.38176798418706, "0.40": 54.20995043857972}
HOT = {"0.85": 0.02775637324973968, "0.40": 0.04134127305265749}
FIX = {True: {"0.85": 0.067, "0.40": 0.077}, False: {"0.85": 0.177, "0.40": 0.205}}
CARD, LAT_W, LAT_T = 1.95, 6.6e-3, 10.87e-12
ETA_LASER, ETA_BEST_1THZ, P_CHIP = 0.8e-6, 0.002, 0.6e-6
Q0, QLO, QHI, P0, LEVEL = 7.2, 5.0, 10.0, 1 / 3, 110.0
CX, SWING, WIRE = 1.12, 190.0 * 0.3 / 1.42, 0.15                                 # fF of the latch's node (record), mV that it needs there, fF left for wires at least (assumed)
STEP = 6.260 / 6.505                                                            # u4_line_pump.json: 0.5 fs against 2.5 fs
MK = {4: 1.0, 2: 2.0}
MEM, HOST, ADD = dict(held=0.079, shared=0.090, swapped=0.260), 0.005, {4: 0.00013, 2: 0.00017}
FS = ("0.85", "0.40")


def n1(K):
    return sum(math.comb(K, n) * (1 - P0) ** n * P0 ** (K - n) * (2 - 2.0 ** (1 - n)) for n in range(1, K + 1))


def pt(f, K, p, N):
    return [q for q in PT["points"] if q["friction_ps"] == f and q["K"] == K and abs(q["pump"] - p) < 1e-9 and q["slots"] == N][0]


def room(f, K, level):
    """fF per strip: coupling to the latch, what the pair carries of it, what is left for wires"""
    s = SWING / level
    return CX * s / (1 - s), CX * s, PT["cells"][f]["wires_fF"][str(K)] - CX * s


def errors(f, K, sig1, trim, votes):
    fx = FIX[trim][f] * math.sqrt(K / 16)
    pr = math.hypot(sig1 / math.sqrt(MK[K]) / IC[f], HOT[f] * math.sqrt(K))
    x, w = np.polynomial.hermite_e.hermegauss(60)
    w = w / w.sum()
    q = norm.sf((1 - fx * x) / pr)
    q = {1: q, 3: 3 * q ** 2 - 2 * q ** 3, 5: 10 * q ** 3 - 15 * q ** 4 + 6 * q ** 5}[votes]
    return 1 / math.hypot(pr, fx), float((w * q).sum())


def line(f):
    r = max((q for q in LINE["rows"] if q["friction_ps"] == f and q.get("works")), key=lambda q: q["cells"])
    u = [q for q in LP["line"] if q["friction_ps"] == f and q["cells"] == r["cells"]][0]
    return dict(r, pump_mVA=u["pump_mVA"], pump_real_mW=u["pump_real_mW"])


def unit(f, K, p, N, votes, trim, form="held", Q=Q0):
    d, ln, m = pt(f, K, p, N), line(f), MK[K]
    F, share = errors(f, K, d["sigma_uA"], trim, votes)
    reads, slots = W * BITS / K, K * N * votes
    T = slots * SLOT
    per_line = math.ceil(16 / ln["cells"])
    e_read, e_line = reads * K * votes * d["energy_fJ"] * 1e-15 / m, W * BITS / 16 * per_line * ln["supply_mW"] * 1e-3 * T
    e_latch = reads * K * votes * LAT_W * LAT_T
    pr = (d["pump_mVA"] * STEP / Q + max(0.0, d["pump_real_mW"])) * 1e-3 / m
    pl = (ln["pump_mVA"] / Q + max(0.0, ln["pump_real_mW"])) * 1e-3
    pu_r, pu_l = reads * pr * T, W * BITS / 16 * per_line * pl * T
    base = e_read + e_line + e_latch + ADD[K] + MEM[form] + HOST
    pump = pu_r + pu_l
    nr, nl = 256 // K, 16 * per_line
    direct = nr * d["energy_fJ"] * 1e-15 / m / (N * SLOT) + nl * ln["supply_mW"] * 1e-3
    a = [(20 / 4.7778) ** 2, 2500 / 4.7778]
    return dict(friction_ps=f, cells_per_tap=K, m=m, V=d["V"], pump=p, slots_per_decision=N, votes=votes, trimmed=trim, form=form, sigma_uA=d["sigma_uA"], level_mV=d["level_mV"], F_of_a_decision=F, wrong_per_one_count_decision=share, wrong_reads_per_token=reads * n1(K) * share, slots_per_read=slots, read_time_ps=T * 1e12,
                sign_rate_on_a_line_GBd=1e-9 / T, pairs_per_line=per_line, cells_per_line_pair=ln["cells"], beside_the_strip_fF=PT["cells"][f]["wires_fF"][str(K)], latch_coupling_fF=room(f, K, d["level_mV"])[0], left_for_wires_fF=room(f, K, d["level_mV"])[2], J=dict(reader_pairs=e_read, line_pairs=e_line, latches=e_latch, adders=ADD[K], memory=MEM[form], host=HOST), pump_J_at_2THz=dict(readers=pu_r, lines=pu_l, all=pump),
                pump_mW_per_pair=dict(reader=pr * 1e3, line=pl * 1e3), J_without_pump=base, J_ideal_pump=base + pump, J_laser_source=base + pump / ETA_LASER, J_if_0p2_percent=base + pump / ETA_BEST_1THZ, efficiency_for_the_card=pump / (CARD - base) if base < CARD else None,
                unit=dict(reader_pairs=nr, line_pairs=nl, direct_W=direct, pump_mW=1e3 * (nr * pr + nl * pl), sources_of_0p6_uW=(nr * pr + nl * pl) / P_CHIP), held_machine=dict(pairs=W / K + W / 16 * per_line, area_cm2=[(W / K + W / 16 * per_line) * x * 1e-8 for x in a]),
                tokens_per_s_at_253_W=dict(ideal=253 / (base + pump), laser=253 / (base + pump / ETA_LASER)))


def choose(f, K, trim, form="held", target=1.0, key="efficiency_for_the_card"):
    best = None
    for q in PT["points"]:
        if q["friction_ps"] != f or q["K"] != K or q["level_mV"] < LEVEL or room(f, K, q["level_mV"])[2] < WIRE:
            continue
        for v in (1, 3, 5):
            o = unit(f, K, q["pump"], q["slots"], v, trim, form)
            if o["wrong_reads_per_token"] < target and (best is None or o[key] < best[key]):
                best = o
    return best


if __name__ == "__main__":
    out = dict(what=__doc__.split("\n")[0], label="design arithmetic (one program) on in-model numbers (one program) and on published values as Part IV quotes them", arch2_sha256=hashlib.sha256(open(ARCH, "rb").read()).hexdigest(), chosen=[])
    for key, nm in (("efficiency_for_the_card", "least pump"), ("slots_per_read", "fewest slots")):
        for K in (4, 2):
            for trim in (True, False):
                for f in FS:
                    o = choose(f, K, trim, key=key)
                    if o is None:
                        print("%s: %s ps, taps of %d, %s: no point" % (nm, f, K, "trimmed" if trim else "no trim"))
                        continue
                    out["chosen"].append(dict(by=nm, **o))
                    print("%-12s %s ps, taps of %d, %-8s: pump %.0f %%, %d slot(s), vote of %d (%.0f mV at the read): F %.2f, %.2g wrong reads per token ; %d slots per read ; %.2f fF left for wires ; %.3f J without the pump, %.2f mJ of pump, card at %.3f %%, laser %.0f J" % (
                        nm, f, K, "trimmed" if trim else "no trim", 100 * o["pump"], o["slots_per_decision"], o["votes"], o["level_mV"], o["F_of_a_decision"], o["wrong_reads_per_token"], o["slots_per_read"], o["left_for_wires_fF"], o["J_without_pump"], 1e3 * o["pump_J_at_2THz"]["all"], 100 * o["efficiency_for_the_card"], o["J_laser_source"]))
    json.dump(out, open(os.path.join(HERE, "u4_energy2.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
