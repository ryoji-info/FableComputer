# -*- coding: utf-8 -*-
"""How strong is the SUM at the gate and after one and two followers, as a whole distribution and not only its weakest slot?
Both codes, 0.1407 and 0.1259, thermal noise, all 16-slot rows; levels in each code's own unit and as a part of its own noise-free full level."""
import json, cmath, math, os, glob
import recount as R
H, PACK = R.HERE, R.PACK
JD = [os.path.join(PACK, "ha", x) for x in ("jobs", "r11_jobs")]
def first(form, names, nA):
    out = {k: [] for k in ("SUM gate", "SUM f1", "SUM f2")}; eq = {k: [] for k in out}
    for n in names:
        fn = [p for p in ([os.path.join(PACK, "ha", x, n + ".json") for x in ("res", "r11_out")] if form == "as stored" else [os.path.join(H, "out", "first", form, n + ".json")]) if os.path.exists(p)][0]
        d = json.load(open(fn)); zero = [r for r in d["runs"] if r["noiseA"] == 0][0]; bits = [s[0] for s in zero["sets"]]
        m = sum(b * complex(x, y) for b, x, y in zip(bits, zero["Zre"][0], zero["Zim"][0])) / len(bits); unit, turn = abs(m), cmath.exp(-1j * cmath.phase(m))
        for r in d["runs"]:
            if round(r["noiseA"] / 0.0038) != nA: continue
            for k in out:
                c = R.OUT1[k]
                for s, x, y in zip(r["sets"], r["Zre"][c], r["Zim"][c]):
                    w = 1 if (s[0] > 0) != (s[1] > 0) else -1; v = (complex(x, y) * turn).real / unit * w
                    (out if w > 0 else eq)[k].append(v)
    return out, eq, unit
def second(form, tags, nA):
    sec = os.path.join(PACK, "va") if form == "as stored" else os.path.join(H, "out", "second", form)
    ax = R.second_axis([f for f in sorted(glob.glob(os.path.join(sec, "va_circ_A_*.json"))) if not f.endswith("_tab.json")])
    out = {k: [] for k in ("SUM gate", "SUM f1", "SUM f2")}; eq = {k: [] for k in out}
    for tag in tags:
        d = json.load(open(os.path.join(sec, "va_circ_%s.json" % tag))); cfg = d["cfg"]
        for ci, c in enumerate(cfg["circuits"]):
            if c.get("kind") != "HA" or round(c.get("noise", 0) / 0.00384) != nA: continue
            turn, unit = ax[(round(c["p"], 6), cfg.get("nc", 240))]; rr = {r["name"]: r for r in d["rows"] if r["ci"] == ci}
            for k in out:
                for a, b, s in zip(rr["a"]["bits"], rr["b"]["bits"], rr[R.NAMES2[k]]["slots"]):
                    w = 1 if (a > 0) != (b > 0) else -1
                    (out if w > 0 else eq)[k].append((complex(*s["zh"]) * turn).real / unit * w)
    return out, eq, unit
def st(v):
    m = sum(v) / len(v); s = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)); return "%.2f +- %.2f (%.1f)" % (m, s, m / s)
res = {}
for p, n0, n1, t0, t1 in (("0.1407", ["ha1_x0.95_f0"], ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12", "r11_ha1_x0.95_f0_s64"], ["A_n0_p0.1407"], ["A_th_p0.1407_a", "A_th_p0.1407_b"]), ("0.1259", ["ha1_x0.85_f0"], ["ha1_x0.85_f0", "r11_ha1_x0.85_f0_s64"], ["A_n0_p0.1259"], ["A_th_p0.1259"])):
    for form in ("as stored", "density", "pressure"):
        for name, f, a, b in (("first", first, n0, n1), ("second", second, t0, t1)):
            o0, e0, u = f(form, a, 0); o1, e1, u = f(form, b, 1)
            for k in e1:
                m = sum(e1[k]) / len(e1[k]); res["%s/%s/%s/%s" % (p, form, name, k)] = dict(slots=len(e1[k]), mean=m, spread=math.sqrt(sum((x - m) ** 2 for x in e1[k]) / (len(e1[k]) - 1)), no_noise=min(e0[k]), unit=u)
            print("%s %-9s %-6s unit %.4f | a=b, no noise: %s | a=b, thermal, %4d slots, mean +- spread (mean/spread): %s | a<>b thermal: %s" % (
                p, form, name, u, "; ".join("%.2f" % min(e0[k]) for k in e0), len(e1["SUM f2"]), "; ".join(st(e1[k]) for k in e1), "; ".join(st(o1[k]) for k in ("SUM f2",))))
# the lowest SUM after two followers over all slots of the rows of Table 3, thermal noise; below zero = wrong (Part V prints the lowest RIGHT one)
for p, a, b in (("0.1407", ["ha1_x0.95_f0", "ha1x_x0.95_f0_s12"], ["A_th_p0.1407_a", "A_th_p0.1407_b"]), ("0.1259", ["ha1_x0.85_f0"], ["A_th_p0.1259"]), ("0.1555", ["ha1_x1.05_f0", "ha1x_x1.05_f0_s12"], ["A_th_p0.1555"])):
    for form in ("as stored", "density", "pressure", "both_end"):
        for name, f, j in (("first", first, a), ("second", second, b)):
            o1, e1, u = f(form, j, 1); v = sorted(o1["SUM f2"] + e1["SUM f2"])
            res["lowest/%s/%s/%s" % (p, form, name)] = dict(slots=len(v), lowest=v[0], next=v[1:4])
            print("%s %-9s %-6s lowest SUM after two followers of %d slots: %.3f (next: %s)" % (p, form, name, len(v), v[0], " ".join("%.3f" % x for x in v[1:4])))
json.dump(res, open(os.path.join(H, "sum_levels.json"), "w", newline="\n"), indent=1)
