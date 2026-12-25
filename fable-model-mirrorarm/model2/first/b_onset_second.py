# -*- coding: utf-8 -*-
"""Stage B, part B2: onsets of the second program by a straight line between the last decaying and the first growing pump.  Written 24 December 2026 by the third subagent.  Reads files only.   writes b_onset_second.json"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(H, "b_indep2.json"), encoding="utf-8"))["rows"]; src = [("b_indep2.json", x) for x in R]
for f in ("b_indep2g_M.json", "b_indep2g_G.json"):
    src += [(f, x) for x in json.load(open(os.path.join(H, f), encoding="utf-8"))["rows"]]
g = {}
for f, x in src:
    g.setdefault((x["law"], x["ps"], float(x["R"]), x["end"], x["cells"], x["steps_per_period"], x["filter"]), {})[round(x["p"], 3)] = x["rate_per_ps"]
out = []
for k in sorted(g, key=str):
    r = sorted((p, v) for p, v in g[k].items() if v is not None); lost = sorted(p for p, v in g[k].items() if v is None); on = None
    for (a, u), (b, v) in zip(r, r[1:]):
        if u < 0 <= v and on is None:
            on = a - u * (b - a) / (v - u)
    best = max(((v, p) for p, v in r if p > 0), default=(None, None)); out.append(dict(law=k[0], friction_ps=k[1], R_ohm_um=k[2], source_end=k[3], cells=k[4], steps_per_period=k[5], filter=k[6], onset_p=on, best_rate_per_ps=best[0], at_p=best[1], pumps_with_a_state=[p for p, _ in r], pumps_without_a_state=lost))
    print("law %s %.2f ps R %5.1f %-7s %3d cells %4d steps filter %.3f: onset %s | best rate %+.3f at p %.2f | states at %s, none at %s" % (*k, "none " if on is None else "%.4f" % on, *best, r and [p for p, _ in r], lost))
json.dump(out, open(os.path.join(H, "b_onset_second.json"), "w", encoding="utf-8"), indent=1)
