# -*- coding: utf-8 -*-
"""Recount of the rows of the second code, round 2, from the stored phasors alone (rules: hread.py; files: rowfiles.py; open points: notes.md, "Readings taken where the text is open").
   recount.py A    stage A, folder rows    -> recount_A.json
   recount.py B1   part B1, folder b_rows  -> recount_B1.json
Both go into recount_second.json by make_recount.py.  Clocks, nominal clocks, laws and friction times are taken from the plan and the design file, not from the row files."""
import json, math, os, sys, time

import numpy as np

import hread as H
import rowfiles as F

PART = sys.argv[1]; PV = json.load(open(os.path.join(F.MODEL2, "common", "plan2_values.json"), encoding="utf-8")); DF = json.load(open(os.path.join(F.MODEL2, "design", "design_choice2.json"), encoding="utf-8")); assert DF["status"] == "READY"
UMAX, HMIN = PV["rules"]["speed_noise_free_at_most"], PV["rules"]["density_noise_free_at_least"]
ROWS, FILES = F.load("rows" if PART == "A" else "b_rows"); IX = F.index(ROWS); nan = np.nan


def plan_sets():
    arm = {a["name"]: a for a in DF["arms"]}; out = []
    if PART == "A":
        for s in PV["sets_stage_A"]:
            c, nom = s["clocks"], s["nominal"]
            if s["name"] == "A85-G-85": c, nom = arm["A85"]["clocks"], arm["A85"]["nominal_clock"]
            elif s["name"] == "A40-G-40": c, nom = arm["A40"]["clocks"], arm["A40"]["nominal_clock"]
            elif s["name"] == "A85-G-40": c, nom = arm["A85"]["clocks_at_040"], arm["A85"]["nominal_clock_at_040"]
            elif isinstance(nom, str): nom = DF["nominal_clocks"][s["name"]]
            out.append(dict(name=s["name"], arm=s["arm"], law=s["law"], friction_ps=PV["friction_times"][s["friction"]]["ps"], clocks=c, nominal=nom, kappa=PV["contact"]["kappa"]))
    else:
        for d in ("N", "D"):
            for law in ("M", "G"):
                q = PV["stage_B"]["B1_part_VI"]["designs"][d]; out.append(dict(name="P6%s-%s" % (d, law), arm="quarter", law=law, friction_ps=0.85, clocks=[q["clock"]], nominal=q["clock"], kappa=None, drift_J=q["drift_J"]))
    return out


def batch(s, what, scale, clock):
    """all pairs of a batch -> pairs, y of arm A and of arm B [pair][slot][read end], mask of the slots that may be read [pair][counted slot][read end], rows.  After a loss the phasors are blanked."""
    ps = sorted({k[4] for k in IX if k[:4] == (s, what, scale, clock)})
    if not ps:
        return None
    ra, rb = ([IX[(s, what, scale, clock, p, a)] for p in ps] for a in "AB"); end = np.arange(17)[:, None] * ra[0]["slot"] + np.array(H.ENDS)[None]; Y = []
    for rr in (ra, rb):
        y = np.array([r["y"] for r in rr])
        for i, r in enumerate(rr):
            y[i][end >= r["loss"]] = nan
        Y.append(y)
    loss = np.array([min(a["loss"], b["loss"]) for a, b in zip(ra, rb)]); read = (end[None] < loss[:, None, None])[:, 1:]; tight = ((end[None] < loss[:, None, None]) & (end[None] >= (loss - ra[0]["record"])[:, None, None])).sum()
    return dict(pairs=ps, A=Y[0], B=Y[1], read=read, rows=ra + rb, tight=int(tight))


three = lambda d, k: {n: d[n][k] for n in H.NAMES}
lost = lambda b: sum(r["lost"] for r in b["rows"])
fast = lambda b, only_whole=False: max((r["umax"] for r in b["rows"] if not (only_whole and r["lost"])), default=None)
thin = lambda b, only_whole=False: min((r["density_min"] for r in b["rows"] if not (only_whole and r["lost"])), default=None)


def reading(free, noisy, j):
    fr, v0 = H.frozen(free["A"][0][:, j], free["B"][0][:, j])
    return (None, None, None) if fr is None else (fr, v0, H.with_noise(noisy["A"][:, :, j], noisy["B"][:, :, j], noisy["read"][:, :, j], fr, v0) if noisy else None)


def part_reading(free, noisy, j):
    """a noise-free row was lost: the rules on the slots that both arms still had before the loss (extra key only)"""
    use = free["read"][0, :, j]; D, S = (free["A"][0][1:, j] - free["B"][0][1:, j])[use], (free["A"][0][1:, j] + free["B"][0][1:, j])[use]; a, b = H.A[use], H.B[use]; o = dict(slots_read=int(use.sum()), slots=[int(k) + 1 for k in np.nonzero(use)[0]])
    if ((a == 1) & (b == 0)).any() and (a == b).any():
        t = math.degrees(np.angle(D[(a == 1) & (b == 0)].mean())); x = np.abs(H.turn(D, t)); o["margin_SUM_of_these_slots"] = float(x[a != b].min() - x[a == b].max()) / 2
    return o


def tests_of(st, what, scale, clock, variant, why, fr, v0, j, own_axes=None):
    b = batch(st["name"], what, scale, clock)
    if b is None:
        return None
    q = H.with_noise(b["A"][:, :, j], b["B"][:, :, j], b["read"][:, :, j], fr, v0); got = int(b["read"][:, :, j].sum()); t = dict(clock=clock, why=why, noise_scale=scale, W_um=b["rows"][0]["W_um"], pairs=len(b["pairs"]), slots_planned=16 * len(b["pairs"]), slots_read=got, rows_lost=lost(b), slots_lost=16 * len(b["pairs"]) - got,
             wrong=three(q, "wrong"), lowest_right=three(q, "lowest_right"), F=three(q, "F"), speed_with_noise=fast(b), density_min_with_noise=thin(b), variant=variant, spread=three(q, "spread"), mean_shift=three(q, "mean_shift"), read_end=H.ENDS[j], where_wrong={n: [[b["pairs"][p], k] for p, k in q[n]["where"]] for n in H.NAMES},
             slots_within_one_record_of_the_loss=b["tight"])
    return t


sets, det = [], []
for st in plan_sets():
    src = st["name"]; note = ""
    if PART == "A" and st["name"] == "A85-G-40" and not any(k[0] == src for k in IX):
        a, b = (next(x for x in DF["arms"] if x["name"] == n) for n in ("A85", "A40")); assert DF["A40_is_A85"] and all(a[k] == b[k] for k in ("lengths_nm", "contact", "levels", "clock")) and a["clocks_at_040"] == b["clocks"] and a["nominal_clock_at_040"] == b["nominal_clock"]
        src, note = "A40-G-40", "no rows of its own; the design file says that A40 is A85 (lengths, contact, levels, clocks and nominal clock compared here: equal), so these are the rows of A40-G-40 once more"
    if not any(k[0] == src for k in IX):
        print("NO ROWS for", st["name"]); continue
    S = dict(st, name=src); clocks, keep, D = [], {}, dict(name=st["name"], clocks=[])
    for c in st["clocks"]:
        f, n = batch(src, "tune", 0, c), batch(src, "tune", 1, c)
        if f is None or n is None:
            print("tuning rows missing", src, c); continue
        rec = dict(clock=c, slots_tuning=16 * len(n["pairs"]), rows_lost_tuning=lost(n), rows_lost_noise_free=lost(f), speed_noise_free=fast(f), density_min_noise_free=thin(f), speed_with_noise=fast(n), density_min_with_noise=thin(n)); why = []; best = None; ends = []
        for j in range(5):
            fr, v0, q = reading(f, n, j)
            if fr is None:
                continue
            ends.append(dict(read_end=H.ENDS[j], frozen=fr, smaller_F=H.smaller(q), noisy={k: {a: b for a, b in q[k].items()} for k in H.NAMES}, slots_read=int(n["read"][:, :, j].sum())))
            if best is None or H.smaller(q) > H.smaller(best[3]):
                best = (j, fr, v0, q)
        if best is None:
            rec.update(read_end=None, size0=None, size1=None, angle_deg=None, wave_unequal=None, **{k: {n_: None for n_ in H.NAMES} for k in ("margin", "F", "wrong_tuning", "wrong_noise_free", "spread", "axis_deg", "threshold", "lowest_right_tuning")}, smaller_F=None, slots_read_tuning=int(n["read"][:, :, 1].sum()))
            rec["noise_free_slots_before_the_loss"] = {str(H.ENDS[j]): part_reading(f, n, j) for j in range(5)}; why.append("a noise-free row was lost (at %s of slot %s)" % tuple(", ".join(x) for x in zip(*[("%.2f" % (r["loss"] % r["slot"]), "%d" % (r["loss"] // r["slot"])) for r in f["rows"] if r["lost"]])))
        else:
            j, fr, v0, q = best; keep[c] = best; s1, s2 = H.sizes(f["A"][0][:, j], f["B"][0][:, j]); w0 = H.wrong_without_noise(v0, fr)
            rec.update(read_end=H.ENDS[j], **s1, margin=three(fr, "margin"), F=three(q, "F"), wrong_tuning=three(q, "wrong"), wrong_noise_free=w0, spread=three(q, "spread"), axis_deg=three(fr, "axis"), threshold=three(fr, "threshold"), lowest_right_tuning=three(q, "lowest_right"), smaller_F=H.smaller(q), sizes_both_arms=s2, slots_read_tuning=int(n["read"][:, :, j].sum()))
            if any(w0.values()):
                why.append("wrong output without noise")
        if rec["speed_noise_free"] > UMAX: why.append("speed without noise %.4f > %.2f" % (rec["speed_noise_free"], UMAX))
        if rec["density_min_noise_free"] < HMIN: why.append("lowest density without noise %.4f < %.2f" % (rec["density_min_noise_free"], HMIN))
        if rec["rows_lost_tuning"]: why.append("%d of %d tuning rows with noise lost" % (rec["rows_lost_tuning"], len(n["rows"])))
        rec.update(admissible=not why, why_not="; ".join(why)); clocks.append(rec); D["clocks"].append(dict(clock=c, ends=ends, where_wrong={k: [[n["pairs"][p], s] for p, s in best[3][k]["where"]] for k in H.NAMES} if best else None))
    ok = [c for c in clocks if c["admissible"]]; own = max(ok, key=lambda c: c["smaller_F"])["clock"] if ok else None; nom = st["nominal"]
    any_best = max((c for c in clocks if c["smaller_F"] is not None), key=lambda c: c["smaller_F"])["clock"]
    out = dict(name=st["name"], arm=st["arm"], law=st["law"], friction_ps=st["friction_ps"], kappa=st["kappa"], noise_sigma_nm=PV["noise"]["sigma_n_nm"], W_um=0.686, clocks=clocks, chosen_clock=own, nominal_clock=nom, clock_with_the_largest_F_of_all=any_best, tests=[], note=note)
    if "drift_J" in st:
        out["drift_J"] = st["drift_J"]
    tested = sorted({k[3] for k in IX if k[0] == src and k[1] in ("test", "less")}, key=lambda c: (c != nom, c))
    for c in tested:
        why = " and ".join(w for w, x in (("nominal", nom), ("own choice", own)) if x == c) or "neither nominal nor chosen by this reading"
        for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
            j, fr, v0, _ = keep[c]; t = tests_of(S, what, sc, c, "", why, fr, v0, j)
            if t:
                out["tests"].append(t)
    # ---- variants at the nominal clock
    for c in sorted({k[3] for k in IX if k[0] == src and k[1] == "r1noise"}):
        j, fr, v0, _ = keep[c]; t = tests_of(S, "r1noise", 1, c, "noise of round 1", "nominal" if c == nom else "?", fr, v0, j); f1 = batch(src, "r1noise", 0, c); f0 = batch(src, "tune", 0, c)
        t["noise_free_pair_against_the_tuning_pair"] = None if f1 is None else float(max(np.abs(f1[a] - f0[a]).max() for a in "AB")); out["tests"].append(t)
    for c in sorted({k[3] for k in IX if k[0] == src and k[1] == "kappa1"}):
        j, fr, v0, _ = keep[c]; f1 = batch(src, "kappa1", 0, c); fr1, v1 = H.frozen(f1["A"][0][:, j], f1["B"][0][:, j]); t = tests_of(S, "kappa1", 1, c, "kappa 1", "nominal" if c == nom else "?", fr1, v1, j); s1, _ = H.sizes(f1["A"][0][:, j], f1["B"][0][:, j])
        t["noise_free_pair"] = dict(s1, read_end=H.ENDS[j], margin=three(fr1, "margin"), axis_deg=three(fr1, "axis"), threshold=three(fr1, "threshold"), wrong_noise_free=H.wrong_without_noise(v1, fr1), speed_noise_free=fast(f1), density_min_noise_free=thin(f1), wrong_with_the_axes_of_kappa_045=H.wrong_without_noise(H.project(f1["A"][0][:, j], f1["B"][0][:, j], fr), fr))
        u = tests_of(S, "kappa1", 1, c, "kappa 1", "nominal", fr, H.project(f1["A"][0][:, j], f1["B"][0][:, j], fr), j); t["with_the_frozen_axes_of_kappa_045"] = {k: u[k] for k in ("wrong", "lowest_right", "F", "spread")}; out["tests"].append(t)
    for c in sorted({k[3] for k in IX if k[0] == src and k[1] == "finetune"}):
        f, n = batch(src, "finetune", 0, c), batch(src, "finetune", 1, c); best = None
        for j in range(5):
            fr, v0, q = reading(f, n, j)
            if best is None or H.smaller(q) > H.smaller(best[3]):
                best = (j, fr, v0, q)
        j, fr, v0, q = best; s1, _ = H.sizes(f["A"][0][:, j], f["B"][0][:, j]); t = tests_of(S, "finetest", 1, c, "twice the cells", "nominal" if c == nom else "?", fr, v0, j)
        t["tuning"] = dict(s1, read_end=H.ENDS[j], margin=three(fr, "margin"), axis_deg=three(fr, "axis"), threshold=three(fr, "threshold"), F=three(q, "F"), wrong_tuning=three(q, "wrong"), rows_lost_tuning=lost(n), wrong_noise_free=H.wrong_without_noise(v0, fr), speed_noise_free=fast(f), density_min_noise_free=thin(f), speed_with_noise=fast(n), density_min_with_noise=thin(n)); out["tests"].append(t)
        j0, fr0, w0, _ = keep[c]; u = tests_of(S, "finetest", 1, c, "", "", fr0, H.project(f["A"][0][:, j0], f["B"][0][:, j0], fr0), j0); t["with_the_frozen_axes_of_the_plans_grid"] = {k: u[k] for k in ("wrong", "lowest_right", "F", "spread")}
    br = sorted({k[1] for k in IX if k[0] == src and k[1].startswith("bridge")})
    if br:
        j = keep[nom][0]; out["bridge"] = []
        for w in br:
            f = batch(src, w, 0, nom); fr, v0 = H.frozen(f["A"][0][:, j], f["B"][0][:, j]); s1, _ = H.sizes(f["A"][0][:, j], f["B"][0][:, j]); r = f["rows"][0]
            out["bridge"].append(dict(what=w, k_edge_nm=r["k_edge_nm"], kappa=r["kappa"], read_end=H.ENDS[j], **s1, margin=three(fr, "margin"), wrong_noise_free=H.wrong_without_noise(v0, fr), speed_noise_free=fast(f), density_min_noise_free=thin(f)))
    t1 = [t for t in out["tests"] if t["variant"] == "" and t["noise_scale"] == 1 and t["clock"] == nom]; c0 = next(c for c in clocks if c["clock"] == nom)
    out["works"] = None if not t1 or c0["read_end"] is None else (not any(c0["wrong_noise_free"].values()) and t1[0]["rows_lost"] == 0 and not any(t1[0]["wrong"].values())); sets.append(out); det.append(D)

name = "recount_%s" % PART
json.dump(dict(code="second", made_by="recount", written=time.strftime("%Y-%m-%d %H:%M:%S"), part=PART, files={k: v["sha256"] for k, v in FILES.items()}, sets=sets), open(os.path.join(F.HERE, name + ".json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
json.dump(det, open(os.path.join(F.HERE, name + "_details.json"), "w", encoding="utf-8"), allow_nan=False)
f3 = lambda d, p: " / ".join("-" if d[n] is None else p % d[n] for n in H.NAMES); g = lambda x, p: "-" if x is None else p % x
for s in sets:
    print("\n%s  arm %s law %s %.2f ps   chosen %s  nominal %s   works %s   %s" % (s["name"], s["arm"], s["law"], s["friction_ps"], g(s["chosen_clock"], "%.3f"), g(s["nominal_clock"], "%.3f"), s["works"], s["note"][:60]))
    for c in s["clocks"]:
        print("  %.3f end %s size %s %s angle %s wave %s | margin %s | F %s | wrong %s of %d (read %s) free %s | u %.4f h %.4f noisy %.3f %.3f | lost %d+%d | %s %s" % (c["clock"], g(c["read_end"], "%.3f"), g(c["size0"], "%.4f"), g(c["size1"], "%.4f"), g(c["angle_deg"], "%.2f"), g(c["wave_unequal"], "%.4f"), f3(c["margin"], "%.4f"), f3(c["F"], "%.2f"),
              f3(c["wrong_tuning"], "%d"), c["slots_tuning"], c["slots_read_tuning"], f3(c["wrong_noise_free"], "%d"), c["speed_noise_free"], c["density_min_noise_free"], c["speed_with_noise"], c["density_min_with_noise"], c["rows_lost_noise_free"], c["rows_lost_tuning"], "ADMISSIBLE" if c["admissible"] else "not:", c["why_not"]))
    for t in s["tests"]:
        print("  test %.3f (%s) x%-3g %s  pairs %d read %d of %d lost rows %d | wrong %s | lowest right %s | F %s | spread %s | u %.3f h %.3f  tight %d" % (t["clock"], t["why"], t["noise_scale"], t["variant"], t["pairs"], t["slots_read"], t["slots_planned"], t["rows_lost"], f3(t["wrong"], "%d"), f3(t["lowest_right"], "%.3f"), f3(t["F"], "%.2f"), f3(t["spread"], "%.5f"), t["speed_with_noise"], t["density_min_with_noise"], t["slots_within_one_record_of_the_loss"]))
    for b in s.get("bridge", []):
        print("  %s edge %g kappa %g end %.3f size %.4f %.4f angle %.2f wave %.4f margin %s u %.4f h %.4f" % (b["what"], b["k_edge_nm"], b["kappa"], b["read_end"], b["size0"], b["size1"], b["angle_deg"], b["wave_unequal"], f3(b["margin"], "%.4f"), b["speed_noise_free"], b["density_min_noise_free"]))
print("\n%s.json written %s, SHA-256 %s" % (name, time.strftime("%H:%M:%S"), F.sha(os.path.join(F.HERE, name + ".json"))))
