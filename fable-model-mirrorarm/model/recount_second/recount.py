# -*- coding: utf-8 -*-
"""Recount of every set of second\\rows from the stored phasors alone (rules: reader.py; files: rowsio.py).
Writes recount_second.json (common/result_schema.md, part 2, with extra keys) and recount_second_details.json (every read end, axes, spreads, places of wrong slots).

RULES THAT THE TEXT LEAVES OPEN, AND WHAT IS DONE HERE (fixed before the driver's result was opened)
 1. Failed rows.  "A row with noise whose density reaches zero has failed" (PLAN.md, part B).  A slot is read only if in both arms its read period ended before the row failed;
    30 of the failed rows ran on after the density had passed through zero and hold finite phasors after that: these are NOT read.
    "wrong", "F", "spread", "lowest_right": over the slots that were read.  "undecided": counted slots that could not be read.
    Beside it: "wrong_if_undecided_counts", "wrong_whole_pairs" (pairs without a failed arm only), "wrong_all_finite" (every finite phasor, also after the failure).
 2. "speed" of a batch: largest abs(q/h) of the rows that did not fail (null if all failed); "speed_all_rows": with the failed rows up to the last record before the failure.
 3. Sizes, angle, wave for unequal bits: Appendix C does not define them.  Main keys: arm B's mean phasors (as Table 5 of Part VI was made); "sizes_both_arms", "sizes_slots": two other ways.
 4. "works": no wrong output without noise at the chosen clock, no wrong output and no failed row in the thermal test rows.
 5. "chosen_note": "at the end of the list" only if the list has more than one clock."""
import hashlib, json, math, os, sys, time

import numpy as np

import reader as R
import rowsio as IO

HERE = os.path.dirname(os.path.abspath(__file__)); KEY = sys.argv[1] if len(sys.argv) > 1 else "Z"
PV = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8")); LIM_NF, LIM_OLD = 0.36, PV["model"]["speed_limit_rule_9"]
ROWS = IO.load_all(); T0 = 1.0 / PV["model"]["f0"]
INFO = {s["name"]: dict(geometry=s["geometry"], design=s.get("design"), contact=s.get("contact"), R_ohm_um=s.get("R_ohm_um"), form=s["form"], clocks=s["clocks"]) for s in PV["sets_with_noise"]}
for s in ("QB0", "QB150", "QV150"):
    INFO[s + "p"] = dict(INFO[s], extra="bridge set with the pressure kept at the source end while fluid flows out")
ORDER = ["QB0", "QB150", "QV150", "M50", "M220", "MC1", "MC2", "QB0p", "QB150p", "QV150p"]

by = {}
for r in ROWS:
    k = (r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]); assert k not in by, ("twice", k); by[k] = r
for s in sorted({r["set"] for r in ROWS}):
    if s not in INFO:                                                       # lane C's designs
        INFO[s] = dict(geometry="mirror", design=s, contact="c250", R_ohm_um=None, form="V", clocks=sorted({r["clock"] for r in ROWS if r["set"] == s and r["what"] == "tune"}))


def block(s, what, scale, clock):
    """all pairs of a batch: output phasors [pair][slot][read end] of arm A and arm B; nan where the read period had not ended when the row failed.  Also with every finite phasor kept."""
    ps = sorted({k[4] for k in by if k[:4] == (s, what, scale, clock)}); rr = [[by[(s, what, scale, clock, p, a)] for p in ps] for a in "AB"]; Z = []; ZF = []
    ends = np.arange(17)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]
    for rows in rr:
        z = np.array([IO.arm_output(r, KEY) for r in rows]); ZF.append(z.copy())
        for i, r in enumerate(rows):
            if r["failed"]:
                z[i][ends > r["failed_at"]] = np.nan
        Z.append(z)
    return ps, Z, ZF, rr


def speed(rr, key="umax"):
    ok = [r[key] for rows in rr for r in rows if not r["failed"]]; al = [r[key] for rows in rr for r in rows]
    return (max(ok) if ok else None), max(al)


def trip(d, k):
    return {n: d[n][k] for n in R.OUT}


out, details = [], []
for s in ORDER:
    if s not in INFO or not any(r["set"] == s for r in ROWS):
        print("no rows for", s); continue
    inf = INFO[s]; cl, det = [], dict(name=s, clocks=[], test=[])
    for c in inf["clocks"]:
        _, F, _, rf = block(s, "tune", 0, c); ps, N, NF, rn = block(s, "tune", 1, c)
        if len(F[0]) != 1 or not ps:
            print("tuning rows missing", s, c); continue
        ends, j = R.tune(F[0][0], F[1][0], N[0], N[1]); e = ends[j]; ax, q = e["ax"], e["noisy"]; sz = R.sizes(F[0][0][:, j], F[1][0][:, j])
        failed = sum(r["failed"] for x in rn + rf for r in x); u0, u1, w0, w1 = speed(rf)[1], speed(rn), speed(rf, "umax_40fs")[1], speed(rn, "umax_40fs"); why = []
        if any(e["wrong_free"].values()) or not e["positive"]:
            why.append("wrong output without noise")
        if failed:
            why.append("%d rows failed" % failed)
        if u0 > LIM_NF:
            why.append("fluid speed of the noise-free pair %.4f > %.2f" % (u0, LIM_NF))
        clean = not any(e["wrong_free"].values()) and e["positive"] and not failed
        cl.append(dict(clock=c, read_end=e["read_end"], **sz["armB"], margin={n: ax[n][2] for n in R.OUT}, F=trip(q, "F"), wrong_tuning=trip(q, "wrong"), slots_tuning=q["slots"], wrong_noise_free=e["wrong_free"],
                       speed_thermal=u1[1], speed_noise_free=u0, rows_failed=failed, admissible=not why, why_not="; ".join(why), smaller_F=e["minF"], spread=trip(q, "spread"), lowest_right_tuning=trip(q, "lowest_right"),
                       undecided_tuning=q["undecided"], axis_deg={n: ax[n][0] for n in R.OUT}, threshold={n: ax[n][1] for n in R.OUT}, speed_thermal_40fs=w1[1], speed_noise_free_40fs=w0,
                       admissible_first_rule=clean and u1[1] <= LIM_OLD, admissible_40fs=clean and w1[1] <= LIM_OLD, sizes_both_arms=sz["both"], sizes_slots=sz["slots"], density_min_noise_free=min(r["density_min"] for x in rf for r in x)))
        det["clocks"].append(dict(clock=c, ends=[dict(read_end=x["read_end"], axis={n: x["ax"][n][0] for n in R.OUT}, threshold={n: x["ax"][n][1] for n in R.OUT}, margin={n: x["ax"][n][2] for n in R.OUT}, minF=x["minF"], wrong_free=x["wrong_free"],
                                                       noisy={n: {k: v for k, v in x["noisy"][n].items()} for n in R.OUT}) for x in ends]))
    pick = lambda ok: max((x for x in cl if ok(x)), key=lambda x: x["smaller_F"], default=None)
    best = pick(lambda x: x["admissible"]); note = ""
    if best is None:
        best = max(cl, key=lambda x: x["smaller_F"]); note = "none admissible, best one anyway"
    elif len(cl) > 1 and best is cl[-1]:
        note = "at the end of the list"
    o1, o2 = pick(lambda x: x["admissible_first_rule"]), pick(lambda x: x["admissible_40fs"])
    rec = dict(name=s, geometry=inf["geometry"], design=inf["design"], contact=inf["contact"], R_ohm_um=inf["R_ohm_um"], form=inf["form"], noise="thermal, section 4 of the plan", W_um=0.686, clocks=cl, chosen_clock=best["clock"], chosen_note=note,
               chosen_clock_first_rule=o1 and o1["clock"], chosen_clock_40fs=o2 and o2["clock"], test=[])
    # ---- test rows with everything frozen from the tuning rows
    c = best["clock"]; j = IO.ENDS.index(best["read_end"]); _, F, _, _ = block(s, "tune", 0, c); ax = R.axes(F[0][0][:, j], F[1][0][:, j]); free = R.values(F[0][0][:, j], F[1][0][:, j], ax)
    others = {(k[1], k[2], k[3]) for k in by if k[0] == s and k[1] != "tune" and k[3] != c}
    if others:
        print("test rows at another clock than the one chosen here:", s, others)
    for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
        ps, Z, ZF, rr = block(s, what, sc, c)
        if not ps:
            continue
        q = R.batch(Z[0][:, :, j], Z[1][:, :, j], ax, free); u, w = speed(rr), speed(rr, "umax_40fs"); good = [i for i in range(len(ps)) if not (rr[0][i]["failed"] or rr[1][i]["failed"])]
        t = dict(noise_scale=sc, W_um=0.686 / sc ** 2, pairs=len(ps), slots=q["slots"], wrong=trip(q, "wrong"), lowest_right=trip(q, "lowest_right"), F=trip(q, "F"), speed=u[0], rows_failed=sum(r["failed"] for x in rr for r in x),
                 decided=q["decided"], undecided=q["undecided"], wrong_if_undecided_counts={n: q[n]["wrong"] + q["undecided"] for n in R.OUT}, spread=trip(q, "spread"), speed_all_rows=u[1], speed_40fs=w[0], speed_40fs_all_rows=w[1],
                 pairs_without_a_failed_arm=len(good), wrong_ones=trip(q, "wrong_ones"), wrong_zeros=trip(q, "wrong_zeros"))
        if t["rows_failed"]:
            a = R.batch(ZF[0][:, :, j], ZF[1][:, :, j], ax, free); t["wrong_all_finite"], t["decided_all_finite"], t["F_all_finite"], t["lowest_right_all_finite"] = trip(a, "wrong"), a["decided"], trip(a, "F"), trip(a, "lowest_right")
            if good:
                g = R.batch(Z[0][good][:, :, j], Z[1][good][:, :, j], ax, free); t["wrong_whole_pairs"], t["slots_whole_pairs"], t["F_whole_pairs"], t["lowest_right_whole_pairs"] = trip(g, "wrong"), g["decided"], trip(g, "F"), trip(g, "lowest_right")
        rec["test"].append(t); det["test"].append(dict(noise_scale=sc, where={n: [(ps[i], k) for i, k in q[n]["where"]] for n in R.OUT}, mean_shift=trip(q, "mean_shift")))
    t1 = [t for t in rec["test"] if t["noise_scale"] == 1]
    rec["works"] = (not any(best["wrong_noise_free"].values()) and not any(t1[0]["wrong"].values()) and not t1[0]["rows_failed"]) if t1 else None
    out.append(rec); det.update(axes={n: list(ax[n]) for n in R.OUT}, read_end=best["read_end"], clock=c); details.append(det)

name = "recount_second" if KEY == "Z" else "recount_read_" + KEY
res = dict(code="second", made_by="recount", written=time.strftime("%Y-%m-%d %H:%M:%S"), read=KEY, files={k: v["sha256"] for k, v in IO.FILES.items()}, open_points=__doc__.split("\n\n")[1].splitlines(), sets=out)
json.dump(res, open(os.path.join(HERE, name + ".json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
json.dump(dict(read=KEY, sets=details), open(os.path.join(HERE, name + "_details.json"), "w", encoding="utf-8"), allow_nan=False)
f3 = lambda d, p: " / ".join("-" if d[n] is None else p % d[n] for n in R.OUT)
for r in out:
    print("\n%s  %s %s %s form %s   chosen %.3f %s   (first rule: %s, 40-fs rule: %s)   works: %s" % (r["name"], r["geometry"], r["design"] or "", r["contact"] or "%s ohm um" % r["R_ohm_um"], r["form"], r["chosen_clock"], r["chosen_note"], r["chosen_clock_first_rule"], r["chosen_clock_40fs"], r["works"]))
    for x in r["clocks"]:
        print("  %.3f end %.3f  size %.4f %.4f angle %6.2f wave %.4f | margin %s | F %s | wrong %s of %d, free %s | u %.3f free %.3f 40fs %.3f | %s %s" % (x["clock"], x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"], f3(x["margin"], "%.4f"),
              f3(x["F"], "%.2f"), f3(x["wrong_tuning"], "%d"), x["slots_tuning"], f3(x["wrong_noise_free"], "%d"), x["speed_thermal"], x["speed_noise_free"], x["speed_thermal_40fs"], "admissible" if x["admissible"] else "NOT", x["why_not"]))
    for t in r["test"]:
        print("  noise x %-3g  pairs %d slots %d decided %d | wrong %s | lowest right %s | F %s | spread %s | speed %s all %.3f 40fs %s | failed %d" % (t["noise_scale"], t["pairs"], t["slots"], t["decided"], f3(t["wrong"], "%d"), f3(t["lowest_right"], "%.3f"), f3(t["F"], "%.2f"),
              f3(t["spread"], "%.5f"), "-" if t["speed"] is None else "%.3f" % t["speed"], t["speed_all_rows"], "-" if t["speed_40fs"] is None else "%.3f" % t["speed_40fs"], t["rows_failed"]), end="")
        print("   [undecided as wrong %s; whole pairs %s of %s; all finite %s of %s]" % (f3(t["wrong_if_undecided_counts"], "%d"), f3(t["wrong_whole_pairs"], "%d") if "wrong_whole_pairs" in t else "-", t.get("slots_whole_pairs"), f3(t["wrong_all_finite"], "%d"), t["decided_all_finite"]) if t["rows_failed"] else "")
p = os.path.join(HERE, name + ".json"); print("\n%s  SHA-256 %s  %s" % (os.path.basename(p), hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S")))
