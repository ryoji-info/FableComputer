# -*- coding: utf-8 -*-
"""P2 / P4 (physics check of round 3): the noise of a receiver made of published parts in the plan's unit "s_stage" (spread of the set at noise scale 1, arms at 353 K), and what the loops of the plan's 2.3 would then have as F.  Arithmetic.
Inputs: p2_field.json (strip), PLAN3 A3 (F of the half adder 32.4 / 22.9 at margins 0.2855 / 0.1983), hot arm runs_a85s_076_*_p1.json (margin, temperature), receiver as in p2_numbers.py: mixer 9.25 dB, amplifier with 10 dB noise figure at 50 ohm in 70 GHz, both strips.
usage: python p2_stage.py     printed: p2_stage.out ; written: p2_stage.json"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in L("p2_field")}
rec = math.sqrt(4 * 1.380649e-23 * 290 * 50 * 10 * 70e9) * 1e3 / 10 ** (-9.25 / 20) / math.sqrt(2)
PL = {0.85: (0.2855, 32.4), 0.40: (0.1983, 22.9)}
er = lambda f: math.erfc(f / math.sqrt(2))
out = []
print("receiver noise seen at the strip, both strips used: %.2f mV" % rec)
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    m, f = PL[tau]
    s1 = m / f / math.sqrt(2)
    r = {int(q["lam"]): q for q in L("runs_a85s_076_%s_p1" % t2)["rows"] if q["tc"] == 2.5}
    Mh = abs(complex(*r[1]["S"][-1]) - complex(*r[0]["S"][-1])) / 2
    sh = s1 * math.sqrt((r[0]["T"][-1] + r[1]["T"][-1]) / 2 / 353)
    for n in (2, 3):
        for c in (0.2, 0.5):
            for sl, what in ((60, "as modelled, arms at 353 K, margin of the plan"), (46, "as to be built, hot arms")):
                g = F[(sl, n, 0.0, c)]["mV_per_unit_of_the_sum"]
                spread = s1 * math.sqrt(n) * g                                 # the plan's unit: arms at 353 K
                sst = rec / spread
                M, own = (m, s1) if sl == 60 else (Mh, sh)
                Fa, Fr = M / (own * math.sqrt(n)), M * g / math.hypot(own * math.sqrt(n) * g, rec)
                out.append(dict(tau=tau, n=n, load_fF=c, case=what, spread_mV=spread, receiver_in_spreads=sst, F_arms=Fa, F_with_receiver=Fr, wrong_per_read=er(Fr)))
                print("%.2f ps, %d arms, %.1f fF, %-47s: spread of the arms (353 K) %.3f mV, receiver = %.1f spreads ; F %.1f, with the receiver %.1f, wrong per read %.0e" % (tau, n, c, what, spread, sst, Fa, Fr, er(Fr)))
json.dump(out, open(os.path.join(HERE, "p2_stage.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
