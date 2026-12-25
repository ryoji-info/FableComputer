# -*- coding: utf-8 -*-
"""d5_write.py (lane C, round 3): improvement.json: each operation built from half adders of two arms with an ideal stage after every read, against the one-read form of PLAN3.
usage: d5_write.py <json name>    reads d3_pool_read.json, d3_ana_read.json, analogue_reference.json, outer_components.json (round 2, physics); the counts of the earlier study, typed in below, are left out of the package"""
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from d5_circuits import circuits, energies, energy, energy_one_read
J = lambda n: json.load(open(os.path.join(H, n), encoding="utf-8"))
pool, ana, ref = J("d3_pool_read.json"), J("d3_ana_read.json"), J("analogue_reference.json")
E = energies()
C = circuits()
STAGE = dict(
    source="round 2's physics check, section Q6: published devices, read mostly as abstracts, and arithmetic; no circuit was simulated or run",
    power_W_per_stage="about 1 (selector and driver 0.5 to 0.8, flip-flop 0.5; a divider of two latches 0.59)",
    time="mixer, amplifier, latch and driver are 7 or 8 gate delays in a row: 9 to 11 ps at 1.34 ps each, 22 to 26 ps at 3.2 ps each; only 2.0 ps are free between the read and the next edge. So a slot becomes 22 to 38 ps, or the bit waits one more slot of 14.49 ps (two slots, 29 ps, for every read)",
    the_arm_beside_it="an arm takes 20 to 40 uW (the same report)",
    arithmetic="1 W over a slot of 22 to 38 ps is 22 to 38 pJ for every decision of a stage, against 0.8 to 3.6 fJ for the clock and the S gates of a read of two to seven arms: with such a stage the number of stages, not the number of arms, sets the power and the time",
    not_added="this line is not added to the energies of clock and S gates")


def F(n, ps):
    q = pool["%.2f" % ps]["n%d" % n]
    return dict(noise_scale_1=round(q["noise"]["1"]["F_min"], 1), noise_scale_2=round(q["noise"]["2"]["F_min"], 1))


def a_side(key, extra=None, per=None):
    n, t, ok, txt = C[key]
    c = n.count()
    d = dict(circuit=txt, logic_checked_for_all_inputs=ok, arms=c["arms"], reads=c["reads"], stages=c["stages"], slots_from_inputs_to_outputs=t, bits_that_the_stages_must_keep_for_later_slots=c["waiting_bits"], energy_fJ_per_operation={p: energy(n, E[p]) for p in E}, F_of_each_read={"%.2f" % ps: F(2, ps) for ps in (0.85, 0.40)},
             time_with_a_stage_from_published_electronics_ps=[round(22.0 * t), round(38.0 * t)], stages_in_a_row=t)
    d.update(extra or {})
    return d


def b_side(n, thresholds, extra=None):
    d = dict(arms=n, thresholds=thresholds, reads=1, stages=1, slots_from_inputs_to_outputs=1, F={"%.2f" % ps: F(n, ps) for ps in (0.85, 0.40)}, energy_fJ_per_operation={p: energy_one_read(n, E[p]) for p in E}, time_with_a_stage_from_published_electronics_ps=[22, 38], stages_in_a_row=1)
    d.update(extra or {})
    return d


ops = []
ops.append(dict(operation="half adder", from_half_adders=a_side("half adder"), one_read=b_side(2, 2), what_changes="nothing: the half adder is already the one-read form with two arms"))
ops.append(dict(operation="full adder", from_half_adders=a_side("full adder"), one_read=b_side(3, 3, dict(outputs="SUM = level 1 or 3, CARRY = level at least 2"))))
ops.append(dict(operation="count of 7", from_half_adders=a_side("count of 7"), one_read=b_side(7, 7, dict(outputs="the three bits of the level"))))
ops.append(dict(operation="accumulator a <- a XOR b, one update", from_half_adders=a_side("half adder", dict(circuit="one half adder; its SUM is written back into the S gates of arm a, which are the register")), one_read=b_side(2, 2), what_changes="nothing in arms, reads or slots: one half adder is enough for a XOR b, and the S gates of arm a hold the state"))
fa = a_side("full adder", dict(circuit="two half adders and an OR as in the full adder, with the CARRY written back; the loop carry -> second half adder -> OR -> carry takes two slots, the first half adder of the next bit runs in the meantime", slots_per_bit=2, slots_for_a_word_of_8_bits=17))
ops.append(dict(operation="serial adder, per bit", from_half_adders=fa, one_read=b_side(3, 3, dict(slots_per_bit=1, slots_for_a_word_of_8_bits=8, outputs="SUM = level 1 or 3; CARRY = level at least 2, written into arm c"))))


def cnt(ps, w, var, grid, sc):
    r = [r for r in ana["Q3"] if r["friction_ps"] == ps and r["w"] == w and r["variant"] == var and r["grid"] == grid and r["noise_scale"] == sc]
    return dict(planned_reads=r[0]["planned_reads"], expected_wrong=round(r[0]["expected_wrong_gauss"], 2), seen=r[0]["seen"]) if r else None


lad = b_side(2, 2, dict(arms_note="widths 1.2088 and 0.7912 W0; the S gates take levels between the bits (a step from numbers to voltages for each arm, not counted here)"))
lad["F"] = "not one number: the distance of the points from the thresholds differs; nearest point 0.043 v_unit from a threshold, see counts"
lad["energy_fJ_per_operation"] = {p: energy_one_read(2, E[p]) for p in E}
lad["energy_note"] = "taken as for random bits; levels between the bits take less for the S-gate steps (inferred)"
ladder_counts = {"%.2f" % ps: {"%s, w = %g, %s, noise scale %d" % (g, w, v, sc): cnt(ps, w, v, g, sc) for g, w, v, sc in [("5x5", 0.7, "corrected", 0), ("5x5", 0.7, "corrected", 1), ("5x5", 0.7, "corrected", 2), ("5x5", 0.7, "uncorrected", 0), ("5x5", 0.7, "uncorrected", 1), ("5x5", 0.7, "uncorrected", 2),
                                                                                                                                  ("5x5", 0.5, "corrected", 0), ("5x5", 0.5, "corrected", 1), ("5x5", 0.5, "corrected", 2), ("5x5", 0.5, "uncorrected", 0), ("5x5", 0.5, "uncorrected", 1), ("5x5", 0.5, "uncorrected", 2), ("9x9", 0.7, "corrected", 0), ("9x9", 0.7, "corrected", 1)]} for ps in (0.85, 0.40)}
earlier = {"left_out": "left out of the package: numbers and set-up of the author's earlier study (unpublished); what the paper uses of it stands in its Section 10.4, Table 14 and Figure 11 (d)"}
ops.append(dict(operation="Part II's ladder (weighted sum of two inputs, three symbols)", from_half_adders=a_side("Part II's ladder, 25 points, w = 0.7"), one_read=lad, one_read_counts=ladder_counts, earlier_study=earlier,
                what_changes="the whole-number circuit gives the ideal symbol at every point; the one-read form is wrong now and then at the points next to a threshold (see counts)"))
for o in ops:
    a, b = o["from_half_adders"], o["one_read"]
    o["ratio"] = dict(arms=round(a["arms"] / b["arms"], 2), stages=a["stages"] / b["stages"], slots=a["slots_from_inputs_to_outputs"] / b["slots_from_inputs_to_outputs"], energy={p: round(a["energy_fJ_per_operation"][p]["sum_fJ"] / b["energy_fJ_per_operation"][p]["sum_fJ"], 2) for p in E})
part5 = [
    dict(component="NOT", part_V="a link with a phase of 450 degrees in place of 270 between two cells", here="no arm: the bit is taken as 'level below the threshold' at the stage, or the two level sets of the S gates are exchanged"),
    dict(component="majority gate MAJ(a, b, c)", part_V="one pumped cell with three input links (and the cells that feed it)", here="three equal arms on one read, one threshold (level at least 2)", F="as the full adder"),
    dict(component="AND, OR with a constant bit", part_V="MAJ(a, b, FALSE), MAJ(a, b, TRUE): one cell and a constant line", here="two arms and one threshold (level 2 for AND, level at least 1 for OR), no constant arm; or three arms with the third held at 0 or 1", F="as the half adder, or as the full adder"),
    dict(component="program bit", part_V="the third input P of a majority gate", here="the S gates of the third arm (p = 0: AND, p = 1: OR); or the stage's choice between two thresholds on two arms", F="as the full adder, or as the half adder"),
    dict(component="half adder", part_V="12 cells on five levels with 13 links: four sources (a, b, TRUE, FALSE), AND, OR, a second FALSE, XOR and four followers", here="two arms, one read, two thresholds, one stage"),
    dict(component="register cell", part_V="a cell under a continuous pump that keeps its phase", here="the S gates of an arm, held by the stage's output voltage"),
    dict(component="accumulator a <- a XOR b", part_V="nine cells: the register, b, TRUE and FALSE, AND, OR, a second FALSE, XOR and one follower, with a write link", here="two arms, one read, one stage; the stage sets the S gates of arm a"),
]
out = dict(status="READY", part_V_components=dict(source="Part V, Sections 2 and 5.1 (Table 1) and 6 for its side; PLAN3 sections 1.1, 2.2 and 2.3 for this side", rows=part5), made_by="d5_write.py (design, lane C)", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", operations=ops, stage_from_published_electronics=STAGE,
           energies_used=dict(source="round 2's physics check, outer_components.json: kinetic runs of one arm with the electrons' own heat (cooling 2.5 ps, collision rate in proportion to the temperature), lengths as to be built", clock_fJ_per_arm_and_slot_bit0_bit1={p: E[p]["clock"] for p in E}, S_gates_fJ_per_bit_change=E["0.85"]["step"],
                              how="arithmetic: every arm that takes part costs one slot of clock and, with the chance 2p(1-p) that its bit differs from the one before, one change of its S gates; inputs random and independent, a new operation in every slot; arms that wait cost nothing"),
           status_of_the_numbers={"F, margins, counts of the one-read forms": "runs of the design program (rows of arms added; ideal stage)", "arms, reads, stages, slots": "counted; the logic of every circuit was checked for all inputs", "energies": "arithmetic from the physics check's kinetic runs", "stage from published electronics": "the physics check's reading of published devices, and arithmetic; not run"})
p = os.path.join(H, sys.argv[1])
assert not os.path.exists(p)
json.dump(out, open(p + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False)
os.rename(p + ".tmp", p)
print("sha256", hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
for o in ops:
    a, b = o["from_half_adders"], o["one_read"]
    print("| %s | %d, %d, %d | %d | %s, %s | %d, %d, %d | %d | %s | %s, %s | %s |" % (o["operation"], a["arms"], a["reads"], a["stages"], a["slots_from_inputs_to_outputs"], a["energy_fJ_per_operation"]["0.85"]["sum_fJ"], a["energy_fJ_per_operation"]["0.40"]["sum_fJ"], b["arms"], b["thresholds"], b["stages"], b["slots_from_inputs_to_outputs"],
          "-" if isinstance(b["F"], str) else "%s / %s" % (b["F"]["0.85"]["noise_scale_1"], b["F"]["0.40"]["noise_scale_1"]), b["energy_fJ_per_operation"]["0.85"]["sum_fJ"], b["energy_fJ_per_operation"]["0.40"]["sum_fJ"], json.dumps(o["ratio"])))
