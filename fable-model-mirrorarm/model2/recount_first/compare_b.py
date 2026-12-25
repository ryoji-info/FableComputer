# -*- coding: utf-8 -*-
"""compare_b.py - step 6: my stageB_recount.json (made first, hash in REPORT.md) beside the driver's stageB_first.json, parts B2 and B3."""
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
J = lambda p: json.load(open(p, encoding="utf-8"))
mine = J(os.path.join(HERE, "stageB_recount.json"))
drv = J(os.path.join(F, "stageB_first.json"))
print("compare_b.py", time.strftime("%Y-%m-%d %H:%M:%S"))
worst = {}


def note(kind, d, where):
    if kind not in worst or d > worst[kind][0]:
        worst[kind] = (d, where)


def n(x):
    return "None" if x is None else "%.4f" % x


print("\n=== B2 ===")
D = {}
for block in ("B2", "B2_with_both_conditions_at_all_times"):
    for e in drv[block]:
        k = (e["law"], e["friction_ps"], e["R_ohm_um"], e["source_end"])
        assert k not in D, k
        D[k] = e
print("cases: mine %d, driver %d, same keys %s" % (len(mine["B2"]), len(D), set(D) == {(e["law"], e["friction_ps"], e["R_ohm_um"], e["source_end"]) for e in mine["B2"]}))
nrows = 0
for e in mine["B2"]:
    k = (e["law"], e["friction_ps"], e["R_ohm_um"], e["source_end"])
    d = D[k]
    assert [r["p"] for r in d["rows"]] == [r["p"] for r in e["rows"]]
    for a, b in zip(e["rows"], d["rows"]):
        nrows += 1
        w = "%s p %.2f" % (k, a["p"])
        note("rate, slope 20-39, mine - driver's slope 20-39", abs(a["rate_per_ps"] - b["rate_from_phasors_periods_20_to_39"]), w)
        dm = abs(a["rate_counted"] - b["rate_per_ps"])
        note("rate, mine counted - driver's rate_per_ps (matrix)", dm, w)
        note("umax", abs(a["umax"] - b["umax"]), w)
        note("density_min", abs(a["density_min"] - b["density_min"]), w)
        if a["lost_state"] or a["lost_from_rest"] or b["lost"]:
            print("   %-55s lost: mine state %s, from rest %s; driver %s at %s" % (w, a["lost_state"], a["lost_from_rest"], b["lost"], b["lost_at"]))
            note("lost flags", float(bool(a["lost_state"] or a["lost_from_rest"]) != bool(b["lost"])), w)
        if dm > 0.002:
            print("   %-55s slope %+.4f, two powers %+.4f, three powers %+.4f | driver: matrix %+.4f at %.3f THz, slope %+.4f" %
                  (w, a["rate_per_ps"], a["rate_two_powers"], a["rate_three_powers_sine_start"], b["rate_per_ps"], b["frequency_THz"], b["rate_from_phasors_periods_20_to_39"]))
    print("%-34s onset: mine %s (cubic, from the table's pumps) / %s (line), driver %s; speed there mine %s, driver %s" %
          (k, n(e["onset_p"]), n(e["onset_p_straight_line"]), n(d.get("onset_p")), n(e["umax_at_onset"]), n(d.get("umax_at_onset"))))
    if e["onset_p"] is not None and d.get("onset_p") is not None:
        note("onset, from the table's pumps - driver's refined", abs(e["onset_p"] - d["onset_p"]), str(k))
    if (e["onset_p"] is None) != (d.get("onset_p") is None):
        print("      ONLY ONE of the two has an onset:", {q: d[q] for q in d if q not in ("rows", "other_grids", "note")})
print("rows compared:", nrows)

print("\n=== B3 ===")
for e in drv["B3"]:
    print("driver:", e["cell"], e["name_in_the_file"], "law", e["law"], "cells", e["cells"], [q for q in e if q not in ("cell", "name_in_the_file", "law", "cells", "npp", "rates", "one_slot")])
M3 = {(e["cell"], e["law"]): e for e in mine["B3"]}
used = set()
for d in drv["B3"]:
    k = (d["cell"], d["law"])
    if k not in M3:
        k2 = [q for q in M3 if q[1] == d["law"] and (q[0] == d.get("name_in_the_file") or d["cell"].startswith(q[0]))]
        if not k2:
            print("   not among my closed cells:", k, d["name_in_the_file"])
            continue
        k = k2[0]
    e = M3[k]
    used.add(k)
    dr = {round(r["scale"], 6): r for r in d["rates"]}
    print("%s law %s: scales of rates mine %s, driver %s" % (k[0], k[1], [r["scale"] for r in e["rates"]], sorted(dr)))
    for a in e["rates"]:
        b = dr[round(a["scale"], 6)]
        w = "%s %s scale %.2f" % (k[0], k[1], a["scale"])
        if b.get("rate_from_phasors_periods_20_to_39") is not None:
            note("B3 rate, slope 20-39, mine - driver's slope", abs(a["rate_per_ps"] - b["rate_from_phasors_periods_20_to_39"]), w)
        note("B3 rate, mine counted - driver's rate_per_ps", abs(a["rate_counted"] - b["rate_per_ps"]), w)
        note("B3 umax", abs(a["umax"] - b["umax"]), w)
        note("B3 density_min", abs(a["density_min"] - b["density_min"]), w)
        print("   rate %-24s mine %+.4f (slope %+.4f, two powers %+.4f) | driver %+.4f (slope %s, two powers %s)" %
              (w, a["rate_counted"], a["rate_per_ps"], a["rate_two_powers"], b["rate_per_ps"], n(b.get("rate_from_phasors_periods_20_to_39")), n(b.get("rate_from_phasors_two_powers"))))
    ds = {(round(r["scale"], 6), r.get("input_a", 0.01)): r for r in d["one_slot"]}
    for a in e["one_slot"]:
        b = ds.get((round(a["scale"], 6), a["input_a"])) or [r for r in d["one_slot"] if abs(r["scale"] - a["scale"]) < 1e-9][0]
        w = "%s %s scale %.2f" % (k[0], k[1], a["scale"])
        note("B3 largest gain", abs(a["gain_largest"] - b["gain_largest"]), w)
        note("B3 smallest gain", abs(a["gain_smallest"] - b["gain_smallest"]), w)
        note("B3 response", float(np.abs(np.array(a["response"]) - np.array(b["response"])).max()), w)
        note("B3 slot umax", abs(a["umax"] - b["umax"]), w)
        print("   gain %-24s mine %.4f / %.4f | driver %.4f / %.4f" % (w, a["gain_largest"], a["gain_smallest"], b["gain_largest"], b["gain_smallest"]))
print("my closed cells without a partner:", set(M3) - used)

print("\nthe loaded cell:")
ld = [d for d in drv["B3"] if (d["cell"], d["law"]) not in M3 and not any(d["cell"].startswith(q[0]) for q in M3)]
for d in ld:
    print("  driver entry", d["cell"], d["name_in_the_file"], d["law"], [q for q in d])
    for key in d:
        if isinstance(d[key], list) and d[key] and isinstance(d[key][0], dict) and "gain_largest" in d[key][0]:
            for b in d[key]:
                a = [r for r in mine["B3_with_load"] if r["law"] == d["law"] and abs(r["scale"] - b["scale"]) < 1e-9 and abs(r["input_a"] - b.get("input_a", r["input_a"])) < 1e-12
                     and (("closed" in r["kind"]) == ("closed" in key))]
                txt = " ; ".join("%s %.4f / %.4f" % (r["kind"], r["gain_largest"], r["gain_smallest"]) for r in a)
                print("     %-34s scale %.2f input %s: driver %.4f / %.4f | mine %s" % (key, b["scale"], b.get("input_a"), b["gain_largest"], b["gain_smallest"], txt))
                if a:
                    note("loaded cell, largest gain", min(abs(r["gain_largest"] - b["gain_largest"]) for r in a), "%s %s %.2f" % (d["law"], key, b["scale"]))
                    note("loaded cell, smallest gain", min(abs(r["gain_smallest"] - b["gain_smallest"]) for r in a), "%s %s %.2f" % (d["law"], key, b["scale"]))

print("\nlargest differences:")
for k, v in worst.items():
    print("   %-60s %.3g   (%s)" % (k, v[0], v[1]))
