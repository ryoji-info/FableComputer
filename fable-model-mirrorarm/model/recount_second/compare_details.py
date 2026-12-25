# -*- coding: utf-8 -*-
"""Step 3, the rest of the numbers of the driver's result, all recomputed by my reader from the stored rows:
 a) batches with failed rows read the driver's way (pairs with a failed arm left out): are the driver's numbers those of that way?
 b) wrong slots one by one, failed rows one by one, smallest densities;
 c) the frozen choice files against axes, thresholds, margins, read end and clock from the tuning rows;
 d) the driver's extra block "same_rows_with_other_reads"."""
import json, os
import numpy as np
import reader as R, rowsio as IO

HERE = os.path.dirname(os.path.abspath(__file__)); SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second")
D = json.load(open(os.path.join(SEC, "result_second.json"), encoding="utf-8")); M = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8"))
ds = {s["name"]: s for s in D["sets"] + D["sets_with_the_pressure_kept_at_the_source_end"]}; ms = {s["name"]: s for s in M["sets"]}
rows = IO.load_all(); by = {(r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]): r for r in rows}; OUT = R.OUT; worst = {}; bad = []


def near(tag, a, b, tol=1e-9):
    if b is None or a is None:
        if a is not b:
            bad.append((tag, a, b))
        return
    e = abs(a - b); worst[tag.split("|")[0]] = max(worst.get(tag.split("|")[0], 0.0), e)
    if e > tol * max(1, abs(a), abs(b)):
        bad.append((tag, a, b))


def get(s, what, sc, c, key="Z"):
    ps = sorted({k[4] for k in by if k[:4] == (s, what, sc, c)}); rr = [[by[(s, what, sc, c, p, a)] for p in ps] for a in "AB"]
    return ps, rr, [np.array([IO.arm_output(r, key) for r in x]) for x in rr]


print("a, b) batches read with whole pairs only")
for n, d in ds.items():
    c, end = ms[n]["chosen_clock"], [x for x in ms[n]["clocks"] if x["clock"] == ms[n]["chosen_clock"]][0]["read_end"]; j = IO.ENDS.index(end); _, _, F = get(n, "tune", 0, c); ax = R.axes(F[0][0][:, j], F[1][0][:, j]); free = R.values(F[0][0][:, j], F[1][0][:, j], ax)
    for t in d["test"]:
        sc = t["noise_scale"]; ps, rr, Z = get(n, "less" if sc == 0.5 else "test", sc, c); fail = [rr[0][i]["failed"] or rr[1][i]["failed"] for i in range(len(ps))]; g = [i for i in range(len(ps)) if not fail[i]]
        fl = sorted((r["pair"], r["arm"]) for x in rr for r in x if r["failed"]); dfl = sorted((f[4], f[5]) for f in t["failed"])          # the driver lists [set, what, clock, scale, pair, arm]
        if fl != dfl:
            bad.append(("%s x%g list of failed rows" % (n, sc), len(fl), t["failed"][:3]))
        if t["density_min"] is not None or fl:
            near("smallest density|%s %g" % (n, sc), min((r["density_min"] for i in g for r in (rr[0][i], rr[1][i])), default=None), t["density_min"])
        if not g:
            print("  %-7s x %-3g no pair without a failed arm; driver: slots %r, wrong %r" % (n, sc, t["slots"], t["wrong"])); continue
        q = R.batch(Z[0][g][:, :, j], Z[1][g][:, :, j], ax, free); ok = q["slots"] == t["slots"]
        for o in OUT:
            ok &= q[o]["wrong"] == t["wrong"][o]; near("F|%s %g %s" % (n, sc, o), q[o]["F"], t["F"][o]); near("spread|%s %g %s" % (n, sc, o), q[o]["spread"], t["spread"][o]); near("lowest right|%s %g %s" % (n, sc, o), q[o]["lowest_right"], t["lowest_right"][o])
        near("speed|%s %g" % (n, sc), max(r["umax"] for i in g for r in (rr[0][i], rr[1][i])), t["speed"]); near("speed 40 fs|%s %g" % (n, sc), max(r["umax_40fs"] for i in g for r in (rr[0][i], rr[1][i])), t["speed_40fs"])
        mine = sorted((ps[g[i]], k, o) for o in OUT for i, k in q[o]["where"]); ws = t["wrong_slots"]; theirs = sorted((w["pair"], w["slot"], w["output"]) if isinstance(w, dict) else tuple(w[:3]) for w in ws)
        print("  %-7s x %-3g pairs kept %2d, slots %4d: counts %s; wrong decisions in the list: recount %d, driver %d, same list: %s; failed rows %d" % (n, sc, len(g), q["slots"], "equal" if ok else "DIFFER", len(mine), len(theirs), mine == theirs, len(fl)))
        if not ok:
            bad.append(("counts %s %g" % (n, sc), [q[o]["wrong"] for o in OUT], t["wrong"]))
        if mine != theirs:
            bad.append(("list of wrong slots %s %g" % (n, sc), mine[:3], ws[:3]))
print("c) choice files against the tuning rows")
for n in ds:
    f = json.load(open(os.path.join(SEC, "rows", "choice_%s.json" % n), encoding="utf-8")); m = ms[n]; b = [x for x in m["clocks"] if x["clock"] == m["chosen_clock"]][0]
    same = f["clock"] == m["chosen_clock"] and f["read_end"] == b["read_end"] and IO.ENDS[f["j"]] == b["read_end"]
    for i, (o, q) in enumerate(zip(OUT, "SCO")):
        near("choice: axis|%s %s" % (n, o), b["axis_deg"][o], f["axes"]["th_" + q]); near("choice: threshold|%s %s" % (n, o), b["threshold"][o], f["axes"]["c_" + q]); near("choice: margin|%s %s" % (n, o), b["margin"][o], f["axes"]["m_" + q]); near("choice: margin list|%s %s" % (n, o), b["margin"][o], f["margin"][i])
    tf = sorted({(r["file"], IO.FILES[r["file"]]["finished"]) for r in rows if r["set"] == n and r["what"] in ("test", "less")}); tt = sorted({(r["file"], IO.FILES[r["file"]]["finished"]) for r in rows if r["set"] == n and r["what"] == "tune"})
    print("  %-7s clock %.3f end %.3f: %s; written %s; tuning file ended %s; test files ended %s" % (n, f["clock"], f["read_end"], "same" if same else "DIFFERS", f["written"], tt[0][1], ", ".join(x[1][11:] for x in tf)))
    if not same:
        bad.append(("choice " + n, f["clock"], m["chosen_clock"]))
print("d) the same rows with the driver's other reads")
for key in ("part6", "plan_y", "wave"):
    for d in D["same_rows_with_other_reads"][key]:
        n = d["name"]; c = d["chosen_clock"]; k = "Z_" + key; best = None; cand = []
        for cl in ms[n]["clocks"]:
            _, _, F = get(n, "tune", 0, cl["clock"], k); _, _, N = get(n, "tune", 1, cl["clock"], k); e, j = R.tune(F[0][0], F[1][0], N[0], N[1]); clean = not any(e[j]["wrong_free"].values()) and e[j]["positive"] and cl["speed_noise_free"] <= 0.36
            cand.append((clean, e[j]["minF"], cl["clock"], e, j, F))
        own = max([x for x in cand if x[0]] or cand, key=lambda x: x[1])[2]; ch = [x for x in cand if x[2] == ms[n]["chosen_clock"]][0]; _, _, cc, e, j, F = ch       # clock frozen with the read "Z", as the driver has it; own: the clock that rule 9 would take with this read
        ok = cc == c and R.READ_ENDS[j] == d["read_end"]; sz = R.sizes(F[0][0][:, j], F[1][0][:, j])["armB"]
        for q in ("size0", "size1", "angle_deg", "wave_unequal"):
            near("%s: sizes|%s %s" % (key, n, q), sz[q], d[q])
        for o in OUT:
            near("%s: F tuning|%s %s" % (key, n, o), e[j]["noisy"][o]["F"], d["F_tuning"][o])
        line = []
        for t in d["test"]:
            sc = t["noise_scale"]; ps, rr, Z = get(n, "less" if sc == 0.5 else "test", sc, cc, k); g = [i for i in range(len(ps)) if not (rr[0][i]["failed"] or rr[1][i]["failed"])]
            if not g:
                line.append("x%g none" % sc); continue
            q = R.batch(Z[0][g][:, :, j], Z[1][g][:, :, j], e[j]["ax"], e[j]["free"]); w = [q[o]["wrong"] for o in OUT]; ok &= w == [t["wrong"][o] for o in OUT] and q["slots"] == t["slots"]; line.append("x%g %s of %d" % (sc, "/".join(map(str, w)), q["slots"]))
            for o in OUT:
                near("%s: F test|%s %g %s" % (key, n, sc, o), q[o]["F"], t["F"][o])
        print("  %-6s %-7s clock %.3f end %.3f %s  wrong: %s%s" % (key, n, cc, R.READ_ENDS[j], "same" if ok else "DIFFERS", "; ".join(line), "" if own == cc else "   (rule 9 with this read would take the clock %.3f)" % own))
        if not ok:
            bad.append(("other read %s %s" % (key, n), (cc, R.READ_ENDS[j]), (c, d["read_end"])))
print("largest differences:", {k: "%.1e" % v for k, v in sorted(worst.items())})
print("%d differences" % len(bad))
for b in bad:
    print("   ", b)
