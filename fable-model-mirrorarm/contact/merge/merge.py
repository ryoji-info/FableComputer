# merge.py: the orchestrating session's own comparison of the four result files of the contact test, second part.
# Reads only; writes merge.json and merge.txt beside itself.
import json, os, math
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
here = os.path.dirname(os.path.abspath(__file__))
def load(p):
    return json.load(open(os.path.join(base, p), encoding="utf-8"))
files = {
    ("first", "driver"): r"first2\result_first.json",
    ("second", "driver"): r"second2\result_second.json",
    ("first", "recount"): r"recount_first\recount_first.json",
    ("second", "recount"): r"recount_second\recount_second.json",
}
data = {k: load(v) for k, v in files.items()}
pred = load(r"ref2\predictions.json")
cn = load(r"ref2\clock_noise2.json")

def key(s):
    rule = s.get("noise_rule") or s.get("rule")
    return (s["design"], float(s["R"]), float(s.get("law") or 0), rule)

sets = {}
for (code, who), d in data.items():
    for s in d["sets"]:
        sets.setdefault(key(s), {})[(code, who)] = s
order = [key(s) for s in data[("first", "driver")]["sets"]]
assert all(len(sets[k]) == 4 for k in order), "a set is missing in one of the four files"
assert len(sets) == 14

out = []
problems = []
def w(x): return [x["SUM"], x["CARRY"], x["OR"]]
lines = []
P = lines.append
P("Own comparison of the four result files (driver and recount of both codes)")
P("")
for k in order:
    g = sets[k]
    design, R, law, rule = k
    row = {"design": design, "R": R, "law": law, "rule": rule}
    # 1. driver against recount, each code: chosen clock, read end, counts, works
    for code in ("first", "second"):
        a, b = g[(code, "driver")], g[(code, "recount")]
        if abs(a["chosen_clock"] - b["chosen_clock"]) > 1e-12: problems.append((k, code, "chosen clock differs"))
        if a["works"] != b["works"]: problems.append((k, code, "works differs"))
        if len(a["clocks"]) != len(b["clocks"]): problems.append((k, code, "number of clocks differs"))
        for ca, cb in zip(a["clocks"], b["clocks"]):
            if abs(ca["clock"] - cb["clock"]) > 1e-12: problems.append((k, code, "clock list differs"))
            if abs(ca["read_end"] - cb["read_end"]) > 1e-9: problems.append((k, code, ca["clock"], "read end differs"))
            for q in ("wrong_tuning", "wrong_noise_free"):
                if w(ca[q]) != w(cb[q]): problems.append((k, code, ca["clock"], q + " differs"))
            if ca["admissible"] != cb["admissible"]: problems.append((k, code, ca["clock"], "admissible differs"))
            for o in ("SUM", "CARRY", "OR"):
                for q in ("margin", "F"):
                    va, vb = ca[q][o], cb[q][o]
                    if va is None or vb is None:
                        if va != vb: problems.append((k, code, ca["clock"], q, o, "one is null"))
                    elif abs(va - vb) > 1e-9 * max(1.0, abs(va)): problems.append((k, code, ca["clock"], q, o, va, vb))
        if len(a["test"]) != len(b["test"]): problems.append((k, code, "number of tests differs"))
        for ta, tb in zip(a["test"], b["test"]):
            if ta["noise_scale"] != tb["noise_scale"] or ta["slots"] != tb["slots"]: problems.append((k, code, "test list differs"))
            if w(ta["wrong"]) != w(tb["wrong"]): problems.append((k, code, ta["noise_scale"], "test counts differ", w(ta["wrong"]), w(tb["wrong"])))
            for o in ("SUM", "CARRY", "OR"):
                va, vb = ta["F"][o], tb["F"][o]
                if va is None or vb is None:
                    if va != vb: problems.append((k, code, ta["noise_scale"], "F", o, "one is null"))
                elif abs(va - vb) > 1e-9 * max(1.0, abs(va)): problems.append((k, code, ta["noise_scale"], "F", o, va, vb))
    # 2. the two codes side by side
    for code in ("first", "second"):
        s = g[(code, "driver")]
        cc = [c for c in s["clocks"] if abs(c["clock"] - s["chosen_clock"]) < 1e-12][0]
        e = {"chosen_clock": s["chosen_clock"], "note": s["chosen_note"], "works": s["works"], "A_n": s["A_n"],
             "read_end": cc["read_end"], "wave_unequal": cc["wave_unequal"], "angle_deg": cc["angle_deg"],
             "size0": cc["size0"], "size1": cc["size1"],
             "F_tuning": cc["F"], "speed_thermal": cc["speed_thermal"], "speed_noise_free": cc["speed_noise_free"],
             "slowest_wave": cc["slowest_wave"],
             "tests": {str(t["noise_scale"]): {"wrong": w(t["wrong"]), "slots": t["slots"], "F": t["F"], "speed": t["speed"]} for t in s["test"]},
             "clocks": [{"clock": c["clock"], "admissible": c["admissible"], "why_not": c["why_not"], "wave_unequal": c["wave_unequal"],
                         "F": c["F"], "wrong_tuning": w(c["wrong_tuning"]), "wrong_noise_free": w(c["wrong_noise_free"]),
                         "speed_thermal": c["speed_thermal"], "speed_noise_free": c["speed_noise_free"], "read_end": c["read_end"]} for c in s["clocks"]]}
        row[code] = e
    out.append(row)

P("Problems between a driver and its recount (counts, choices, margins, F): %d" % len(problems))
for p in problems: P("   " + repr(p))
P("")
# reference wave without a contact at the published clocks, from this morning's held states (first / second code)
def held_wave(path, design, clock, key_variant):
    d = load(path)
    rows = d["rows"] if isinstance(d, dict) else d
    z = {}
    for r in rows:
        if r["design"] == design and abs(float(r["contact"])) < 1e-12 and abs(r["clock"] - clock) < 1e-12 and r.get("variant") in key_variant and float(r.get("level", 0) or 0) == 0:
            z[r["bit"]] = r["Z"]
    return z
P("%-22s %-6s | %-5s %-5s | %-13s %-13s | %-7s %-7s | %-5s %-5s | %-5s %-5s | %-14s %-14s | %-14s %-14s | %-11s %-11s | %-11s %-11s" % (
  "set", "rule", "clk1", "clk2", "wave 1", "wave 2", "angle1", "angle2", "Ftu1", "Ftu2", "spd1", "spd2", "x1 first", "x1 second", "x2 first", "x2 second", "x0.5 first", "x0.5 second", "works1", "works2"))
for r in out:
    f, s = r["first"], r["second"]
    name = "%s %g%s" % (r["design"], r["R"], (" law %g" % r["law"]) if r["law"] else "")
    def t(e, sc):
        x = e["tests"].get(sc)
        return "-" if x is None else "/".join(str(v) for v in x["wrong"])
    def fmin(e):
        F = e["F_tuning"]; return min(F["SUM"], F["CARRY"])
    P("%-22s %-6s | %-5g %-5g | %-13.5f %-13.5f | %-7.2f %-7.2f | %-5.2f %-5.2f | %-5.3f %-5.3f | %-14s %-14s | %-14s %-14s | %-11s %-11s | %-11s %-11s" % (
      name, r["rule"], f["chosen_clock"], s["chosen_clock"], f["wave_unequal"], s["wave_unequal"], f["angle_deg"], s["angle_deg"], fmin(f), fmin(s),
      f["speed_thermal"], s["speed_thermal"], t(f, "1"), t(s, "1"), t(f, "2"), t(s, "2"), t(f, "0.5"), t(s, "0.5"), str(f["works"]), str(s["works"])))
P("")
P("Test rows: F (smaller of SUM and CARRY) at noise 1, 2, 0.5, 0.25; first / second")
for r in out:
    f, s = r["first"], r["second"]
    name = "%s %g%s %s" % (r["design"], r["R"], (" law %g" % r["law"]) if r["law"] else "", r["rule"])
    def ft(e, sc):
        x = e["tests"].get(sc)
        if x is None: return "  -  "
        return "%5.2f" % min(x["F"]["SUM"], x["F"]["CARRY"])
    P("%-24s " % name + "  ".join("%s: %s / %s" % (sc, ft(f, sc), ft(s, sc)) for sc in ("1", "2", "0.5", "0.25", "3", "4")))
P("")
P("All tuning clocks: clock, admissible (first/second), wave (first/second), F min of SUM and CARRY (first/second), speed with noise (first/second), wrong in tuning rows (first; second)")
for r in out:
    f, s = r["first"], r["second"]
    name = "%s %g%s %s" % (r["design"], r["R"], (" law %g" % r["law"]) if r["law"] else "", r["rule"])
    P(name)
    for cf, cs in zip(f["clocks"], s["clocks"]):
        def fm(c):
            a, b = c["F"]["SUM"], c["F"]["CARRY"]
            return float("nan") if a is None or b is None else min(a, b)
        P("   %.3f  adm %s/%s  wave %.5f/%.5f  F %.2f/%.2f  speed %.3f/%.3f  wrong %s ; %s  %s | %s" % (cf["clock"], "y" if cf["admissible"] else "n", "y" if cs["admissible"] else "n",
          cf["wave_unequal"], cs["wave_unequal"], fm(cf), fm(cs), cf["speed_thermal"], cs["speed_thermal"], cf["wrong_tuning"], cs["wrong_tuning"], cf["why_not"], cs["why_not"]))
P("")
# 3. against the reference's predictions (made before any count)
P("Against the reference's predictions (all outputs together in 1,024 slots at noise 1): expected (d as estimated .. d 10 % smaller), counted first, counted second; expected clock, chosen")
for s in pred["sets"]:
    k = (s["design"], float(s["R"]), float(s.get("law") or 0), s["rule"])
    if k not in sets: 
        P("   prediction for a set that is not in the results: " + repr(k)); continue
    r = [x for x in out if (x["design"], x["R"], x["law"], x["rule"]) == k][0]
    def tot(e, sc="1"):
        x = e["tests"].get(sc); return None if x is None else sum(x["wrong"])
    P("   %-24s expected clock %s chosen %g / %g ; expected %s .. %s ; counted %s / %s" % ("%s %g law %g %s" % k, s["expected_choice"], r["first"]["chosen_clock"], r["second"]["chosen_clock"],
      json.dumps(s["expected_wrong_all_outputs_in_1024_slots"]), json.dumps(s["expected_wrong_all_outputs_in_1024_slots_if_d_is_10_percent_smaller"]), tot(r["first"]), tot(r["second"])))
P("")
P("Rule B over thermal noise with the clock on (reference, clock_noise2.json)")
for r in cn["rows"]:
    P("   %s J %g clock %g : %.3f +- %.3f" % (r["contact"], r["J"], r["clock"], r["rule_B_over_thermal"], r["error"]))
json.dump({"problems": problems, "sets": out}, open(os.path.join(here, "merge.json"), "w", encoding="utf-8"), indent=1)
open(os.path.join(here, "merge.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
