# Step (4): the stored recount (recount8_second.json) against the driver's result8_second.json, number by number.
# Written after the recount was stored (09:59:51). Reads both files; writes compare8_second.json. No number of the recount is changed here.
import json, os, time
import rows_in as R

HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "recount8_second.json"), encoding="utf8"))
B = json.load(open(os.path.join(R.SEC, "result8_second.json"), encoding="utf8"))
TOL = 1e-9
stat = {}                 # section -> [whole numbers compared, real numbers compared, largest difference of a real number]
diff = []


def cmp(sec, tag, a, b, tol=TOL):
    s = stat.setdefault(sec, [0, 0, 0.0])
    if a is None or b is None:
        s[0] += 1
        if a is not b:
            diff.append(dict(section=sec, what=tag, recount=a, driver=b))
        return
    if isinstance(a, (list, tuple)):
        for i, (x, y) in enumerate(zip(a, b)):
            cmp(sec, "%s [%d]" % (tag, i), x, y, tol)
        if len(a) != len(b):
            diff.append(dict(section=sec, what=tag + " length", recount=len(a), driver=len(b)))
        return
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or (isinstance(a, int) and isinstance(b, int)):
        s[0] += 1
        if a != b:
            diff.append(dict(section=sec, what=tag, recount=a, driver=b))
        return
    s[1] += 1
    s[2] = max(s[2], abs(a - b))
    if abs(a - b) > tol:
        diff.append(dict(section=sec, what=tag, recount=a, driver=b, difference=a - b))


# ---------------------------------------------------------------- T0
for a, b in zip(A["T0"], B["T0"]):
    f = "T0 %.2f ps" % a["friction_ps"]
    for k in ("friction_ps", "clock", "step", "theta_deg", "rows", "rows_lost"):
        cmp("T0", f + " " + k, a[k], b[k])
    for x in ("PH", "PL", "NH", "NL"):
        cmp("T0", f + " a " + x, a["a"][x], b["a"][x])
    for x in "HL":
        cmp("T0", f + " zeros " + x, a["zeros"][x], b["zeros"][x]); cmp("T0", f + " mirror " + x, a["mirror"][x], b["mirror"][x])
    for c in ("on_off", "sign"):
        for k in ("largest_along", "largest_across", "rows"):
            cmp("T0", f + " histories %s %s" % (c, k), a["histories"][c][k], b["histories"][c][k])
    for g in ("g_plus", "g_minus"):
        for k in ("largest_along", "largest_across"):
            cmp("T0", f + " weight change %s %s" % (g, k), a["weight_change"][g][k], b["weight_change"][g][k])
    c, d = a["clock_sizes"], b["clock_sizes"]
    for k in ("g", "u", "w"):
        cmp("T0", f + " clock sizes " + k, c[k], d[k])
    cmp("T0", f + " changing, along", c["changing_largest_difference"], d["changing_largest_along"])
    cmp("T0", f + " changing, across", c["changing_largest_difference_across"], d["changing_largest_across"])
    k = "%.2f" % a["friction_ps"]
    cmp("T0", f + " g_1", c["g_1_from_g_of_u"], B["tables"]["clock_sizes"][k]["g_1"]); cmp("T0", f + " g_2", c["g_2_from_g_of_u"], B["tables"]["clock_sizes"][k]["g_2"])
    for i, j in zip(a["inner_only"], b["inner_only"]):
        for k in ("outer_level", "step_fraction", "angle_deg"):
            cmp("T0", f + " inner only %.1f %s" % (i["outer_level"], k), i[k], j[k])
        for x in "HL":
            cmp("T0", f + " inner only %.1f zeros %s" % (i["outer_level"], x), i["zeros"][x], j["zeros"][x])
    # speed and density: the driver leaves the rows with other levels (inner gate alone) out of the total
    rows = [r for pat in ("held", "history", "change", "size", "random") for r in R.raw_many("t0_%s_%s_*.json" % (pat, "85" if a["friction_ps"] == 0.85 else "40"))]
    cmp("T0", f + " speed, rows at the plan's levels", max(r["umax"] for r in rows), b["speed"]); cmp("T0", f + " density, rows at the plan's levels", min(r["density_min"] for r in rows), b["density_min"])
    inner = R.raw_many("t0_inner_%s_*.json" % ("85" if a["friction_ps"] == 0.85 else "40"))
    for j in b["inner_only"]:
        q = [r for r in inner if r["outer_level"] == j["outer_level"]]
        cmp("T0", f + " inner only %.1f speed" % j["outer_level"], max(r["umax"] for r in q), j["speed"]); cmp("T0", f + " inner only %.1f density" % j["outer_level"], min(r["density_min"] for r in q), j["density_min"])

# ---------------------------------------------------------------- sets
Bs = {s["name"]: s for s in B["sets"]}
As = {s["name"]: s for s in A["sets"]}
cmp("sets", "names of the sets", sorted(As), sorted(Bs))
ENG = {"processor": ("processor f4",), "card, single": ("card f4",), "card, double": ("card f8",), "both": ("mixed",)}
TK = ("noise_scale", "reads", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c", "lowest_right_plain", "lowest_right_parity", "rows_lost",
      "speed_with_noise", "density_min_with_noise", "reads_lost", "groups")
for n, a in As.items():
    b = Bs[n]
    sec = "set " + n
    for k in ("friction_ps", "clock", "size", "step", "theta_deg", "rows_lost"):
        cmp(sec, n + " " + k, a[k], b[k])
    twins = b.get("arm_rows_of_noise_free_twins", 0)
    cmp(sec, n + " arm_rows (with the noise-free twins)", a["arm_rows"], b["arm_rows"] + twins)
    if n.startswith("A8"):
        for k in ("speed_with_noise", "density_min_with_noise"):
            cmp(sec, n + " " + k, a[k], b[k])
        for q in b["per_K"]:
            p = [x for x in a["per_K"] if x["K"] == q["K"]][0]
            for k in ("reads", "rms_sum", "rms_e_noise_free", "rms_e_with_noise", "ratio_dB_noise_free", "ratio_dB_with_noise", "mean_e_noise_free", "mean_e_with_noise"):
                cmp(sec, "%s K %d %s" % (n, q["K"], k), p[k], q[k])
        continue
    if "a" in b:
        for x in ("PH", "PL", "NH", "NL"):
            cmp(sec, n + " a " + x, a["a"][x], b["a"][x])
    for x in "HL":
        cmp(sec, n + " zeros " + x, a["zeros"][x], b["zeros"][x])
    if n.startswith("R-OO") or n.startswith("R-SG") or n.startswith("S-SG"):
        cmp(sec, n + " largest_y_at_g_0", a["largest_y_at_g_0"], b["largest_y_at_g_0"])
    for k in ("speed_noise_free", "density_min_noise_free"):
        cmp(sec, n + " " + k, a[k], b[k])
    if n.startswith("B2"):
        cmp(sec, n + " unit", a["unit"], b["unit"]); cmp(sec, n + " g_1", a["g_1"], b["g_1"])
        if a["g_2"] is not None:
            cmp(sec, n + " g_2", a["g_2"], b["g_2"])
    cmp(sec, n + " values of K", [x["K"] for x in a["per_K"]], [x["K"] for x in b["per_K"]])
    for p, q in zip(a["per_K"], b["per_K"]):
        t = "%s K %d " % (n, p["K"])
        for k in ("tuning_reads", "spread", "F_plain", "F_parity", "works"):
            cmp(sec, t + k, p[k], q[k])
        nf = p.get("noise_free") or p.get("noise_free_twins")
        for k in ("reads", "wrong_plain", "wrong_parity", "largest_abs_v_minus_c"):
            cmp(sec, t + "noise free " + k, nf[k], q["noise_free"][k])
        cmp(sec, t + "number of tests", len(p["tests"]), len(q["tests"]))
        for u, v in zip(p["tests"], q["tests"]):
            for k in TK:
                cmp(sec, t + "scale %d %s" % (u["noise_scale"], k), u[k], v[k])
            for e, w in v.get("by_engine", {}).items():
                m = [u["by_engine"].get(x) for x in ENG[e]][0]
                if m is None:
                    diff.append(dict(section=sec, what=t + "engine " + e, recount=sorted(u["by_engine"]), driver=e))
                    continue
                for k in ("reads", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c"):
                    cmp(sec, t + "scale %d, %s, %s" % (u["noise_scale"], e, k), m[k], w[k])
        if n.startswith("B2"):
            w = [x for x in a["without_table"]["test1"] if x["K"] == p["K"]][0]; v = q["without_table"]
            cmp(sec, t + "without table, reads", w["reads"], v["reads"]); cmp(sec, t + "without table, wrong plain", w["wrong_plain"], v["wrong_noise_free_plain"])
            cmp(sec, t + "without table, wrong parity", w["wrong_parity"], v["wrong_noise_free_parity"])
            cmp(sec, t + "without table, largest error", w["largest_error_thirds"], v["largest_error_thirds"])

# ---------------------------------------------------------------- lists of wrong reads
def mine(name, per_K, K, scale):
    for p in per_K:
        if p["K"] == K:
            for t in p["tests"]:
                if t["noise_scale"] == scale:
                    w = t["wrong_reads"]
                    return w if isinstance(w, list) else w["first"]
    return []
lists = [(w["set"], w) for w in B["wrong_reads"]]
for s in B["sets"]:
    lists += [(s["name"], w) for w in s.get("wrong_reads", [])]
got = set()
for name, w in lists:
    sc = w.get("noise_scale", 1)
    m = [x for x in mine(name, As[name]["per_K"], w["K"], sc) if x["group"] == w["groups"][0] and x["first_cell"] == w["first_cell"] and x["slot"] == w["slot"]]
    if len(m) != 1:
        diff.append(dict(section="wrong reads", what="%s K %d scale %s groups %s slot %d" % (name, w["K"], sc, w["groups"], w["slot"]), recount=len(m), driver=1))
        continue
    got.add((name, w["K"], sc, m[0]["group"], m[0]["first_cell"], m[0]["slot"]))
    cmp("wrong reads", "%s K %d v" % (name, w["K"]), m[0]["v"], w["v"], 1e-6); cmp("wrong reads", "count", int(m[0]["c"]), int(w["count"])); cmp("wrong reads", "nonzero", m[0]["n"], w["nonzero"])
all_mine = set()
for n, a in As.items():
    if n.startswith("A8"):
        continue
    for p in a["per_K"]:
        for t in p["tests"]:
            w = t["wrong_reads"]
            for x in (w if isinstance(w, list) else w["first"]):
                all_mine.add((n, p["K"], t["noise_scale"], x["group"], x["first_cell"], x["slot"]))
print("wrong reads listed one by one: recount", len(all_mine), "driver", len(lists), "matched", len(got), "only in the recount:", sorted(all_mine - got)[:12])
only = sorted(all_mine - got)

# ---------------------------------------------------------------- U
U, V = A["U"], B["U"]
key = lambda r: (r["friction_ps"], r["kind"], r["level_set"], round(r["eps"], 6), r["g"])
T = {key(r): r for r in U["table"]}
for r in V["table"]:
    m = T[key(r)]
    for k in ("y", "speed", "density_min", "lost"):
        cmp("U table", "%s %s" % (key(r), k), m[k], r[k])
cmp("U table", "entries", len(T), len(V["table"]))
key = lambda r: (r["friction_ps"], round(r["eps_P"], 6), round(r["eps_N"], 6), r["trit"], int(r["g"]))
T = {key(r): r for r in U["cells"]}
for r in V["cells"]:
    m = T[key(r)]
    cmp("U cells", "%s v" % (key(r),), m["v"], r["v"]); cmp("U cells", "%s w" % (key(r),), m["w"], r["w"])
cmp("U cells", "entries", len(T), len(V["cells"]))
key = lambda r: (r["friction_ps"], round(r["eps_P"], 6), r["zero"])
T = {key(r): r for r in U["trim"]}
for r in V["trim"]:
    m = T[key(r)]
    for k in ("d", "w_left", "speed", "density_min"):
        cmp("U trim", "%s %s" % (key(r), k), m[k], r[k])
    if r["d"] is not None:
        cmp("U trim", "%s v_left" % (key(r),), m["v_left"], r["v_left"]); cmp("U trim", "%s d against my own zero of the curve" % (key(r),), m["d_by_my_interpolation"], r["d"], 1e-7)
# v of the +1 and -1 cells: the driver puts the +1 cell (P at H trimmed) and the -1 cell (P at L trimmed) of one arm into both lines
for f in (0.85, 0.40):
    for e in (-0.02, -0.01, 0.01, 0.02):
        h, l = T[(f, e, "zero-high")], T[(f, e, "zero-low")]
        for z in ("zero-high", "zero-low"):
            r = [x for x in V["trim"] if key(x) == (f, e, z)][0]
            if r["v_plus_cell"] is not None:
                cmp("U trim", "%s %s %s v_plus_cell" % (f, e, z), h["v_plus_cell"], r["v_plus_cell"])
            if r["v_minus_cell"] is not None:
                cmp("U trim", "%s %s %s v_minus_cell" % (f, e, z), l["v_minus_cell"], r["v_minus_cell"])
cmp("U trim", "entries", len(T), len(V["trim"]))
Uw = 0
for a, b in zip(U["counted"], V["counted"]):
    n = a["name"]
    sec = "set " + n
    for k in ("name", "friction_ps", "clock", "size", "theta_deg", "step", "arm_rows", "rows_lost"):
        cmp(sec, n + " " + k, a[k], b[k])
    for p, q in zip(a["per_K"], b["per_K"]):
        t = "%s K %d " % (n, p["K"])
        cmp(sec, t + "K", p["K"], q["K"]); cmp(sec, t + "noise alone", p["spread_against_table"], q["spread_noise"])
        for k in ("noise_scale", "groups", "reads", "reads_lost", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c", "lowest_right_plain", "lowest_right_parity"):
            cmp(sec, t + "noise " + k, p["tests"][0][k], q["tests"][0][k])
        for k in ("reads", "reads_lost", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c", "lowest_right_plain", "lowest_right_parity"):
            cmp(sec, t + "table " + k, p["noise_free"][k], q["noise_free"][k])
    cmp(sec, n + " speed", a["per_K"][0]["tests"][0]["speed_with_noise"], b["speed_with_noise"]); cmp(sec, n + " density", a["per_K"][0]["tests"][0]["density_min_with_noise"], b["density_min_with_noise"])
    for w in b["wrong_reads"]:
        p = [x for x in a["per_K"] if x["K"] == w["K"]][0]
        L = p["tests"][0]["wrong_reads"] if w["noise"] else p["noise_free"]["wrong_reads"]
        L = L if isinstance(L, list) else L["first"]
        m = [x for x in L if x["group"] == w["groups"][0] and x["first_cell"] == w["first_cell"] and x["slot"] == w["slot"]]
        if len(m) != 1:
            diff.append(dict(section=sec, what="wrong read %s" % w, recount=len(m), driver=1)); continue
        cmp(sec, n + " wrong read v", m[0]["v"], w["v"], 1e-6); Uw += 1
print("wrong reads of set U listed by the driver and found in the recount:", Uw)

tot = [sum(s[0] for s in stat.values()), sum(s[1] for s in stat.values()), max(s[2] for s in stat.values())]
for k, s in stat.items():
    print("%-14s whole numbers and words %5d, real numbers %5d, largest difference %.2e" % (k, *s))
print("ALL: whole %d, real %d, largest difference of a real number %.2e; DIFFERENCES: %d" % (*tot, len(diff)))
for d in diff[:80]:
    print("  ", d)
json.dump(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), recount_sha256=R.sha(os.path.join(HERE, "recount8_second.json")), driver_sha256=R.sha(os.path.join(R.SEC, "result8_second.json")),
               tolerance=TOL, by_section={k: dict(whole=s[0], real=s[1], largest_difference=s[2]) for k, s in stat.items()}, whole=tot[0], real=tot[1], largest_difference=tot[2],
               differences=diff, wrong_reads_only_in_the_recount=[list(x) for x in only]),
          open(os.path.join(HERE, "compare8_second.json"), "w", encoding="utf8", newline="\n"), indent=1, allow_nan=False)
