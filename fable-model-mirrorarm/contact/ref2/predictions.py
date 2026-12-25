# -*- coding: utf-8 -*-
"""R6: predictions for the sets with noise, made before any count is known to this subagent (reference, second part, 23 December 2026).

An ESTIMATE, not a run.  How it is made:
 wave     Z0, Z1 = drain phasors of the two bits, held states of the third program without noise (density form, 200 cells), at the best of the five read ends;  D = |Z1 - Z0|
 noise    one cell, bit b, rms per quadrature:  s_b = size x k_b x g_b.   size = 0.00384 x (rule-B ratio of plan_values.json) or 0.00384 (rule A);  k_b = answer of the cell at rest to the source noise,
          per unit size (ref/noise_ref.json; with drift ref/noise_drift.json);  g_b = growth of the source noise with the clock on, along the axis on which SUM is decided (clock_noise2.json), brought
          to every clock by  g = 1/(1 + c clock^2)  with c from the measured clocks of the same contact.  Not measured: 150 ohm um with a = 0.26 (taken from 150 with one R); no contact with drift (this
          morning's clock_noise.json at 0.060, mean over both directions).
          'with the factor of R5' is this noise: what the codes have at the drain with the clock on.  'without' is the thermal noise that rule B stands for (g_b = 1; with drift divided by the 3 to 7 %
          by which rule B is too large at rest): about what a real cell 0.69 um wide would have, because the thermal noise itself hardly changed with the clock.
 read     Part VI, Appendix C: the difference of the two drains is projected on the axis of the unequal bits; SUM = 1 if its size is above half of D.
          wrong:  (0,0): 2 Q(D/2 / (sqrt2 s_0));  (1,1): 2 Q(D/2 / (sqrt2 s_1));  (0,1), (1,0): Q(D/2 / sqrt(s_0^2 + s_1^2)).   Chance per slot: mean over the four, each with the weight 1/4.
 width    the noise falls as 1/sqrt(width); 0.00384 is the thermal noise of a cell 0.69 um wide at rest.  The width given is the one at which the chance is 1e-4.
 others   CARRY and OR are read on the sum of the two drains, on the axis of the largest gap: wrong CARRY  (1,1) Q(D/2 / (sqrt2 s_1)), (0,1), (1,0) Q(D/2 / sqrt(s_0^2 + s_1^2));  wrong OR the same with (0,0) and s_0.
Left out: the switching edge between slots and the memory of the slot before (with a contact of 20 ohm um or more the free wave decays at a rate of 0.39 or faster without drift, so less than 1e-4 of it is left at the read;
without a contact and with drift some percent are); the choice of read end and clock from 128 noisy slots; the scatter of a count; noise that is not small (the answer to twice the noise is taken as twice the
answer); the difference between the two codes (up to 1 % in the wave, 1 % in the size of the noise).  Axes and thresholds come from a noise-free pair in the plan, so noise does not move them.
Writes predictions.json and predictions.md."""
import json
import math
import os
import time

import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
pv = J(C, "common", "plan_values.json")["added_2026_12_23"]
held, held2 = J(C, "ref", "held_ref.json")["states"], J(HERE, "held2_ref.json")["rows"]
nr, nd = J(C, "ref", "noise_ref.json"), J(C, "ref", "noise_drift.json")
sizes = J(C, "common", "noise_sizes.json")
gr = J(HERE, "clock_noise2.json")
R9 = nr["contacts_ohm_um"]
WIDTH = nr["width_um_where_0p00384_is_thermal"]
Q = lambda d: 0.5 * math.erfc(d / math.sqrt(2))
CEIL = 0.386


def key(R, law):
    return "%g" % R if law == 0 else "%g law %g" % (R, law)


def k_bits(design, R, law):
    """answer of the drain to the source noise per unit size, bit 0 and bit 1, at rest"""
    return gr["k_rest"]["%s|%s" % (design, key(R, law))]


def growth(design, R, law, A, which="curve"):
    c = gr[which]["%s|%s" % (design, key(R, law))]
    return [1 / (1 + q * A * A) for q in c]


def wave(design, R, law, A):
    """list over the read ends of (Z0, Z1), and the largest fluid speed of the two bits"""
    if law == 0 and R != 65:
        x = [s for n in (200, 400) for s in held if s["design"] == design and s["form"] == "density" and s["R"] == R and s["clock"] == A and s["cells"] == n][0]      # N without a contact at 0.120 exists on 400 cells only
        if x["unequal"][0] is None:
            return None, None
        z = [np.array(x["size%d" % b]) * np.exp(1j * np.radians(x["phase%d_deg" % b])) for b in (0, 1)]
        return list(zip(*z)), x["speed"]
    z, u = {}, []
    for r in held2:
        if r["design"] == design and r["R"] == R and r["law"] == law and r["clock"] == A and r["cells"] == 200:
            if r["failed"]:
                return None, None
            z[r["bit"]] = [complex(*v) for v in r["Z"]]
            u.append(r["umax"])
    return list(zip(z[0], z[1])), max(u)


def wrong(D, s0, s1):
    r2 = math.sqrt(2)
    return 0.25 * (2 * Q(D / 2 / (r2 * s0)) + 2 * Q(D / 2 / (r2 * s1)) + 2 * Q(D / 2 / math.hypot(s0, s1)))


def wrong_all(D, s0, s1):
    """wrong SUMs, CARRYs and ORs together, expected number per slot"""
    r2, m = math.sqrt(2), Q(D / 2 / math.hypot(s0, s1))
    return wrong(D, s0, s1) + 0.25 * (Q(D / 2 / (r2 * s1)) + 2 * m) + 0.25 * (Q(D / 2 / (r2 * s0)) + 2 * m)


out = dict(note="R6, predictions made before any count was known to the reference; an estimate, not a run; meaning: predictions.py", made=time.strftime("%Y-%m-%d %H:%M:%S"), width_um_of_the_size_0p00384=WIDTH if not isinstance(WIDTH, dict) else WIDTH,
           text=__doc__, sets=[])
W0 = gr["width_um"]
L = ["| set | clock | D | largest speed, quiet / noise 1 | d without / with | chance of a wrong SUM per slot, noise 1: without / with the factor | noise 2: without / with | width for 1e-4 (um): without / with |", "|---|---|---|---|---|---|---|---|"]
fm = lambda p: "%.2f" % p if p >= 0.1 else "%.3f" % p if p >= 0.01 else "%.0e" % p if p >= 1e-12 else "< 1e-12"
for st in pv["sets_with_noise"]:
    des, R, law, rule = st["design"], st["R"], st["law"], st["rule"]
    ratio = 1.0 if rule == "A" or R == 0 else pv["noise_sizes_rule_B"][key(R, law)]["ratio"]
    name = "%s, %s%s%s" % (des, "no contact" if R == 0 else "%g ohm um" % R, "" if law == 0 else ", a = %g" % law, "" if rule == "B" else ", rule A")
    rec = dict(design=des, R=R, law=law, rule=rule, size=0.00384 * ratio, clocks=[])
    k = k_bits(des, R, law)
    for A in st["clocks"]:
        w, u = wave(des, R, law, A)
        if w is None:
            rec["clocks"].append(dict(clock=A, no_state=True))
            L.append("| %s | %.3f | no held state: the density reaches zero | | | | | |" % (name, A))
            continue
        D = max(abs(b - a) for a, b in w)
        g = growth(des, R, law, A)
        st_ = gr["speed_step"].get("%s|%s" % (des, key(R, law)), gr["speed_step"].get("%s|%g" % (des, R)))      # rise of the largest speed by noise of the size 0.00384
        un = None if st_ is None else u + ratio * st_
        row = dict(clock=A, unequal=D, speed=u, speed_in_noisy_rows=un, admissible=bool((u if un is None else un) <= CEIL), growth=g)
        base = gr["base_rest"]["%s|%s" % (des, key(R, law))]
        for tag, gg in (("without", (1 / base, 1 / base)), ("with", growth(des, R, law, A, "curve_axis")), ("with_mean_of_both_directions", g)):
            s = [0.00384 * ratio * k[b] * gg[b] for b in (0, 1)]
            row[tag] = dict(noise_one_cell=s, d=D / 2 / math.hypot(*s), wrong_SUM_noise1=wrong(D, *s), wrong_SUM_noise2=wrong(D, 2 * s[0], 2 * s[1]),
                            wrong_SUM_half_noise=wrong(D, s[0] / 2, s[1] / 2), wrong_SUM_quarter_noise=wrong(D, s[0] / 4, s[1] / 4),
                            wrong_all_outputs={str(m): wrong_all(D, m * s[0], m * s[1]) for m in (0.25, 0.5, 1, 2)},
                            wrong_all_outputs_if_d_is_10_percent_smaller={str(m): wrong_all(0.9 * D, m * s[0], m * s[1]) for m in (0.25, 0.5, 1, 2)})
            f = brentq(lambda f: math.log(max(wrong(D, f * s[0], f * s[1]), 1e-300)) - math.log(1e-4), 1e-3, 1e3)
            row[tag]["width_um_for_1e-4"] = W0 / f ** 2
        rec["clocks"].append(row)
        a, b = row["without"], row["with"]
        L.append("| %s | %.3f%s | %.4f | %.3f / %s | %.2f / %.2f | %s / %s | %s / %s | %.2f / %.2f |" % (name, A, "" if row["admissible"] else " *", D, u, "-" if un is None else "%.3f" % un, a["d"], b["d"], fm(a["wrong_SUM_noise1"]), fm(b["wrong_SUM_noise1"]),
                                                                                       fm(a["wrong_SUM_noise2"]), fm(b["wrong_SUM_noise2"]), a["width_um_for_1e-4"], b["width_um_for_1e-4"]))
    ok = [c for c in rec["clocks"] if c.get("admissible")]
    if ok:
        best = max(ok, key=lambda c: c["with"]["d"])
        rec["expected_choice"] = best["clock"]
        rec["expected_wrong_all_outputs_in_1024_slots"] = {str(m): {t: 1024 * best[t]["wrong_all_outputs"][str(m)] for t in ("without", "with")} for m in (0.25, 0.5, 1, 2)}
        rec["expected_wrong_all_outputs_in_1024_slots_if_d_is_10_percent_smaller"] = {str(m): 1024 * best["with"]["wrong_all_outputs_if_d_is_10_percent_smaller"][str(m)] for m in (0.25, 0.5, 1, 2)}
        rec["expected_wrong_SUM_of_1024"] = {"noise1": {t: 1024 * best[t]["wrong_SUM_noise1"] for t in ("without", "with")}, "noise2": {t: 1024 * best[t]["wrong_SUM_noise2"] for t in ("without", "with")}}
    out["sets"].append(rec)
L.append("\n\\* largest fluid speed in the noisy tuning rows expected above 0.386, the limit of Part VI's rule. Speed with noise = held states without noise + the rise of the largest speed by source noise (clock_noise2.py), scaled to the size of rule B. D = wave for unequal bits.")
L2 = ["", "| set | clock expected to be chosen (largest d with a speed of at most 0.386 with noise) | wrong SUM expected in 1,024 slots, noise 1: without / with the factor | noise 2: without / with | wrong SUM, CARRY and OR together in 1,024 slots, with the factor: noise 1/4, 1/2, 1, 2 | the same if d is 10 % smaller |", "|---|---|---|---|---|---|"]
f2 = lambda v: "%.0f" % v if v >= 10 else "%.1f" % v if v >= 0.95 else "%.2f" % v if v >= 0.01 else "0.00"
for r in out["sets"]:
    n = "%s, %s%s%s" % (r["design"], "no contact" if r["R"] == 0 else "%g" % r["R"], "" if r["law"] == 0 else ", a = %g" % r["law"], "" if r["rule"] == "B" else ", rule A")
    if "expected_choice" in r:
        e = r["expected_wrong_SUM_of_1024"]
        L2.append("| %s | %.3f | %s / %s | %s / %s | %s | %s |" % (n, r["expected_choice"], f2(e["noise1"]["without"]), f2(e["noise1"]["with"]), f2(e["noise2"]["without"]), f2(e["noise2"]["with"]),
                                                           ", ".join(f2(r["expected_wrong_all_outputs_in_1024_slots"][str(m)]["with"]) for m in (0.25, 0.5, 1, 2)),
                                                           ", ".join(f2(r["expected_wrong_all_outputs_in_1024_slots_if_d_is_10_percent_smaller"][str(m)]) for m in (0.25, 0.5, 1, 2))))
    else:
        L2.append("| %s | none | | | | |" % n)
# a check at the only contact value where Part VI has printed numbers (Table B10, form 'density': smaller F of SUM and CARRY, first / second code; its counts at R = 0 are published and known)
F6 = {("N", 0.14): (14.6, 15.1), ("N", 0.12): (13.8, 13.3), ("D", 0.06): (11.4, 10.9)}
out["check_without_a_contact"] = []
L3 = ["", "| no contact: design, clock | d of this estimate, without / with the factor | F of Part VI's codes (Table B10, density kept) | F over d (with) |", "|---|---|---|---|"]
for r in out["sets"]:
    for c in r["clocks"]:
        if r["R"] == 0 and (r["design"], c["clock"]) in F6:
            f = F6[r["design"], c["clock"]]
            out["check_without_a_contact"].append(dict(design=r["design"], clock=c["clock"], d_without=c["without"]["d"], d_with=c["with"]["d"], F_part_VI=f))
            L3.append("| %s, %.3f | %.1f / %.1f | %.1f / %.1f | %.2f / %.2f |" % (r["design"], c["clock"], c["without"]["d"], c["with"]["d"], *f, f[0] / c["with"]["d"], f[1] / c["with"]["d"]))
json.dump(out, open(os.path.join(HERE, "predictions.json"), "w", encoding="utf-8"), indent=1)
open(os.path.join(HERE, "predictions.md"), "w", encoding="utf-8").write("\n".join(L + L2 + L3) + "\n")
print("\n".join(L + L2 + L3))
