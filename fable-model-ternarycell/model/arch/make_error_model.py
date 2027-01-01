# -*- coding: utf-8 -*-
"""make_error_model.py: writes error_model.json for lane err (PLAN8.md, Section 6, point 2).
Label: design arithmetic (one program) on read noise from one program; see "state" and "sources" in the file.
usage: PY_VENV -B -X utf8 make_error_model.py error_model.json [replace.json]
replace.json (optional): {"state": "...", "sigma": {"0.85": {...}, "0.40": {...}}, ...} with numbers of the codes or of lane design."""
import os
import sys
import json
import time
import math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from statistics import NormalDist
import unit8 as U
import reader8 as RD

ND = NormalDist()


def two_q(F):
    """share outside +-F of a normal distribution"""
    return math.erfc(F / math.sqrt(2))


def f_needed(p):
    return ND.inv_cdf(1 - p / 2)


CLOUD = r"part8\cloud\part8-cloud-model\model\out"
# ------------------------------------------------------------------------------ inputs, each with its source
DN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_numbers8.json"), encoding="utf-8"))
SIGMA = {ps: dict(DN["sigma"][ps], hot={"0.85": 0.5 / 24, "0.40": 0.5 / 16}[ps]) for ps in ("0.85", "0.40")}   # noise of one cell (two arms) along the read axis, in steps
SIGMA_SRC = {
    "cold_burst_on": "lane design, predictions8.json, set R-SG, program design_200, K = 1 (in-model, one program: the design program; thermal noise at 353 K, ideal reader)",
    "cold_row16_onoff": "lane design, predictions8.json, set R-OO, program design_200, K = 16, spread divided by 4 (rows with half of the bursts off)",
    "cold_sizes": "lane design, predictions8.json, set A8, program design_200, K = 16, root mean square of the error with noise divided by 4 (sizes of the clock)",
    "hot": "Part VII, Section 11.3: F = 24 (0.85 ps) and 16 (0.40 ps) for two hot arms against their own noise alone (arithmetic on kinetic runs); 0.5 / F"}
CLOUD_VALUES = {"0.85": {"cold_burst_on": 0.01451, "cold_row16_onoff": 0.0618 / 4, "slope_H": -0.032, "slope_L": -0.026}, "0.40": {"cold_burst_on": 0.02044, "cold_row16_onoff": 0.0859 / 4, "slope_H": -0.036, "slope_L": -0.0305}}
SLOPE = DN["slope"]          # what a length error of one arm adds to the cell's read, steps per +1 % (mean of the +1 % and -1 % runs)
SLOPE_SRC = "lane design, predictions8.json, one_arm_longer_along (in-model, one program, no noise; mean of the expectations for the two codes)"
TABLE16 = {  # Part VII, Table 16, three levels: wrong decisions per read with a published mixer and an assumed amplifier
    "0.85": {"exact": [6e-8, 5e-5], "slightly off": [6e-6, 8e-4]},
    "0.40": {"exact": [8e-5, 4e-3], "slightly off": [2e-3, 3e-2]}}
STATE = ("final form of lane arch, 27 December 2026: noise of cold arms, slopes and budget of unequal arms from lane design's stored predictions (design program, one program; design_numbers8.json names the hashes), "
         "hot arms and the reader of published parts from Part VII; no counted number of the two codes is in it (lane arch does not open their folders)")
REPLACE = {
    "when": "as soon as result8_first.json and result8_second.json, or design\\predictions8.json, exist",
    "sigma_cell (cold arms)": "spread_K / sqrt(K) of the set (R-SG for sign input, R-OO for bursts on or off, B2 in thirds of a step: divide by 3), noise scale 1; keep both codes' values",
    "rate of wrong reads": "the counted share where a set has wrong reads, else the normal estimate 2 Q(F) from spread_K, named as an estimate; a zero in N reads bounds the rate at 3 / N",
    "slopes of unequal arms": "the table 'cells' of U: v of a zero cell per 1 % of eps, H and L; the counted rows U-85 and U-40 for the share of wrong reads",
    "A8": "rms_e_with_noise of the A8 sets divided by sqrt(K) is sigma_cell for sizes of the clock",
    "how": "make_error_model.py takes a second file with such numbers (see its first lines); copy the programs unit8.py, reader8.py and make_error_model.py into your own folder first"}
if len(sys.argv) > 2:
    rep = json.load(open(sys.argv[2], encoding="utf-8"))
    for k in ("0.85", "0.40"):
        SIGMA[k].update(rep.get("sigma", {}).get(k, {}))
        SLOPE[k].update(rep.get("slope", {}).get(k, {}))
    SIGMA_SRC.update(rep.get("sigma_src", {}))
    SLOPE_SRC = rep.get("slope_src", SLOPE_SRC)
    STATE = rep.get("state", STATE)

# ------------------------------------------------------------------------------ versions
VERS = {
    "D1": dict(code="OO1", K=1, mode="plain", what="digital version: every read has the three values -1, 0, +1 (two thresholds, three symbols: the read of Part II's unit); all adding is done by logic outside the arms"),
    "D16": dict(code="SG1", K=16, mode="parity", what="counts of 16 cells, a burst in every slot whose sign is the bit, decoded with the known parity of the count (17 valid levels, two steps apart)"),
    "D16-OO": dict(code="OO1", K=16, mode="plain", what="counts of 16 cells, bursts on or off, nearest whole count (33 levels, one step apart)"),
    "D16-SG-plain": dict(code="SG1", K=16, mode="plain", what="as D16 without the use of the parity"),
    "D8": dict(code="SG1", K=8, mode="parity", what="as D16 with rows of 8"),
    "D32": dict(code="SG1", K=32, mode="parity", what="as D16 with rows of 32 (a whole activation block; the longest row that one activation scale allows)"),
    "A2": dict(code="SG2", K=16, mode="parity", what="two bits per slot: four signed clock sizes -3, -1, +1, +3 thirds of a step, rows of 16, parity known"),
    "A2-K8": dict(code="SG2", K=8, mode="parity", what="as A2 with rows of 8"),
    "A2-OO-K4": dict(code="OO2", K=4, mode="plain", what="two bits per slot, clock sizes 0, 1, 2, 3 thirds, rows of 4, nearest whole count"),
    "A8": dict(code="AN8", K=16, mode="none", what="one slot per activation: a signed clock size, the read is not rounded"),
}
place_text = {"OO1": "2^m, m = 0 ... 7 (one slot each)", "SG1": "2^m, m = 0 ... 7 (one slot each)", "SG2": "4^k, k = 0 ... 3 (one slot each)", "OO2": "4^k, k = 0 ... 3 (one slot each)"}

rng = np.random.default_rng(20261227_2)
t_all, x_all = U.make_data(1200, 5120, rng, "t4")
sig_rms = {}
q80, d80 = U.quantise(x_all, "q80")
sig_rms["one activation"] = float(np.sqrt(np.mean(q80.astype(float) ** 2)))
Ub = U.reference_block_sums(t_all, q80)
sig_rms["block of 32"] = float(np.sqrt(np.mean(Ub.astype(float) ** 2)))
sig_rms["group of 128"] = float(np.sqrt(np.mean(((Ub * d80).reshape(1200, -1, 4).sum(-1)) ** 2) / np.mean(d80 ** 2)))
sig_rms["dot product of 5,120"] = float(np.sqrt(np.mean(((Ub * d80).sum(-1)) ** 2) / np.mean(d80 ** 2)))

out = {
    "what": "Errors that the ternary unit of Part VIII puts into the sums of a ternary network, for lane err (PLAN8.md, Sections 6 and 7).",
    "made_by": "lane arch, make_error_model.py with unit8.py", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "state": STATE,
    "label": "design arithmetic (one program); the read noise in it is in-model, one program, with an ideal reader",
    "python": sys.version.split()[0], "numpy": np.__version__,
    "to_replace_later": REPLACE,
    "form_of_a_dot_product": {
        "y": "y = sum over blocks b of 32 inputs:  s[group of 128 that holds b] * d[b] * U[b],   U[b] = sum of t_j q_j",
        "q": "8-bit activations in blocks of 32 with one scale d = max|x| / 127 (Q8_0 as Part III assumed it), or the odd form q' = 2a - 255 with d' = max|x| / 255 (same error: see yardstick)",
        "rows": "a read covers K cells inside ONE block (K divides 32), because inputs of another block have another scale: 32/K rows per block, 128/K per weight group",
        "units": "all errors of U below are in units of d, the step of the 8-bit block (one unit of q)",
        "typical_size_of_the_sum_in_d": sig_rms,
        "typical_size_note": "root mean square over 1,200 dot products of 5,120 random ternary weights (a third zeros) with Student-t activations (4 degrees of freedom), as in Part III 5.1"},
    "yardstick": {
        "pass_line": "error power of the reads = error power that the 8-bit blocks already add (Part III, Sections 5.1 and 5.2); per dot product of N weights that is N * (2/3) / 12 in units of d squared",
        "dB_of_the_8_bit_blocks": json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "t_unit8.json")))["yardstick_dB"],
        "dB_from_rate": "error of the dot product in dB = yardstick - 10 log10(p / pass_rate)   for the versions with counts",
        "dB_from_sigma": "error in dB = yardstick - 20 log10(sigma_cell / pass_sigma)   for A8",
        "Part_III": "42.5 dB (Student-t), 45.5 dB (Gaussian): Part III, Section 5.1"},
    "how_to_inject": {
        "counts (D1, D16, A2 and their kin)": "U[b] -> U[b] + e,  e = sum over the 32/K rows and the slots of  P * z,  z = 0 with probability 1 - p, +1 or -1 with p/2 each, P = the place weight of the slot (one_wrong_read.places_in_d). "
                                              "Drawn without computing the reads by unit8.inject_block_errors(shape, code, K, p, rng, mode). The full path (digits, counts, noise, decoding) is unit8.unit_block_sums.",
        "unrounded (A8)": "U[b] -> U[b] + normal(0, 127.5 * sigma_cell * sqrt(32)); the same for every row length K, because the noise of the cells adds",
        "unequal arms (U)": "a fixed error o_j of every cell in steps acts as a wrong weight: t_j -> t_j + o_j in A8; in the versions with counts it moves the read before the decoding (unit8.unit_block_sums with offsets=...)",
        "independence": "thermal errors: new in every read. Unequal arms: the same in every read of a cell (seeded once per network)."},
    "versions": {}, "sources": {"sigma_cell": SIGMA_SRC, "slope": SLOPE_SRC, "published reader": "Part VII, Table 16, column 'three levels' (kinetic check, field calculation, arithmetic on published devices)"}}

for name, v in VERS.items():
    C = U.CODES[v["code"]]
    slots = len(C["place"])
    e = dict(what=v["what"], code=v["code"], K=v["K"], slots_per_activation=slots, decoding=v["mode"], reads_per_block_of_32=32 // v["K"] * slots, reads_per_group_of_128=128 // v["K"] * slots,
             multiply_accumulate_bits_per_read=v["K"] * 8 // slots)
    if v["mode"] != "none":
        f = (0.5 if C["form"] == "odd" else 1.0) * (2.0 if v["mode"] == "parity" else 1.0)
        pl = [abs(p) * f for p in C["place"]]
        pr = U.allowed_rate(v["code"], v["K"], v["mode"])
        e["one_wrong_read"] = dict(changes_the_sum_by="plus or minus one place weight: " + place_text[v["code"]] + (" times 1/2" if f == 0.5 else ""), places_in_d=pl, how_often="each place once per row and activation: a share 1/%d of the reads each" % slots,
                                   mean_square_in_d2=sum(p * p for p in pl) / slots,
                                   largest_place_over_typical_group_sum=max(pl) / sig_rms["group of 128"], largest_place_over_typical_dot_product=max(pl) / sig_rms["dot product of 5,120"])
        e["pass_rate"] = pr
        e["F_needed_for_pass_rate"] = f_needed(pr)
        e["expected_wrong_reads_per_token_at_pass_rate"] = pr * 25598361600 / v["K"] * slots
    else:
        e["pass_sigma_cell_steps"] = U.allowed_sigma_AN8()
        e["error_of_a_block_sum_in_d"] = "127.5 * sigma_cell * sqrt(32) = 721.2 * sigma_cell"
    cases = []
    for ps in ("0.85", "0.40"):
        for key, txt in (("cold_burst_on", "arms' own thermal noise at 353 K, equal arms, ideal reader"), ("hot", "own noise of hot arms, equal arms, ideal reader")):
            s = SIGMA[ps][key]
            if key == "cold_burst_on" and (not C["sign"] or v["code"] == "AN8"):
                s = SIGMA[ps]["cold_sizes" if v["code"] == "AN8" else "cold_row16_onoff"]
            row = dict(friction_ps=float(ps), case=txt, sigma_cell_steps=s, source=("cold_sizes" if (key == "cold_burst_on" and v["code"] == "AN8") else "cold_row16_onoff" if (key == "cold_burst_on" and not C["sign"]) else key))
            if v["mode"] == "none":
                row["error_dB_at_yardstick_42_5"] = 42.5 - 20 * math.log10(s / U.allowed_sigma_AN8())
                row["repeated_reads_needed_for_the_pass_line"] = (s / U.allowed_sigma_AN8()) ** 2
            else:
                sk = s * math.sqrt(v["K"]) / C["unit"]
                F = (1.0 if v["mode"] == "parity" else 0.5) / sk
                p = two_q(F)
                row.update(F=F, rate_of_wrong_reads_normal_estimate=p, passes=bool(p <= e["pass_rate"]), margin_F=F - e["F_needed_for_pass_rate"],
                           error_dB_at_yardstick_42_5=(42.5 - 10 * math.log10(p / e["pass_rate"])) if p > 1e-300 else None)
            cases.append(row)
        # a reader of published parts, one slot per read (reader8.py; Part VII's mixer and assumed amplifier), and how many slots it needs
        for load in (0.2, 0.5):
            a, b_ = RD.noise(v["K"], load, ps)
            sk = math.hypot(a, b_)                                                                    # steps, one read of one slot
            row = dict(friction_ps=float(ps), case="reader of published parts (Part VII's mixer and assumed amplifier), %.1f fF, one slot per read, hot arms, settings exact" % load, reader_noise_steps=a, arm_noise_steps=b_, source="reader8.py")
            if v["mode"] == "none":
                sc = sk / math.sqrt(v["K"])
                row.update(sigma_cell_steps=sc, error_dB_at_yardstick_42_5=42.5 - 20 * math.log10(sc / U.allowed_sigma_AN8()), repeated_reads_needed_for_the_pass_line=(sc / U.allowed_sigma_AN8()) ** 2)
            else:
                F = (1.0 if v["mode"] == "parity" else 0.5) * C["unit"] / sk
                p = two_q(F)
                need = (1.0 if v["mode"] == "parity" else 0.5) * C["unit"] / e["F_needed_for_pass_rate"]
                row.update(F=F, rate_of_wrong_reads_normal_estimate=p, passes=bool(p <= e["pass_rate"]), slots_per_read_needed_for_the_pass_line=RD.slots(v["K"], load, ps, need)[1])
            cases.append(row)
        if name == "D1":
            for st, (a, b) in TABLE16[ps].items():
                cases.append(dict(friction_ps=float(ps), case="published mixer and assumed amplifier, settings %s" % st, rate_of_wrong_reads_range=[a, b], source="published reader",
                                  passes="%s" % ("yes" if b <= e["pass_rate"] else ("only at the lower end" if a <= e["pass_rate"] else "no")),
                                  note="given in Part VII for three levels of two arms with equal clock halves; the mirrored pair of a ternary cell has the same step and noise, and its common part cancels, so 'slightly off' is an upper end here (inferred)"))
    e["cases"] = cases
    out["versions"][name] = e

# ------------------------------------------------------------------------------ unequal arms
un = {"slope_steps_per_percent": SLOPE, "rule": "o_j = slope[state of arm P] * eps_P - slope[state of arm N] * eps_N, eps in per cent; weight +1: P at H, N at L; -1: P at L, N at H; 0: both H or both L, by turns. The factor of the clock (0, 1, -1, or a size) multiplies o_j.", "cases": []}
trials, n = 1500, 5120
for ps in ("0.85", "0.40"):
    for eps in (0.5, 1.0, 2.0):
        r2 = np.random.default_rng(31)
        t = r2.integers(-1, 2, (trials, n)).astype(np.int8)
        x = r2.standard_t(4, (trials, n))
        zero_high = r2.random(t.shape) < 0.5
        PH = np.where(t == 1, True, np.where(t == -1, False, zero_high)); NH = np.where(t == -1, True, np.where(t == 1, False, zero_high))
        sH, sL = SLOPE[ps]["H"], SLOPE[ps]["L"]
        o = np.where(PH, sH, sL) * r2.normal(0, eps, t.shape) - np.where(NH, sH, sL) * r2.normal(0, eps, t.shape)
        row = dict(friction_ps=float(ps), eps_rms_percent=eps, offset_per_cell_rms_steps=float(np.sqrt(np.mean(o ** 2))), offset_row_of_16_rms_steps_sign_input=float(np.sqrt(np.mean(o ** 2)) * 4))
        q, d = U.quantise(x, "odd")
        ref = U.reference_block_sums(t, q)
        for nm, code, K, mode in (("D16", "SG1", 16, "parity"), ("D16-SG-plain", "SG1", 16, "plain"), ("D32", "SG1", 32, "parity"), ("A2", "SG2", 16, "parity"), ("A8", "AN8", 16, "none")):
            got, wr = U.unit_block_sums(t, q, code, K, mode=mode, sigma_cell=SIGMA[ps]["cold_burst_on"], offsets=o, rng=r2)
            err = float(np.mean((((got - ref) * d).sum(-1)) ** 2)); sg = float(np.mean(((t * x).sum(-1)) ** 2))
            row[nm] = dict(wrong_reads=wr if mode != "none" else None, reads=int(trials * n / K * len(U.CODES[code]["place"])), error_dB=U.dB(sg, err))
        un["cases"].append(row)
un["note"] = "error_dB here is against the integer result of the 8-bit blocks, with thermal noise (cold arms) and the fixed offsets together, 1,500 dot products of 5,120; the 8-bit blocks' own error stands at 42.5 to 42.7 dB. Without a trim. 'null' means no wrong read."
out["unequal_arms"] = un
out["cloud_record_values_for_comparison"] = dict(values=CLOUD_VALUES, source=CLOUD + r": s2_read_85.out, s2_read_40.out (noise), s1_read.out (slopes)", verdict="noise within 3 %, slopes within 7 % of lane design's values that are used here")
# the whole budget of a row of 16 (lane design, 3 (d)) as fixed errors of the cells, with thermal noise
bud = []
for r in DN["budget_row_of_16"]:
    ps = "%.2f" % r["friction_ps"]
    row = dict(friction_ps=r["friction_ps"], tolerances=r["tolerances"], trim=r["trim"], lines_steps=r["lines_steps"], fixed_part_row_of_16_steps=r["fixed_part_steps"], fixed_error_per_cell_rms_steps=r["fixed_part_steps"] / 4)
    r3 = np.random.default_rng(57)
    t = r3.integers(-1, 2, (800, 5120)).astype(np.int8); x = r3.standard_t(4, t.shape)
    q, d = U.quantise(x, "odd"); ref = U.reference_block_sums(t, q)
    o = r3.normal(0, r["fixed_part_steps"] / 4, t.shape)
    for nm, code, K, mode in (("D8", "SG1", 8, "parity"), ("D16", "SG1", 16, "parity"), ("D16-SG-plain", "SG1", 16, "plain"), ("D32", "SG1", 32, "parity"), ("A2", "SG2", 16, "parity"), ("A8", "AN8", 16, "none")):
        got, wr = U.unit_block_sums(t, q, code, K, mode=mode, sigma_cell=SIGMA[ps]["hot"], offsets=o, rng=r3)
        err = float(np.mean((((got - ref) * d).sum(-1)) ** 2))
        row[nm] = dict(wrong_reads=None if mode == "none" else wr, reads=int(t.size / K * len(U.CODES[code]["place"])), error_dB=U.dB(float(np.mean(((t * x).sum(-1)) ** 2)), err))
    bud.append(row)
out["whole_budget"] = dict(rows=bud, note="fixed errors of all kinds in lane design's budget (held levels, clock size of a line, width, length with or without a trim, phase of the reference, the reader's scale) put together as one normal error per cell that multiplies the input, with the noise of hot arms and an ideal reader; 800 dot products of 5,120; inferred: independent errors, although a clock line and a reader's scale act on many cells at once",
                           tolerances="tight, middle and loose as lane design defines them in the lines")
out["other_errors"] = {
    "clock_size_of_a_line_off_by_a_share_h": "every product on that line is off by h times its size. A8: an error of 20 log10(1/h) dB (1 %: 40 dB, 3 %: 30.5 dB) if all lines are off independently. Versions with counts: nothing, as long as the read stays inside its threshold (a row of 16 with 3 %: 0.10 steps rms)",
    "scale_of_a_read_off_by_a_share_h": "a count c is read as c (1 + h): with the parity it goes wrong only if |c| h is above 1 (h above 6 % at count 16), with the plain decoding above 0.5 (3 %)",
    "label": "inferred, arithmetic of this lane"}
out["sweep_for_lane_err"] = {
    "rate_p": "10^-9 to 10^-1; marks: pass_rate of the version, and the cases above",
    "ratio_dB_for_A8": "5 to 50 dB; marks: 21.5 and 18 dB (own noise of hot arms, one read), 24.2 and 21.1 dB (cold arms), and 42.5 dB (pass line)",
    "ways_to_say_the_same_error": "p of a version with counts and a ratio in dB are tied by yardstick.dB_from_rate, so that sparse large errors (counts) and dense small ones (A8) of the same power can be compared"}
out["bound"] = {
    "what_lane_arch_tolerates": "the error power of the reads may not exceed that of the 8-bit activation blocks: pass_rate of every version with counts, pass_sigma_cell_steps of A8; ten times less for a margin of 10 dB (Part III, Section 5.2)",
    "closed_forms": {"counts": "pass_rate = (1 - z)/12 * K / sum over slots of place^2 (places in d), z = share of zero weights (1/3 assumed)", "A8": "pass_sigma_cell = sqrt((1 - z)/12) / 127.5"},
    "it_is_a_proxy": "Part III calls it a proxy: what the model tolerates is open, and errors of counts are rare and large, not dense and small (Part III, Section 5.1). Lane err measures it on a small network."}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
for k, e in out["versions"].items():
    print("%-13s K %2d slots %d reads/group %4d" % (k, e["K"], e["slots_per_activation"], e["reads_per_group_of_128"]), "pass rate %.3g (F %.2f)" % (e["pass_rate"], e["F_needed_for_pass_rate"]) if "pass_rate" in e else "pass sigma %.5f" % e["pass_sigma_cell_steps"])
    for c in e["cases"]:
        if "F" in c:
            print("      %.2f ps %-60s F %5.2f p %.1e %s" % (c["friction_ps"], c["case"][:60], c["F"], c["rate_of_wrong_reads_normal_estimate"], "passes" if c["passes"] else "FAILS"))
        elif "sigma_cell_steps" in c:
            print("      %.2f ps %-60s %.1f dB, repeats %.0f" % (c["friction_ps"], c["case"][:60], c["error_dB_at_yardstick_42_5"], c["repeated_reads_needed_for_the_pass_line"]))
        else:
            print("      %.2f ps %-60s p %s: passes %s" % (c["friction_ps"], c["case"], c["rate_of_wrong_reads_range"], c["passes"]))
for r in bud:
    print("budget %.2f ps, %-6s %-8s fixed %.3f steps on a row of 16:" % (r["friction_ps"], r["tolerances"], r["trim"], r["fixed_part_row_of_16_steps"]), "; ".join("%s wrong %s, %s dB" % (k, "-" if r[k]["wrong_reads"] is None else "%.1e" % r[k]["wrong_reads"], "none" if r[k]["error_dB"] is None else "%.1f" % r[k]["error_dB"]) for k in ("D8", "D16", "D16-SG-plain", "D32", "A2", "A8")))
for r in un["cases"]:
    print("unequal arms %.2f ps, %.1f %%: per cell %.4f, row of 16 %.3f;" % (r["friction_ps"], r["eps_rms_percent"], r["offset_per_cell_rms_steps"], r["offset_row_of_16_rms_steps_sign_input"]),
          "; ".join("%s wrong %s, %s dB" % (k, "-" if r[k]["wrong_reads"] is None else "%.1e" % r[k]["wrong_reads"], "none" if r[k]["error_dB"] is None else "%.1f" % r[k]["error_dB"]) for k in ("D16", "D16-SG-plain", "D32", "A2", "A8")))
