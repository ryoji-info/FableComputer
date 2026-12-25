# -*- coding: utf-8 -*-
"""The bridge sets of lane B beside this morning's rows of the same code (contact/second2/result_second.json, noise rule B: a wave of chosen size fed in at the drain end). No run."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); C2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "second2")
O = ("SUM", "CARRY", "OR"); tr = lambda v, f: "-" if not v else " / ".join(f % v[o] for o in O)
old = {(s["design"], s["R"]): s for s in json.load(open(os.path.join(C2, "result_second.json"), encoding="utf-8"))["sets"] if s["law"] == 0 and s["noise_rule"] == "B"}
d = json.load(open(os.path.join(HERE, "result_second.json"), encoding="utf-8")); new = {s["name"]: s for s in d["sets"] + d["sets_with_the_pressure_kept_at_the_source_end"]}
P = ["| rows | noise | clock | wave for unequal bits | F SUM / CARRY / OR: tuning | test, scale 1 | test, scale 2 | wrong at scale 1 | at scale 2 | at scale 0.5 |", "|---|---|---|---|---|---|---|---|---|---|"]


def line(lab, noise, s, clock):
    c = [x for x in s["clocks"] if x["clock"] == clock][0]; t = {y["noise_scale"]: y for y in s["test"]} if s["chosen_clock"] == clock else {}
    g = lambda k, q, f: tr(t[k][q], f) if k in t and t[k][q] else "-"
    P.append("| %s | %s | %.3f | %.4f | %s | %s | %s | %s | %s | %s |" % (lab, noise, clock, c["wave_unequal"], tr(c["F"], "%.2f"), g(1, "F", "%.2f"), g(2, "F", "%.2f"), g(1, "wrong", "%d"), g(2, "wrong", "%d"), g(0.5, "wrong", "%d"))); return c, t


out = {}
for n, k, ck in (("QB0", ("N", 0), 0.120), ("QB150", ("N", 150), 0.400)):
    a = line("this morning, %s, %g ohm um" % k, "rule B", old[k], ck); mf = lambda F: min(F["SUM"], F["CARRY"])
    for m in (n, n + "p"):
        if m in new:
            b = line(m + (", pressure kept" if m.endswith("p") else ""), "thermal", new[m], ck); r = dict(tuning=mf(b[0]["F"]) / mf(a[0]["F"])); r.update({"scale_%g" % s: mf(b[1][s]["F"]) / mf(a[1][s]["F"]) for s in (1, 2) if s in b[1] and s in a[1]}); out[m] = r
t = "\n".join(P) + "\n\nSmaller F of SUM and CARRY over this morning's: " + "; ".join("%s: %s" % (m, ", ".join("%s %.2f" % x for x in r.items())) for m, r in out.items()) + ". The plan's ratio of the noise sizes (rule B over thermal): 0.70 at R = 0, 0.94 at 150 ohm um."
print(t); open(os.path.join(HERE, "logs", "bridge.md"), "w", encoding="utf-8").write(t + "\n")
