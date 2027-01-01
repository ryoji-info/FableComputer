# -*- coding: utf-8 -*-
"""g_append.py (lane design, second sitting): adds ONE short section "Second sitting, on the card" at the end of REPORT.md and of FOR_THE_PAPER.md, as the task asks.  Nothing above it is changed: the program checks that the old text is still the head of the new file.
If the section is there already, only that section is written again.  Numbers come from card\\g_*.json.   Usage: python g_append.py [show]"""
import hashlib
import json
import math
import os
import sys
import time

from scipy.special import ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, "card", f), encoding="utf-8"))
D = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
g2, g3, g3p, g4, g5, g6, g6t, g7, a8 = J("g_g2.json"), J("g_g3.json")["cases"], J("g_g3p.json")["cases"], J("g_g4.json")["cases"], J("g_g5.json")["cases"], J("g_g6.json")["cases"], J("g_g6t.json")["cases"], J("g_g7.json")["cases"], D("q_a8_read.json")["rows"]
FR = (0.85, 0.40)
near = lambda a, b: abs(a - b) < 1e-9
two = lambda f, a="%.1f": " / ".join(a % f(p) for p in FR)


def sm(x, d=0):
    a, b = (("%." + str(d) + "e") % x).split("e")
    return "%s × 10^%d" % (a, int(b))


p4 = lambda p, case, sc, n: [c for c in g4 if near(c["friction_ps"], p) and c["case"].startswith(case) and c["noise_scale"] == sc and c["periods"] == n][0]
p5 = lambda p, sc=1.0: [c for c in g5 if near(c["friction_ps"], p) and c["noise_scale"] == sc][0]
p5k = lambda p, sc, K: [r for r in p5(p, sc)["per_K"] if r["K"] == K][0]
p6 = lambda p, sd, tr, n: [c for c in g6 if near(c["friction_ps"], p) and c["scatter_of_the_lengths"] == sd and c["trim"] == tr and c["periods"] == n][0]
p3p = lambda p, cl, tr: [c for c in g3p if near(c["friction_ps"], p) and c["tolerances"] == cl and c["trim"] == tr][0]
wr = lambda p, cl, k: p3p(p, cl, TR)["wrong_per_read"][k]["per_read"]
p3 = lambda p, cl, tr: [c for c in g3 if near(c["friction_ps"], p) and c["tolerances"] == cl and c["trim"] == tr][0]
old = lambda p: [x for x in a8 if near(x["friction_ps"], p)][0]["dB_from_fixed_errors_of_1_percent_arms"]["trim, a shift of its own for each level set"]
TR = "longer arm trimmed"
F1 = lambda p: p5(p)["F_plain_of_a_cell"]
z9 = -float(ndtri(0.5e-9))
Kn = lambda p: int((2 * F1(p) / z9) ** 2)
P128 = lambda p: p5k(p, 1.0, 128)["per_read_parity_from_the_measured_arm_distributions"]
tw = lambda p: [c for c in g6t if near(c["friction_ps"], p) and near(c["scatter_of_the_lengths"], 0.01)][0]["dB"]["a shift on each arm for the least error over all x"]


def need(p):
    k = [(n, 10 ** (p6(p, 0.0, "-", n)["ratio_dB_from_single_cells"] / 10)) for n in (1, 3, 8, 16, 29, 32, 52, 64)]
    y = 10 ** 4.25
    return [a + (y - b) / (d - b) * (c - a) for (a, b), (c, d) in zip(k, k[1:]) if b < y <= d][0]


ratio = [c["F_parity_run_over_budget"] for c in g3]
rngs = [r["predicted_wrong"]["plain_95"][0] <= r["wrong_plain"] <= r["predicted_wrong"]["plain_95"][1] for s in g2["sets"] for r in s["per_K"] if r.get("predicted_wrong")]
EQ, MY = "equal arms", "middle class of errors, longer arm trimmed"
gain = lambda p: p4(p, EQ, 1.0, 3)["F_parity"] / p4(p, EQ, 1.0, 1)["F_parity"]
HEAD = "\n## Second sitting, on the card\n"
WHEN = time.strftime("%H:%M")
REPORT = HEAD + f"""
Added on 27 December 2026, {WHEN} JST, by the subagent of the second sitting (Claude Opus 5.6). Nothing above this line was changed. Its files are the ones named g_* and the folder card, both here; notes in notes_g.md; all tables, tests and rule breaks in **REPORT_G.md**. Label: in-model, one program (the design program, its rows run on the graphics card; in 64 bit the card gives leap8.py's numbers to 4e-15 steps).

**Confirmed by the card's rows:**

- F against K and the wrong reads of all sets, now in the plan's full size: {sum(rngs)} of {len(rngs)} counts of wrong plain reads lie inside the ranges of predictions8.json. F_plain of a cell over all slots is {two(F1, "%.2f")}; Section 1 above has 33.93 / 24.44 for it.
- The budget of Section 3 (d). With all errors drawn at once F_parity is {min(ratio):.2f} to {max(ratio):.2f} times the budget's in 12 cases.
- The normal distribution far out in its tail: {p5k(0.85, 1.0, 128)["reads"]:,} reads of 128 cells per case, at noise scales 1 and 2.
- The gain of a read over three periods, here in rows: {two(gain, "%.2f")}. The reads over 8 and 16 periods. Swapped weights. The smaller noise on 200 cells per half.
- The cloud record: its other three noise runs are equal to the stored rows too.

**Changed:**

- Answer 8 and Section 3 (e), one slot per activation. With equal arms 42.5 dB is reached with {two(need, "%.0f")} periods (extrapolated above: 29 / 52). But arms of 1 % that are trimmed at the full clock keep a fixed error of {two(lambda p: p6(p, 0.01, TR, 64)["ratio_dB_fixed_error_alone"])} dB, not {two(old)} as in q_a8_read.json, because the trim does not hold at smaller clock sizes. So no read length reaches 42.5 dB with such arms.
- Section 3 (d), budget: its F holds, its rates of wrong reads do not where the arms are trimmed. Loose class with parity: {sm(wr(0.85, "loose", "parity"), 1)} / {sm(wr(0.40, "loose", "parity"), 1)} per read, not 9.7e-10 / 1.0e-8. Middle class with the plain decoding: {sm(wr(0.85, "middle", "plain"), 1)} / {sm(wr(0.40, "middle", "plain"), 1)}, not 1.5e-8 / 7.3e-6. The trim leaves a part of the read across the axis, and an error of the reference phase turns it into the read; such products of errors are not normal in their tail.
- Answer 11 and design_choice8.json. The unit as a whole has an F_parity of {two(lambda p: p4(p, EQ, 1.0, 3)["F_parity"])} (25.55 / 19.65 was for Part VII's levels in the first slot), and {two(lambda p: p4(p, MY, 1.0, 3)["F_parity"])} with all errors of the middle class (11.3 / 9.0 was for a read over one period).
- Answers 7 and 10, Sections 3 (e) and (g). With F averaged over the slots the largest row at one wrong read in 10^9 is {Kn(0.85)} / {Kn(0.40)} cells (131 / 66 above), and a row of 128 is wrong {sm(P128(0.85))} / {sm(P128(0.40), 1)} times per read (5.9e-10 / 1.1e-5 above).
- Answer 3 says that no read of 16 cells was wrong in the rows at a slot of 6 ps. That is not right for 0.40 ps at noise scale 2: 1 plain read of 96 was wrong, none with parity, as the table in Section 3 (b) says.
"""
PAPER = HEAD + f"""
Added on 27 December 2026, {WHEN} JST (second sitting, Claude Opus 5.6). Nothing above this line was changed. Label: in-model, one program (the design program, rows run on the graphics card). Full tables: REPORT_G.md.

**To change in the text above:**

- "Two bits per slot do not pay", last two sentences. New: "With equal arms the read would have to last about {need(0.85):.0f} / {need(0.40):.0f} carrier periods to reach 42.5 dB. With arms that scatter by 1 % no read is long enough: the trim holds at the full clock only, and most activations use a smaller one, so the fixed error alone leaves {two(lambda p: p6(p, 0.01, TR, 64)["ratio_dB_fixed_error_alone"], "%.0f")} dB. With a second trim, one shift on each arm of a cell, it would leave {two(tw, "%.0f")} dB (calculated)."
- Table A: with F averaged over all slots the row "sign, with parity" has F {two(lambda p: 2 * F1(p) / 4)} and a largest row of {Kn(0.85)} / {Kn(0.40)}.
- "Short slots and long reads": three periods give {two(gain, "%.2f")} times the F of one in rows of 16, but only {two(lambda p: p4(p, MY, 1.0, 3)["F_parity"] / p4(p, MY, 1.0, 1)["F_parity"], "%.2f")} times when the arms, levels and clocks have the errors of the middle class.

**To add:**

- "The unit was run as a whole: rows of 16, the sign as input, the weight on the inner gate, one trimmed arm in each cell, a read over three periods. With equal arms F is {two(lambda p: p4(p, EQ, 1.0, 3)["F_parity"])}. With errors on every part at once (5 mV on the held levels, 2 % on each clock line, 1 % on width and length, 3 degrees on the reference phase, 1 % on the reader's scale) it is {two(lambda p: p4(p, MY, 1.0, 3)["F_parity"])}. No read of {p4(0.85, MY, 1.0, 3)["reads"]:,} was wrong in any of the four cases. Without the trim F falls to {two(lambda p: p4(p, "middle class of errors, no trim", 1.0, 3)["F_parity"])}."
- "Adding the errors in squares gives F right, but not the rate of wrong reads. The trim of the lengths leaves a part of the read across the axis, {two(lambda p: p3p(p, "loose", TR)["rms_part_across_the_axis_of_a_row"], "%.2f")} steps with loose tolerances, and an error of the reference phase turns it into the read. A row is then wrong with parity {sm(wr(0.85, "loose", "parity"))} / {sm(wr(0.40, "loose", "parity"))} times per read, where a normal distribution gives 10^-9 / 10^-8. With an exact phase and scale it would be {sm(wr(0.85, "loose", "parity, no error of the reader"))} / {sm(wr(0.40, "loose", "parity, no error of the reader"))}."
- "The thermal noise itself stays normal far out in its tail: over {p5k(0.40, 2.0, 128)["reads"]:,} reads of 128 cells at twice the noise and 0.40 ps, {p5k(0.40, 2.0, 128)["wrong_parity"]} were wrong with parity where a normal distribution gives {p5k(0.40, 2.0, 128)["normal_estimate_parity_measured_spread"]:.0f}."

| claim | label | file and key |
|---|---|---|
| the unit as a whole | in-model, one program | card\\g_g4.json: cases (periods 3) |
| all errors at once; rare wrong reads | in-model, one program; the rare rates with a normal thermal noise | card\\g_g3.json, card\\g_g3p.json: cases |
| sets in full size | in-model, one program | card\\g_g2.json: sets |
| far tail, F over all slots, largest rows | in-model, one program; largest rows arithmetic | card\\g_g5.json: cases |
| one slot per activation, long reads | in-model, one program; pass line external (Part III) | card\\g_g6.json: cases |
| a second trim | arithmetic on a table of the design program, no noise | card\\g_g6t.json: cases |
"""

if __name__ == "__main__":
    for f, add in (("REPORT.md", REPORT), ("FOR_THE_PAPER.md", PAPER)):
        if sys.argv[1:] == ["show"]:
            print("=== " + f + add)
            continue
        p = os.path.join(HERE, f)
        b = open(p, "rb").read()
        head = b.split(HEAD.encode())[0]
        if not head.endswith(b"\n"):
            raise SystemExit("unexpected end of " + f)
        new = head + add.encode("utf-8")
        open(p + ".tmp", "wb").write(new)
        assert open(p + ".tmp", "rb").read()[:len(head)] == head
        os.replace(p + ".tmp", p)
        print("%s: %d bytes as before (SHA-256 of that part %s), section of %d bytes added; now SHA-256 %s" % (f, len(head), hashlib.sha256(head).hexdigest(), len(add.encode("utf-8")), hashlib.sha256(new).hexdigest()))
