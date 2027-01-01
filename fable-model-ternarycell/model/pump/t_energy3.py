# -*- coding: utf-8 -*-
"""t_energy3.py (lane pump, test): the energy table of u4_table3.json worked out a second way.  Per bit product in fJ, constants typed from the reports, nothing imported from u4_energy3.py or u4_table3.py.
Constants typed: 25,598,361,600 weights, 8 bits; hot cell and pair together: F, the smaller of the counts at raised noise (lower end) and the linear noise at the read; fixed errors 0.067 / 0.077 and 0.177 / 0.205 steps for 16 cells; slot 14.49 ps; latch 6.6 mW for 10.87 ps; memory 0.079 / 0.090 / 0.260 J; host 0.005 J; adders 0.13 / 0.17 mJ;
  stub 1.333 pH and 1 ohm; latch node 1.12 fF, 40.1 mV; line pairs 9.66 mW for three cells and 9.50 mW for two (kinetic runs).
Read from the outputs of the circuit runs: energy of a decision, level, pump current (u4_points3.json); F (u3_raised_scan_*.json, u3_linear3_*.json); pump of a line pair (u4_line_pump3.json).
The vote is worked out by drawing the fixed error on a grid (the first program uses Gauss-Hermite points).  The operating point with the least pump is searched again by hand-written loops.
written: t_energy3.json, printed: t_energy3.out"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
P, LP, TAB = J("u4_points3.json"), J("u4_line_pump3.json")["line"], J("u4_table3.json")
CN = {(r["friction_ps"], r["K"], r["pump"], r["slots"]): r for g in ("85", "40") for r in J("u3_raised_scan_%s.json" % g)["rows"]}
for g in ("85", "40"):
    for r in J("u3_linear3_%s.json" % g)["rows"]:
        k = (r["friction_ps"], r["K"], r["pump"], r["slots"])
        CN[k] = dict(CN[k], F_low=min(CN[k]["F_low"], r["F_linear_at_the_read"]))                     # the smaller of the two methods
Nb = 25598361600 * 8
Q = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))                               # (first form of this test: NormalDist().cdf, which loses all digits below 1e-16 and put three numbers of wrong reads of 1e-8 outside the limits)
FIXED = {"0.85": (0.067, 0.177), "0.40": (0.077, 0.205)}
MEM = {"held": 0.079, "shared": 0.090, "swapped": 0.260}
LINE = {"0.85": (3, 9.656, 0.25), "0.40": (2, 9.500, 0.30)}
rows = []


def vote(p, n):
    return {1: p, 3: p * p * (3 - 2 * p), 5: p ** 3 * (10 - 15 * p + 6 * p * p)}[n]


def wrong_reads(f, K, Frand, trimmed, votes):
    fix = FIXED[f][0 if trimmed else 1] * math.sqrt(K) / 4
    s, w = 0.0, 0.0
    for i in range(-3000, 3001):
        x = i * 0.003
        g = math.exp(-x * x / 2)
        w += g
        s += g * vote(Q(-(1 - fix * x) * Frand), votes)
    one = {4: (sum(math.comb(4, n) * 2 ** n * (2 - 2.0 ** (1 - n)) for n in range(1, 5))) / 81, 2: 10 / 9}[K]
    return Nb / K * one * s / w, 1 / math.sqrt(1 / Frand ** 2 + fix ** 2)


def account(f, K, q, votes, form):
    m = K == 2 and 2.0 or 1.0
    T = K * q["slots"] * votes * 14.49
    cells, mW, p = LINE[f]
    lp = max((r for r in LP if r["friction_ps"] == f and r["pump"] == p), key=lambda r: r["kinetic_line_mV"])
    n = -(-16 // cells)
    direct = q["energy_fJ"] * votes / m + n * mW * T / 16 + 6.6 * 10.87 * votes
    pr = (q["pump_mVA"] / 7.2 + max(q["pump_real_mW"], 0.0)) / m
    pl = lp["pump_mVA"] / 7.2 + max(lp["pump_real_mW"], 0.0)
    pump = pr * T / K + n * pl * T / 16
    return direct * 1e-15 * Nb + {4: 0.00013, 2: 0.00017}[K] + MEM[form] + 0.005, pump * 1e-15 * Nb


def left(f, K, q):
    c = P["cells"]["%s, %d cells" % (f, K)]
    w = 2 * math.pi * 1.076
    z = 1 + (0.001 + 1j * w * 0.0013333333) * (c["GL_mS"] + 1j * w * c["C_there_fF"])
    return c["tank_metal_fF"] / c["m"] - 1.12 * (190 * 0.3 / 1.42) / (q["level_mV"] * abs(z))


bad = 0
for v in TAB["versions"]:
    K = v["cells_per_tap"]
    for f in ("0.85", "0.40"):
        o = v[f]
        q = [r for r in P["points"] if r["friction_ps"] == f and r["K"] == K and r["pump"] == o["pump"] and r["slots"] == o["slots_per_decision"]][0]
        Fr = CN[(f, K, o["pump"], o["slots_per_decision"])]["F_low"]
        base, pump = account(f, K, q, o["votes"], v["form"])
        wr, F = wrong_reads(f, K, Fr, v["trimmed"], o["votes"])
        for nm, a, b, tol in (("without the pump", base, o["J_without_pump"], 2e-3), ("pump", pump, o["pump_J_at_2THz"]["all"], 2e-3), ("laser kind of source", base + pump / 0.8e-6, o["J_laser_source"], 2e-3), ("efficiency for 1.95 J", pump / (1.95 - base), o["efficiency_for_the_card"], 2e-3), ("F", F, o["F_of_a_decision"], 2e-3), ("left for wires", left(f, K, q), o["left_for_wires_fF"], 2e-3), ("wrong reads", wr, o["wrong_reads_per_token"], 2e-2)):
            r = abs(a / b - 1)
            rows.append(dict(version=v["version"], friction_ps=f, quantity=nm, here=a, table=b, relative=r, within=r < tol))
            bad += r >= tol
        best = None
        for r in P["points"]:
            key = (f, K, r["pump"], r["slots"])
            if r["friction_ps"] != f or r["K"] != K or key not in CN or r["level_mV"] < 110 or left(f, K, r) < 0.15:
                continue
            for vo in (1, 3, 5):
                w, _ = wrong_reads(f, K, CN[key]["F_low"], v["trimmed"], vo)
                if w < 1:
                    b, p = account(f, K, r, vo, v["form"])
                    e = p / (1.95 - b)
                    if b < 1.95 and (best is None or e < best[0]):
                        best = (e, r["pump"], r["slots"], vo)
        same = best[1:] == (o["pump"], o["slots_per_decision"], o["votes"])
        rows.append(dict(version=v["version"], friction_ps=f, quantity="same point found", here=list(best[1:]), table=[o["pump"], o["slots_per_decision"], o["votes"]], relative=0.0 if same else 1.0, within=same))
        bad += not same
num = [r for r in rows if r["quantity"] not in ("same point found", "wrong reads")]
wrr = [r for r in rows if r["quantity"] == "wrong reads"]
print("%d energies, efficiencies, F and capacitances compared: largest difference %.2g ; %d numbers of wrong reads: largest difference %.2g ; points found again: %d of %d ; outside the limits: %d" % (len(num), max(r["relative"] for r in num), len(wrr), max(r["relative"] for r in wrr), sum(r["within"] for r in rows if r["quantity"] == "same point found"), len(TAB["versions"]) * 2, bad))
for r in rows:
    if not r["within"]:
        print("  OUTSIDE:", r)
json.dump(dict(what=__doc__.split("\n")[0], compared=len(num), largest=max(r["relative"] for r in num), wrong_reads_compared=len(wrr), wrong_reads_largest=max(r["relative"] for r in wrr), points_found_again=sum(r["within"] for r in rows if r["quantity"] == "same point found"), points=len(TAB["versions"]) * 2, outside=int(bad), rows=rows), open(os.path.join(HERE, "t_energy3.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
