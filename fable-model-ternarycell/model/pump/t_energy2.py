# -*- coding: utf-8 -*-
"""t_energy2.py (lane pump, test): the energy table of u4_table2.json worked out a second way.  Per bit product in fJ, constants typed from the reports, nothing imported from u4_energy2.py or u4_table2.py.
Constants typed: 25,598,361,600 weights, 8 bits; 80.38 / 54.21 uA per count; hot cell 0.02776 / 0.04134 steps; fixed errors 0.067 / 0.077 and 0.177 / 0.205 steps for 16 cells; slot 14.49 ps; latch 6.6 mW for 10.87 ps; memory 0.079 / 0.090 / 0.260 J; host 0.005 J; adders 0.13 / 0.17 mJ.
Read from the outputs of the circuit runs: energy of a decision, noise, pump current (u4_points.json); direct power and cells of a line pair (u2_load2.json); its pump (u4_line_pump.json).
The vote is worked out by drawing the fixed error on a grid (the first program uses Gauss-Hermite points).
Also: is the operating point that the table uses the one with the least pump among all allowed points?  Searched again here by hand-written loops.
written: t_energy2.json, printed: t_energy2.out"""
import json
import math
import os
import time
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
P, LD, LP, TAB = J("u4_points.json"), J("u2_load2.json")["rows"], J("u4_line_pump.json")["line"], J("u4_table2.json")
Nb = 25598361600 * 8
Q = NormalDist().cdf
CONST = {"0.85": (80.38, 0.02776, 0.067, 0.177), "0.40": (54.21, 0.04134, 0.077, 0.205)}
MEM = {"held": 0.079, "shared": 0.090, "swapped": 0.260}
rows = []


def vote(p, n):
    return {1: p, 3: p * p * (3 - 2 * p), 5: p ** 3 * (10 - 15 * p + 6 * p * p)}[n]


def wrong_reads(f, K, sig, trimmed, votes):
    ic, hot, f1, f2 = CONST[f]
    m = {4: 1.0, 2: 2.0}[K]
    fix = (f1 if trimmed else f2) * math.sqrt(K) / 4
    rnd = math.sqrt((sig / ic) ** 2 / m + K * hot ** 2)
    s, w = 0.0, 0.0
    for i in range(-3000, 3001):                                                 # the fixed error in steps of 0.003 spreads, to 9 spreads
        x = i * 0.003
        g = math.exp(-x * x / 2)
        w += g
        s += g * vote(Q(-(1 - fix * x) / rnd), votes)
    one = {4: (sum(math.comb(4, n) * 2 ** n * (2 - 2.0 ** (1 - n)) for n in range(1, 5))) / 81, 2: 10 / 9}[K]
    return Nb / K * one * s / w, 1 / math.sqrt(rnd ** 2 + fix ** 2)


def account(f, K, q, votes, form):
    m = {4: 1.0, 2: 2.0}[K]
    T = K * q["slots"] * votes * 14.49                                             # ps per bit
    L = max((r for r in LD if r["friction_ps"] == f and r.get("works")), key=lambda r: r["cells"])
    lp = [r for r in LP if r["friction_ps"] == f and r["cells"] == L["cells"]][0]
    n = -(-16 // L["cells"])
    direct = q["energy_fJ"] * votes / m + n * L["supply_mW"] * T / 16 + 6.6 * 10.87 * votes
    pr = (q["pump_mVA"] * 6.260 / 6.505 / 7.2 + q["pump_real_mW"]) / m
    pl = lp["pump_mVA"] / 7.2 + lp["pump_real_mW"]
    pump = pr * T / K + n * pl * T / 16
    base = direct * 1e-15 * Nb + {4: 0.00013, 2: 0.00017}[K] + MEM[form] + 0.005
    return base, pump * 1e-15 * Nb


bad = 0
for v in TAB["versions"]:
    K = v["cells_per_tap"]
    for f in ("0.85", "0.40"):
        o = v[f]
        q = [r for r in P["points"] if r["friction_ps"] == f and r["K"] == K and r["pump"] == o["pump"] and r["slots"] == o["slots_per_decision"]][0]
        base, pump = account(f, K, q, o["votes"], v["form"])
        wr, F = wrong_reads(f, K, q["sigma_uA"], v["trimmed"], o["votes"])
        for nm, a, b, tol in (("without the pump", base, o["J_without_pump"], 2e-3), ("pump", pump, o["pump_J_at_2THz"]["all"], 2e-3), ("laser kind of source", base + pump / 0.8e-6, o["J_laser_source"], 2e-3), ("efficiency for 1.95 J", pump / (1.95 - base), o["efficiency_for_the_card"], 2e-3), ("F", F, o["F_of_a_decision"], 2e-3), ("wrong reads", wr, o["wrong_reads_per_token"], 2e-2)):
            r = abs(a / b - 1)
            rows.append(dict(version=v["version"], friction_ps=f, quantity=nm, here=a, table=b, relative=r, within=r < tol))
            bad += r >= tol
        # the search again
        best = None
        for r in P["points"]:
            if r["friction_ps"] != f or r["K"] != K or r["level_mV"] < 110:
                continue
            left = P["cells"][f]["wires_fF"][str(K)] - 1.12 * (190 * 0.3 / 1.42) / r["level_mV"]
            if left < 0.15:
                continue
            for vo in (1, 3, 5):
                w, _ = wrong_reads(f, K, r["sigma_uA"], v["trimmed"], vo)
                if w < 1:
                    b, p = account(f, K, r, vo, v["form"])
                    e = p / (1.95 - b)
                    if best is None or e < best[0]:
                        best = (e, r["pump"], r["slots"], vo)
        same = best[1:] == (o["pump"], o["slots_per_decision"], o["votes"])
        rows.append(dict(version=v["version"], friction_ps=f, quantity="same point found", here=list(best[1:]), table=[o["pump"], o["slots_per_decision"], o["votes"]], relative=0.0 if same else 1.0, within=same))
        bad += not same
num = [r for r in rows if r["quantity"] not in ("same point found", "wrong reads")]
wrr = [r for r in rows if r["quantity"] == "wrong reads"]
print("%d energies, efficiencies and F compared: largest difference %.2g ; %d numbers of wrong reads: largest difference %.2g ; points found again: %d of %d ; outside the limits: %d" % (len(num), max(r["relative"] for r in num), len(wrr), max(r["relative"] for r in wrr), sum(r["within"] for r in rows if r["quantity"] == "same point found"), len(TAB["versions"]) * 2, bad))
for r in rows:
    if not r["within"]:
        print("  OUTSIDE:", r)
json.dump(dict(what=__doc__.split("\n")[0], compared=len(num), largest=max(r["relative"] for r in num), wrong_reads_compared=len(wrr), wrong_reads_largest=max(r["relative"] for r in wrr), points_found_again=sum(r["within"] for r in rows if r["quantity"] == "same point found"), points=len(TAB["versions"]) * 2, outside=int(bad), rows=rows), open(os.path.join(HERE, "t_energy2.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
