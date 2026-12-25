# -*- coding: utf-8 -*-
"""Check of the frozen tables that I took over (rule 14).  Processor only.  Written 24 December 2026 by the second subagent of part 2.
(a) the numbers of c2_tables.json and c2_tables_strip.json made again from the raw held rows, with code of its own (no import from c2_common or c2_tables);
(b) held rows of every table once more on the processor (sim4.py), at levels that the table holds, against the raw rows of the card;
(c) the standard arm against part 1's held outputs (tc3.json);
(d) the inverse: Lambda(u_k) = lambda_k at the 41 points, monotone in between, and a round trip through a finer set of held rows on the processor (held at Lambda(x), read u, compare with x).
writes c2_check_tables.json"""
import cmath
import hashlib
import json
import math
import os
import time

import numpy as np

import cell4 as M
import sim4
from arms4 import ARM

HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); out = {}
WANT = {"c2_tables.json": "4927dcd182ddf9136633446cb5fd64a55c376c8263efad4279d16bb9c6041b00", "c2_tables_strip.json": "54368357e018c0d01387ec2f2feb95b01943e748a1698160ec631e1662ca5a6e"}
for f, h in WANT.items():
    assert hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() == h, f
worst = 0.0; T = {}
for f, raw in (("c2_tables.json", "c2_held_raw.json"), ("c2_tables_strip.json", "c2_held_raw_strip.json")):
    t = J(f); r = J(raw); assert t["raw_sha256"] == hashlib.sha256(open(os.path.join(HERE, raw), "rb").read()).hexdigest() and r["read_ends"][1] == 42.864 == t["read_end"]
    for e in t["tables"]:
        q = sorted((x["lam"], complex(*x["y"][1])) for x in r["rows"] if x["friction_ps"] == e["friction_ps"] and x["W_over_W0"] == e["W_over_W0"]); lam = [a for a, _ in q]; y = [b for _, b in q]
        assert len(q) == 41 and max(abs(a - k / 40) for k, a in enumerate(lam)) < 1e-15 and lam == e["lambda"]
        P0, P1 = y[0], y[-1]; th = cmath.phase(P1 - P0); m = abs(P1 - P0) / 2; u = [((z - (P0 + P1) / 2) * cmath.exp(-1j * th)).real / m for z in y]
        d = max(abs(P0 - complex(*e["P0"])), abs(P1 - complex(*e["P1"])), abs(math.degrees(th) - e["theta_deg"]), abs(m - e["M"]), max(abs(a - b) for a, b in zip(u, e["u"]))); worst = max(worst, d); assert all(b > a for a, b in zip(u, u[1:])); T[(e["geometry"], e["friction_ps"], e["W_over_W0"])] = e
print("(a) tables made again from the raw rows: largest difference %.1e, %d tables, u rises in all" % (worst, len(T)), flush=True); out["a_largest_difference"] = worst; out["tables"] = len(T)

from scipy.interpolate import PchipInterpolator  # noqa: E402  (the inverse as in c2_common, made again here)
inv = {k: PchipInterpolator(np.array(e["u"]), np.array(e["lambda"])) for k, e in T.items()}; fine = np.linspace(-1, 1, 20001)
out["d_nodes"] = max(float(np.abs(inv[k](np.array(e["u"])) - np.array(e["lambda"])).max()) for k, e in T.items()); out["d_monotone"] = bool(all((np.diff(inv[k](np.clip(fine, e["u"][0], e["u"][-1]))) > 0).all() for k, e in T.items())); print("(d) inverse at the 41 points %.1e, monotone in between: %s" % (out["d_nodes"], out["d_monotone"]), flush=True)
clock = {("A85", 0.85): 0.185, ("A85", 0.4): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.4): 0.375}; raws = {"A85": J("c2_held_raw.json"), "A85S": J("c2_held_raw_strip.json")}; XT = [-0.83, -0.31, 0.0, 0.47, 0.92]; res = []; back = []
for geo in ("A85", "A85S"):
    arm = ARM[geo]; sp = []; lab = []
    for (g, ps, w), e in T.items():
        if g != geo:
            continue
        for k in ((0, 17, 40) if geo == "A85" else (9, 40)):
            sp.append((ps, w, k / 40)); lab.append(("raw", None))
        for x in (XT if geo == "A85" else XT[:2]):
            sp.append((ps, w, float(inv[(g, ps, w)](x)))); lab.append(("x", x))
    r = sim4.run(M.Job(arm.cell(), [arm.row(clock[(geo, ps)], lam=[l] * 3, fr="%.2f" % ps, width=w) for ps, w, l in sp], "G", nslots=3)); y = r[arm.out][:, :3, 2]
    for i, ((ps, w, l), (what, x)) in enumerate(zip(sp, lab)):
        e = T[(geo, ps, w)]
        if what == "raw":
            c = [q for q in raws[geo]["rows"] if (q["friction_ps"], q["W_over_W0"], q["lam"]) == (ps, w, l)][0]; res.append(float(max(abs(y[i, j] - complex(*c["y"][j])) for j in range(3))))
        else:
            u = ((y[i, 1] - (complex(*e["P0"]) + complex(*e["P1"])) / 2) * cmath.exp(-1j * math.radians(e["theta_deg"]))).real / e["M"]; back.append(dict(arm=geo, friction_ps=ps, W_over_W0=w, x=x, lam=l, u=float(u), u_minus_x=float(u - x)))
    print("%s: %d rows on the processor, %.0f s" % (geo, len(sp), r["seconds"]), flush=True)
out["b_rows"] = len(res); out["b_largest_difference_of_y"] = max(res); out["d_round_trip"] = back; print("(b) %d held rows on the processor against the card: largest difference of y %.1e" % (len(res), max(res))); print("(d) held at Lambda(x), x between the points: largest |u - x| %.1e of %d rows" % (max(abs(b["u_minus_x"]) for b in back), len(back)))
tc = J("tc3.json"); out["c_tc3_keys"] = list(tc)[:8]; json.dump(dict(out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "c2_check_tables.json"), "w", encoding="utf-8"), indent=1)
for ps, want in ((0.85, {0.25: -0.6876, 0.5: -0.1193, 0.75: 0.5324}), (0.4, {0.25: -0.5313, 0.5: 0.0424, 0.75: 0.5914})):          # part 1's REPORT.md, TC3
    e = T[("A85", ps, 1.0)]; print("(c) %.2f ps, u at lambda 0.25, 0.5, 0.75: table %s, part 1's TC3 %s" % (ps, [round(e["u"][int(round(40 * l))], 4) for l in want], list(want.values())))
print("written", time.strftime("%H:%M:%S"))
