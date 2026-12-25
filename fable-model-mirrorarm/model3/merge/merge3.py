# Round 3: my own comparison (the orchestrating session's): the two codes side by side, each driver against
# its blind recount, and the design program's stored predictions.  Reads only; writes merge3.txt and merge3.json
# beside this file.  Run:  python -B -X utf8 merge3.py
import json, os, sys, time

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_T = os.path.join(B, "merge", "merge3.txt")
OUT_J = os.path.join(B, "merge", "merge3.json")
FILES = {
    "first": os.path.join(B, "first", "c2_result3_first.json"),
    "second": os.path.join(B, "second", "c2_result3_second.json"),
    "recount_first": os.path.join(B, "recount_first", "recount3_first.json"),
    "recount_second": os.path.join(B, "recount_second", "recount3_second.json"),
    "predictions": os.path.join(B, "design", "predictions3.json"),
}
lines = []
problems = []


def out(s=""):
    lines.append(s)


def load(p):
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def norm(name):
    n = str(name).replace(",", "").replace(":", "").strip()
    if " at " in n:
        n = n.split(" at ")[0].strip()
    if n.startswith("C0"):
        return "C0-85" if "85" in n else "C0-40"
    return n


def fmin(v):
    if isinstance(v, (list, tuple)) and v:
        v = [x for x in v if isinstance(x, (int, float))]
        return min(v) if v else None
    if isinstance(v, dict) and v:
        v = [x for x in v.values() if isinstance(x, (int, float))]
        return min(v) if v else None
    return v if isinstance(v, (int, float)) else None


def f2(x, n=2):
    return "-" if x is None else ("%." + str(n) + "f") % x


def tkey(t):
    kind = str(t.get("kind"))
    if kind.startswith("round 2") or kind.startswith("part_VI"):  # C0 is read on round 2's stored test rows; the four files name that kind differently
        kind = "random"
    return (kind, t.get("noise_scale"), t.get("s_stage"), t.get("variant") or "")


INT_KEYS = ["slots_planned", "slots_read", "rows_lost", "slots_lost", "wrong_level", "updates", "wrong_updates",
            "sum_bits", "wrong_sum_bits", "carries_written", "carries_decided", "wrong_carries", "words", "wrong_words",
            "wrong_AND", "wrong_OR", "rows_with_an_error"]


def counts(t):
    c = {}
    for k in INT_KEYS:
        if k in t and t[k] is not None:
            c[k] = t[k]
    w = t.get("wrong")
    if isinstance(w, dict):
        for k, v in w.items():
            c["wrong." + k] = v
    fs = t.get("first_slots_after_a_change")
    if isinstance(fs, dict):
        for k, v in fs.items():
            c["first_slots." + k] = v
    ri = t.get("reads_against_ideal_sequence")
    if isinstance(ri, dict):
        for k, v in ri.items():
            c["ideal_sequence." + k] = v
    return c


def wrong_total(c):
    return sum(v for k, v in c.items() if (k.startswith("wrong") or k in ("first_slots.wrong", "ideal_sequence.wrong")) and isinstance(v, (int, float)))


D = {k: load(p) for k, p in FILES.items()}
out("Round 3: the two codes, the blind recounts and the design program's predictions (merge3.py)")
out("made " + time.strftime("%Y-%m-%d %H:%M:%S"))
for k, p in FILES.items():
    d = D[k]
    out("  %-15s %s  %s" % (k, "found, made " + str(d.get("time")) if isinstance(d, dict) else "NOT THERE", p))
out()


def sets_of(d):
    r = {}
    if not isinstance(d, dict):
        return r
    for s in d.get("sets", []) or []:
        r[norm(s.get("name"))] = s
    return r


SETS = {k: sets_of(D[k]) for k in ("first", "second", "recount_first", "recount_second")}
names = list(SETS["first"].keys())
for n in SETS["second"]:
    if n not in names:
        names.append(n)
out("set names: first %s" % list(SETS["first"].keys()))
out("           second %s" % list(SETS["second"].keys()))
for rc in ("recount_first", "recount_second"):
    if D[rc] is not None:
        out("           %s %s" % (rc, list(SETS[rc].keys())))
out()

# ---- 1. sets: tuning numbers
out("1. Tuning (noise-free and tuning rows), first ; second")
out("%-12s | clock           | smallest margin   | F tuning        | speed           | density         | works" % "set")
J = {"sets": {}, "tests": {}, "analogue": {}}
for n in names:
    a, b = SETS["first"].get(n), SETS["second"].get(n)

    def g(s, k):
        if s is None:
            return None
        v = s.get(k)
        if k == "smallest_margin" and v is None:
            v = fmin(s.get("margins"))
        if k == "clock" and v is None:
            v = s.get("nominal_clock")
        return v
    row = {}
    for k in ("clock", "smallest_margin", "F_min", "speed_noise_free", "density_min_noise_free", "works", "wrong_noise_free", "wrong_tuning", "rows_lost_tuning"):
        row[k] = [g(a, k), g(b, k)]
    J["sets"][n] = row

    def pair(k, nd=4):
        x, y = row[k]
        return "%7s ; %-7s" % (f2(fmin(x), nd) if not isinstance(x, bool) else x, f2(fmin(y), nd) if not isinstance(y, bool) else y)
    out("%-12s | %s | %s | %s | %s | %s | %s ; %s" % (n, pair("clock", 3), pair("smallest_margin"), pair("F_min", 2), pair("speed_noise_free"), pair("density_min_noise_free"), row["works"][0], row["works"][1]))
    for k in ("wrong_noise_free", "wrong_tuning", "rows_lost_tuning"):
        for who, v in zip(("first", "second"), row[k]):
            tot = sum(v.values()) if isinstance(v, dict) else v
            if tot not in (0, None):
                problems.append("%s %s: %s = %s" % (who, n, k, v))
    if a is not None and b is not None:
        ma, mb = fmin(row["smallest_margin"][0]), fmin(row["smallest_margin"][1])
        if ma and mb and abs(ma / mb - 1) > 0.03:
            problems.append("%s: smallest margins differ by %.1f %%" % (n, 100 * (ma / mb - 1)))
        if row["works"][0] != row["works"][1]:
            problems.append("%s: works differs: %s ; %s" % (n, row["works"][0], row["works"][1]))
out()

# ---- 2. tests
out("2. Test rows: per set and kind, (slots read, rows lost, wrong in all, smallest F) first ; second")
tot = {"first": {}, "second": {}}
for n in names:
    ta = {tkey(t): t for t in (SETS["first"].get(n) or {}).get("tests", [])}
    tb = {tkey(t): t for t in (SETS["second"].get(n) or {}).get("tests", [])}
    keys = list(ta.keys()) + [k for k in tb if k not in ta]
    for k in keys:
        cells = []
        for who, tt in (("first", ta), ("second", tb)):
            t = tt.get(k)
            if t is None:
                cells.append("not run")
                continue
            c = counts(t)
            w = wrong_total(c)
            sc = k[1]
            agg = tot[who].setdefault(sc, {"slots": 0, "lost": 0, "wrong": 0, "tests": 0})
            agg["slots"] += c.get("slots_read", 0) or 0
            agg["lost"] += c.get("rows_lost", 0) or 0
            agg["wrong"] += w
            agg["tests"] += 1
            extra = ""
            for kk, lab in (("updates", "upd"), ("sum_bits", "sum"), ("carries_decided", "car"), ("words", "words")):
                if kk in c:
                    extra += " %s %s" % (lab, c[kk])
            cells.append("%5s read, %s lost, %s wrong, F %s%s" % (c.get("slots_read"), c.get("rows_lost"), w, f2(fmin(t.get("F")), 1), extra))
            if w != 0 or (c.get("rows_lost") or 0) != 0:
                problems.append("%s %s %s: wrong %s, rows lost %s" % (who, n, k, w, c.get("rows_lost")))
        out("   %-10s %-15s x%s st %-4s %-10s | %s ; %s" % (n, k[0], k[1], k[2], k[3], cells[0], cells[1]))
        J["tests"]["|".join([n] + [str(x) for x in k])] = cells
out()
out("   totals over all test entries (slots read, rows lost, wrong): ")
for who in ("first", "second"):
    for sc in sorted(tot[who], key=lambda x: str(x)):
        a = tot[who][sc]
        out("      %-6s noise scale %s: %d entries, %d slots, %d rows lost, %d wrong" % (who, sc, a["tests"], a["slots"], a["lost"], a["wrong"]))
out()

# ---- 3. each driver against its recount
out("3. Each driver against its blind recount (every count; F and margins to 1e-6)")
for who, rc in (("first", "recount_first"), ("second", "recount_second")):
    if D[rc] is None:
        out("   %s: recount file not there yet" % who)
        continue
    nd = ns = nt = 0
    diffs = []
    for n in SETS[who]:
        s, r = SETS[who][n], SETS[rc].get(n)
        if r is None:
            diffs.append("%s: not in the recount" % n)
            continue
        ns += 1
        for k in ("F_min", "smallest_margin", "works"):
            x, y = s.get(k), r.get(k)
            if k == "smallest_margin":
                x = fmin(s.get("margins")) if x is None else x
                y = fmin(r.get("margins")) if y is None else y
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
                if abs(x - y) > 1e-6 * max(1.0, abs(x)):
                    diffs.append("%s %s: %s ; %s" % (n, k, x, y))
            elif x != y and y is not None:
                diffs.append("%s %s: %s ; %s" % (n, k, x, y))
        ts = {tkey(t): t for t in s.get("tests", [])}
        tr = {tkey(t): t for t in r.get("tests", [])}
        for k, t in ts.items():
            u = tr.get(k)
            if u is None:
                diffs.append("%s %s: test not in the recount" % (n, k))
                continue
            nt += 1
            c1, c2 = counts(t), counts(u)
            for kk in sorted(set(c1) | set(c2)):
                if kk in c1 and kk in c2 and c1[kk] != c2[kk]:
                    diffs.append("%s %s %s: %s ; %s" % (n, k, kk, c1[kk], c2[kk]))
                    nd += 1
            x, y = fmin(t.get("F")), fmin(u.get("F"))
            if x is not None and y is not None and abs(x - y) > 1e-6 * max(1.0, abs(x)):
                diffs.append("%s %s F: %s ; %s" % (n, k, x, y))
        for k in tr:
            if k not in ts:
                diffs.append("%s %s: only in the recount" % (n, k))
    out("   %s: %d sets and %d test entries compared, %d lines differ" % (who, ns, nt, len(diffs)))
    for dline in diffs[:40]:
        out("      ! " + dline)
    J["recount_" + who] = {"sets": ns, "tests": nt, "differences": diffs}
    if diffs:
        problems.append("%s against its recount: %d lines differ" % (who, len(diffs)))
out()

# ---- 4. analogue
out("4. The analogue unit (first ; second%s)" % (" ; recount of the first" if D["recount_first"] else ""))
AN = {k: (D[k] or {}).get("analogue") or {} for k in ("first", "second", "recount_first", "recount_second")}
whos = [w for w in ("first", "second", "recount_first", "recount_second") if AN[w]]


def idx(lst, keyf):
    r = {}
    for e in lst or []:
        r.setdefault(keyf(e), e)
    return r


out("   Q1, comparator: width and shift of u - x (per friction time and noise scale)")
q1 = {w: idx(AN[w].get("Q1"), lambda e: (e.get("friction_ps"), e.get("noise_scale"))) for w in whos}
for k in sorted(set().union(*[set(q1[w]) for w in whos]) if whos else [], key=lambda x: (str(x[0]), str(x[1]))):
    cells = []
    for w in whos:
        e = q1[w].get(k)
        cells.append("-" if e is None else "width %s shift %s reads %s" % (f2(e.get("width_std_u_minus_x"), 4), f2(e.get("shift_mean_u_minus_x"), 4), e.get("reads")))
    out("      %s ps, noise x%s: %s" % (k[0], k[1], " ; ".join(cells)))
    J["analogue"]["Q1|%s|%s" % k] = cells
out("   Q2, sign of the weighted sum: wrong signs of reads (near zero | others)")
q2 = {w: idx(AN[w].get("Q2"), lambda e: (e.get("friction_ps"), e.get("w"), e.get("sign_B"), e.get("variant"), e.get("noise_scale"))) for w in whos}
agg = {}
for w in whos:
    for k, e in q2[w].items():
        kk = (k[0], k[3], k[4])
        a = agg.setdefault(kk, {}).setdefault(w, {"reads": 0, "wrong": 0, "nz_reads": 0, "nz_wrong": 0})
        a["reads"] += e.get("reads") or 0
        a["wrong"] += (e.get("reads") or 0) - (e.get("right") or 0)
        nz = e.get("near_zero") or {}
        a["nz_reads"] += nz.get("reads") or 0
        a["nz_wrong"] += (nz.get("reads") or 0) - (nz.get("right") or 0)
for kk in sorted(agg, key=lambda x: (str(x[0]), str(x[1]), str(x[2]))):
    cells = []
    for w in whos:
        a = agg[kk].get(w)
        cells.append("-" if a is None else "%d of %d (%d of %d | %d of %d)" % (a["wrong"], a["reads"], a["nz_wrong"], a["nz_reads"], a["wrong"] - a["nz_wrong"], a["reads"] - a["nz_reads"]))
    out("      %s ps, %-11s noise x%s: %s" % (kk[0], kk[1], kk[2], " ; ".join(cells)))
    J["analogue"]["Q2|%s|%s|%s" % kk] = cells
out("   Q3, 2-bit ladder: wrong symbols of reads (first 8 reads per point in brackets)")
q3 = {w: idx(AN[w].get("Q3"), lambda e: (e.get("friction_ps"), e.get("arm"), e.get("grid"), e.get("w"), e.get("variant"), e.get("noise_scale"))) for w in whos}
allk = sorted(set().union(*[set(q3[w]) for w in whos]) if whos else [], key=lambda x: tuple(str(y) for y in x))
for k in allk:
    cells = []
    vals = []
    for w in whos:
        e = q3[w].get(k)
        if e is None:
            cells.append("-")
            continue
        f8 = e.get("first_8_per_point") or {}
        cells.append("%s of %s%s" % (e.get("wrong"), e.get("reads"), (" (%s of %s)" % (f8.get("wrong"), f8.get("reads"))) if f8 else ""))
        vals.append((w, e.get("wrong"), e.get("reads")))
    out("      %s ps %-5s %-3s w %-4s %-11s x%s: %s" % (k[0], k[1], k[2], k[3], k[4], k[5], " ; ".join(cells)))
    J["analogue"]["Q3|" + "|".join(str(x) for x in k)] = cells
    d = dict((w, (wr, rd)) for w, wr, rd in vals)
    for who, rc in (("first", "recount_first"), ("second", "recount_second")):
        if who in d and rc in d and d[who] != d[rc]:
            problems.append("Q3 %s: %s %s against its recount %s" % (k, who, d[who], d[rc]))
for who, rc in (("first", "recount_first"), ("second", "recount_second")):
    if rc in whos:
        nd = 0
        for k, a in agg.items():
            if who in a and rc in a and (a[who]["wrong"], a[who]["reads"]) != (a[rc]["wrong"], a[rc]["reads"]):
                nd += 1
                problems.append("Q2 %s: %s %s against its recount %s" % (k, who, a[who], a[rc]))
        out("   %s against its recount: Q2 groups that differ: %d" % (who, nd))
out()

# ---- 5. predictions (structure printed, then matched where the names fit)
P = D["predictions"]
out("5. The design program's predictions (stored before the codes ran)")
if isinstance(P, dict):
    out("   top keys: %s" % list(P.keys())[:30])
    out("   stored_before: %s" % json.dumps(P.get("stored_before"))[:300])
    ps = P.get("sets")
    out("   %-8s | smallest margin: predicted, first ; second | F at noise x1: predicted, tuning first ; second, test first ; second | F at noise x2: predicted, test first ; second | other keys" % "set")
    J["predictions"] = {}
    for s in (ps if isinstance(ps, list) else []):
        n = norm(s.get("name"))
        a, b = SETS["first"].get(n), SETS["second"].get(n)

        def sm(x):
            if x is None:
                return None
            v = x.get("smallest_margin")
            return fmin(x.get("margins")) if v is None else v

        def tf(x, sc):
            if x is None:
                return None
            v = [fmin(t.get("F")) for t in x.get("tests", []) if t.get("noise_scale") == sc and fmin(t.get("F")) is not None]
            return min(v) if v else None
        rest = [k for k in s.keys() if k not in ("name", "arm", "friction_ps", "clock", "arms", "outputs", "read_end", "F_min_at_the_other_read_ends_scale_1", "theta_deg", "thresholds", "margins", "spread", "F", "F_min", "spread_scale_2", "F_min_scale_2")]
        extra = {k: s[k] for k in rest if not isinstance(s[k], (list, dict)) or len(json.dumps(s[k])) < 120}
        out(("   %-8s | %s, %s ; %s | %s, %s ; %s, %s ; %s | %s, %s ; %s | %s" % (
            n, f2(sm(s), 4), f2(sm(a), 4), f2(sm(b), 4),
            f2(fmin(s.get("F_min")), 1), f2(fmin((a or {}).get("F_min")), 1), f2(fmin((b or {}).get("F_min")), 1), f2(tf(a, 1), 1), f2(tf(b, 1), 1),
            f2(fmin(s.get("F_min_scale_2")), 1), f2(tf(a, 2), 1), f2(tf(b, 2), 1), json.dumps(extra)))[:520])
        J["predictions"][n] = {"margin": [sm(s), sm(a), sm(b)], "F1": [fmin(s.get("F_min")), tf(a, 1), tf(b, 1)], "F2": [fmin(s.get("F_min_scale_2")), tf(a, 2), tf(b, 2)]}
        for who, x in (("first", a), ("second", b)):
            if x is not None and sm(s) and sm(x) and abs(sm(x) / sm(s) - 1) > 0.05:
                problems.append("prediction %s: margin of the %s code %.1f %% off" % (n, who, 100 * (sm(x) / sm(s) - 1)))
    pa = P.get("analogue")
    if isinstance(pa, dict):
        out("   analogue predictions, keys: %s" % list(pa.keys()))
        for k, v in pa.items():
            if isinstance(v, list):
                out("     %s: %d entries" % (k, len(v)))
                for e in v[:60]:
                    if isinstance(e, dict):
                        out(("        " + json.dumps({kk: vv for kk, vv in e.items() if not isinstance(vv, (list, dict)) or len(json.dumps(vv)) < 100}))[:330])
            else:
                out(("     %s: %s" % (k, json.dumps(v)))[:330])
out()
out("6. Problems found by this script: %d" % len(problems))
for p in problems:
    out("   ! " + p)
with open(OUT_T, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
J["problems"] = problems
J["made"] = time.strftime("%Y-%m-%d %H:%M:%S")
with open(OUT_J, "w", encoding="utf-8", newline="\n") as f:
    json.dump(J, f, indent=1)
print("\n".join(lines))
