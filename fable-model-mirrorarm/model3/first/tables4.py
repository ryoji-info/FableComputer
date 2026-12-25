# -*- coding: utf-8 -*-
"""Tables of the report of round 3 (first code), made from result3_first.json, the row files and the files of the tests.  Written 24 December 2026.
usage: tables4.py            prints every table
       tables4.py report     fills the places {{NAME}} of report_text4.md and writes REPORT.md
       tables4.py rows       writes ROWS3.md"""
import glob
import hashlib
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = os.path.join(HERE, "rows"); load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); have = lambda n: os.path.exists(os.path.join(HERE, n))
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); at = lambda f: time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f)))
j = lambda a, f="%.4f", s=", ": s.join("-" if x is None else f % x for x in a); T = {}


def table(name, head, rows):
    T[name] = "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])


def total(tests, scale):
    q = [t for t in tests if t["noise_scale"] == scale]
    if not q:
        return "-"
    n = sum(t["slots_read"] for t in q); return "%d / %d of %s (%d)" % (sum(sum(t["wrong"].values()) for t in q), sum(t["wrong_level"] for t in q), format(n, ","), sum(t["rows_lost"] for t in q))


def of_results():
    S = load(HERE, "result3_first.json")["sets"]; c0 = [s for s in S if s["name"].startswith("C0")]; new = [s for s in S if not s["name"].startswith("C0")]
    f1 = lambda s: min([min(t["F"]) for t in s["tests"] if t["noise_scale"] == 1 and t["kind"] == "random"] or [float("nan")]); f2 = lambda s: min([min(t["F"]) for t in s["tests"] if t["noise_scale"] == 2 and t["kind"] == "random"] or [float("nan")])
    table("SETS", ["set", "arms", "friction (ps)", "clock", "read end", "smallest margin", "smallest F: tuning; test rows, scale 1; scale 2", "largest speed, lowest density without noise", "scale 1: wrong outputs / wrong levels of the slots read (rows lost)", "scale 2: the same", "works"],
          [[s["name"], "%d x %s" % (len(s["arms"]), s["arm"]), "%.2f" % s["friction_ps"], "%.3f" % s["clock"], "%.3f" % s["read_end"], "%.4f" % min(s["margins"]), "%.2f; %.2f; %.2f" % (min(s["F"]), f1(s), f2(s)), "%.4f, %.4f" % (s["speed_noise_free"], s["density_min_noise_free"]), total(s["tests"], 1), total(s["tests"], 2), {True: "yes", False: "no", None: "-"}[s["works"]]] for s in S])
    table("CUTS", ["set", "clock", "theta (deg)", "thresholds", "margins, rule of A2", "margins, rule of 1.1 (its theta)", "bit 0: smallest, largest v of one arm", "bit 1: smallest, largest", "spread", "F of the thresholds (tuning rows)"],
          [[s["name"], "%.3f" % s["clock"], "%.1f" % s["theta_deg"], j(s["thresholds"]), j(s["margins"]), "%s (%.1f)" % (j(s["rule_1_1"]["margins"]), s["rule_1_1"]["theta_deg"]) if s["rule_1_1"] else "not all levels occurred", "%.4f, %.4f" % (s["single_arm"]["a0_min"], s["single_arm"]["a0_max"]), "%.4f, %.4f" % (s["single_arm"]["a1_min"], s["single_arm"]["a1_max"]), "%.5f" % s["spread"], j(s["F"], "%.2f")] for s in S])
    table("LEVELS", ["set", "level", "bounds L, U", "smallest and largest v that occurred", "slots", "inside"],
          [[s["name"], b["level"], "%.4f, %.4f" % (b["L"], b["U"]), "%.4f, %.4f" % (o["v_min"], o["v_max"]) if o["slots"] else "did not occur", o["slots"], "-" if not o["slots"] else "yes" if o["v_min"] >= b["L"] - 1e-12 and o["v_max"] <= b["U"] + 1e-12 else "NO"] for s in S for b, o in zip(s["level_bounds"], s["levels_noise_free"])])
    table("ENDS", ["set", "read end", "theta (deg)", "smallest margin", "spread", "smallest F (tuning rows)", "smallest F, test rows at scale 1"],
          [[s["name"], "%.3f" % e["read_end"], "%.1f" % e["theta_deg"], "%.4f" % min(e["margins"]), "%.5f" % e["spread"], "%.2f" % e["F_min"], "%.2f" % x if x else "-"] for s in S for e, x in sorted([(dict(read_end=s["read_end"], theta_deg=s["theta_deg"], margins=s["margins"], spread=s["spread"], F_min=min(s["F"])), f1(s))] + [(e, next((q["F_min"] for t in s["tests"] if t["noise_scale"] == 1 and t["kind"] == "random" for q in t.get("other_read_ends", []) if q["read_end"] == e["read_end"]), None)) for e in s["other_read_ends"]], key=lambda q: q[0]["read_end"])])
    tw = {(e["set"], {"random": "random", "mode1": "program_mode_1", "mode2": "program_mode_2"}[e["rows"].rstrip("12").rstrip("_") if e["rows"].startswith("random") else e["rows"][:5]], int(e["rows"][-1])): e for e in (load(HERE, "twins4.json")["rows"] if have("twins4.json") else [])}
    twin = lambda s, t: "one pair for all" if "twins_without_noise" not in t else "%d; %s" % (t["twins_without_noise"]["wrong_level"], "yes" if t["twins_without_noise"]["inside_the_bounds_of_the_tuning_rows"] else "outside by at most %.0e" % tw[(s["name"], t["kind"], t["noise_scale"])]["largest_distance_outside"])
    table("TESTS", ["set", "rows", "noise scale", "groups", "slots read of planned", "rows lost", "wrong levels", "wrong outputs", "smallest F", "spread", "lowest right", "largest speed, lowest density with noise", "the same groups without noise: wrong levels; inside the bounds of the tuning rows"],
          [[s["name"], t["kind"].replace("program_mode_", "program, mode "), t["noise_scale"], t["groups"], "%d of %d" % (t["slots_read"], t["slots_planned"]), t["rows_lost"], t["wrong_level"], ", ".join("%s %d" % kv for kv in t["wrong"].items()), "%.2f" % min(t["F"]), "%.5f" % t["spread"], "%.3f" % t["lowest_right"], "%.4f, %.4f" % (t["speed_with_noise"], t["density_min_with_noise"]), twin(s, t)] for s in S for t in s["tests"]])
    if have("arms_noise4.json"):
        table("ARMNOISE", ["set", "rows", "clock", "noise scale", "slots", "one arm: rms along the axis (bit 0; bit 1)", "sum of the arms", "sum / (sqrt(n) x one arm) (chance)", "mean shift of v (chance)"], [[e["set"], e["rows"], "%.3f" % e["clock"], e["noise_scale"], e["slots"], "%.5f (%.5f; %.5f)" % (e["single"], e["single_bit0"], e["single_bit1"]), "%.5f" % e["sum"], "%.3f (%.3f)" % (e["quotient"], e["chance"]), "%+.5f (%.5f)" % (e["mean"], e["chance_of_the_mean"])] for e in load(HERE, "arms_noise4.json")["rows"]])
    table("PROGRAM", ["set", "mode", "noise scale", "wrong AND of the slots with p = 0", "wrong OR of the slots with p = 1", "first slots after a change of p", "wrong outputs there", "wrong levels there"],
          [[s["name"], t["kind"][-1], t["noise_scale"], "%d of %d" % (t["wrong_AND"], t["slots_AND"]), "%d of %d" % (t["wrong_OR"], t["slots_OR"]), t["first_slots_after_a_change"]["slots"], t["first_slots_after_a_change"]["wrong"], t["first_slots_after_a_change"]["wrong_level"]] for s in new for t in s["tests"] if "wrong_AND" in t])
    table("STRIP", ["set", "clock", "sizes, bit 0 and 1", "angle (deg)", "wave between the bits", "margins", "margins, rule of 1.1", "spread", "F of the thresholds (tuning rows)", "wrong levels, no noise / scale 1", "largest speed, lowest density without noise", "inside 0.36 and 0.45", "with noise"],
          [[s["name"], "%.3f%s" % (c["clock"], " (nominal)" if c["clock"] == s["nominal_clock"] else ""), "%.4f, %.4f" % (c["size0"], c["size1"]), "%.1f" % c["angle_deg"], "%.4f" % c["wave_unequal"], j(c["margins"]), j(c["rule_1_1"]["margins"]) if c["rule_1_1"] else "-", "%.5f" % c["spread"], j(c["F_of_the_thresholds"], "%.2f"), "%d / %d" % (c["wrong_noise_free"]["level"], c["wrong_tuning"]["level"]), "%.4f, %.4f" % (c["speed_noise_free"], c["density_min_noise_free"]), "yes" if c["inside_the_limits_of_plan_2"] else "no", "%.4f, %.4f" % (c["speed_with_noise"], c["density_min_with_noise"])] for s in new if "clocks" in s for c in s["clocks"]])
    p3 = lambda d, f: " / ".join(f % d[k] for k in ("SUM", "CARRY", "OR")); rows = []
    for s in c0:
        six = s["part_VI_read"]; rows.append([s["name"][4:], "tuning (8 pairs)", j(s["margins"], "%.5f"), j(s["F"], "%.2f"), p3(dict(SUM=s["wrong_tuning"]["SUM"], CARRY=s["wrong_tuning"]["CARRY"], OR=s["wrong_tuning"]["OR"]), "%d"), p3(six["at_42_864"]["margin"], "%.5f"), p3(six["at_42_864"]["F"], "%.2f"), p3(six["at_42_864"]["wrong"], "%d"), "%s; %s (%.3f)" % (p3(six["as_stored_in_round_2"]["margin"], "%.5f"), p3(six["as_stored_in_round_2"]["F"], "%.2f"), six["as_stored_in_round_2"]["read_end"])])
        for t in s["tests"]:
            a, b = t["part_VI_read"]["as_stored_in_round_2"], t["part_VI_read"]["at_42_864"]; rows.append([s["name"][4:], "test, scale %d (64 pairs)" % t["noise_scale"], "", j(t["F"], "%.2f"), p3(t["wrong"], "%d"), "", p3(b["F"], "%.2f"), p3(b["wrong"], "%d"), "%s, wrong %s (%.3f)" % (p3(a["F"], "%.2f"), p3(a["wrong"], "%d"), a["read_end"])])
    table("C0", ["rows", "part", "ladder: margins of thresholds 1, 2", "ladder: F of thresholds 1, 2", "ladder: wrong SUM / CARRY / OR", "Part VI's read at 42.864: margins SUM / CARRY / OR", "its F", "its wrong", "as stored in round 2 (its read end)"], rows)


def of_tests():
    if have("tc3.json"):
        table("TC3", ["friction (ps)", "clock", "lambda", "size", "phase (deg)", "u, along P1 - P0", "across, in units of M", "largest speed", "lowest density"], [["%.2f" % e["friction_ps"], "%.3f" % e["clock"], "%.2f" % e["lam"], "%.4f" % e["size"], "%.2f" % e["phase_deg"], "%+.4f" % e["u"], "%+.4f" % e["across"], "%.4f" % e["umax"], "%.4f" % e["hmin"]] for e in load(HERE, "tc3.json")])
    if have("tc4.json"):
        d = load(HERE, "tc4.json"); w = lambda e: "%.4f%s" % (e["g_c"], "" if e["g_c_of_this_width"] else " (the standard arm's)")
        table("TC4N", ["friction (ps)", "held bit", "W / W0", "g_c", "rms per quadrature", "over the linear program (chance)", "over the standard arm (chance)", "sqrt(W0 / W)", "quotient of the last two", "the same from the linear program (what g_c changes)"], [["%.2f" % e["friction_ps"], e["bit"], "%.4f" % e["width"], w(e), "%.6f" % e["rms"], "%.4f (%.4f)" % (e["over_linear"], e["chance"]), "%.4f (%.4f)" % (e["over_the_standard_arm"], e["chance_of_the_ratio"]), "%.4f" % e["width_alone"], "%.4f" % e["over_width_alone"], "%.4f" % e["linear_of_g_c"]] for e in d["noise_at_rest"]])
        table("TC4F", ["friction (ps)", "clock", "W / W0", "g_c", "bit 0: size, phase", "bit 1: size, phase", "P1 - P0: size, phase", "largest speed, lowest density"], [["%.2f" % e["friction_ps"], "%.3f" % e["clock"], "%.4f" % e["width"], "%.4f" % e["g_c"], "%.4f, %.2f" % (e["size"][0], e["phase_deg"][0]), "%.4f, %.2f" % (e["size"][1], e["phase_deg"][1]), "%.4f, %.2f" % (e["wave_unequal"], e["theta_deg"]), "%.4f, %.4f" % (e["umax"], e["hmin"])] for e in d["noise_free"]])
    if have("tc5.json"):
        d = load(HERE, "tc5.json")
        table("TC5W", ["arm", "read", "friction (ps)", "bit", "214 cells", "428 cells", "642 cells", "carried on to fine cells", "linear program", "difference of the last two"], [weak(e, d["weak_clock"]) for e in d["weak_clock"] if e["cells"] == 214])
        table("TC5S", ["friction (ps)", "clock", "strip read: sizes, bit 0 and 1", "wall read", "strip over wall", "phase, strip less wall (deg)", "wave between the bits: strip, wall, quotient", "largest speed", "lowest density"], [["%.2f" % e["friction_ps"], "%.3f%s" % (e["clock"], " (per unit clock)" if e["clock"] < 0.01 else ""), j(e["size_strip"]), j(e["size_wall"]), j(e["strip_over_wall"]), j(e["phase_strip_less_wall_deg"], "%.2f"), "%.4f, %.4f, %.4f" % (e["wave_strip"], e["wave_wall"], e["wave_strip_over_wall"]), "%.4f" % max(e["umax"]), "%.4f" % min(e["hmin"])] for e in d["strip_against_wall"]])
        T["TC5C"] = ", ".join("%s %.1e" % kv for kv in d["card_against_processor"].items())
    if have("grid4.json"):
        d = load(HERE, "grid4.json")["rows"]; key = sorted({(e["friction_ps"], e["clock"]) for e in d}, key=lambda k: (-k[0], k[1]))
        three = lambda k, q: ", ".join("%.4f" % e[q] for e in sorted((e for e in d if (e["friction_ps"], e["clock"]) == k), key=lambda e: e["cells"])); first = lambda k: next(e for e in d if (e["friction_ps"], e["clock"]) == k and e["cells"] == 214)
        table("GRID", ["friction (ps)", "clock", "wave between the bits on 214, 428, 642 cells", "carried on to fine cells", "214 cells over it", "largest speed, held bits", "lowest density, held bits"], [["%.2f" % k[0], "%.3f" % k[1], three(k, "wave_strip"), "%.4f" % first(k)["wave_carried_on_to_fine_cells"], "%+.1f %%" % (100 * (first(k)["over_fine_cells"] - 1)), three(k, "umax"), three(k, "hmin")] for k in key])
    if have("place4.json"):
        bits = lambda e: "%g" % e["bit_of_the_slot"] if e["time_in_the_slot"] < 51 or e["bit_after"] is None else "%g, changing to %g" % (e["bit_of_the_slot"], e["bit_after"])
        table("PLACE", ["set", "clock", "extreme of the noise-free tuning rows", "value", "place x (nm from the middle)", "where", "slot; time in the slot", "bit of the arm", "density; rest density there", "same extreme at -x", "arm row"],
              [[e["set"], "%.3f" % e["clock"], e["what"], "%.4f" % e["value_card"], "%+.1f" % e["x_nm"], e["region"], "%d; %.2f" % (e["slot"], e["time_in_the_slot"]), bits(e), "%.4f; %.4f" % (e["density_there"], e["rest_density_there"]), "%.4f" % e["extreme_at_the_mirrored_place"], e["row"]] for e in load(HERE, "place4.json")["rows"]])


def weak(e, L):
    import cmath
    import math
    q = {x["cells"]: x for x in L if all(x[k] == e[k] for k in ("arm", "read", "friction_ps", "bit"))}; z = lambda x: x["answer"] * cmath.exp(1j * math.radians(x["phase_deg"])); s = lambda a: "%.4f, %.2f" % (abs(a), math.degrees(cmath.phase(a)))
    f = z(q[642]) + (z(q[642]) - z(q[428])) * (1 / 9) / (1 / 4 - 1 / 9); r = e["linear"] * cmath.exp(1j * math.radians(e["linear_phase_deg"])); return [e["arm"], e["read"], "%.2f" % e["friction_ps"], e["bit"], s(z(q[214])), s(z(q[428])), s(z(q[642])), s(f), s(r), "%.5f" % (abs(f - r) / abs(r))]


def of_files():
    rows = []; tim = []
    for f in sorted(glob.glob(os.path.join(ROWS, "*.json"))):
        d = load(f); r = d["rows"]; b = os.path.basename(f); rows.append(["rows\\" + b, at(f), sha(f)]); tim.append([b, len(r), sum(x["noise_scale"] > 0 for x in r), d["job"]["cells"], d["job"]["slots"], "%.1f" % d["seconds_on_the_card"], sum(d["lost"])])
    T["CARDSUM"] = "%.0f" % sum(float(x[5]) for x in tim); table("TIMES", ["file", "rows", "with noise", "cells", "slots", "seconds on the card", "rows lost"], tim)
    rows += [[b, at(os.path.join(HERE, b)), sha(os.path.join(HERE, b))] for b in ["result3_first.json", "c0_first.json"] + sorted(os.path.basename(x) for x in glob.glob(os.path.join(HERE, "cut_*.json"))) + [x for x in ("tc2_cpu.json", "tc2_card.json", "tc3.json", "tc4.json", "tc5.json", "tc5_cpu.npz", "lin_first.json", "loop_test_cpu.json", "loop_test_card.json", "changing4.json", "grid4.json", "place4.json", "lost_row4.json", "check_reader.json", "row_check4.json", "twins4.json", "arms_noise4.json") if have(x)] if have(b)]; table("FILES", ["file", "time", "SHA-256"], rows)


WHAT = dict(tune="8 groups without noise (twin_of_scale 1) and the same 8 groups with noise at scale 1, at every tuning clock", random1="64 groups at noise scale 1; the same groups without noise (twin_of_scale 1)", random2="64 groups at noise scale 2; the same groups without noise (twin_of_scale 2)", mode1_1="program mode 1, 32 groups at scale 1, and without noise", mode1_2="program mode 1, 32 groups at scale 2, and without noise", mode2_1="program mode 2, 32 groups at scale 1, and without noise", mode2_2="program mode 2, 32 groups at scale 2, and without noise")


def rows_md():
    out = [open(os.path.join(HERE, "rows_text4.md"), encoding="utf-8").read().rstrip("\n"), "", "| file | set | what | rows | clocks | noise scales | seeds | rows lost | SHA-256 |", "|---|---|---|---|---|---|---|---|---|"]
    for f in sorted(glob.glob(os.path.join(ROWS, "*.json"))):
        d = load(f); r = d["rows"]; b = os.path.basename(f); s = [x["seed"] for x in r if x["noise_scale"]]; w = b[:-5].rsplit("_", 1)[0]
        out.append("| `rows\\%s` | %s | %s | %d | %s | %s | %s to %s | %d | %s |" % (b, d["job"]["set"], WHAT[w], len(r), ", ".join("%.3f" % c for c in sorted({x["clock"] for x in r})), ", ".join("%g" % n for n in sorted({x["noise_scale"] for x in r})), format(min(s), ","), format(max(s), ","), sum(d["lost"]), sha(f)))
    open(os.path.join(HERE, "ROWS3.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("ROWS3.md: %d files" % len(glob.glob(os.path.join(ROWS, "*.json"))))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "rows":
        rows_md(); sys.exit()
    of_results(); of_tests(); of_files(); T["NOW"] = time.strftime("%H:%M"); e = open(os.path.join(HERE, "verify4.log"), encoding="utf-8-sig").read(); assert "all as before: True" in e; T["ENDTIME"] = e.split()[-1]
    if what == "report":
        s = open(os.path.join(HERE, "report_text4.md"), encoding="utf-8").read(); names = set(re.findall(r"\{\{(\w+)\}\}", s)); assert names <= set(T), names - set(T)
        for n in names:
            s = s.replace("{{%s}}" % n, T[n])
        open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8").write(s); print("REPORT.md written", T["NOW"], "tables not used:", sorted(set(T) - names))
    else:
        for n, t in T.items():
            print("\n#### " + n + "\n\n" + t)
