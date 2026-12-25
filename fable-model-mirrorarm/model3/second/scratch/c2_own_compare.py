# -*- coding: utf-8 -*-
"""Every line of the third count (logs\\c2_own_check.txt, made by c2_own_check.py from the raw rows) against c2_result3_second.json, by program.   -> logs\\c2_own_compare.txt
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import json, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = json.load(open(os.path.join(HERE, "c2_result3_second.json"), encoding="utf-8")); A = R["analogue"]; S = {s["name"]: s for s in R["sets"]}; OUT = []; bad = 0; seen = set(); cur = None
FR = {"85": 0.85, "40": 0.40}
for l in open(os.path.join(HERE, "logs", "c2_own_check.txt"), encoding="utf-8-sig").read().splitlines():
    m = re.match(r"(Q2|Q3|Q3G|Q3S)-(85|40)\s+w (\S+) ([+-]1) (\w+)\s+scale (\d): (.*)", l)
    if m:
        kind, f, w, sB, v, sc, t = m[1], FR[m[2]], float(m[3]), int(m[4]), m[5], int(m[6]), m[7]; n = [int(x) for x in re.findall(r"(\d+) of (\d+)", t)[0]]
        if kind == "Q2":
            x = [q for q in A["Q2"] if (q["friction_ps"], q["w"], q["sign_B"], q["variant"], q["noise_scale"]) == (f, w, sB, v, sc)][0]; p = [int(a) for y in re.findall(r"(\d+) of (\d+)", t)[:3] for a in y]; q = [x["reads"] - x["right"], x["reads"], x["near_zero"]["reads"] - x["near_zero"]["right"], x["near_zero"]["reads"], x["others"]["reads"] - x["others"]["right"], x["others"]["reads"]]; y = re.search(r"miss (\S+);", t)[1]; b = x["largest_abs_y_of_a_miss"]; ok = p == q and (y == "-") == (b is None) and (b is None or abs(float(y) - b) < 6e-5)
        else:
            x = [q for q in A["Q3"] if (q["friction_ps"], q["w"], q["grid"], q["arm"], q["variant"], q["noise_scale"]) == (f, w, "9x9" if kind == "Q3G" else "5x5", "A85S" if kind == "Q3S" else "A85", v, sc)][0]; e = [int(a) for a in re.search(r"first 8 per point: (\d+) of (\d+)", t).groups()]; pts = sorted(tuple(float(a) for a in z) for z in re.findall(r"\((-?[\d.]+), (-?[\d.]+)\)", re.search(r"points with a miss: (\[.*?\])", t)[1])); ok = n == [x["wrong"], x["reads"]] and e == [x["first_8_per_point"]["wrong"], x["first_8_per_point"]["reads"]] and pts == sorted((z["x_A"], z["x_B"]) for z in x["misses"])
        seen.add((kind, f, w, sB, v, sc)); bad += not ok; OUT.append("%-4s %s" % ("ok" if ok else "BAD", l[:110])); continue
    m = re.match(r"(ACC|SER)-(85|40): axis (\S+), thresholds \[(.*?)\], margins \[(.*?)\], spread (\S+), smallest F (\S+)", l)
    if m:
        cur = S[m[1] + "-" + m[2]]; g = lambda a: [float(z) for z in a.split()]; ok = abs(float(m[3]) - cur["theta_deg"]) < 1e-9 and all(abs(a - b) < 6e-5 for a, b in zip(g(m[4]) + g(m[5]), cur["thresholds"] + cur["margins"])) and abs(float(m[6]) - cur["spread"]) < 6e-6 and abs(float(m[7]) - cur["F_min"]) < 6e-3; bad += not ok; OUT.append("%-4s %s" % ("ok" if ok else "BAD", l[:110])); continue
    m = re.match(r"\s+(\w+)\s+scale (\d) s_stage (\d): (.*)", l)
    if m:
        k = (m[1], int(m[2]), int(m[3])); L = [t for t in cur["tests"] + cur["noise_free_loop_rows"] if (t["kind"], t["noise_scale"], t["s_stage"]) == k]; x = L[0]; n = [int(a) for y in re.findall(r"(\d+) of (\d+)", m[4]) for a in y]; lost = int(re.search(r"lost rows (\d+)", m[4])[1])
        if cur["name"].startswith("ACC"):
            ideal = int(re.search(r"ideal sequence (\d+)", m[4])[1]); ok = n[:2] == [x["wrong_updates"], x["updates"]] and ideal == x["reads_against_ideal_sequence"]["wrong"]
        else:
            ok = n[:6] == [x["wrong_sum_bits"], x["sum_bits"], x["wrong_carries"], x["carries_decided"], x["wrong_words"], x["words"]]
        ok = ok and "decisions: True" in m[4] and lost == x["rows_lost"]; seen.add((cur["name"],) + k); bad += not ok; OUT.append("%-4s %s %s" % ("ok" if ok else "BAD", cur["name"], l.strip()[:110])); continue
    bad += 1; OUT.append("NOT UNDERSTOOD " + l)
want = len(A["Q2"]) + len(A["Q3"]) + sum(len(S[n]["tests"]) for n in ("ACC-85", "ACC-40", "SER-85", "SER-40")); have = len([k for k in seen if not (k[0][:3] in ("ACC", "SER") and k[2] == 0)]); OUT.append("%d lines, %d do not agree; entries of the result file with rows (Q2, Q3, tests of ACC and SER): %d, compared: %d" % (len(OUT), bad, want, have)); print("\n".join(OUT[-3:])); open(os.path.join(HERE, "logs", "c2_own_compare.txt"), "w", encoding="utf-8").write("\n".join(OUT) + "\n"); raise SystemExit(1 if bad or want != have else 0)