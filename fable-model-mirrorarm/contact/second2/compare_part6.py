# -*- coding: utf-8 -*-
"""The sets without a contact beside what Part VI's text says (part6.md: Table 4, Table 5, Tables B4, B8, B10; second code).  Reads result_second.json.  The numbers of the text are typed in here, with their table.
usage: python compare_part6.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__)); res = json.load(open(os.path.join(HERE, "result_second.json"), encoding="utf-8")); S = {s["set"]: s for s in res["sets"]}; O = ("SUM", "CARRY", "OR")
one = lambda v, f: " / ".join(f % v[o] for o in O); clk = lambda s, c: [x for x in S[s]["clocks"] if x["clock"] == c][0]
# Table 5 (tuning rows; both conditions at all times): sizes, angle, wave for unequal bits, margin of SUM, F of SUM and CARRY, fluid speed.  Table B10 (density kept): margin, smaller F, speed of the tuning rows
T5 = {("N_0", 0.120): (0.437, 0.480, 32, 0.254, 0.127, 13.4, 13.0, 0.292), ("N_0", 0.140): (0.479, 0.538, 30, 0.266, 0.133, 15.1, 15.6, 0.318), ("D_0", 0.060): (0.415, 0.347, 58, 0.372, 0.186, 12.2, 11.0, 0.355)}
B10 = {("N_0", 0.120): (0.138, 13.3, 0.356), ("N_0", 0.140): (0.145, 15.1, 0.405), ("D_0", 0.060): (0.196, 10.9, 0.371)}
print("**Tuning rows (128 slots each)**\n\n| set, clock | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margin of SUM | F of SUM, CARRY | wrong SUM / CARRY / OR | largest fluid speed |\n|---|---|---|---|---|---|---|---|")
for k in (("N_0", 0.120), ("N_0", 0.140), ("D_0", 0.060)):
    c, t, b = clk(*k), T5[k], B10[k]; name = "N, no drift" if k[0] == "N_0" else "D, 0.5 of the threshold"
    print("| %s, %.3f: this run (corrected ends) | %.3f, %.3f | %.1f | %.3f | %.3f | %.1f, %.1f | %s | %.3f |" % (name, k[1], c["size0"], c["size1"], c["angle_deg"], c["wave_unequal"], c["margin"]["SUM"], c["F"]["SUM"], c["F"]["CARRY"], one(c["wrong_tuning"], "%d"), c["speed_thermal"]))
    print("| Part VI, Table B10, density kept (Section 7.9) | - | - | - | %.3f | smaller one %.1f | none wrong | %.3f |" % b)
    print("| Part VI, Table 5, both conditions at all times (Sections 6, 7) | %.3f, %.3f | %d | %.3f | %.3f | %.1f, %.1f | none wrong | %.3f |" % t)
# test rows: wrong, F and speed by noise.  Tables 4 and B4 (final design), B8 (control 0.140), B10 (density kept: wrong together)
P = {"D_0": ("final design, Tables 4 and B4", {1: ("0 / 0 / 0", "11.82 / 12.06 / 12.04", 0.357, "0.72 / 0.77 / 0.75"), 2: ("0 / 0 / 0", "5.57 / 6.16 / 6.15", 0.375, "0.44 / 0.47 / 0.44"), 3: ("1 / 0 / 0", "3.87 / 3.65 / 3.65", 0.383, "0.20 / 0.24 / 0.11"), 4: ("2 / 0 / 3", "2.99 / 2.93 / 2.93", 0.402, "0.01 / 0.24 / 0.09")}, {0.060: (0, 0, 1, 7)}),
     "N_0": ("control at the clock 0.140, Table B8", {1: ("0 / 0 / 0", "14.79 / 15.06 / 15.04", 0.318, "0.73 / 0.78 / 0.78"), 2: ("0 / 0 / 0", "7.19 / 7.34 / 7.33", 0.326, "0.52 / 0.56 / 0.55"), 3: ("0 / 0 / 0", "4.91 / 4.89 / 4.89", 0.336, "0.46 / 0.55 / 0.34"), 4: ("0 / 0 / 0", "3.98 / 3.84 / 3.84", 0.344, "0.26 / 0.25 / 0.12")}, {0.120: (0, 0, 0, 1), 0.140: (0, 0, 0, 0)})}
r = json.load(open(os.path.join(os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"), "control", "source_rows", "read.json"), encoding="utf-8"))["second"]
v3 = lambda v, f: " / ".join(f % x for x in v)
print("\n**Test rows (1,024 slots at 1 and 2 times, 512 at 3 and 4 times the thermal noise).** \"Density kept\": Part VI's rows with the same seeds and the density kept at x = 0 while fluid flows out, but the published drain end (counts: Table B10 of the text; the split, F and the speed: the package's own reading, control/source_rows/read.json). \"Both\": Part VI's published rows, both conditions at all times (final design: Tables 4 and B4, clock 0.060; control: Table B8, clock 0.140, because Part VI has no test rows of that kind at 0.120).\n")
print("| set, clock, noise | wrong SUM / CARRY / OR: this run | density kept | both | F SUM / CARRY / OR: this run | density kept | both | lowest right level: this run | density kept | both | fluid speed: this run, density kept, both |\n|---|---|---|---|---|---|---|---|---|---|---|")
for s, k in (("D_0", "D"), ("N_0", {0.120: "N", 0.140: "C"}[S["N_0"]["chosen_clock"]])):
    t, row, dens = P[s]; d = dens[S[s]["chosen_clock"]]; at = "" if s == "D_0" else " (0.140)"
    for y, z in zip(S[s]["test"], r[k]["density"]["test"]):
        q = row[y["noise_scale"]]; assert z["noise"] == y["noise_scale"] and sum(z["wrong"]) == d[y["noise_scale"] - 1], (s, y["noise_scale"])
        print("| %s, %.3f, %g x | %s | %s | %s%s | %s | %s | %s%s | %s | %s | %s%s | %.3f, %.3f, %.3f%s |" % (s[0], S[s]["chosen_clock"], y["noise_scale"], one(y["wrong"], "%d"), v3(z["wrong"], "%d"), q[0], at, one(y["F"], "%.2f"), v3(z["F"], "%.2f"), q[1], at, one(y["lowest_right"], "%.2f"), v3(z["lowest"], "%.2f"), q[3], at, y["speed"], z["umax"], q[2], at))
