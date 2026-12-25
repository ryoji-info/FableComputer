# -*- coding: utf-8 -*-
"""recount2.py - the recount of the first code's rows with noise, round 2 (stage A and stage B, part B1).

Reads  first\\rows\\tune_*, test_*, old_*, kap1_*, fine_*  and  first\\b_rows\\tune_*, test_*, half_*, fine_*, finehalf_*
Writes recount_first.json (layout: common\\result_schema2.md, part 2, "made_by": "recount") and prints tables.
Opens no result, choice, count or report file of the driver.  Everything comes from the stored phasors (reader2.py)."""
import glob
import json
import os
import sys
import time

import numpy as np

import reader2 as R

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
OUTFILE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "recount_first.json")

# sets, clocks, nominal clocks: PLAN2.md section 3, plan2_values.json, design\design_choice2.json (nominal_clocks, clocks)
STAGE_A = [
    ("M220-M-85", "M220", "M", 0.85, 0.140, [0.100, 0.140]),
    ("MC2-M-85", "MC2", "M", 0.85, 0.130, [0.130, 0.150]),
    ("M220-G-85", "M220", "G", 0.85, 0.140, [0.100, 0.140, 0.180, 0.220, 0.260]),
    ("MC2-G-85", "MC2", "G", 0.85, 0.190, [0.130, 0.150, 0.170, 0.190, 0.210]),
    ("A85-G-85", "A85", "G", 0.85, 0.185, [0.125, 0.145, 0.165, 0.185, 0.200]),
    ("A40-G-40", "A40", "G", 0.40, 0.255, [0.165, 0.195, 0.225, 0.255, 0.275]),
    ("MC2-G-40", "MC2", "G", 0.40, 0.270, [0.150, 0.190, 0.230, 0.270, 0.310]),
]
STAGE_B = [("P6N-M", "quarter", "M", 0.85, 0.120, [0.120]), ("P6N-G", "quarter", "G", 0.85, 0.120, [0.120]),
           ("P6D-M", "quarter", "M", 0.85, 0.060, [0.060]), ("P6D-G", "quarter", "G", 0.85, 0.060, [0.060])]


def num(x):
    return None if x is None or not np.isfinite(x) else float(x)


def tuning_clock(rows, clock):
    """noise-free pair and the pairs with noise at a clock"""
    here = [r for r in rows if abs(r["desc"]["clock"] - clock) < 1e-12]
    nf = R.pairs([r for r in here if r["desc"]["noise_scale"] == 0])
    ns = R.pairs([r for r in here if r["desc"]["noise_scale"] != 0])
    assert len(nf) == 1, "one noise-free pair expected, found %d" % len(nf)
    assert all(r["desc"]["noise_scale"] == 1 for p in ns for r in p)
    return nf[0], ns


def clock_entry(clock, nf, prs):
    ends, j = R.tune(nf, prs)
    e = ends[j]
    c, cal, s = e["count"], e["nf"]["cal"], e["nf"]["sizes"]
    adm, why, um, hm = R.admissible(nf, e, prs)
    ent = dict(clock=clock, read_end=e["read_end"], size0=s["size0"], size1=s["size1"], angle_deg=s["angle_deg"], wave_unequal=s["wave_unequal"],
               margin={o: cal[o][2] for o in R.OUT}, F=c["F"], wrong_tuning=c["wrong"], slots_tuning=c["slots_planned"],
               slots_read_tuning=c["slots_read"], rows_lost_tuning=c["rows_lost"], wrong_noise_free=e["nf"]["wrong"],
               speed_noise_free=um, density_min_noise_free=hm, speed_with_noise=num(c["speed_with_noise"]),
               density_min_with_noise=num(c["density_min_with_noise"]), admissible=bool(adm), why_not=why,
               # further numbers of the recount
               pairs_tuning=len(prs), axis_deg={o: float(np.degrees(cal[o][0])) for o in R.OUT}, threshold={o: cal[o][1] for o in R.OUT},
               spread=c["spread"], lowest_right_tuning=c["lowest_right"], mean_shift=c["mean_shift"],
               distance_of_the_mean_phasors=s["distance_of_the_mean_phasors"], largest_wave_for_equal_bits=s["largest_wave_for_equal_bits"],
               all_read_ends=[dict(read_end=q["read_end"], margin={o: q["nf"]["cal"][o][2] for o in R.OUT}, F=q["count"]["F"],
                                   wrong_tuning=q["count"]["wrong"], wrong_noise_free=q["nf"]["wrong"], wave_unequal=q["nf"]["sizes"]["wave_unequal"],
                                   slots_read=q["count"]["slots_read"]) for q in ends])
    return ent, e, j


def test_entry(clock, why, scale, prs, e, j, variant, width):
    c = R.count(prs, j, e["nf"]["cal"], e["nf"]["v0"])
    return dict(clock=clock, why=why, noise_scale=scale, W_um=width, pairs=c["pairs"], slots_planned=c["slots_planned"], slots_read=c["slots_read"],
                rows_lost=c["rows_lost"], slots_lost=c["slots_lost"], wrong=c["wrong"], lowest_right=c["lowest_right"], F=c["F"],
                speed_with_noise=num(c["speed_with_noise"]), density_min_with_noise=num(c["density_min_with_noise"]), variant=variant,
                read_end=R.READ_ENDS[j], spread=c["spread"], mean_shift=c["mean_shift"], wrong_slots_pair_slot_output=c["wrong_slots"],
                speed_with_noise_rows_not_lost=num(c["speed_with_noise_rows_not_lost"]),
                density_min_with_noise_rows_not_lost=num(c["density_min_with_noise_rows_not_lost"]))


def one_set(name, arm, law, ps, nominal, clocks, folder, stage):
    d = os.path.join(FIRST, folder)
    files = []
    f = os.path.join(d, "tune_%s.json" % name)
    job, rows = R.load(f)
    files.append(f)
    have = sorted({r["desc"]["clock"] for r in rows})
    entries, frozen, tests = [], {}, []
    for c in have:
        nf, prs = tuning_clock(rows, c)
        ent, e, j = clock_entry(c, nf, prs)
        entries.append(ent)
        frozen[c] = (e, j, nf)
    adm = [x for x in entries if x["admissible"]]
    chosen = max(adm, key=lambda x: min(x["F"]["SUM"], x["F"]["CARRY"]))["clock"] if adm else None
    kap = sorted({r["desc"]["kappa"] for r in rows})

    def why(c):
        n, o = abs(c - nominal) < 1e-12, chosen is not None and abs(c - chosen) < 1e-12
        return "nominal and own choice" if n and o else "nominal" if n else "own choice" if o else "neither nominal nor chosen by the rule"

    for f in sorted(glob.glob(os.path.join(d, "test_%s_c*.json" % name))):
        jb, rw = R.load(f)
        files.append(f)
        for c in sorted({r["desc"]["clock"] for r in rw}):
            for n in sorted({r["desc"]["noise_scale"] for r in rw}):
                sel = [r for r in rw if r["desc"]["clock"] == c and r["desc"]["noise_scale"] == n]
                e, j, _ = frozen[c]
                W = sorted({r["desc"].get("W_um_equivalent") or r["desc"]["W"] / n ** 2 for r in sel})
                tests.append(test_entry(c, why(c), n, R.pairs(sel), e, j, "", W[0]))
    # variants
    f = os.path.join(d, "old_%s.json" % name)
    if stage == "A" and os.path.exists(f):
        jb, rw = R.load(f)
        files.append(f)
        c = rw[0]["desc"]["clock"]
        e, j, _ = frozen[c]
        tests.append(test_entry(c, why(c), 1, R.pairs(rw), e, j, "noise of round 1", 0.686))
    f = os.path.join(d, "kap1_%s.json" % name)
    if stage == "A" and os.path.exists(f):
        jb, rw = R.load(f)
        files.append(f)
        c = rw[0]["desc"]["clock"]
        nf = R.pairs([r for r in rw if r["desc"]["noise_scale"] == 0])[0]
        j = frozen[c][1]                                               # read end of the set's tuning rows at that clock
        e = dict(read_end=R.READ_ENDS[j], nf=R.noise_free(nf[0]["Z"][j, 1:], nf[1]["Z"][j, 1:]))
        t = test_entry(c, why(c), 1, R.pairs([r for r in rw if r["desc"]["noise_scale"] == 1]), e, j, "kappa 1", 0.686)
        s = e["nf"]["sizes"]
        t["noise_free_of_the_variant"] = dict(sizes=s, margin={o: e["nf"]["cal"][o][2] for o in R.OUT}, wrong=e["nf"]["wrong"],
                                              speed=max(r["umax"] for r in nf), density_min=min(r["hmin"] for r in nf),
                                              axis_deg={o: float(np.degrees(e["nf"]["cal"][o][0])) for o in R.OUT}, threshold={o: e["nf"]["cal"][o][1] for o in R.OUT})
        tests.append(t)
    own = [("fine_", "twice the cells")] if stage == "A" else [("half_", "half the time step"), ("fine_", "twice the cells"),
                                                               ("finehalf_", "twice the cells, half the time step of that grid")]
    for pre, label in own:                                             # everything from the file's own tuning rows
        f = os.path.join(d, "%s%s.json" % (pre, name))
        if not os.path.exists(f):
            continue
        jb, rw = R.load(f)
        files.append(f)
        c = rw[0]["desc"]["clock"]
        nf = R.pairs([r for r in rw if r["desc"]["noise_scale"] == 0])
        assert len(nf) == 1
        ns = [r for r in rw if r["desc"]["noise_scale"] == 1]
        tu = [r for r in ns if "_ft1_" in r["desc"]["tag"] or "_t1_" in r["desc"]["tag"]]
        te = [r for r in ns if "_fn1_" in r["desc"]["tag"] or "_n1_" in r["desc"]["tag"]]
        assert len(tu) + len(te) == len(ns)
        ent, e, j = clock_entry(c, nf[0], R.pairs(tu))
        t = test_entry(c, why(c), 1, R.pairs(te), e, j, label, 0.686)
        t["tuning_of_the_variant"] = ent
        tests.append(t)
    nom = [t for t in tests if abs(t["clock"] - nominal) < 1e-12 and t["noise_scale"] == 1 and t["variant"] == ""]
    nf_ok = [x for x in entries if abs(x["clock"] - nominal) < 1e-12]
    works = None
    if nom and nf_ok:
        w0 = nf_ok[0]["wrong_noise_free"]
        works = bool(all(w0[o] == 0 and nf_ok[0]["margin"][o] > 0 for o in R.OUT) and nom[0]["rows_lost"] == 0 and all(nom[0]["wrong"][o] == 0 for o in R.OUT))
    s = dict(name=name, arm=arm, law=law, friction_ps=ps, kappa=kap[0], noise_sigma_nm=job["noise_sigma_nm"], W_um=0.686, clocks=entries,
             chosen_clock=chosen, nominal_clock=nominal, tests=tests, works=works, clocks_planned=clocks, clocks_found=have,
             row_files=[os.path.relpath(x, FIRST) for x in files])
    if stage == "B":
        s["drift_J"] = sorted({r["desc"]["J"] for r in rows})[0]
    return s


def table(s):
    print("\n== %s  (arm %s, law %s, %.2f ps, kappa %s)  clocks %s  chosen %s  nominal %s  works %s" %
          (s["name"], s["arm"], s["law"], s["friction_ps"], s["kappa"], s["clocks_found"], s["chosen_clock"], s["nominal_clock"], s["works"]))
    t3 = lambda d, f="%.4f": " / ".join("-" if d[o] is None else f % d[o] for o in R.OUT)
    for c in s["clocks"]:
        print("  tuning %.3f end %.3f sizes %.4f %.4f angle %.2f wave %.4f margin %s F %s wrong %s of %d nf-wrong %s lost %d | nf speed %.4f dens %.4f | noise speed %.4f dens %.4f | %s %s"
              % (c["clock"], c["read_end"], c["size0"], c["size1"], c["angle_deg"], c["wave_unequal"], t3(c["margin"]), t3(c["F"], "%.2f"), t3(c["wrong_tuning"], "%d"),
                 c["slots_read_tuning"], t3(c["wrong_noise_free"], "%d"), c["rows_lost_tuning"], c["speed_noise_free"], c["density_min_noise_free"],
                 c["speed_with_noise"], c["density_min_with_noise"], "admissible" if c["admissible"] else "NOT admissible:", c["why_not"]))
    for t in s["tests"]:
        print("  test %.3f scale %g %-22s [%s] pairs %d slots %d of %d rows lost %d wrong %s lowest %s F %s speed %.4f dens %.4f end %.3f"
              % (t["clock"], t["noise_scale"], t["variant"] or "-", t["why"], t["pairs"], t["slots_read"], t["slots_planned"], t["rows_lost"], t3(t["wrong"], "%d"),
                 t3(t["lowest_right"], "%.3f"), t3(t["F"], "%.2f"), t["speed_with_noise"], t["density_min_with_noise"], t["read_end"]))
        if t["wrong_slots_pair_slot_output"]:
            print("       wrong [pair, slot, output]:", t["wrong_slots_pair_slot_output"][:40], "..." if len(t["wrong_slots_pair_slot_output"]) > 40 else "")


if __name__ == "__main__":
    sets = []
    for s in STAGE_A:
        sets.append(one_set(*s, folder="rows", stage="A"))
        table(sets[-1])
        if s[0] == "A40-G-40":
            # same arm, law, friction time and clocks (ROWS.md; design_choice2.json, "A40_is_A85"): one set of rows for two names
            import copy
            t = copy.deepcopy(sets[-1])
            t.update(name="A85-G-40", arm="A85", same_rows_as="A40-G-40")
            later = t
    sets.append(later)
    print("\n== A85-G-40: the same rows as A40-G-40")
    nA = len(sets)
    for s in STAGE_B:
        sets.append(one_set(*s, folder="b_rows", stage="B"))
        table(sets[-1])
    out = dict(code="first", made_by="recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), reader="reader2.py, written from Appendix C and PLAN2.md 1.5, 1.6",
               note="sets 0 to %d are stage A (A85-G-40 has the rows of A40-G-40), the rest is stage B, part B1. F, thresholds and margins of a test are frozen from the "
                    "tuning rows of its clock. A slot counts as read if both arms' read periods ended before the loss of the row." % (nA - 1), sets=sets)
    with open(OUTFILE, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, allow_nan=False)
    print("\nwritten", OUTFILE, time.strftime("%H:%M:%S"))
