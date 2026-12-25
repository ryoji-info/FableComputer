# -*- coding: utf-8 -*-
# Tables of the report from c2_extra.json; run inside c2_report.py (uses its names md, table, there, J).  Written 24 December 2026.
X = J("c2_extra.json") if there("c2_extra.json") else None
VL = dict(corrected="cor", uncorrected="unc")


@table("otherzero")
def _():
    if not X:
        return "not made"
    k = {}
    for e in X["other_zero"]:
        k.setdefault((e["set"], e["friction_ps"], e["w"], e["sign_B"]), {})[e["noise_scale"]] = e
    own = {}
    for e in A["Q3"] + A["Q2"]:
        if e["variant"] == "uncorrected" and e["arm"] == "A85":
            own[("Q2" if e["grid"] == "11x11" else "Q3", e["friction_ps"], e["w"], e["sign_B"], e["noise_scale"])] = e["wrong"]
    return md(["set", "friction (ps)", "w", "sign of B", "wrong with the case's own zero (lambda = 1/2): no noise / 1 / 2", "wrong with the zero of the corrected case: no noise / 1 / 2", "reads"], [[a, "%.2f" % b, c, "+" if d > 0 else "-", " / ".join(str(own.get((a, b, c, d, s), "-")) for s in (0, 1, 2)), " / ".join(str(v[s]["wrong"]) for s in sorted(v)), " / ".join(th(v[s]["reads"]) for s in sorted(v))] for (a, b, c, d), v in k.items()])


@table("armnoise")
def _():
    if not X:
        return "not made"
    g = {}
    for e in X["arm_noise"]:
        g.setdefault((e["arm"], e["friction_ps"], e["W_over_W0"], e["noise_scale"]), []).append(e)
    ms = {k: sum(e["rms"] ** 2 * e["slots"] for e in v) / sum(e["slots"] for e in v) for k, v in g.items()}; out = []
    for k in sorted(g, key=lambda k: (k[0], -k[1], k[3], -k[2])):
        n = sum(e["slots"] for e in g[k]); r = ms[k] ** 0.5; one = ms.get((k[0], k[1], 1.0, k[3])); out.append([k[0], "%.2f" % k[1], k[3], "%.4f" % k[2], th(n), "%.5f" % r, "%.4f" % (r / one ** 0.5) if one else "-", "%.4f" % (k[2] ** -0.5), "%.5f" % (r * k[2] ** 0.5 / k[3])])
    return md(["arm", "friction (ps)", "noise scale", "W / W0", "slots", "rms along the set's axis", "over the standard arm's", "sqrt(W0 / W)", "rms x sqrt(W / W0) / scale"], out)


@table("closest")
def _():
    if not X:
        return "not made"
    return md(["arm", "friction (ps)", "w", "grid", "table", "T", "noise in y, scale 1", "closest read without noise: point, y, read", "its distance from the threshold", "in units of the noise", "smallest distance of an exact unit"], [[e["arm"], "%.2f" % e["friction_ps"], e["w"], e["grid"].replace("x", " x "), e["variant"], "%.4f" % e["T"], "%.4f" % e["noise_in_y_scale_1"], "(%g, %g), %+.4f, %+.4f" % tuple(e["closest_read"][k] for k in ("x_A", "x_B", "y", "read")), "%.4f" % e["closest_read"]["distance"], "%.2f" % e["closest_read"]["in_noise"], "%.4f" % e["closest_of_the_exact_unit"]["distance"]] for e in X["closest"]])


@table("free")
def _():
    if not X:
        return "not made"
    f = [e for e in X["free"] if e["set"] == "Q3"]; pts = [(p["x_A"], p["x_B"]) for p in f[0]["points"]] if f else []; val = lambda e, p: next(q for q in e["points"] if (q["x_A"], q["x_B"]) == p); out = []
    for w in (0.7, 0.5):
        c = [e for e in f if e["w"] == w]
        if c:
            out.append("w = %s, T = %.4f:\n\n" % (w, c[0]["T"]) + md(["x_A, x_B", "y"] + ["%.2f ps, %s" % (e["friction_ps"], e["variant"]) for e in c], [["%g, %g" % p, "%+.4f" % val(c[0], p)["y"]] + ["%+.4f%s" % (val(e, p)["read"], " (wrong)" if ((val(e, p)["read"] > -e["T"]) + (val(e, p)["read"] > e["T"])) != ((val(e, p)["y"] > -e["T"]) + (val(e, p)["y"] > e["T"])) else "") for e in c] for p in pts]))
    return "\n\n".join(out)


@table("q1parts")
def _():
    if not X or not X.get("Q1_parts"):
        return "not made"
    return md(["friction (ps)", "noise scale", "x", "reads", "shift that the noise makes (chance)", "width"], [["%.2f" % e["friction_ps"], e["noise_scale"], e["x"], th(e["reads"]), "%+.4f (%.4f)" % (e["shift_by_the_noise"], e["chance"]), "%.4f" % e["width"]] for e in X["Q1_parts"]])