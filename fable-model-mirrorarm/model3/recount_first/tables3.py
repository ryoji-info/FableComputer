# -*- coding: utf-8 -*-
"""tables3.py - the printed tables of the driver's REPORT.md and REPORT_C2.md against the numbers.
The expected numbers come from the driver's result file where compare3.py / compare3b.py found it equal to mine, else they are worked out here from the rows.
A printed number passes if it is the expected one rounded to the printed digits."""
import json
import math
import os
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
D = json.load(open(os.path.join(FIRST, "c2_result3_first.json"), encoding="utf-8"))
SETS = {s["name"]: s for s in D["sets"]}
A = D["analogue"]
NUM = re.compile(r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?(?:e[-+]\d+)?(?![\w])")
ok_n, bad_n = Counter(), Counter()


def nums(cell):
    out = []
    for m in NUM.findall(cell.replace("**", "")):
        t = m.replace(",", "") if re.fullmatch(r"[-+]?\d{1,3}(,\d{3})+(\.\d+)?", m) else m.rstrip(",")
        for p in t.split(","):
            if p:
                dig = len(p.split("e")[0].split(".")[1]) if "." in p else 0
                out.append((float(p), dig, "e" in p, p))
    return out


def tables(path):
    """[(line of the header, [header cells], [[cells], ...])]"""
    out, cur = [], None
    for i, line in enumerate(open(path, encoding="utf-8")):
        if line.startswith("|"):
            c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if cur is None:
                cur = (i + 1, c, [])
                out.append(cur)
            elif not set("".join(c)) <= set("-: "):
                cur[2].append(c)
        else:
            cur = None
    return out


def check(name, line, cells, expected):
    """cells: list of cells whose numbers are compared, in order, with the list `expected`"""
    got = [x for c in cells for x in nums(c)]
    exp = [float(x) for x in expected if x is not None]
    if len(got) != len(exp):
        bad_n[name] += 1
        print("LENGTH", name, "line", line, [g[3] for g in got], [round(e, 5) for e in exp])
        return
    for (v, dig, sci, raw), e in zip(got, exp):
        tol = 0.5 * 10.0 ** (-dig) * (1 + 1e-9) + 1e-12
        if sci:
            tol = 0.5 * 10 ** (math.floor(math.log10(abs(e))) if e else -20) * 1.01 + 1e-17
        if abs(v - e) <= tol:
            ok_n[name] += 1
        else:
            bad_n[name] += 1
            print("DIFFERS", name, "line", line, "printed", raw, "expected", e)


def tests(s, scale, kinds=None):
    return [t for t in s["tests"] if t["noise_scale"] == scale and (kinds is None or t["kind"] in kinds)]


wrong_all = lambda ts: sum(sum(t["wrong"].values()) for t in ts)


# ------------------------------------------------------------------------------------------------------------ REPORT.md
for line, head, rows in tables(os.path.join(FIRST, "REPORT.md")):
    h = " | ".join(head)
    for c in rows:
        s = SETS.get(c[0])
        if h.startswith("set | arms | friction"):
            e = [s["friction_ps"], s["clock"], 42.864, min(s["margins"]), s["F_min"], tests(s, 1, ("random",))[0]["F"] and min(tests(s, 1, ("random",))[0]["F"]), min(tests(s, 2, ("random",))[0]["F"]),
                 s["speed_noise_free"], s["density_min_noise_free"]]
            for sc in (1, 2):
                ts = tests(s, sc)
                e += [wrong_all(ts), sum(t["wrong_level"] for t in ts), sum(t["slots_read"] for t in ts), sum(t["rows_lost"] for t in ts)]
            check("REPORT 1 all sets", line, c[2:-1], e)
        elif h.startswith("set | clock | theta (deg) | thresholds"):
            r = s["rule_1_1"]
            e = [s["clock"], s["theta_deg"]] + s["thresholds"] + s["margins"] + ((r["margins"] + [r["theta_deg"]]) if r else []) + [s["single_arm"][k] for k in ("a0_min", "a0_max", "a1_min", "a1_max")] + [s["spread"]] + s["F"]
            check("REPORT 4.1 axis, thresholds, margins", line, c[1:], e)
        elif h.startswith("set | level | bounds"):
            j = int(c[1])
            b, o = s["level_bounds"][j], s["levels_noise_free"][j]
            check("REPORT 4.1 levels and bounds", line, c[2:5], [b["L"], b["U"]] + ([o["v_min"], o["v_max"]] if o["slots"] else []) + [o["slots"]])
        elif h.startswith("set | read end | theta"):
            o = [x for x in s["other_read_ends"] + [dict(read_end=42.864, theta_deg=s["theta_deg"], margins=s["margins"], spread=s["spread"], F_min=s["F_min"])] if x["read_end"] == float(c[1])][0]
            t = tests(s, 1, ("random",))[0]
            f = min(t["F"]) if c[1] == "42.864" else [x["F_min"] for x in t.get("other_read_ends", []) if x["read_end"] == float(c[1])]
            check("REPORT 4.2 other read ends", line, c[1:], [o["read_end"], o["theta_deg"], min(o["margins"]), o["spread"], o["F_min"]] + (f if isinstance(f, list) else [f]))
        elif h.startswith("set | rows | noise scale | groups | slots read of planned | rows lost | wrong levels | wrong outputs"):
            k = {"random": "random", "program, mode 1": "program_mode_1", "program, mode 2": "program_mode_2"}[c[1]]
            t = tests(s, int(c[2]), (k,))[0]
            cells = c[2:7] + [re.sub(r"[A-Z]+|bit\d", "", x) for x in c[7:8]] + c[8:12]
            e = [t["noise_scale"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["wrong_level"]] + list(t["wrong"].values()) + [min(t["F"]), t["spread"], t["lowest_right"], t["speed_with_noise"], t["density_min_with_noise"]]
            check("REPORT 4.3 counts", line, cells, e)
            tw = t.get("twins_without_noise")
            if tw and "one pair" not in c[12]:
                check("REPORT 4.3 twins", line, c[12:], [tw["wrong_level"]] + ([tw["largest_distance_outside_the_bounds"]] if "outside" in c[12] else []))
        elif h.startswith("set | mode | noise scale | wrong AND"):
            t = tests(s, int(c[2]), ("program_mode_" + c[1],))[0]
            f = t["first_slots_after_a_change"]
            check("REPORT 4.3 program bit", line, c[1:3] + [x.replace("p = 0", "") for x in c[3:]], [int(c[1]), t["noise_scale"], t["wrong_AND"], t["slots_AND"], t["wrong_OR"], t["slots_OR"], f["slots"], f["wrong"], f["wrong_level"]])
        elif h.startswith("set | clock | sizes, bit 0 and 1"):
            q = [x for x in s["clocks"] if x["clock"] == float(c[1].split()[0])][0]
            e = [q["clock"], q["size0"], q["size1"], q["angle_deg"], q["wave_unequal"]] + q["margins"] + q["rule_1_1"]["margins"] + [q["spread"]] + q["F_of_the_thresholds"] + [q["wrong_noise_free"]["level"], q["wrong_tuning"]["level"], q["speed_noise_free"], q["density_min_noise_free"]]
            check("REPORT 4.4 strip read, three clocks", line, c[1:11], e)
            check("REPORT 4.4 strip read, three clocks", line, c[12:13], [q["speed_with_noise"], q["density_min_with_noise"]])
        elif h.startswith("rows | part | ladder: margins"):
            s = SETS["C0, " + c[0]]
            p = s["part_VI_read"]
            order = ("SUM", "CARRY", "OR")
            if c[1].startswith("tuning"):
                a, b = p["at_42_864"], p["as_stored_in_round_2"]
                e = s["margins"] + s["F"] + [s["wrong_tuning"][o] for o in order] + [a["margin"][o] for o in order] + [a["F"][o] for o in order] + [a["wrong"][o] for o in order] + [b["margin"][o] for o in order] + [b["F"][o] for o in order] + [b["read_end"]]
                check("REPORT 3 C0", line, c[2:], e)
            else:
                t = tests(s, 1 if "scale 1" in c[1] else 2)[0]
                a, b = t["part_VI_read"]["at_42_864"], t["part_VI_read"]["as_stored_in_round_2"]
                e = t["F"] + [t["wrong"][o] for o in order] + [a["F"][o] for o in order] + [a["wrong"][o] for o in order] + [b["F"][o] for o in order] + [b["wrong"][o] for o in order] + [b["read_end"]]
                check("REPORT 3 C0", line, c[2:], e)
        elif h.startswith("set | rows | clock | noise scale | slots | one arm: rms"):
            n = len(s["arms"])
            f = {"tune": "tune_%s.json", "random1": "random1_%s.json", "random2": "random2_%s.json", "mode1_1": "mode1_1_%s.json", "mode1_2": "mode1_2_%s.json", "mode2_1": "mode2_1_%s.json", "mode2_2": "mode2_2_%s.json"}[c[1]] % c[0]
            d = R.Rows(os.path.join(FIRST, "rows", f))
            clock = float(c[2])
            th = s["theta_deg"] if "clocks" not in s else [q["theta_deg"] for q in s["clocks"] if q["clock"] == clock][0]
            no, nf = R.groups(d, d.find(noise_scale=int(c[3]), clock=clock), n), R.groups(d, d.find(noise_scale=0, clock=clock), n)
            dv, bit = [], []
            for a, b in zip(no, nf):
                dv.append([R.project(d.y[k][1] - d.y[q][1], th)[1:] for k, q in zip(a, b)])
                bit.append([R.bits_of(d, k)[1:] for k in a])
            dv, bit = np.array(dv), np.array(bit)
            rms = lambda x: float(np.sqrt((x ** 2).mean()))
            tot = dv.sum(axis=1)
            one = rms(dv)
            slots = tot.size
            e = [clock, int(c[3]), slots, one, rms(dv[bit == 0]), rms(dv[bit == 1]), rms(tot), rms(tot) / math.sqrt(n) / one, 1 / math.sqrt(2 * slots), float(tot.mean())]
            check("REPORT 4.6 noise of the arms", line, [c[2], c[3], c[4], c[5].replace(";", " "), c[6], c[7], c[8].split("(")[0]], e)

# --------------------------------------------------------------------------------------------------------- REPORT_C2.md
q3 = lambda arm, fr, w, grid, var, n: ([q for q in A["Q3"] if (q["arm"], q["friction_ps"], q["w"], q["grid"], q["variant"], q["noise_scale"]) == (arm, fr, w, grid, var, n)] or [None])[0]
q2 = lambda fr, w, sg, var, n: [q for q in A["Q2"] if (q["friction_ps"], q["w"], q["sign_B"], q["variant"], q["noise_scale"]) == (fr, w, sg, var, n)][0]
held = {a: json.load(open(os.path.join(FIRST, g), encoding="utf-8"))["rows"] for a, g in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}
hx = json.load(open(os.path.join(FIRST, "c2_held_x.json"), encoding="utf-8"))["rows"]
sub = None
for line, head, rows in tables(os.path.join(FIRST, "REPORT_C2.md")):
    h = " | ".join(head)
    for c in rows:
        if h.startswith("what is counted | friction"):
            fr = float(c[1])
            for j, var in ((2, "corrected"), (5, "uncorrected")):
                if c[j] == "not planned":
                    continue
                e = []
                for n in (0, 1, 2):
                    if c[0].startswith("Q3"):
                        arm = "A85S" if "strip" in c[0] else "A85"
                        q = q3(arm, fr, 0.5 if "w = 0.5" in c[0] else 0.7, "9x9" if "9 x 9" in c[0] else "5x5", var, n)
                        if q:
                            e += [q["wrong"], q["reads"]] + ([q["first_8_per_point"]["wrong"], q["first_8_per_point"]["reads"]] if n == 1 and q["grid"] == "5x5" else [])
                    else:
                        q = q2(fr, 0.5 if "w = 0.5" in c[0] else 0.7, -1 if "negative" in c[0] else 1, var, n)
                        e += [q["wrong"], q["reads"]]
                check("REPORT_C2 1 counts", line, c[j:j + 3], e)
        elif h.startswith("friction (ps) | noise scale | rows | reads | width"):
            q = [x for x in A["Q1"] if x["friction_ps"] == float(c[0]) and x["noise_scale"] == (0 if c[1] == "no noise" else int(c[1]))][0]
            s_, m_ = [p["std_u_minus_x"] for p in q["per_x"]], [p["mean_u_minus_x"] for p in q["per_x"]]
            check("REPORT_C2 1 Q1", line, c[2:], [q["rows"], q["reads"], q["width_std_u_minus_x"], q["shift_mean_u_minus_x"], q["largest_abs_u_minus_x"], min(s_), max(s_), min(m_), max(m_), q["rows_lost"]])
        elif h.startswith("set | s_stage | noise scale | groups"):
            s = SETS[c[0]]
            ts = [t for t in s["tests"] if t["s_stage"] == int(c[1]) and t["noise_scale"] == int(c[2])]
            S_ = lambda k: sum(t[k] for t in ts)
            if c[0].startswith("ACC"):
                e = [S_("wrong_updates"), S_("updates"), sum(t["reads_against_ideal_sequence"]["wrong"] for t in ts), sum(t["reads_against_ideal_sequence"]["reads"] for t in ts), S_("rows_lost")]
            else:
                e = [S_("wrong_sum_bits"), S_("sum_bits"), S_("wrong_carries"), S_("carries_decided"), S_("wrong_words"), S_("words"), S_("rows_lost")]
            check("REPORT_C2 2 stored state", line, c[4:], e)
        elif h.startswith("arm | friction (ps) | clock | W / W0 | g_c"):
            t = [x for x in A["tables"] if (x["geometry"], x["friction_ps"], x["W_over_W0"]) == (c[0], float(c[1]), float(c[3]))][0]
            du = np.diff(t["u"])
            check("REPORT_C2 4 tables", line, c[1:], [t["friction_ps"], t["clock"], t["W_over_W0"], t["g_c"]] + t["P0"] + t["P1"] + [t["theta_deg"], t["M"], t["u"][10], t["u"][20], t["u"][30], du.min(), du.max(), max(abs(x) for x in t["across"]), t["speed"], t["density_min"]])
        elif h.startswith("arm | friction (ps) | w | table | widths"):
            t = [x for x in A["cases"] if (x["arm"], x["friction_ps"], x["w"], x["variant"]) == (c[0], float(c[1]), float(c[2]), c[3])][0]
            check("REPORT_C2 4 cases", line, c[1:3] + c[4:], [t["friction_ps"], t["w"]] + t["widths"] + [t["theta_deg"], t["v0"]] + t["G"] + [t["v_unit"]] + t["g"] + [t["T"]] + t["thresholds"])
        elif h.startswith("lambda | 0.85 ps, W 1.0000"):
            t = lambda fr, W: [x for x in A["tables"] if (x["geometry"], x["friction_ps"], x["W_over_W0"]) == ("A85", fr, W)][0]["u"]
            i = round(float(c[0]) / 0.025)
            check("REPORT_C2 4 u(lambda)", line, c[1:], [t(fr, W)[i] for fr in (0.85, 0.40) for W in (1.0, 1.2088, 0.7912)])
        elif h.startswith("x | 0.85 ps, W 1.0000"):
            e = []
            for fr in (0.85, 0.40):
                for W in (1.0, 1.2088, 0.7912):
                    T = R.make_table(held["A85"], fr, W)
                    r = [q for q in hx if (q["arm"], q["friction_ps"], q["W_over_W0"]) == ("A85", fr, W) and (q["x"] is None if c[0].startswith("lambda") else q["x"] is not None and abs(q["x"] - float(c[0])) < 1e-9)][0]
                    u = float(((complex(*r["y"]) - 0.5 * (T["P0"] + T["P1"])) * np.exp(-1j * T["theta"])).real / T["M"])
                    e += [u] if c[0].startswith("lambda") else [float(T["inv"](float(c[0])))]
            check("REPORT_C2 4 inverse", line, [re.sub(r"\(.*?\)", "", x) for x in c[1:]], e)
        elif h.startswith("arm | friction (ps) | w | grid | table | no noise: wrong symbols"):
            e = []
            for n in (0, 1, 2):
                q = q3(c[0], float(c[1]), float(c[2]), c[3].replace(" ", ""), c[4], n)
                if q:
                    e += [q["wrong"], q["reads"]] + ([8, q["first_8_per_point"]["wrong"], q["first_8_per_point"]["reads"]] if n == 1 and q["grid"] == "5x5" else [])
            check("REPORT_C2 5.1 counts", line, c[5:], e)
        elif h.startswith("arm | friction (ps) | w | grid | table | g_A, g_B"):
            q = [q3(c[0], float(c[1]), float(c[2]), c[3].replace(" ", ""), c[4], n) for n in (0, 1, 2)]
            x = [z for z in q if z]
            e = q[0]["g"] + [q[0]["v_unit"], q[0]["mean_of_the_read_less_y"], q[0]["rms_of_the_read_less_y"], q[0]["largest_of_the_read_less_y"]] + [z["noise_in_y"] for z in x[1:]]
            for z in x[1:]:
                e += [z["expected_wrong_from_the_noise"], z["wrong"]]
            e += [max(z["speed"] for z in x), min(z["density_min"] for z in x), sum(z["rows_lost"] for z in x)]
            check("REPORT_C2 5.1 details", line, [y for y in c[5:] if y != "-"], e)
        elif h.startswith("friction (ps) | w | sign of B | table | no noise: right signs"):
            e, last = [], []
            for n in (0, 1, 2):
                q = q2(float(c[0]), float(c[1]), 1 if c[2] == "+" else -1, c[3], n)
                e += [q["right"], q["reads"]] + ([q["near_zero"]["right"], q["near_zero"]["reads"], q["others"]["right"], q["others"]["reads"]] if q["near_zero"]["reads"] else [])
                last += [q["largest_abs_y_of_a_miss"]]
            check("REPORT_C2 5.2 counts", line, c[4:8], e + last)
        elif h.startswith("friction (ps) | w | sign of B | table | points with y not zero"):
            q = [q2(float(c[0]), float(c[1]), 1 if c[2] == "+" else -1, c[3], n) for n in (0, 1, 2)]
            e = [q[0]["points_counted"], q[0]["mean_of_the_read_less_y"], q[0]["rms_of_the_read_less_y"], q[0]["largest_of_the_read_less_y"], q[1]["noise_in_y"], q[2]["noise_in_y"], q[1]["expected_wrong_from_the_noise"], q[1]["wrong"], q[2]["expected_wrong_from_the_noise"], q[2]["wrong"],
                 max(z["speed"] for z in q), min(z["density_min"] for z in q), sum(z["rows_lost"] for z in q)]
            check("REPORT_C2 5.2 details", line, c[4:], e)
        elif h.startswith("set | friction (ps) | w | sign of B | wrong with the case's own zero"):
            rec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "recount3_first.json"), encoding="utf-8"))["analogue"]
            fr, w, sg = float(c[1]), float(c[2]), 1 if c[3] == "+" else -1
            own, alt, rd = [], [], []
            for n in (0, 1, 2):
                if c[0] == "Q2":
                    q = [x for x in rec["Q2"] if (x["friction_ps"], x["w"], x["sign_B"], x["variant"], x["noise_scale"]) == (fr, w, sg, "uncorrected", n)][0]
                    own.append(q["reads"] - q["right"]), alt.append(q["reads"] - q["right_with_the_zero_of_the_corrected_case"])
                else:
                    q = [x for x in rec["Q3"] if (x["arm"], x["grid"], x["friction_ps"], x["w"], x["variant"], x["noise_scale"]) == ("A85", "5x5", fr, w, "uncorrected", n)][0]
                    own.append(q["wrong"]), alt.append(q["wrong_with_the_zero_of_the_corrected_case"])
                rd.append(q["reads"])
            check("REPORT_C2 5.3 the other zero", line, c[4:], own + alt + rd)
        elif h.startswith("x | 0.85 ps, scale 1: reads"):
            e = []
            for fr in (0.85, 0.40):
                for n in (1, 2):
                    p = [y for x in A["Q1"] if (x["friction_ps"], x["noise_scale"]) == (fr, n) for y in x["per_x"] if abs(y["x"] - float(c[0])) < 1e-9][0]
                    e += [p["reads"], p["mean_u"], p["mean_u_minus_x"], p["std_u"]]
            check("REPORT_C2 5.4 per x", line, c[1:], e)
        elif h.startswith("friction (ps) | noise scale | threshold r"):
            q = [x for x in A["Q1"] if (x["friction_ps"], x["noise_scale"]) == (float(c[0]), int(c[1]))][0]
            t = min(q["thresholds"], key=lambda z: abs(z["r"] - float(c[2])))
            check("REPORT_C2 5.4 thresholds", line, c[4:], [t["inputs_on_the_slope"], t["x_star"], t["width"], t["reads_on_the_wrong_side"], t["reads_with_x_not_at_the_threshold"]])
        elif h.startswith("set | theta (deg) | thresholds | margins (rule A2)"):
            s = SETS[c[0]]
            r = s["rule_1_1"]
            check("REPORT_C2 6 cuts", line, c[1:8] + c[9:], [s["theta_deg"]] + s["thresholds"] + s["margins"] + r["margins"] + [r["theta_deg"], s["spread"]] + s["F"] + [s["wrong_noise_free"]["level"], 128, s["wrong_tuning"]["level"], 128, s["speed_noise_free"], s["density_min_noise_free"]])
        elif h.startswith("set | read end | theta"):
            s = SETS[c[0]]
            o = [x for x in s["other_read_ends"] + [dict(read_end=42.864, theta_deg=s["theta_deg"], margins=s["margins"], spread=s["spread"], F_min=s["F_min"])] if x["read_end"] == float(c[1])][0]
            check("REPORT_C2 6 read ends", line, c[1:], [o["read_end"], o["theta_deg"], min(o["margins"]), o["spread"], o["F_min"]])
        elif h.startswith("set | rows | noise scale | s_stage | groups"):
            k = {"toggle": "toggle", "hold": "hold", "hold, 96 slots": "hold_96", "words": "words"}[c[1]]
            t = [x for x in SETS[c[0]]["tests"] if (x["kind"], x["noise_scale"], x["s_stage"]) == (k, 0 if c[2] == "no noise" else int(c[2]), int(c[3]))][0]
            e = [t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["wrong_level"]]
            e += [t["wrong_updates"], t["updates"], t["reads_against_ideal_sequence"]["wrong"], t["reads_against_ideal_sequence"]["reads"]] if k != "words" else [t["wrong_sum_bits"], t["sum_bits"], t["wrong_carries"], t["carries_decided"], t["wrong_words"], t["words"]]
            check("REPORT_C2 6 loop counts", line, c[4:], e)
        elif h.startswith("set | rows | noise scale | s_stage | spread of v"):
            k = {"toggle": "toggle", "hold": "hold", "hold, 96 slots": "hold_96", "words": "words"}[c[1]]
            t = [x for x in SETS[c[0]]["tests"] if (x["kind"], x["noise_scale"], x["s_stage"]) == (k, 0 if c[2] == "no noise" else int(c[2]), int(c[3]))][0]
            e = ([t["spread"], t["F_min"], t["F_min_with_the_stage"]] if t["noise_scale"] else []) + [t["stage_number_rms"], t["lowest_right"], t["mean_shift"]] + t["slots_per_level"] + [t["speed_with_noise"], t["density_min_with_noise"]]
            check("REPORT_C2 6 loop details", line, [x.replace("/", " ") for x in c[4:12] if x != "-"], e)

print("\n%-48s %8s %8s" % ("table", "equal", "differ"))
for k in sorted(set(ok_n) | set(bad_n)):
    print("%-48s %8d %8d" % (k, ok_n[k], bad_n[k]))
print("%-48s %8d %8d" % ("together", sum(ok_n.values()), sum(bad_n.values())))
