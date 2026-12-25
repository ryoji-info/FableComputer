# -*- coding: utf-8 -*-
"""Section 8 of Part VI: the stored rows of the package beside the runs of gap_more.py (published ends again; every end right, density or pressure kept).  -> table, section8_table.json
Subagent "gap", 23 December 2026."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); CEIL = 0.429; VOLT = 0.634
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))


def tables():
    b1 = load(P, "phase", "r3", "runs", "b1.json"); q9 = load(P, "phase", "r2", "runs", "q9.json"); gq = load(P, "gain", "r2", "runs", "cw", "q8q9.json"); K = b1["K_drain"]
    new = {("second", r["kind"], r["bias"], r["amp"], r["ends"]): r for r in load(HERE, "section8_second.json")["rows"]}
    if os.path.exists(os.path.join(HERE, "section8_first.json")):
        new.update({("first", r["kind"], r["bias"], r["amp"], r["ends"]): r for r in load(HERE, "section8_first.json")["rows"]})
    for fn in ("section8_more.json", "section8_small.json"):
        if os.path.exists(os.path.join(HERE, fn)):
            new.update({("second", r["kind"], r["bias"], r["amp"], r["ends"]): r for r in load(HERE, fn)["rows"]})
    old = {("second", "next cell", r["f"], r["A"]): (r["hL_minus1"], r["umax_run"]) for r in b1["rows"]}
    old.update({("second", "own cell", 0.7, r["A"]): (r["drain_minus_hs"], u) for r, u in zip(q9["rows"], q9["umax"])})
    for i, c in enumerate(gq["cases"]):
        if str(c[0]).startswith("q9") or "q9" in str(c[0]) or c[1] in (0.0197, 0.04):
            old["first", "own cell", 0.7, c[1]] = (gq["q9"]["drain_minus_rest"][i], gq["yref"]["umax"][i])
    out = ["| cell | code | bias | wave or clock | published (package): steady shift, largest speed | published ends, run again | every end right, density kept | every end right, pressure kept |", "|---|---|---|---|---|---|---|---|"]; J = dict(rows=[], K_drain=K, volt_per_unit=VOLT)
    f = lambda r, a: "-" if r is None else "failed (not a number)" if not math.isfinite(r["drain"]) else "%.4f, %.3f%s%s" % (r["drain"], r["umax"], " over" if r["umax"] > CEIL else "", "" if a is None or r["ends"] == "published" else " (%+.1f %%)" % (100 * (r["drain"] / a[0] - 1)))
    for k in sorted({x[:4] for x in new}, key=lambda x: (x[1] == "own cell", x[0], x[2], x[3])):
        o = old.get(k); v = [new.get(k + (e,)) for e in ("published", "density", "pressure")]
        out.append("| %s | %s | %.1f | %.4g | %s | %s |" % ("following" if k[1] == "next cell" else "its own", k[0], k[2], k[3], "-" if o is None else "%.4f, %.3f%s" % (o[0], o[1], " over" if o[1] > CEIL else ""), " | ".join(f(x, o) for x in v)))
        J["rows"].append(dict(code=k[0], kind=k[1], bias=k[2], amp=k[3], stored=o, published_again=v[0] and [v[0]["drain"], v[0]["umax"]], density=v[1] and [v[1]["drain"], v[1]["umax"]], pressure=v[2] and [v[2]["drain"], v[2]["umax"]]))
    for e in ("published", "density", "pressure"):
        if e == "published":
            c = [(d, k, u) for k, (d, u) in old.items() if k[1] == "next cell" and u <= CEIL]
        else:
            c = [(r["drain"], k[:4], r["umax"]) for k, r in new.items() if k[1] == "next cell" and k[4] == e and r["umax"] <= CEIL and r["finite"]]
        if c:
            d, k, u = max(c); J["largest usable, " + e] = dict(shift=d, bias=k[2], amp=k[3], speed=u, volt=d * K * VOLT, times_short_of_0p60=0.60 / d, times_short_of_0p45=0.45 / d)
    json.dump(J, open(os.path.join(HERE, "section8_table.json"), "w"), indent=1); return out, J


if __name__ == "__main__":
    t, J = tables(); print("\n".join(t))
    for k, v in J.items():
        if k.startswith("largest"):
            print(k, v)
