# Round 2, my own comparison of the two codes (stage A), their recounts and the design lane's predictions.
# Reads only result files; runs nothing. Written by the orchestrating session, 24 December 2026.
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_TXT = os.path.join(ROOT, "merge", "merge2.txt")
OUT_JSON = os.path.join(ROOT, "merge", "merge2.json")

FILES = {
    "first": os.path.join(ROOT, "first", "result_first.json"),
    "second": os.path.join(ROOT, "second", "result_second.json"),
    "recount_first": os.path.join(ROOT, "recount_first", "recount_first.json"),
    "recount_second": os.path.join(ROOT, "recount_second", "recount_second.json"),
}
PRED = os.path.join(ROOT, "design", "predictions2.json")

lines = []


def p(s=""):
    lines.append(s)


def load(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sets_of(d):
    if d is None:
        return {}
    return {s["name"]: s for s in d.get("sets", [])}


def clock_entry(s, clock):
    for c in s.get("clocks", []):
        if abs(c["clock"] - clock) < 1e-9:
            return c
    return None


def tests_at(s, clock, scale, variant=""):
    out = []
    for t in s.get("tests", []):
        if abs(t["clock"] - clock) < 1e-9 and abs(float(t["noise_scale"]) - scale) < 1e-9 and (t.get("variant") or "") == variant:
            out.append(t)
    return out


def f3(x):
    return "%.4f" % x if x is not None else "  -   "


def f2(x):
    return "%6.2f" % x if x is not None else "   -  "


def tri(d, fmt="%d"):
    if d is None:
        return "-"
    return "/".join(fmt % d[k] for k in ("SUM", "CARRY", "OR"))


data = {k: load(v) for k, v in FILES.items()}
S = {k: sets_of(v) for k, v in data.items()}
pred = load(PRED)

p("Round 2, stage A: the two codes side by side (merge2.py)")
for k, v in FILES.items():
    d = data[k]
    p("  %-15s %s  %s" % (k, "found, made %s" % d.get("time") if d else "NOT THERE", v))
p()

names = []
for k in ("first", "second"):
    for n in S[k]:
        if n not in names:
            names.append(n)

summary = {}
problems = []

p("1. At the nominal clock, no noise and tuning rows (first ; second)")
p("%-11s %6s | %-17s | %-17s | %-13s | %-13s | %-13s | %-13s | %s" % (
    "set", "clock", "wave unequal", "size bit 0", "angle", "speed", "density", "F tuning min", "adm"))
for n in names:
    a = S["first"].get(n)
    b = S["second"].get(n)
    nom = (a or b)["nominal_clock"]
    ca = clock_entry(a, nom) if a else None
    cb = clock_entry(b, nom) if b else None
    row = {"nominal_clock": nom}

    def g(c, k):
        return c.get(k) if c else None

    def gmin(c):
        if not c:
            return None
        F = c.get("F") or {}
        return min(F["SUM"], F["CARRY"]) if F else None

    row["wave"] = [g(ca, "wave_unequal"), g(cb, "wave_unequal")]
    row["size0"] = [g(ca, "size0"), g(cb, "size0")]
    row["size1"] = [g(ca, "size1"), g(cb, "size1")]
    row["angle"] = [g(ca, "angle_deg"), g(cb, "angle_deg")]
    row["speed"] = [g(ca, "speed_noise_free"), g(cb, "speed_noise_free")]
    row["density"] = [g(ca, "density_min_noise_free"), g(cb, "density_min_noise_free")]
    row["F_tuning_min"] = [gmin(ca), gmin(cb)]
    row["admissible"] = [g(ca, "admissible"), g(cb, "admissible")]
    row["read_end_tuning"] = [g(ca, "read_end"), g(cb, "read_end")]
    row["chosen_clock"] = [a.get("chosen_clock") if a else None, b.get("chosen_clock") if b else None]
    row["works"] = [a.get("works") if a else None, b.get("works") if b else None]
    summary[n] = row
    p("%-11s %6.3f | %s ; %s | %s ; %s | %5s ; %5s | %s ; %s | %s ; %s | %s ; %s | %s ; %s" % (
        n, nom, f3(row["wave"][0]), f3(row["wave"][1]), f3(row["size0"][0]), f3(row["size0"][1]),
        ("%.1f" % row["angle"][0]) if row["angle"][0] is not None else "-",
        ("%.1f" % row["angle"][1]) if row["angle"][1] is not None else "-",
        f3(row["speed"][0])[:5], f3(row["speed"][1])[:5], f3(row["density"][0])[:5], f3(row["density"][1])[:5],
        f2(row["F_tuning_min"][0]), f2(row["F_tuning_min"][1]), row["admissible"][0], row["admissible"][1]))
    w = row["wave"]
    if w[0] is not None and w[1] is not None:
        row["wave_rel_diff_percent"] = 100.0 * (w[0] - w[1]) / w[1]
    if row["chosen_clock"][0] is not None and row["chosen_clock"][1] is not None and abs(row["chosen_clock"][0] - row["chosen_clock"][1]) > 1e-9:
        problems.append("%s: the two codes chose different clocks (%s ; %s)" % (n, row["chosen_clock"][0], row["chosen_clock"][1]))
p()
p("   wave of the first code against the second, percent: " + ", ".join(
    "%s %+.1f" % (n, summary[n]["wave_rel_diff_percent"]) for n in names if "wave_rel_diff_percent" in summary[n]))
p("   chosen clocks (first ; second): " + ", ".join("%s %s ; %s" % (n, summary[n]["chosen_clock"][0], summary[n]["chosen_clock"][1]) for n in names))
p()

p("2. Test rows at the nominal clock (first ; second): slots read, rows lost, wrong SUM/CARRY/OR, F SUM/CARRY/OR")
for scale in (1.0, 2.0):
    p("   noise scale %g" % scale)
    for n in names:
        a = S["first"].get(n)
        b = S["second"].get(n)
        nom = summary[n]["nominal_clock"]
        ta = tests_at(a, nom, scale) if a else []
        tb = tests_at(b, nom, scale) if b else []
        key = "test_scale_%g" % scale
        summary[n][key] = {}
        for code, tt in (("first", ta), ("second", tb)):
            if len(tt) > 1:
                problems.append("%s, %s code, scale %g: %d test entries at the nominal clock without a variant" % (n, code, scale, len(tt)))
            if tt:
                t = tt[0]
                summary[n][key][code] = {
                    "slots_read": t["slots_read"], "rows_lost": t["rows_lost"], "slots_lost": t.get("slots_lost"),
                    "wrong": t["wrong"], "F": t["F"], "read_end": t.get("read_end"),
                    "speed_with_noise": t.get("speed_with_noise"), "density_min_with_noise": t.get("density_min_with_noise"),
                    "lowest_right": t.get("lowest_right")}
            else:
                summary[n][key][code] = None

        def one(x):
            if not x:
                return "not run"
            return "%4d read, %d lost, wrong %s, F %s, dens %.3f" % (
                x["slots_read"], x["rows_lost"], tri(x["wrong"]), tri(x["F"], "%.1f"), x["density_min_with_noise"])

        p("   %-11s %s  ;  %s" % (n, one(summary[n][key]["first"]), one(summary[n][key]["second"])))
p()

p("3. Verdicts (works at the nominal clock, noise scale 1): first ; second")
for n in names:
    w = summary[n]["works"]
    p("   %-11s %s ; %s" % (n, w[0], w[1]))
    if w[0] is not None and w[1] is not None and w[0] != w[1]:
        problems.append("%s: the two codes differ on 'works' (%s ; %s)" % (n, w[0], w[1]))
p()

p("4. Other test entries (variants, other clocks)")
for code in ("first", "second"):
    for n, s in S[code].items():
        nom = s["nominal_clock"]
        for t in s.get("tests", []):
            v = t.get("variant") or ""
            if v == "" and abs(t["clock"] - nom) < 1e-9:
                continue
            p("   %-6s %-11s clock %.3f scale %g variant '%s' why '%s': %d read, %d lost, wrong %s, F %s" % (
                code, n, t["clock"], float(t["noise_scale"]), v, t.get("why", ""), t["slots_read"], t["rows_lost"],
                tri(t["wrong"]), tri(t["F"], "%.1f")))
p()

p("5. Each driver against its recount (counts, lost rows, F at the nominal clock)")
for code in ("first", "second"):
    rc = S["recount_" + code]
    if not rc:
        p("   %s: no recount file yet" % code)
        continue
    ndiff = 0
    ncmp = 0
    for n, s in S[code].items():
        r = rc.get(n)
        if r is None:
            p("   %s %s: not in the recount" % (code, n))
            continue
        nom = s["nominal_clock"]
        for t in s.get("tests", []):
            v = t.get("variant") or ""
            cand = [u for u in r.get("tests", []) if abs(u["clock"] - t["clock"]) < 1e-9 and abs(float(u["noise_scale"]) - float(t["noise_scale"])) < 1e-9 and (u.get("variant") or "") == v]
            if not cand:
                p("   %s %s clock %.3f scale %g variant '%s': not in the recount" % (code, n, t["clock"], float(t["noise_scale"]), v))
                continue
            u = cand[0]
            ncmp += 1
            same = (u["wrong"] == t["wrong"]) and (u["rows_lost"] == t["rows_lost"]) and (u["slots_read"] == t["slots_read"])
            dF = max(abs(u["F"][k] - t["F"][k]) / max(abs(t["F"][k]), 1e-12) for k in ("SUM", "CARRY", "OR")) if (u.get("F") and t.get("F")) else None
            if not same or (dF is not None and dF > 0.02):
                ndiff += 1
                msg = "%s %s clock %.3f scale %g variant '%s': driver wrong %s lost %d read %d F %s | recount wrong %s lost %d read %d F %s" % (
                    code, n, t["clock"], float(t["noise_scale"]), v, tri(t["wrong"]), t["rows_lost"], t["slots_read"], tri(t["F"], "%.2f"),
                    tri(u["wrong"]), u["rows_lost"], u["slots_read"], tri(u["F"], "%.2f"))
                p("   DIFFERENT: " + msg)
                problems.append("recount: " + msg)
        # verdict
        if r.get("works") is not None and r.get("works") != s.get("works"):
            problems.append("recount %s %s: works %s against %s" % (code, n, r.get("works"), s.get("works")))
        if r.get("chosen_clock") is not None and s.get("chosen_clock") is not None and abs(r["chosen_clock"] - s["chosen_clock"]) > 1e-9:
            p("   %s %s: the recount chose clock %s, the driver %s" % (code, n, r["chosen_clock"], s["chosen_clock"]))
    p("   %s: %d test entries compared, %d different" % (code, ncmp, ndiff))
p()

p("6. The design lane's predictions (stored before the codes' results were seen) against the codes")
if pred is None:
    p("   predictions2.json not there")
else:
    pl = pred.get("sets") if isinstance(pred, dict) else pred
    if isinstance(pl, dict):
        items = list(pl.items())
    elif isinstance(pl, list):
        items = [(x.get("name"), x) for x in pl]
    else:
        items = []
    for n, x in items:
        if n not in summary:
            p("   %s: predicted but not in the codes' files" % n)
            continue
        keys = sorted(x.keys())
        row = summary[n]
        t1 = row.get("test_scale_1", {})
        Fa = t1.get("first", {}).get("F") if t1.get("first") else None
        Fb = t1.get("second", {}).get("F") if t1.get("second") else None
        p("   %-11s predicted keys: %s" % (n, ", ".join(keys)))
        for k in keys:
            v = x[k]
            if isinstance(v, (int, float, str)) or (isinstance(v, (list, dict)) and len(json.dumps(v)) < 160):
                p("        %s = %s" % (k, json.dumps(v)))
        p("        codes: clock chosen %s ; %s   wave %s ; %s   F test scale 1 %s ; %s" % (
            row["chosen_clock"][0], row["chosen_clock"][1], f3(row["wave"][0]), f3(row["wave"][1]),
            tri(Fa, "%.1f") if Fa else "-", tri(Fb, "%.1f") if Fb else "-"))
p()

p("7. Problems found by this script: %d" % len(problems))
for x in problems:
    p("   - " + x)

with open(OUT_TXT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump({"summary": summary, "problems": problems}, f, indent=1)
print("\n".join(lines))
