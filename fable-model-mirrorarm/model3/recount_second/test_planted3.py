# -*- coding: utf-8 -*-
"""Does my recount see an error in the rows?  The rows are changed in memory after they are loaded (the files are only read); recount3_ladder.py and recount3_analogue.py then run as they are, with their output in the folder planted\\.
Planted: wrong outputs of single slots, a held level that is not the one the arm had, a lost row.  Expected counts are written down here before the run."""
import contextlib, io, json, math, os, shutil, sys, time

import numpy as np

import reader3 as R

HOME = R.HERE
TMP = os.path.join(HOME, "planted")
os.makedirs(TMP, exist_ok=True)
load0 = R.load
SLOT = 58.581193853837874
log = []


def other(rows, r, k):
    """a noise-free output of the same kind of arm with the OTHER bit"""
    b = 1.0 - r["lam"][k]
    q = next(x for x in rows if x["arm_type"] == r["arm_type"] and x["friction_ps"] == r["friction_ps"] and x["noise_scale"] == r["noise_scale"] and x["clock"] == r["clock"] for j in [k] if x["lam"][j] == b)
    return q["y"][k].copy()


def pick(rows, **k):
    r = [x for x in rows if all(x.get(a) == b for a, b in k.items())]
    assert len(r) == 1, (k, len(r))
    return r[0]


def planted(pattern, folder=R.ROWS):
    rows, f = load0(pattern, folder)
    if pattern == "test_G3-85_*.json":
        r = pick(rows, kind="random", noise_scale=1, group=5, arm="b"); r["y"][7] = other(rows, r, 7); log.append("G3-85 random x1: one arm of group 5 gives the other bit's output in slot 7")
        r = pick(rows, kind="program_mode_2", noise_scale=2, group=3, arm="p"); r["y"][5] = other(rows, r, 5); log.append("G3-85 mode 2 x2: the program arm of group 3 gives the other bit's output in slot 5 (first slot after a change)")
    if pattern == "test_G7-85_*.json":
        r = pick(rows, noise_scale=1, group=0, arm="c"); r["lost"], r["lost_at"], r["loss"] = True, 9 * SLOT + 40.0, 9 * SLOT + 40.0; log.append("G7-85 x1: arm c of group 0 is lost in slot 9 before its read")
    if pattern == "c2_ACC-85_*.json":
        r = pick(rows, kind="toggle", noise_scale=1, s_stage=0, group=3, arm="a"); r["y"][10] = other(rows, r, 10); log.append("ACC-85 toggle x1 s0: the register of group 3 gives the other bit's output in slot 10")
        r = pick(rows, kind="hold_96", noise_scale=1, s_stage=1, group=0, arm="a"); r["lam"][50] = 1.0 - r["lam"][50]; log.append("ACC-85 hold of 96 slots x1 s1: the level held in slot 50 is entered as the other bit")
    if pattern == "c2_SER-40_*.json":
        r = pick(rows, noise_scale=1, s_stage=1, group=2, arm="c"); r["y"][16] = other(rows, r, 16); log.append("SER-40 x1 s1: the carry arm of group 2 gives the other bit's output in slot 16 (last bit of word 2)")
    if pattern == "c2_Q3-85_*.json":
        r = next(x for x in rows if x["noise_scale"] == 1 and x["w"] == 0.5 and x["variant"] == "corrected" and x["group"] == 4 and x["arm"] == "A"); k = 3; r["y"][k] = r["y"][k] + 0.5 * np.exp(-1j * math.radians(34.0)); log.append("Q3-85 w 0.5 corrected x1: arm A of group 4 reads 0.5 too much along the axis in slot 3 (x_A %g, x_B of its partner)" % r["x"][k])
    return rows, f


def run(name):
    s = open(os.path.join(HOME, name), encoding="utf-8").read(); f = io.StringIO()
    with contextlib.redirect_stdout(f):
        exec(compile(s, name, "exec"), {"__name__": "__main__", "__file__": os.path.join(TMP, name)})


R.load, R.HERE = planted, TMP
run("recount3_ladder.py"); run("recount3_analogue.py")
R.load, R.HERE = load0, HOME
a = {s["name"]: s for s in json.load(open(os.path.join(TMP, "part_ladder.json"), encoding="utf-8"))["sets"]}
z = {s["name"]: s for s in json.load(open(os.path.join(HOME, "part_ladder.json"), encoding="utf-8"))["sets"]}
t = lambda S, n, **k: next(x for x in S[n]["tests"] if all(x[p] == q for p, q in k.items()))
bad = 0


def expect(what, got, want):
    global bad
    ok = got == want
    bad += not ok
    print("%s %-86s got %s, expected %s" % ("ok    " if ok else "FAILED", what, got, want))


print("\n".join("planted: " + x for x in log))
x = t(a, "G3-85", kind="random", noise_scale=1); expect("G3-85 random x1: wrong levels; SUM wrong; works", (x["wrong_level"], x["wrong"]["SUM"], a["G3-85"]["works"]), (1, 1, False))
x = t(a, "G3-85", kind="program_mode_2", noise_scale=2); m = x["wrong_AND"] + x["wrong_OR"]; expect("G3-85 mode 2 x2: wrong levels; wrong gate outputs = wrong MAJ = wrong first slots", (x["wrong_level"], m == x["wrong"]["MAJ"] == x["first_slots_after_a_change"]["wrong"]), (1, True)); print("          (gate wrong: %d; the gate's output changes only if a and b differ)" % m)
x = t(a, "G7-85", kind="random", noise_scale=1); expect("G7-85 x1: rows lost, slots lost, slots read; works", (x["rows_lost"], x["slots_lost"], x["slots_read"], x["wrong_level"], a["G7-85"]["works"]), (1, 8, 1016, 0, False))
x = t(a, "ACC-85", kind="toggle", noise_scale=1, s_stage=0); expect("ACC-85 toggle x1 s0: wrong updates, wrong reads against the ideal course, rows with an error", (x["wrong_updates"], x["reads_against_ideal_sequence"]["wrong"], x["rows_with_an_error"], x["where_wrong"]), (1, 1, 1, [[3, 10]]))
x = t(a, "ACC-85", kind="hold_96", noise_scale=1); expect("ACC-85 hold 96 x1: wrong update in slot 50 (the read is right against the ideal course); register differs from the ideal course", (x["wrong_updates"], x["reads_against_ideal_sequence"]["wrong"], x["register_differs_from_ideal"], x["where_wrong"]), (1, 0, 1, [[0, 50]]))
x = t(a, "SER-40", noise_scale=1, s_stage=1); expect("SER-40 x1 s1: wrong sum bits, wrong words", (x["wrong_sum_bits"], x["wrong_words"], x["rows_with_an_error"], a["SER-40"]["works"]), (1, 1, 1, False))
pa, pz = (json.load(open(os.path.join(d, "part_analogue.json"), encoding="utf-8"))["analogue"]["Q3"] for d in (TMP, HOME))
g = lambda L: next(q for q in L if (q["friction_ps"], q["w"], q["grid"], q["arm"], q["variant"], q["noise_scale"]) == (0.85, 0.5, "5x5", "A85", "corrected", 1)); expect("Q3-85 w 0.5 corrected x1: wrong symbols, one point missed once", (g(pa)["wrong"], [m["times"] for m in g(pa)["misses"]], g(pz)["wrong"]), (1, [1], 0))
same = all(json.dumps(a[n]) == json.dumps(z[n]) for n in ("C0-85", "C0-40", "HS-85", "HS-40", "G3-40", "G7-40", "ACC-40", "SER-85")); expect("sets without a planted error come out as before", same, True)
shutil.rmtree(TMP)
print(time.strftime("%Y-%m-%d %H:%M:%S"), "failed", bad, "; frozen recount untouched:", R.sha(os.path.join(HOME, "recount3_second.json")) == "ee913805c494d60aceeeabad46624bfbe633e3988328c3276e3c6f2b5f064d2a")
