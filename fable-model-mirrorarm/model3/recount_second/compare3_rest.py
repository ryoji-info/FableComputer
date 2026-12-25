# -*- coding: utf-8 -*-
"""Step 3, second part: the numbers that only the driver's result files have, made again from the rows with my reader; and the frozen files (choice_*, c2_choice_*, c2_cases, c2_tables) against my numbers and against the times of the rows."""
import glob, json, math, os, time

import numpy as np
from scipy.special import ndtr

import reader3 as R

ME = json.load(open(os.path.join(R.HERE, "recount3_second.json"), encoding="utf-8"))
P2 = json.load(open(os.path.join(R.SECOND, "c2_result3_second.json"), encoding="utf-8"))
AS = np.load(os.path.join(R.HERE, "part_analogue_slots.npz"))
LS = np.load(os.path.join(R.HERE, "part_ladder_slots.npz"))
mine = {s["name"]: s for s in ME["sets"]}
J = R.MAIN
out, n, bad = {}, {}, []


def same(group, a, b, where, tol=1e-9):
    """a driver, b mine"""
    n[group] = n.get(group, 0) + 1
    if isinstance(a, (bool, str)) or a is None or b is None or (isinstance(a, int) and isinstance(b, int)):
        if a != b:
            bad.append((group, where, a, b))
        return
    d = abs(a - b)
    out[group] = max(out.get(group, 0.0), d)
    if not d <= tol * max(1.0, abs(b)):
        bad.append((group, where, a, b))


# ---------------------------------------------------------------------------------------- outputs of a single arm, sizes, angle, admissible
for s in P2["sets"]:
    nm = s["name"]
    if nm[:2] in ("G3", "G7", "HS"):
        rows, _ = R.load("tune_%s_*.json" % nm)
        for c, clk in ([(s, s["clock"])] if nm[:2] != "HS" else [(q, q["clock"]) for q in s["clocks"]] + [(s, s["clock"])]):
            f = [r for r in rows if r["noise_scale"] == 0 and r["clock"] == clk]
            y, b = np.concatenate([r["y"][1:, J] for r in f]), np.concatenate([r["lam"][1:] for r in f])
            p0, p1 = y[b == 0].mean(), y[b == 1].mean()
            q = dict(y0=[p0.real, p0.imag], y1=[p1.real, p1.imag], size0=abs(p0), size1=abs(p1), angle_deg=math.degrees(np.angle(p1 * np.conj(p0))), difference=abs(p1 - p0), wave_unequal=abs(p1 - p0))
            src = c.get("single_arm_outputs", c)
            for k in q:
                if k in src:
                    for a, m in zip(src[k] if isinstance(src[k], list) else [src[k]], q[k] if isinstance(q[k], list) else [q[k]]):
                        same("sizes, angles, wave for unequal bits", a, float(m), (nm, clk, k))
            if "admissible" in c:
                m = next(x for x in mine[nm]["clocks"] if x["clock"] == clk)
                same("admissible (plan 2, rule 1.6)", c["admissible"], not any(m["wrong_noise_free"].values()) and m["speed_noise_free"] <= 0.36 and m["density_min_noise_free"] >= 0.45 and m["rows_lost_tuning"] == 0, (nm, clk))
    # loops: the spread that contains the stage's number
    if nm[:3] in ("ACC", "SER"):
        for t in s["tests"]:
            v, v0, add, L, lev, use = LS["%s|%s|%s|%s" % (nm, t["kind"], t["noise_scale"], t["s_stage"])]
            same("spread with the stage's number", t["spread_with_the_stage"], R.rms((v + add - v0)[use > 0]), (nm, t["kind"], t["noise_scale"], t["s_stage"]))
            same("spread with the stage's number", t["slots_in_spread"], int((use > 0).sum()), nm)
    if nm.startswith("G3"):
        for t in s["tests"]:
            if t["kind"].startswith("program"):
                same("first slots after a change, wrong level", t["first_slots_after_a_change"]["wrong_level"], 0 if mine[nm]["tests"] and next(x for x in mine[nm]["tests"] if (x["kind"], x["noise_scale"]) == (t["kind"], t["noise_scale"]))["wrong_level"] == 0 else -1, nm)

# ---------------------------------------------------------------------------------------- analogue: errors, per-point means, expected wrong
key = lambda q: (round(q[0], 6), round(q[1], 6))
A = P2["analogue"]
f = {0.85: "85", 0.4: "40"}
exp_wrong = {}
for name, L in (("Q2", A["Q2"]), ("Q3", A["Q3"])):
    free = {}
    for x in sorted(L, key=lambda x: x["noise_scale"]):
        if name == "Q2":
            d = AS["Q2|%s|%s|%d|%s|%d" % (f[x["friction_ps"]], x["w"], x["sign_B"], x["variant"], x["noise_scale"])]
            count = d[:, 8] == 0
        else:
            fam = {"5x5": "Q3", "9x9": "Q3G"}[x["grid"]] if x["arm"] == "A85" else "Q3S"
            d = AS["%s|%s|%s|%s|%d" % (fam, f[x["friction_ps"]], x["w"], x["variant"], x["noise_scale"])]
            count = np.ones(len(d), bool)
        y, u = d[:, 2], d[:, 3] / x["v_unit"]
        e = u - y
        w = (name, x["friction_ps"], x["w"], x.get("sign_B"), x.get("grid"), x.get("arm"), x["variant"], x["noise_scale"])
        ALL = np.ones(len(d), bool)
        same("errors in units of v_unit: mean, std, largest", x["std_error"], float(e.std()), w); same("errors in units of v_unit: mean, std, largest", x["largest_error"], float(np.abs(e).max()), w); same("errors in units of v_unit: mean, std, largest", x["mean_error"], float(e.mean()), w)
        same("reads planned", x["reads_planned"], len(d), w)
        a = (math.sqrt(x["w"]), math.sqrt(1 - x["w"]))
        same("T and G", x["T"], sum(a) / 3, w)
        P = {}
        for i, q in enumerate(d):
            P.setdefault(key(q), []).append(i)
        for p in x["per_point"]:
            i = P[round(p["x_A"], 6), round(p["x_B"], 6)]
            same("per point: number, mean, std", p["reads"], len(i), w); same("per point: number, mean, std", p["mean_read"], float(u[i].mean()), w); same("per point: number, mean, std", p["std_read"], float(u[i].std()), w)
        case = w[:-1]
        if x["noise_scale"] == 0:
            free[case] = {k: float(u[i].mean()) for k, i in P.items()}
        else:
            F = free[case]
            r = np.array([F[key(q)] for q in d])
            pts = np.array(sorted({key(q) for q in d[count]})) if name == "Q2" else None
            sel = ALL
            sg = R.rms((u - r)[sel])
            same("spread about the noise-free read", x["spread_about_the_noise_free_read"], sg, w)
            T = sum(a) / 3
            if name == "Q3":
                s0 = np.where(y < -T, 0, np.where(y > T, 2, 1))
                pw = np.where(s0 == 0, ndtr((r + T) / sg), np.where(s0 == 2, ndtr((T - r) / sg), ndtr((-T - r) / sg) + ndtr((r - T) / sg)))
            else:
                pw = np.where(y > 0, ndtr(-r / sg), ndtr(r / sg)) * count
            m = float(pw.sum())
            exp_wrong[w] = (m, x["wrong"] if name == "Q3" else x["reads"] - x["right"], sg)
            same("wrong reads expected from the noise-free read and the spread", x["wrong_expected_from_noise_free_read_and_spread"], m, w, 1e-7)
        if name == "Q3":
            same("nearest point to a threshold", x["nearest_point_to_a_threshold"], float(np.abs(np.abs(y) - sum(a) / 3).min()), w)
for x in A["Q1"]:
    d = AS["Q1|%s|%d" % (f[x["friction_ps"]], x["noise_scale"])]
    X, u, v = d[:, 0], d[:, 3], d[:, 4]
    same("Q1: largest |u - x|, reads on the wrong side, thresholds", x["largest_abs_u_minus_x"], float(np.abs(u - X).max()), "Q1")
    for t in x["thresholds"]:
        same("Q1: largest |u - x|, reads on the wrong side, thresholds", t["threshold"], x["v0"] + t["r"] * x["M"], "Q1")
        same("Q1: largest |u - x|, reads on the wrong side, thresholds", t["wrong_side"], int((((v > t["r"] * x["M"]) != (X > t["r"])) & (np.abs(X - t["r"]) > 1e-9)).sum()), ("Q1", x["friction_ps"], x["noise_scale"], t["r"]))
        same("Q1: largest |u - x|, reads on the wrong side, thresholds", t["reads_with_x_on_the_threshold"], int((np.abs(X - t["r"]) < 1e-9).sum()), "Q1")

# ---------------------------------------------------------------------------------------- frozen thresholds of the sets: numbers and times
stamp = lambda p: time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p)))
print("frozen files (time of the file on the disk) against the first row file that uses them")
rows_of = lambda pat: sorted(glob.glob(os.path.join(R.ROWS, pat)), key=os.path.getmtime)


def started(p):
    """earliest possible start of the batch in a row file: its finish minus the seconds of its runs on the card"""
    x = json.load(open(p, encoding="utf-8"))
    t = time.mktime(time.strptime(x["finished"], "%Y-%m-%d %H:%M:%S"))
    return t - sum(r["seconds"] for r in x["runs"]), t


for p in sorted(glob.glob(os.path.join(R.ROWS, "*choice_*.json"))):
    b = os.path.basename(p)
    nm = b.split("choice_")[1][:-5]
    x = json.load(open(p, encoding="utf-8"))
    m = mine[nm]
    flat = []

    def walk(a, w=""):
        if isinstance(a, dict):
            for k, v in a.items():
                walk(v, w + "." + k)
        elif isinstance(a, list):
            for i, v in enumerate(a):
                walk(v, w + "[%d]" % i)
        else:
            flat.append((w, a))
    walk(x)
    first = rows_of("test_%s_*.json" % nm) if not b.startswith("c2_") else rows_of("c2_loop_%s_*.json" % nm) + rows_of("c2_%s_*.json" % nm)
    s0, _ = started(first[0])
    print("  %-24s %s   first rows: %s, begun not before %s (finished %s)   frozen before: %s" % (b, stamp(p), os.path.basename(first[0]), time.strftime("%H:%M:%S", time.localtime(s0)), stamp(first[0]), os.path.getmtime(p) <= s0 + 1))
    d = dict(flat)
    th = [v for k, v in flat if "threshold" in k and "[" in k]
    print("      keys", list(x)[:30])
    C = {}

    def find(a):
        """every dictionary inside that has theta, thresholds and margins"""
        if isinstance(a, dict):
            if "thresholds" in a and "margins" in a and "theta_deg" in a:
                yield a
            for v in a.values():
                yield from find(v)
        elif isinstance(a, list):
            for v in a:
                yield from find(v)
    K = list(find(x))
    cand = [(m, "")] + [(c, "clock %.3f" % c["clock"]) for c in m.get("clocks", [])] + [(o, "read end %.3f" % o["read_end"]) for o in m["other_read_ends"]] + [(o, "clock %.3f read end %.3f" % (c["clock"], o["read_end"])) for c in m.get("clocks", []) for o in c["other_read_ends"]]
    # the rule of 1.1 with its thresholds at every clock and read end, made here from the rows (my frozen file has thresholds of that rule at 42.864 only)
    tr, _ = R.load(("c2_tune_%s_*.json" if b.startswith("c2_") else "tune_%s_*.json") % nm)
    rules = []
    for ck in sorted({r["clock"] for r in tr}):
        g = R.group_rows([r for r in tr if r["noise_scale"] == 0 and r["clock"] == ck], [a["name"] for a in m["arms"]])
        for j in range(3):
            q = R.rule_levels(np.concatenate([R.ladder_sum(k, j)[1:] for k in g]), np.concatenate([sum(np.array(r["lam"]) for r in k)[1:].astype(int) for k in g]), len(m["arms"]))
            if q:
                rules.append((dict(theta_deg=q["theta"], thresholds=q["c"], margins=q["m"]), "rule 1.1, clock %.3f, read end %.3f" % (ck, R.ENDS[j])))
    hit = 0
    for k in K:
        ok = [w for c, w in cand + rules if len(c.get("thresholds", [])) == len(k["thresholds"]) and c["theta_deg"] == k["theta_deg"] and np.allclose(c.get("thresholds", []), k["thresholds"], atol=1e-12) and np.allclose(c["margins"], k["margins"], atol=1e-12)]
        hit += bool(ok)
        if not ok:
            bad.append(("frozen thresholds", b, k["theta_deg"], k["thresholds"]))
    print("      sets of thresholds in it: %d, of these equal to one of mine: %d" % (len(K), hit))

# ---------------------------------------------------------------------------------------- frozen cases and tables of the analogue unit
C = json.load(open(os.path.join(R.SECOND, "c2_cases.json"), encoding="utf-8"))
print("c2_cases.json", stamp(os.path.join(R.SECOND, "c2_cases.json")), "SHA-256", R.sha(os.path.join(R.SECOND, "c2_cases.json")), "; in the result file:", A["cases"]["sha256"], A["cases"]["frozen_at"])
q3 = {(q["friction_ps"], q["arm"], q["w"], q["variant"]): q for q in ME["analogue"]["Q3"]}
q1 = {q["friction_ps"]: q for q in ME["analogue"]["Q1"]}
cases = C["cases"] if isinstance(C, dict) else C
for c in cases:
    if c["name"] == "Q1":
        m = q1[c["friction_ps"]]
        same("frozen cases", c["v0"], m["v0"], "Q1"); same("frozen cases", c["M"], m["M"], "Q1")
        for h, r in zip(c["thresholds"], (-2, -1, 0, 1, 2)):
            same("frozen cases", h, m["v0"] + r / 3 * m["M"], "Q1")
    else:
        m = q3[c["friction_ps"], c["arm_type"], c["w"], c["variant"]]
        for k in ("theta_deg", "v_unit", "v0", "T"):
            same("frozen cases", c[k], m[k], (c["friction_ps"], c["arm_type"], c["w"], c["sign_B"], c["variant"], k))
        for a, b in zip(c["thresholds"], m["thresholds"]):
            same("frozen cases", a, b, "thresholds")
        for a, b in zip(c["g"], m["g"] if c["variant"] == "corrected" else [1.0, 1.0]):
            same("frozen cases", a, b, "g")
print("   cases in it:", len(cases))
for t in ("c2_tables.json", "c2_tables_A85S.json"):
    p = os.path.join(R.SECOND, t)
    print(t, "file time", stamp(p), "SHA-256", R.sha(p), "; in the result file:", sorted({(x["file"], x["sha256"], x["frozen_at"]) for x in A["tables"] if x["file"] == t}))
fr = [os.path.basename(p) for p in rows_of("c2_Q*.json")][:3]
s0, s1 = started(os.path.join(R.ROWS, fr[0]))
print("first analogue row files:", fr, "; the first was begun not before", time.strftime("%H:%M:%S", time.localtime(s0)), "and finished", time.strftime("%H:%M:%S", time.localtime(s1)))
z0, z1 = started(os.path.join(R.ROWS, "c2_zero_01.json"))
print("c2_zero_01.json: begun not before", time.strftime("%H:%M:%S", time.localtime(z0)), "finished", time.strftime("%H:%M:%S", time.localtime(z1)))
for q in ("c2_table_A85_01.json", "c2_table_A85S_01.json"):
    print(q, "finished", time.strftime("%H:%M:%S", time.localtime(started(os.path.join(R.ROWS, q))[1])))

print("\ncompared, and largest difference:")
for k in n:
    print("  %-70s %6d  %s" % (k, n[k], "%.2e" % out[k] if k in out else "(no broken numbers)"))
print("differ:", len(bad))
for b in bad[:40]:
    print("  ", b)
print("\nwrong reads: counted, and expected from the noise-free read and the spread (my sum)")
for w, (m, c, sg) in exp_wrong.items():
    print("  %-75s counted %3d expected %7.2f  spread %.4f" % (" ".join(str(x) for x in w if x is not None), c, m, sg))
print(time.strftime("%Y-%m-%d %H:%M:%S"))
json.dump(dict(compared=n, largest=out, differ=[[str(x) for x in b] for b in bad], expected=[[list(map(str, w)), m, c, sg] for w, (m, c, sg) in exp_wrong.items()]), open(os.path.join(R.HERE, "compare3_rest.json"), "w", encoding="utf-8"), indent=1)
