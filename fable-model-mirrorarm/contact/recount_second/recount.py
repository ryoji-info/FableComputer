# -*- coding: utf-8 -*-
"""Step 2 of the recount: reads the rows with noise of Part VI's second code (folder second2/rows) with reader.py and writes
    recount_second.json            the layout of common/result_schema.md, part 3, "made_by": "recount"
    recount_second_details.json    axes, thresholds, spreads and F at all five read ends, and every wrong decision with its place
    recount_second_tables.md       the same as tables
Input: the row files tune_*, test_*, less_* and common/plan_values.json, nothing else.  Not opened: result_second.json, REPORT.md, rows/choice.json.
The rows of a set are found by their design, contact, law and noise rule, not by the name of the set.

usage: python -B -X utf8 recount.py
Subagent "recount_second" of the contact test, 23 December 2026 (Claude Opus 5.6)."""
import hashlib
import json
import os
import time

import numpy as np

import reader as R

HERE = os.path.dirname(os.path.abspath(__file__))
CONTACT = os.path.dirname(HERE)
ROWS = os.path.join(CONTACT, "second2", "rows")
PLAN = json.load(open(os.path.join(CONTACT, "common", "plan_values.json"), encoding="utf-8")); ADD = PLAN["added_2026_12_23"]
LEVELS = (PLAN["levels"]["bit0"], PLAN["levels"]["bit1"])
ORDER = [1, 2, 3, 4, 0.5, 0.25]


def read_files():
    """[row], every row with its phasors as an array [slot 0 ... 16][read end 0 ... 4]"""
    out, seen = [], {}
    for f in sorted(os.listdir(ROWS)):
        if f.startswith(("tune_", "test_", "less_")) and f.endswith(".json") and not f.endswith(".job.json"):
            raw = open(os.path.join(ROWS, f), "rb").read(); d = json.loads(raw.decode("utf-8")); seen[f] = hashlib.sha256(raw).hexdigest()
            assert d["read_ends"] == R.READ_ENDS, f
            for r in d["rows"]:
                z = np.array(r["Z"], float); assert z.shape == (17, 5, 2), (f, z.shape)
                out.append(dict(r, Z=z[..., 0] + 1j * z[..., 1], file=f))
    return out, seen


def pairs_in(rows):
    """{pair number: (row of arm A, row of arm B)}; every pair must have both arms, once"""
    out = {}
    for r in rows:
        out.setdefault(r["pair"], {})
        assert r["arm"] in "AB" and r["arm"] not in out[r["pair"]], ("arm twice", r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"])
        out[r["pair"]][r["arm"]] = r
    for p, x in out.items():
        assert set(x) == {"A", "B"}, ("arm missing", p, x.keys())
    return {p: (x["A"], x["B"]) for p, x in sorted(out.items())}


def tuning(rows, sset, clock):
    """rules 1 to 9 for one clock"""
    at = [r for r in rows if r["what"] == "tune" and r["clock"] == clock]
    nf = pairs_in([r for r in at if r["scale"] == 0]); th = pairs_in([r for r in at if r["scale"] == 1])
    assert len(nf) == 1 and len(at) == 2 * (len(nf) + len(th)), (sset, clock, len(nf), len(th), len(at))
    (A0, B0), = nf.values(); ends = []
    for j in range(5):
        z0 = (A0["Z"][:, j], B0["Z"][:, j]); ax = R.axes(*z0)
        ends.append(dict(R.read_level(ax, z0, [(a["Z"][:, j], b["Z"][:, j]) for a, b in th.values()]), ax=ax, wrong0=R.wrong_without_noise(ax, *z0)))
    j, smaller = R.choose_read_end(ends); x = ends[j]; z0 = (A0["Z"][:, j], B0["Z"][:, j]); w = R.waves(*z0)
    speed = max(r["umax"] for p in th.values() for r in p); speed0 = max(A0["umax"], B0["umax"])
    slow = [R.slowest_wave(s, A0["J"]) for s in LEVELS]
    why = []
    if any(x["wrong0"].values()):
        why.append("wrong output without noise: " + ", ".join("%s %d" % (o, x["wrong0"][o]) for o in R.OUTPUTS if x["wrong0"][o]))
    if not speed <= R.SPEED_LIMIT:
        why.append("largest fluid speed of the thermal tuning rows %.4f, limit %.3f" % (speed, R.SPEED_LIMIT))
    if not min(slow) >= R.SLOWEST_LIMIT:
        why.append("slowest wave against the drift %.4f, limit %.3f" % (min(slow), R.SLOWEST_LIMIT))
    rec = dict(clock=clock, read_end=R.READ_ENDS[j], size0=w["size0"], size1=w["size1"], angle_deg=w["angle_deg"], wave_unequal=w["wave_unequal"],
               margin={o: x["ax"][o]["m"] for o in R.OUTPUTS}, F=x["F"], wrong_tuning=x["wrong"], slots_tuning=x["slots"], wrong_noise_free=x["wrong0"],
               speed_thermal=speed, speed_noise_free=speed0, slowest_wave=min(slow), rows_failed=sum(bool(r["failed"]) for r in at), admissible=not why, why_not="; ".join(why))
    det = dict(clock=clock, read_end_index=j, smaller_F_at_the_read_ends=smaller, slowest_waves=slow, waves=w["other"], lowest_right=x["lowest"], spread=x["spread"],
               speed_run_thermal=max(r["umax_run"] for p in th.values() for r in p), speed_x0_thermal=max(r["umax_x0"] for p in th.values() for r in p), density_min=min(r["density_min"] for r in at),
               ends=[dict(read_end=R.READ_ENDS[i], axis_deg={o: float(np.degrees(e["ax"][o]["theta"])) for o in R.OUTPUTS}, threshold={o: float(e["ax"][o]["c"]) for o in R.OUTPUTS},
                          margin={o: float(e["ax"][o]["m"]) for o in R.OUTPUTS}, spread=e["spread"], F=e["F"], wrong=e["wrong"], wrong_noise_free=e["wrong0"], lowest_right=e["lowest"]) for i, e in enumerate(ends)],
               wrong_places=[dict(q, pair=list(th)[q["row"]]) for q in x["where"]])
    return rec, det, dict(j=j, ax=x["ax"], z0=z0, f=smaller[j])


def testing(rows, frozen, what, scale, clock):
    """rule 7 for one batch of test rows, everything frozen from the tuning rows of the same clock"""
    at = [r for r in rows if r["what"] == what and r["scale"] == scale]
    if not at:
        return None, None
    assert {r["clock"] for r in at} == {clock}, (what, scale, {r["clock"] for r in at})
    P = pairs_in(at); j = frozen["j"]
    x = R.read_level(frozen["ax"], frozen["z0"], [(a["Z"][:, j], b["Z"][:, j]) for a, b in P.values()])
    A = {r["noise"] for r in at}; assert len(A) == 1, A
    rec = dict(noise_scale=scale, A_n=A.pop(), pairs=len(P), slots=x["slots"], wrong=x["wrong"], lowest_right=x["lowest"], F=x["F"], speed=max(r["umax"] for r in at), rows_failed=sum(bool(r["failed"]) for r in at))
    det = dict(noise_scale=scale, what=what, spread=x["spread"], density_min=min(r["density_min"] for r in at), speed_run=max(r["umax_run"] for r in at), speed_x0=max(r["umax_x0"] for r in at), wrong_places=[dict(q, pair=list(P)[q["row"]]) for q in x["where"]])
    return rec, det


def main():
    rows, seen = read_files(); sets, details, used = [], [], 0
    for s in ADD["sets_with_noise"]:
        mine = [r for r in rows if (r["design"], r["R"], r["law"], r["rule"]) == (s["design"], s["R"], s["law"], s["rule"])]; used += len(mine)
        name = "%s, %g ohm um%s, noise rule %s" % (s["design"], s["R"], ", law %g" % s["law"] if s["law"] else "", s["rule"])
        if not mine:
            print("NO ROWS for", name); continue
        A = {r["noise"] / r["scale"] for r in mine if r["scale"]}; A = sorted(A); assert A[-1] - A[0] < 1e-15, (name, A)
        clocks = sorted({r["clock"] for r in mine if r["what"] == "tune"}); assert clocks == sorted(s["clocks"]), (name, clocks)
        out = [tuning(mine, name, c) for c in clocks]
        good = [i for i, (rec, _, _) in enumerate(out) if rec["admissible"]]; f = [z["f"] for _, _, z in out]
        best = max(good or range(len(out)), key=lambda i: f[i]); chosen = clocks[best]                                # rule 9
        note = "none admissible, best one anyway" if not good else "at the end of the list" if chosen == max(s["clocks"]) else ""
        tested = {r["clock"] for r in mine if r["what"] != "tune"}; assert tested in (set(), {chosen}), (name, "test rows at", tested, "chosen", chosen)
        test, tdet = [], []
        for scale in ORDER:
            a, b = testing(mine, out[best][2], "less" if scale < 1 else "test", scale, chosen)
            if a:
                test.append(a); tdet.append(b)
        c = out[best][0]; one = [t for t in test if t["noise_scale"] == 1]
        works = None if not one else bool(not any(c["wrong_noise_free"].values()) and not any(one[0]["wrong"].values()))
        sets.append(dict(design=s["design"], R=s["R"], law=s["law"], R_bit0=s["R"] * (1 + LEVELS[0]) ** -s["law"], R_bit1=s["R"] * (1 + LEVELS[1]) ** -s["law"], noise_rule=s["rule"], A_n=A[0],
                         clocks=[x[0] for x in out], chosen_clock=chosen, chosen_note=note, test=test, works=works))
        details.append(dict(set=name, names_in_the_rows=sorted({r["set"] for r in mine}), rows=len(mine), clocks=[x[1] for x in out], chosen_clock=chosen, frozen_read_end=R.READ_ENDS[out[best][2]["j"]], test=tdet))
    assert used == len(rows), "rows that belong to no set: %d" % (len(rows) - used)
    dump = lambda name, x: json.dump(x, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1, default=float)
    dump("recount_second.json", dict(code="second", made_by="recount", sets=sets))
    dump("recount_second_details.json", dict(code="second", made_by="recount", made=time.strftime("%Y-%m-%d %H:%M:%S"), row_files=seen, sets=details))
    tables(sets, details)
    print("%d rows of %d files read, %d sets" % (len(rows), len(seen), len(sets)))
    for n in ("recount_second.json", "recount_second_details.json"):
        print(n, hashlib.sha256(open(os.path.join(HERE, n), "rb").read()).hexdigest(), time.strftime("%Y-%m-%d %H:%M:%S"))


def tables(sets, details):
    three = lambda d, f: " / ".join("-" if d[o] is None else f % d[o] for o in R.OUTPUTS); L = []
    for s, d in zip(sets, details):
        L += ["", "### " + d["set"] + ", A_n %.6f, R under bit 0 / bit 1: %.2f / %.2f" % (s["A_n"], s["R_bit0"], s["R_bit1"]), "",
              "| clock | read end | sizes 0, 1 | angle | wave unequal | margins S / C / O | F S / C / O | wrong tuning | wrong noise-free | speed thermal | speed noise-free | slowest | admissible | lowest right (tuning) |", "|" + "---|" * 14]
        for c, e in zip(s["clocks"], d["clocks"]):
            L.append("| %.3f%s | %.3f | %.4f, %.4f | %.2f | %.5f | %s | %s | %s of %d | %s | %.4f | %.4f | %.4f | %s | %s |" % (
                c["clock"], " **chosen**" if c["clock"] == s["chosen_clock"] else "", c["read_end"], c["size0"], c["size1"], c["angle_deg"], c["wave_unequal"], three(c["margin"], "%.5f"), three(c["F"], "%.3f"),
                three(c["wrong_tuning"], "%d"), c["slots_tuning"], three(c["wrong_noise_free"], "%d"), c["speed_thermal"], c["speed_noise_free"], c["slowest_wave"], "yes" if c["admissible"] else "no: " + c["why_not"], three(e["lowest_right"], "%.2f")))
        L += ["", "chosen clock %.3f, read end %.3f%s; works: %s" % (s["chosen_clock"], d["frozen_read_end"], "; " + s["chosen_note"] if s["chosen_note"] else "", s["works"]), ""]
        if s["test"]:
            L += ["| noise | A_n | pairs | slots | wrong S / C / O | lowest right S / C / O | F S / C / O | speed | failed |", "|" + "---|" * 9]
            for t in s["test"]:
                L.append("| %g x | %.6f | %d | %d | %s | %s | %s | %.4f | %d |" % (t["noise_scale"], t["A_n"], t["pairs"], t["slots"], three(t["wrong"], "%d"), three(t["lowest_right"], "%.4f"), three(t["F"], "%.3f"), t["speed"], t["rows_failed"]))
    open(os.path.join(HERE, "recount_second_tables.md"), "w", encoding="utf-8").write("# Recount of the second code's rows with noise: tables\n\nWritten by `recount.py`.\n" + "\n".join(L) + "\n")


if __name__ == "__main__":
    main()
