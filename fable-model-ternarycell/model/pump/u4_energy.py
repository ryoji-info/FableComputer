# -*- coding: utf-8 -*-
"""u4_energy.py (lane pump, U4): the energy per token with Part IV's pumped pairs in place of the mixers, their oscillators, the amplifiers, the converters and the 1-THz source.  DESIGN ARITHMETIC (one program) on in-model numbers of this lane (one program).
The unit: rows of 16 cells read as taps of K cells (4 or 2), one reader pair per tap that takes the K thresholds one after another ('ladder in time'); every clock line of 16 cells is fed by as many pairs as its load asks for; the data set the sign of these pairs once per bit.
Token: 25,598,361,600 ternary weights x 8 bits (external: Part III, through lanes arch and check).  Zero weights: one third (assumed, as lane arch).
Errors: normal law; F of a decision = one count / root( pair^2 / m + hot arms^2 + fixed^2 ) ; fixed errors: lane design's middle budget for a tap, 0.177 / 0.205 (no trim) and 0.067 / 0.077 steps (trimmed) for 16 cells, times root(K / 16).
A vote of three: the share of wrong votes is averaged over the fixed error.
Energy: (1) direct supply of the reader pairs (energy of a decision from u4_ops.json, / m) ; (2) direct supply of the line pairs (u2_load2.json; on all the time) ; (3) a latch per decision that turns the phase into a level (cloud record's latch, run again here: 6.6 mW for 10.9 ps) ;
(4) the pump at 2.15 THz: real power per pair = its reactive power / Q of a resonant feed (Part IV, Section 11.6: Q 5 to 10; here 7.2, which gives Part IV's 'about 0.1 mW' at 25 %, with both ends beside it) + what the pair takes from the pump ; on for the whole read ; / efficiency of its source ;
(5) adders, memory traffic, host as lane arch, second sitting.
Three efficiencies: 1 (ideal) ; 0.8e-6 (wall plug of a difference-frequency laser source, Part IV [33], at 3.4 THz, continuous; the kind that gives 0.6 uW at 2.06 THz [34]) ; the one at which a token costs 1.95 J (whole graphics card; external, Part III).
written: u4_energy.json, u4_table.md ; printed: u4_energy.out"""
import hashlib
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
ARCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arch2", "result_arch2.json")
A2 = json.load(open(ARCH, encoding="utf-8"))
OPS, LOAD, PUMP = L("u4_ops.json"), L("u2_load2.json"), L("u4_pump.json")
W, BITS, SLOT = 25598361600, 8, 14.49e-12
IC = {"0.85": 80.38176798418706, "0.40": 54.20995043857972}                     # uA per count, strip held (physics)
HOT = {"0.85": 0.02775637324973968, "0.40": 0.04134127305265749}                # steps, one hot cell, read of one period (physics)
FIX = {True: {"0.85": 0.067, "0.40": 0.077}, False: {"0.85": 0.177, "0.40": 0.205}}      # steps, row of 16 (lane design, middle budget)
CARD, LAT_W, LAT_T = 1.95, 6.6e-3, 10.87e-12
ETA_LASER, ETA_BEST_1THZ, P_CHIP = 0.8e-6, 0.002, 0.6e-6
Q0, QLO, QHI = 7.2, 5.0, 10.0
P0 = 1 / 3                                                                      # share of zero weights
MCAP = {1: 0.4147, 2: 0.8713, 4: 1.7844}                                        # fF, the strip's own capacitance (physics)


def n1(K):
    """mean number of thresholds one count away, per read of K cells"""
    return sum(math.comb(K, n) * (1 - P0) ** n * P0 ** (K - n) * (2 - 2.0 ** (1 - n)) for n in range(1, K + 1))


def steady(V, p):
    r = [q for q in PUMP["rows"] if q["seed"] == "lasting" and abs(q["V"] - V) < 1e-9 and abs(q["pump"] - p) < 1e-9][0]
    return r


def pump_real(V, p, Q):
    r = steady(V, p)
    return (r["pump_mVA"] / Q + max(0.0, r["pump_real_mW"])) * 1e-3               # W, m = 1


def decision(V, p, N):
    return [q for q in OPS["decision"] if abs(q["V"] - V) < 1e-9 and abs(q["pump"] - p) < 1e-9 and q["slots"] == N][0]


def errors(f, K, m, sig1, trim, votes):
    fx = FIX[trim][f] * math.sqrt(K / 16) if trim is not None else 0.0
    pr = math.hypot(sig1 / math.sqrt(m) / IC[f], HOT[f] * math.sqrt(K))            # random part, counts
    x, w = np.polynomial.hermite_e.hermegauss(60)
    w = w / w.sum()
    q = norm.sf((1 - fx * x) / pr)
    if votes == 3:
        q = 3 * q * q - 2 * q ** 3
    elif votes != 1:
        raise ValueError
    share = float((w * q).sum())
    return 1 / math.hypot(pr, fx), share


def best_line(f):
    r = [q for q in LOAD["rows"] if q["friction_ps"] == f and q.get("works")]
    return max(r, key=lambda q: q["cells"])


def arch(version, f, trim, target="less than one wrong read per token"):
    r = [q for q in A2["M3_versions"]["rows"] if q["version"] == version and q["friction_ps"] == f and q["trimmed"] == trim][0]
    t = r["targets"][target]
    return t


MEM = dict(held=0.079, shared=0.090, swapped=0.260)                             # J, 32 k of context (arch2, Table 4)
HOST = 0.005
ADD = {4: 0.00013, 2: 0.00017}


def unit(f, K, m, V, p, N, votes, trim, form="held", Q=Q0, latch=True):
    d = decision(V, p, N)
    F, share = errors(f, K, m, d["sigma_uA"], trim, votes)
    reads = W * BITS / K
    slots = K * N * votes                                                      # per bit: all K thresholds are run
    T = slots * SLOT
    ln = best_line(f)
    per_line = math.ceil(16 / ln["cells"])
    e_read = reads * K * votes * d["energy_fJ"] * 1e-15 / m
    e_line = W * BITS / 16 * per_line * ln["supply_mW"] * 1e-3 * T
    e_latch = reads * K * votes * LAT_W * LAT_T if latch else 0.0
    pr_read, pr_line = pump_real(V, p, Q) / m, pump_real(0.94, 0.25, Q)
    pu_read, pu_line = reads * pr_read * T, W * BITS / 16 * per_line * pr_line * T
    pump = pu_read + pu_line
    rest = ADD[K] + MEM[form] + HOST
    base = e_read + e_line + e_latch + rest
    o = dict(friction_ps=f, cells_per_tap=K, m=m, V=V, pump=p, slots_per_decision=N, votes=votes, trimmed=trim, form=form, F_of_a_decision=F, wrong_per_one_count_decision=share, wrong_reads_per_token=reads * n1(K) * share,
             slots_per_read=slots, read_time_ps=T * 1e12, sign_rate_on_a_line_GBd=1e-9 / T, pairs_per_line=per_line, cells_per_line_pair=ln["cells"], free_capacitance_for_wires_fF=2.8255813953488373 / m - MCAP[K],
             J=dict(reader_pairs=e_read, line_pairs=e_line, latches=e_latch, adders=ADD[K], memory=MEM[form], host=HOST), pump_J_at_2THz=dict(readers=pu_read, lines=pu_line, all=pump), pump_mW_per_pair=dict(reader=pr_read * 1e3, line=pr_line * 1e3),
             J_ideal_pump=base + pump, J_laser_source=base + pump / ETA_LASER, efficiency_for_the_card=pump / (CARD - base) if base < CARD else None, J_if_0p2_percent=base + pump / ETA_BEST_1THZ, J_without_pump=base)
    # one unit of 256 cells while it reads
    nr, nl = 256 // K, 16 * per_line
    o["unit"] = dict(reader_pairs=nr, line_pairs=nl, direct_W=nr * d["mean_mW"] * 1e-3 / m + nl * ln["supply_mW"] * 1e-3 + (nr * LAT_W * LAT_T / (N * SLOT) if latch else 0.0), pump_mW=1e3 * (nr * pr_read + nl * pr_line), sources_of_0p6_uW=(nr * pr_read + nl * pr_line) / P_CHIP,
                     pairs_area_um2_at_least=(nr + nl) * (20 / 4.7778) ** 2, pairs_area_um2_at_most=(nr + nl) * 2500 / 4.7778, cells_area_um2=356.0)
    o["held_machine"] = dict(pairs=W / K + W / 16 * per_line, area_cm2=[(W / K + W / 16 * per_line) * a * 1e-8 for a in ((20 / 4.7778) ** 2, 2500 / 4.7778)])
    o["tokens_per_s_at_253_W"] = dict(ideal=253 / o["J_ideal_pump"], laser=253 / o["J_laser_source"])
    return o


if __name__ == "__main__":
    out = dict(what=__doc__.split("\n")[0], label="design arithmetic (one program) on in-model numbers (one program) and published values as Part IV quotes them", inputs=dict(weights=W, bits=BITS, slot_ps=14.49, count_uA=IC, hot_cell_steps=HOT, fixed_steps_row_of_16={str(k): v for k, v in FIX.items()}, Q=[QLO, Q0, QHI], latch_W=LAT_W, latch_ps=LAT_T * 1e12, card_J=CARD, laser_efficiency=ETA_LASER, arch2_sha256=hashlib.sha256(open(ARCH, "rb").read()).hexdigest()[:16]), one_count_decisions_per_read={K: n1(K) for K in (1, 2, 4)}, chosen=[], all=[], electronic={})
    print("one-count decisions per read: " + ", ".join("K %d: %.3f" % (K, n1(K)) for K in (1, 2, 4)))
    for K in (4, 2):
        reads = W * BITS / K
        print("K %d: %.3g reads per token; F for less than one wrong read per token %.2f ; at Part III's line (520,808) %.2f" % (K, reads, -norm.ppf(1 / reads / n1(K)), -norm.ppf(520808 / reads / n1(K))))
    # all points of the reader that were measured: which reach less than one wrong read per token
    cand = [(q["V"], q["pump"], q["slots"], v) for q in OPS["decision"] for v in (1, 3) if q["slots"] <= 2]
    for f in ("0.85", "0.40"):
        for trim in (True, False):
            for K, ms in ((4, (1.0, 1.25, 1.5)), (2, (1.0, 2.5, 3.0))):
                for m in ms:
                    for V, p, N, v in cand:
                        o = unit(f, K, m, V, p, N, v, trim)
                        out["all"].append({k: o[k] for k in ("friction_ps", "cells_per_tap", "m", "V", "pump", "slots_per_decision", "votes", "trimmed", "F_of_a_decision", "wrong_reads_per_token", "slots_per_read", "J_ideal_pump", "J_laser_source", "efficiency_for_the_card", "J_without_pump")} | dict(pump_J=o["pump_J_at_2THz"]["all"]))
    print("\npoints that give less than one wrong read per token (m that leaves room for wires), cheapest at the pump efficiency that equals the card:")
    for f in ("0.85", "0.40"):
        for trim in (True, False):
            for K, m in ((4, 1.25), (2, 2.5)):
                ok = [q for q in out["all"] if q["friction_ps"] == f and q["trimmed"] == trim and q["cells_per_tap"] == K and q["m"] == m and q["wrong_reads_per_token"] < 1]
                ok.sort(key=lambda q: q["efficiency_for_the_card"])
                print("  %s ps, %s, taps of %d, m %.2f: %d points ; " % (f, "trimmed" if trim else "no trim", K, m, len(ok)) + " | ".join("%.0f %% x%d slot(s) vote %d: %d slots, %.3f J without the pump, %.2f mJ of pump, %.3g %%" % (100 * q["pump"], q["slots_per_decision"], q["votes"], q["slots_per_read"], q["J_without_pump"], q["pump_J"] * 1e3, 100 * q["efficiency_for_the_card"]) for q in ok[:3]))
    json.dump(out, open(os.path.join(HERE, "u4_energy.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
