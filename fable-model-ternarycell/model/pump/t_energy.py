# -*- coding: utf-8 -*-
"""t_energy.py (lane pump): the energy table worked out a second way.  Per bit product and with constants typed from the reports, nothing imported from u4_energy.py or u4_table.py; compared with u4_table.json.
Constants typed: 25,598,361,600 weights, 8 bits; 80.38 / 54.21 uA per count; hot cell 0.02776 / 0.04134 steps; fixed errors 0.067 / 0.077 and 0.177 / 0.205 steps for 16 cells; slot 14.49 ps; latch 6.6 mW for 10.87 ps; memory 0.079 / 0.260 J; host 0.005 J.
Read from the outputs of the circuit runs: energy of a decision, noise (u4_ops.json); reactive and real power of the pump (u4_pump.json); direct power and cells of a line pair (u2_load2.json).
written: t_energy.json, printed: t_energy.out"""
import json
import math
import os
import time
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
ops = {(q["V"], q["pump"], q["slots"]): q for q in J("u4_ops.json")["decision"]}
pm = {(q["V"], q["pump"]): q for q in J("u4_pump.json")["rows"] if q["seed"] == "lasting"}
ld = [q for q in J("u2_load2.json")["rows"] if q.get("works")]
tab = J("u4_table.json")
Nb = 25598361600 * 8
N = NormalDist()
bad, rows = 0, []
for v in tab["versions"]:
    for f, ic, hot, fx in (("0.85", 80.38, 0.02776, (0.067, 0.177)), ("0.40", 54.21, 0.04134, (0.077, 0.205))):
        o = v[f]
        K, m, Ns, vo = v["cells_per_tap"], v["m"], o["slots_per_decision"], o["votes"]
        d = ops[(o["V"], o["pump"], Ns)]
        T = K * Ns * vo * 14.49                                                # ps per bit
        L = max((q for q in ld if q["friction_ps"] == f), key=lambda q: q["cells"])
        n = -(-16 // L["cells"])
        reader = d["energy_fJ"] / m * vo                                       # fJ per bit product: K decisions (times votes) for K cells
        line = n * L["supply_mW"] * T / 16                                     # mW ps = fJ
        latch = 6.6 * 10.87 * vo
        p = pm[(o["V"], o["pump"])]
        p0 = pm[(0.94, 0.25)]
        pump = (p["pump_mVA"] / 7.2 + p["pump_real_mW"]) / m * T / K + n * (p0["pump_mVA"] / 7.2 + p0["pump_real_mW"]) * T / 16
        mem = {"held": 0.079, "shared": 0.090, "swapped": 0.260}[v["form"]] + 0.005 + (0.00013 if K == 4 else 0.00017)
        base = (reader + line + latch) * 1e-15 * Nb + mem
        E1, E2 = base + pump * 1e-15 * Nb, base + pump * 1e-15 * Nb / 0.8e-6
        eta = pump * 1e-15 * Nb / (1.95 - base)
        fix = fx[0 if v["trimmed"] else 1] * math.sqrt(K / 16)
        F = 1 / math.sqrt((d["sigma_uA"] / math.sqrt(m) / ic) ** 2 + (hot * math.sqrt(K)) ** 2 + fix ** 2)
        for nm, a, b in (("ideal", E1, o["J_ideal_pump"]), ("laser", E2, o["J_laser_source"]), ("efficiency", eta, o["efficiency_for_the_card"]), ("F", F, o["F_of_a_decision"]), ("pump J", pump * 1e-15 * Nb, o["pump_J_at_2THz"]["all"])):
            r = abs(a / b - 1)
            rows.append(dict(version=v["version"], friction_ps=f, quantity=nm, here=a, table=b, relative=r))
            bad += r > 2e-3
print("%d numbers compared, %d apart by more than 0.2 %%, largest %.2g" % (len(rows), bad, max(q["relative"] for q in rows)))
# one count in both directions: the share of wrong reads that a normal law gives, by hand for one version
q = [r for r in rows if r["quantity"] == "F" and r["version"].startswith("held, taps of 2, trimmed")]
for r in q:
    print("%s ps, taps of 2, trimmed: F %.2f ; %.2g wrong one-count decisions, times 1.111 per read and 1.02e11 reads = %.2g wrong reads per token" % (r["friction_ps"], r["here"], N.cdf(-r["here"]), N.cdf(-r["here"]) * 10 / 9 * Nb / 2))
json.dump(dict(what=__doc__.split("\n")[0], compared=len(rows), apart=bad, largest=max(r["relative"] for r in rows), rows=rows), open(os.path.join(HERE, "t_energy.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
