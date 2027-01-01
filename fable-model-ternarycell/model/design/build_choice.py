# -*- coding: utf-8 -*-
"""build_choice.py (lane design, PLAN8 Section 4, point 4): design_choice8.json, the unit that the numbers of this lane point to.  Every number is read from the lane's files; every choice says whether it is a result or a judgement."""
import hashlib
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ld = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
P, T, X, E, B, G = ld("predictions8.json"), ld("tables8.json"), ld("q_d_exact.json"), ld("q_efg.json"), ld("q_b.json"), ld("q_d_budget.json")
C = {"0.85": ld("q_c_85.json")["rows"], "0.40": ld("q_c_40.json")["rows"]}
PS = ("0.85", "0.40")
S = {s["name"]: s["programs"]["design_100"] for s in P["sets"]}
K = lambda nm, k: next(r for r in S[nm]["per_K"] if r["K"] == k)
q = {"0.85": "85", "0.40": "40"}
two = lambda f: {p: f(p) for p in PS}
slot = lambda p, mode, x: next(r for r in B[p]["slots"] if r["mode"] == mode and r["slot_ps"] == x)
inner = lambda p, nm: next(r for r in C[p] if r["name"] == nm)
bud = lambda p, tol, trim: next(r for r in G if abs(r["friction_ps"] - float(p)) < 1e-9 and r["tolerances"] == tol and r["trim"] == trim)
code = lambda p, nm: next(r for r in E["e"] if abs(r["friction_ps"] - float(p)) < 1e-9 and r["code"] == nm)
r = lambda x, n=4: round(float(x), n)
out = dict(what="The unit that the numbers of lane design point to (PLAN8, Section 4, point 4)", made_by="lane design, Claude Opus 5.6", written=time.strftime("%Y-%m-%d %H:%M:%S JST"), label="in-model, one program (the design program), unless a line says otherwise; an ideal reader, no heat, arms do not act on each other",
           unit=dict(cells="16 clock lines by 16 rows, 256 cells, 512 arms A85S (kind P and kind N in every cell)", K=16, input="the sign of the burst, one bit per slot, 8 slots for an 8-bit value", decoding="parity: the number n of trits in the row that are not zero is known from the weights; valid counts lie two steps apart, 17 of them for K = 16",
                     weight="held on the inner S gate alone (+1.00 or -0.20); all outer S gates at one common level, +0.20", zero_cells="half zero-high, half zero-low, in turn", trim="one shift of the inner gate of the longer arm of each cell (or one for each of its two levels)",
                     slot="14.49 ps as in Part VII while the reader or swapped weights ask for it; the arms with weights that stay would do 6 ps", read="three carrier periods (3.0 ps) that end at 42.864 units", clocks=dict(P["clocks"]), read_end_units=42.864),
           numbers=dict(step=two(lambda p: r(T[p + "_100"]["step"])), F_parity_K16=two(lambda p: r(K("R-SG-" + q[p], 16)["F_parity"], 2)), F_plain_K16_on_or_off=two(lambda p: r(K("R-OO-" + q[p], 16)["F_plain"], 2)), F_parity_K64=two(lambda p: r(K("R-SG-" + q[p], 64)["F_parity"], 2)),
                        F_parity_K16_with_a_read_of_3_periods=two(lambda p: r(K("R-SG-" + q[p], 16)["F_parity"] * next(x["times_one_period"] for x in B[p]["reads_in_part_VII_slot"] if x["periods"] == 3), 2)),
                        F_parity_K16_all_errors_middle_trimmed=two(lambda p: r(bud(p, "middle", "trimmed")["cold"]["F_parity"], 2)), F_parity_K16_all_errors_middle_no_trim=two(lambda p: r(bud(p, "middle", "no trim")["cold"]["F_parity"], 2)),
                        F_parity_K16_all_errors_middle_trimmed_hot_arms=two(lambda p: r(bud(p, "middle", "trimmed")["hot"]["F_parity"], 2))),
           choices=[
    dict(what="two equal arms with the clock halves of the second one exchanged", kind="result", why="a zero reads zero exactly, -1 is minus +1 exactly, and a slot without a burst reads zero", numbers=dict(zeros_steps=0.0, mirror_steps=two(lambda p: max(T[p + "_100"]["mirror"].values()))), source="tables8.json"),
    dict(what="input = the sign of the burst, decoded with the parity of the row", kind="result", why="at one wrong read in 1e9 from the arms' noise alone it allows 4 times as many cells on one read as bursts on or off, and 5 times as many weight-times-bit products as two bits per slot; for a reader with M levels it does M - 1 products, on or off (M - 1)/2",
         numbers=dict(largest_K_at_1e_9={nm: two(lambda p: code(p, nm)["K_max"]["1e-09"]) for nm in ("sign, parity", "bursts on or off", "two bits, signed sizes, parity", "two bits, sizes from zero")}), source="q_efg.json (e), q_levels.json"),
    dict(what="K = 16", kind="judgement", why="the noise of the arms would allow more (F_parity at K = 64 in 'numbers'); 16 keeps F_parity near 10 when all errors of the middle budget are counted, asks a reader for 17 valid counts, and is one eighth of a weight group. With a reader of three levels, as Part VII's stage, K is 2 with this input, not 1",
         numbers=dict(F_parity=two(lambda p: {str(k): r(K("R-SG-" + q[p], k)["F_parity"], 2) for k in (1, 2, 4, 8, 16, 32, 64)}), row_of_128_in_one_read={p: [dict(decoding=x["decoding"], arms=x["arms"], F=r(x["F_128"], 2), wrong_per_read=x["wrong_per_read_128"]) for x in E["g"] if abs(x["friction_ps"] - float(p)) < 1e-9 and x["code"] == "sign"] for p in PS}), source="predictions8.json, q_efg.json (g), q_levels.json"),
    dict(what="slot", kind="judgement on a result", why="result: with weights that stay a slot of 6 ps leaves at most a few thousandths of a step of the slot before, and at 4 to 5 ps the leftover is one fixed share of the count before, which a reader can take off. Judgement: 14.49 ps stays the slot of the design, because no published reader or burst switch is near even that rate (Part VII) and the longer slot allows a read over three periods",
         numbers=dict(leftover_sign_largest_steps=two(lambda p: {str(x): r(slot(p, "burst", x)["history"]["sign"]["largest"], 5) for x in (4.0, 5.0, 6.0, 8.0)}), share_of_the_slot_before=two(lambda p: {str(x): r(slot(p, "burst", x)["history"]["sign"]["tap1"], 5) for x in (4.0, 5.0, 6.0)}),
                      F_plain_cell=two(lambda p: {str(x): r(slot(p, "burst", x)["F_plain_cell"], 2) for x in (4.0, 5.0, 6.0, 8.0, 14.49)}), F_times_for_reads_of_1_2_3_periods=two(lambda p: [r(x["times_one_period"], 3) for x in B[p]["reads_in_part_VII_slot"]])), source="q_b.json"),
    dict(what="the weight on the inner S gate alone, all outer S gates at +0.20", kind="judgement on a result", why="result: it costs 2 / 4 % of the step and 1 / 3 % of F. Judgement: worth it, because every arm then has one held node in place of two, and the outer gates may be off by ten times as much as the inner ones. At 0.40 ps the fluid is then 0.364 fast, just above Part VII's limit of 0.36; outer gates at +0.60 keep the limit and cost 5 % of F",
         numbers=two(lambda p: {nm: dict(step_fraction=r(inner(p, nm)["step_fraction"]), F_plain_cell=r(inner(p, nm)["F_plain"], 2), speed=r(inner(p, nm)["speed"]), density_min=r(inner(p, nm)["density_min"])) for nm in ("Part VII's levels", "outer 0.2", "outer 0.6", "outer 1.0")}), source="q_c_85.json, q_c_40.json"),
    dict(what="trim", kind="judgement on a result", why="result: arms with a standard deviation of 1 % in length put a fixed error on a row of 16 that is 2 to 3 times the thermal spread; a shift of the inner gate of the longer arm brings it below the thermal spread. With parity a row of 16 works without a trim up to about 1 % if nothing else is wrong. Judgement: trim, because the other errors add up",
         numbers=two(lambda p: {str(u["sd"]): {k: dict(row16_rms_steps=r(v["row16_rms_along"]), wrong_plain=v["wrong_reads_of_a_row_of_16"]["plain"], wrong_parity=v["wrong_reads_of_a_row_of_16"]["parity"]) for k, v in u["cases"].items()} for u in X[p]["unequal"]}), source="q_d_exact.json"),
    dict(what="not taken: two bits per slot, one slot per activation, three symbols from a row", kind="result", why="two bits per slot cut the threshold to a third and so the row to about a tenth; one slot per activation keeps 30 / 27 dB of a group sum at any K, far below Part III's 42.5 dB; three symbols keep about 7 dB of a row's count",
         numbers=dict(one_slot_per_activation_dB=two(lambda p: r(K("A8-" + q[p], 16)["ratio_dB_with_noise"], 2)), three_symbols_dB_at_K16=two(lambda p: r(next(x for x in E["f"] if abs(x["friction_ps"] - float(p)) < 1e-9 and x["code"] == "sign" and x["K"] == 16)["ratio_dB"], 2))), source="predictions8.json, q_efg.json (e), (f)")],
           not_in_these_numbers=["the reader's own noise and its number of levels", "the switched 1-THz burst: its size, phase and jitter on 16 lines", "hot electrons (Part VII: F 24 / 16 for two hot arms in place of 34 / 25)", "strips that are not held and their load", "a second code"])
f = os.path.join(HERE, "design_choice8.json")
open(f, "w", encoding="utf-8").write(json.dumps(out, indent=1, allow_nan=False))
print("design_choice8.json", hashlib.sha256(open(f, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
print(json.dumps(out["numbers"], indent=1))
