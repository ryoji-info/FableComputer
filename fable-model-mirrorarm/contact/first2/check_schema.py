# -*- coding: utf-8 -*-
"""Are result_first.json, held2_first.json and small2_first.json in the layout of common/result_schema.md, and do they hold everything that plan_values.json (key added_2026_12_23) lists?  json only."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "common"); rd = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); V = rd(C, "plan_values.json"); P = V["added_2026_12_23"]; bad = []
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool); three = lambda d, t=num: set(d) == {"SUM", "CARRY", "OR"} and all(t(v) for v in d.values()); whole = lambda x: isinstance(x, int) and not isinstance(x, bool)


def ok(cond, what):
    if not cond:
        bad.append(what)


r = rd(HERE, "result_first.json"); ok(r["code"] == "first" and r["made_by"] == "driver", "head"); want = P["sets_with_noise"]; ok(len(r["sets"]) == len(want), "number of sets")
for s, w in zip(r["sets"], want):
    n = s["name"]; ok((s["design"], s["R"], s["law"], s["noise_rule"]) == (w["design"], w["R"], w["law"], w["rule"]), n + " is another set"); key = "%g" % w["R"] + (" law %g" % w["law"] if w["law"] else "")
    ok(s["A_n"] == (P["noise_size_rule_A"]["first"] if w["rule"] == "A" else P["noise_sizes_rule_B"][key]["first"]), n + " noise size"); ok([c["clock"] for c in s["clocks"]] == w["clocks"], n + " clocks"); ok(all(num(s[k]) for k in ("R_bit0", "R_bit1")), n + " R_bit")
    for c in s["clocks"]:
        ok(all(num(c[k]) for k in ("read_end", "size0", "size1", "angle_deg", "wave_unequal", "speed_thermal", "speed_noise_free", "slowest_wave")) and three(c["margin"]) and three(c["F"]) and three(c["wrong_tuning"], whole) and three(c["wrong_noise_free"], whole), "%s %.3f values" % (n, c["clock"]))
        ok(c["slots_tuning"] == 128 and whole(c["rows_failed"]) and isinstance(c["admissible"], bool) and isinstance(c["why_not"], str) and (c["admissible"] == (c["why_not"] == "")), "%s %.3f slots or reason" % (n, c["clock"]))
    ok(s["chosen_clock"] in w["clocks"] and all(x in ("", "at the end of the list", "none admissible, best one anyway") for x in s["chosen_note"].split("; ")), n + " choice")
    sc = {t["noise_scale"]: t for t in s["test"]}; must = [] if w.get("tuning_rows_only") else w.get("test_multiples", [1, 2]); wrong1 = sum(sc[1]["wrong"].values()) if must else 0; must = must + ([0.5, 0.25] if wrong1 else [])
    ok(list(sc) == must, "%s noise scales %s in place of %s" % (n, list(sc), must)); ok(s["works"] is (None if not must else (wrong1 == 0 and not any([c for c in s["clocks"] if c["clock"] == s["chosen_clock"]][0]["wrong_noise_free"].values()))), n + " works")
    for m, t in sc.items():
        ok(t["pairs"] == (64 if m <= 2 else 32) and t["slots"] == 16 * t["pairs"] and abs(t["A_n"] - m * s["A_n"]) < 1e-12 and three(t["wrong"], whole) and three(t["lowest_right"]) and three(t["F"]) and num(t["speed"]) and whole(t["rows_failed"]), "%s x %g" % (n, m))
h = rd(HERE, "held2_first.json"); H = P["held_states_added"]; have = {(x["design"], x["R"], x["law"], x["clock"], x["bit"]) for x in h["rows"]}
need = {(d, R, a, k, b) for d in "ND" for k in V["designs"][d]["held_clocks"] for b in (0, 1) for R, a in [(R, 0) for R in H["one_R"]] + [(R, a) for a in H["law_exponents"] for R in H["law_contacts"]]}
ok(h["code"] == "first" and h["cells"] == 99 and len(h["read_ends"]) == 5 and have == need and len(h["rows"]) == len(need), "held2: rows"); ok(all(len(x["Z"]) == 5 and num(x["umax"]) and num(x["R_bit"]) and num(x["J"]) and x["cells"] == 99 and x["failed"] is False and abs(x["R_bit"] - x["R"] * (0.8 if x["bit"] == 0 else 1.4) ** -x["law"]) < 1e-9 for x in h["rows"]), "held2: values")
q = rd(HERE, "small2_first.json"); Q = P["small_signal_added"]; got = {(x["R"], x["level"]) for x in q["rows"] if x["J"] == Q["J"]}
ok(q["code"] == "first" and q["clock"] == Q["clock"] and got == {(R, l) for R in Q["contacts"] for l in Q["levels"]} and all(num(x["size_per_clock"]) and num(x["phase_deg"]) and isinstance(x["steady"], bool) and num(x["gain_dB_against_J0"]) for x in q["rows"] if x["J"] == Q["J"]), "small2")
print("layout and completeness: %d sets, %d clocks, %d tests; %d held states; %d small signals with J = %g; faults: %s" % (len(r["sets"]), sum(len(s["clocks"]) for s in r["sets"]), sum(len(s["test"]) for s in r["sets"]), len(h["rows"]), len(got), Q["J"], bad or "none"))
