# Part VII model work, round 1: my own comparison of the two codes' results,
# their blind recounts and lane C's predictions.  Reads only; writes merge.txt
# and merge.json beside itself.
import json, os, math, sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def load(rel):
    with open(os.path.join(BASE, rel), encoding="utf-8") as f:
        txt = f.read()
    # predictions.json holds NaN: Python reads it
    return json.loads(txt)


D1 = load(r"first\result2_first.json")
D2 = load(r"second\result_second.json")
R1 = load(r"recount_first\recount_first.json")
R2 = load(r"recount_second\recount_second.json")
PR = load(r"mirror\predictions.json")

KEYS = ("SUM", "CARRY", "OR")


def three(d):
    """dict with SUM/CARRY/OR (any case) -> tuple"""
    if d is None:
        return (None, None, None)
    if isinstance(d, (list, tuple)):
        return tuple(d)
    out = []
    low = {str(k).lower(): v for k, v in d.items()}
    for k in KEYS:
        out.append(low.get(k.lower()))
    return tuple(out)


def by_name(res, extra_key=None):
    m = {}
    for s in res["sets"]:
        m[s["name"]] = s
    if extra_key and extra_key in res:
        for s in res[extra_key]:
            m[s["name"]] = s
    return m


S1 = by_name(D1, "extra_sets_pressure_kept")
S2 = by_name(D2, "sets_with_the_pressure_kept_at_the_source_end")
Q1 = by_name(R1, "extra_sets_pressure_kept")
Q2 = by_name(R2)

NAMES = ["QB0", "QB150", "QV150", "M50", "M220", "MC1", "MC2", "QB0p", "QB150p", "QV150p"]


def clock_entry(s, clock):
    for c in s["clocks"]:
        if abs(c["clock"] - clock) < 1e-9:
            return c
    return None


def test_entry(s, scale):
    for t in s.get("test", []):
        if abs(float(t["noise_scale"]) - scale) < 1e-9:
            return t
    for key in ("less", "half", "test_half", "step4b", "more"):
        v = s.get(key)
        if isinstance(v, list):
            for t in v:
                if isinstance(t, dict) and "noise_scale" in t and abs(float(t["noise_scale"]) - scale) < 1e-9:
                    return t
        elif isinstance(v, dict) and "noise_scale" in v and abs(float(v["noise_scale"]) - scale) < 1e-9:
            return v
    return None


def fmt3(t, nd=2):
    if t is None or t[0] is None:
        return "-"
    if all(isinstance(x, int) or (isinstance(x, float) and float(x).is_integer()) for x in t):
        return "/".join(str(int(x)) for x in t)
    return "/".join(("%." + str(nd) + "f") % x for x in t)


problems = []
merged = {}

say("PART VII MODEL WORK, ROUND 1: the two codes, their recounts, lane C's predictions")
say("Files: first\\result2_first.json, second\\result_second.json, recount_first\\recount_first.json,")
say("       recount_second\\recount_second.json, mirror\\predictions.json")
say("")

# ---------------------------------------------------------------- 1. driver against its recount
say("1. EACH DRIVER AGAINST ITS BLIND RECOUNT (chosen clock, read end, tuning, test rows at scale 1)")
for code, S, Q in (("first", S1, Q1), ("second", S2, Q2)):
    for n in NAMES:
        if n not in S or n not in Q:
            say("   %-6s %-7s missing in %s" % (code, n, "driver" if n not in S else "recount"))
            if n in ("QB0", "QB150", "QV150", "M50", "M220", "MC1", "MC2"):
                problems.append("%s %s missing" % (code, n))
            continue
        s, q = S[n], Q[n]
        diffs = []
        if abs(s["chosen_clock"] - q["chosen_clock"]) > 1e-9:
            diffs.append("chosen clock %s / %s" % (s["chosen_clock"], q["chosen_clock"]))
        cs, cq = clock_entry(s, s["chosen_clock"]), clock_entry(q, s["chosen_clock"])
        if cs is None or cq is None:
            diffs.append("no clock entry")
        else:
            for k in ("read_end", "size0", "size1", "angle_deg", "wave_unequal", "speed_noise_free", "rows_failed"):
                a, b = cs.get(k), cq.get(k)
                if a is None or b is None:
                    continue
                tol = 1e-6 * max(1.0, abs(a))
                if abs(a - b) > tol:
                    diffs.append("%s %.6g / %.6g" % (k, a, b))
            for k in ("margin", "F", "wrong_tuning", "wrong_noise_free"):
                a, b = three(cs.get(k)), three(cq.get(k))
                if a[0] is None or b[0] is None:
                    continue
                if any(abs(x - y) > 1e-6 * max(1.0, abs(x)) for x, y in zip(a, b)):
                    diffs.append("%s %s / %s" % (k, fmt3(a, 4), fmt3(b, 4)))
        for scale in (1.0, 0.5):
            ts, tq = test_entry(s, scale), test_entry(q, scale)
            if ts is None and tq is None:
                continue
            if ts is None or tq is None:
                diffs.append("test at scale %s only in %s" % (scale, "driver" if tq is None else "recount"))
                continue
            for k in ("wrong", "F"):
                a, b = three(ts.get(k)), three(tq.get(k))
                if a[0] is None or b[0] is None:
                    continue
                if any(abs(x - y) > 1e-6 * max(1.0, abs(x)) for x, y in zip(a, b)):
                    diffs.append("scale %s %s %s / %s" % (scale, k, fmt3(a, 4), fmt3(b, 4)))
            if ts.get("rows_failed", 0) != tq.get("rows_failed", 0):
                diffs.append("scale %s rows_failed %s / %s" % (scale, ts.get("rows_failed"), tq.get("rows_failed")))
        if s.get("works") != q.get("works"):
            diffs.append("works %s / %s" % (s.get("works"), q.get("works")))
        say("   %-6s %-7s %s" % (code, n, "equal" if not diffs else "DIFFERENT: " + "; ".join(diffs)))
        for d in diffs:
            # the pressure-kept wave/size definitions are the only expected differences
            problems.append("%s %s: %s" % (code, n, d))
say("")

# ---------------------------------------------------------------- 2. the two codes side by side
say("2. THE TWO CODES SIDE BY SIDE (first ; second)")
say("   set      clock          read end        wave unequal      tuning F (smaller)   test x1 wrong S/C/O      test F S/C/O (x1)                 works")
for n in NAMES:
    if n not in S1 or n not in S2:
        continue
    a, b = S1[n], S2[n]
    ca, cb = clock_entry(a, a["chosen_clock"]), clock_entry(b, b["chosen_clock"])
    ta, tb = test_entry(a, 1.0), test_entry(b, 1.0)
    Fa, Fb = three(ta["F"]), three(tb["F"])
    tFa, tFb = three(ca["F"]), three(cb["F"])
    wa, wb = three(ta["wrong"]), three(tb["wrong"])
    row = {
        "clock": [a["chosen_clock"], b["chosen_clock"]],
        "read_end": [ca["read_end"], cb["read_end"]],
        "wave_unequal": [ca["wave_unequal"], cb["wave_unequal"]],
        "size0": [ca["size0"], cb["size0"]], "size1": [ca["size1"], cb["size1"]],
        "angle_deg": [ca["angle_deg"], cb["angle_deg"]],
        "tuning_F": [list(tFa), list(tFb)],
        "test_wrong_x1": [list(wa), list(wb)],
        "test_F_x1": [list(Fa), list(Fb)],
        "rows_failed_x1": [ta.get("rows_failed"), tb.get("rows_failed")],
        "speed_noise_free": [ca.get("speed_noise_free"), cb.get("speed_noise_free")],
        "works": [a.get("works"), b.get("works")],
    }
    for scale, key in ((2.0, "x2"), (0.5, "x05")):
        ua, ub = test_entry(a, scale), test_entry(b, scale)
        row["test_wrong_" + key] = [list(three(ua["wrong"])) if ua else None, list(three(ub["wrong"])) if ub else None]
        row["rows_failed_" + key] = [ua.get("rows_failed") if ua else None, ub.get("rows_failed") if ub else None]
        row["slots_" + key] = [ua.get("slots") if ua else None, ub.get("slots") if ub else None]
        row["test_F_" + key] = [list(three(ua["F"])) if ua and ua.get("F") else None, list(three(ub["F"])) if ub and ub.get("F") else None]
    merged[n] = row
    say("   %-7s  %.3f ; %.3f  %.3f ; %.3f  %.4f ; %.4f   %5.2f ; %5.2f        %-10s ; %-10s  %-15s ; %-15s  %s ; %s" % (
        n, a["chosen_clock"], b["chosen_clock"], ca["read_end"], cb["read_end"],
        ca["wave_unequal"], cb["wave_unequal"], min(tFa[:2]), min(tFb[:2]),
        fmt3(wa), fmt3(wb), fmt3(Fa), fmt3(Fb), a.get("works"), b.get("works")))
    if a.get("works") != b.get("works"):
        problems.append("works differs between the codes in %s" % n)
say("")
say("   Ratios second/first: wave for unequal bits and the smaller F of SUM and CARRY in the test rows")
for n in NAMES:
    if n not in merged:
        continue
    r = merged[n]
    w = r["wave_unequal"][1] / r["wave_unequal"][0]
    f1 = min(r["test_F_x1"][0][:2])
    f2 = min(r["test_F_x1"][1][:2])
    same_clock = abs(r["clock"][0] - r["clock"][1]) < 1e-9
    say("   %-7s wave %.3f   F %.3f   %s" % (n, w, f2 / f1, "" if same_clock else "(different clocks: %.3f ; %.3f)" % tuple(r["clock"])))
say("")

# clocks tried in both codes: which were admissible, and the same-clock comparison
say("   Every clock that both codes ran: wave for unequal bits, smaller tuning F, admissible (first ; second)")
for n in NAMES:
    if n not in S1 or n not in S2:
        continue
    a, b = S1[n], S2[n]
    for ca in a["clocks"]:
        cb = clock_entry(b, ca["clock"])
        if cb is None:
            say("   %-7s %.3f only in the first code" % (n, ca["clock"]))
            continue
        fa, fb = three(ca.get("F")), three(cb.get("F"))
        sa = min(fa[:2]) if fa[0] is not None else float("nan")
        sb = min(fb[:2]) if fb[0] is not None else float("nan")
        say("   %-7s %.3f  wave %.4f ; %.4f   F %6.2f ; %6.2f   speed without noise %.3f ; %.3f   failed rows %s ; %s   admissible %s ; %s" % (
            n, ca["clock"], ca["wave_unequal"], cb["wave_unequal"], sa, sb,
            ca.get("speed_noise_free", float("nan")), cb.get("speed_noise_free", float("nan")),
            ca.get("rows_failed"), cb.get("rows_failed"), ca.get("admissible"), cb.get("admissible")))
    for cb in b["clocks"]:
        if clock_entry(a, cb["clock"]) is None:
            say("   %-7s %.3f only in the second code" % (n, cb["clock"]))
say("")

# ---------------------------------------------------------------- 3. noise scales 2 and 0.5
say("3. TEST ROWS AT TWICE AND AT HALF THE THERMAL NOISE (driver's own way of counting; first ; second)")
for n in NAMES:
    if n not in merged:
        continue
    r = merged[n]
    for key, label in (("x2", "x 2  "), ("x05", "x 0.5")):
        wa, wb = r["test_wrong_" + key]
        if wa is None and wb is None:
            continue
        say("   %-7s %s wrong %-12s ; %-12s  failed rows %s ; %s  slots %s ; %s" % (
            n, label, fmt3(tuple(wa)) if wa else "-", fmt3(tuple(wb)) if wb else "-",
            r["rows_failed_" + key][0], r["rows_failed_" + key][1], r["slots_" + key][0], r["slots_" + key][1]))
say("")

# ---------------------------------------------------------------- 4. lane C's predictions
say("4. LANE C'S PREDICTIONS (one program, stored 20:24:17 before it knew a count) AGAINST THE TWO CODES")
PS = {s["name"]: s for s in PR["sets"]}
for n in NAMES:
    if n not in PS or n not in merged:
        continue
    p = PS[n]
    at = p.get("at_the_chosen_clock", {})
    keys = sorted(at.keys())
    say("   %-7s expected clock %s, read end %s, works %s" % (n, p.get("expected_choice"), p.get("expected_read_end"), p.get("expected_works")))
    say("           counted: clocks %.3f ; %.3f   wrong %s ; %s   F %s ; %s" % (
        merged[n]["clock"][0], merged[n]["clock"][1], fmt3(tuple(merged[n]["test_wrong_x1"][0])), fmt3(tuple(merged[n]["test_wrong_x1"][1])),
        fmt3(tuple(merged[n]["test_F_x1"][0])), fmt3(tuple(merged[n]["test_F_x1"][1]))))
    for k in keys:
        v = at[k]
        if isinstance(v, (int, float, str)) or v is None:
            say("           predicted %-34s %s" % (k, v))
        elif isinstance(v, dict) and len(v) <= 6:
            say("           predicted %-34s %s" % (k, json.dumps(v)))
    # predicted numbers at each code's own clock
    for c in p.get("clocks", []):
        for code, i in (("first", 0), ("second", 1)):
            if abs(c.get("clock", -1) - merged[n]["clock"][i]) < 1e-9:
                short = {k: v for k, v in c.items() if isinstance(v, (int, float)) and k != "clock"}
                say("           at the %s code's clock %.3f lane C has: %s" % (code, c["clock"], ", ".join("%s %.4g" % kv for kv in list(short.items())[:14])))
say("")

say("Problems between a driver and its recount, or a different verdict between the codes: %d" % len(problems))
for p in problems:
    say("   - " + p)

with open(os.path.join(HERE, "merge.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(OUT) + "\n")
with open(os.path.join(HERE, "merge.json"), "w", encoding="utf-8") as f:
    json.dump({"sets": merged, "problems": problems}, f, indent=1)
