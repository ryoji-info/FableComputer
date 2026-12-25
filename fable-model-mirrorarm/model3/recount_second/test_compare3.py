# -*- coding: utf-8 -*-
"""Does the comparison see a wrong number?  Single entries of a COPY of the driver's result file are changed (one at a time); the two programs that compare (make_report3.py: the verdict of a line; compare3.py: the list of
entries that differ) must each show exactly the change.  The copies lie in this folder (mutated_*.json, removed at the end); the driver's file is only read."""
import contextlib, copy, io, json, os, random, re, time

import reader3 as R

SRC = os.path.join(R.SECOND, "c2_result3_second.json")
ORIG = json.load(open(SRC, encoding="utf-8"))
TMP, OUT = os.path.join(R.HERE, "mutated_result.json"), os.path.join(R.HERE, "mutated_report.md")


def run(name, swaps):
    s = open(os.path.join(R.HERE, name), encoding="utf-8").read()
    for a, b in swaps:
        assert a in s, a
        s = s.replace(a, b)
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        exec(compile(s, name, "exec"), {"__name__": "__main__", "__file__": os.path.join(R.HERE, name)})
    return f.getvalue()


def both(data):
    json.dump(data, open(TMP, "w", encoding="utf-8"))
    p = 'os.path.join(R.SECOND, "c2_result3_second.json")'
    a = run("make_report3.py", [(p, repr(TMP)), ('open(H("REPORT.md"), "w"', "open(%r, \"w\"" % OUT)])
    b = run("compare3.py", [(p, repr(TMP)), ('open(os.path.join(R.HERE, "compare3.json"), "w"', "open(%r, \"w\"" % OUT)])
    return int(re.search(r"lines confirmed: (\d+) of", a).group(1)), int(re.search(r"entries that differ: (\d+)", b).group(1)), int(re.search(r"first table: (\d+) of", a).group(1))


def at(x, path):
    for k in path[:-1]:
        x = x[k]
    return x, path[-1]


names = [s["name"] for s in ORIG["sets"]]
I = names.index
q = lambda L, **k: next(i for i, x in enumerate(ORIG["analogue"][L]) if all(x[a] == b for a, b in k.items()))
t = lambda s, **k: next(i for i, x in enumerate(ORIG["sets"][I(s)]["tests"]) if all(x[a] == b for a, b in k.items()))
M = [("G3-85, program mode 1, x 2: one wrong OR more", ("sets", I("G3-85"), "tests", t("G3-85", kind="program_mode_1", noise_scale=2), "wrong_OR"), 1),
     ("G7-40, random, x 2: one wrong bit0 more", ("sets", I("G7-40"), "tests", t("G7-40", noise_scale=2), "wrong", "bit0"), 1),
     ("HS-85, x 1: one wrong level more", ("sets", I("HS-85"), "tests", t("HS-85", noise_scale=1), "wrong_level"), 1),
     ("C0 0.40 ps, x 1: one lost row more", ("sets", 1, "tests", 0, "rows_lost"), 1),
     ("ACC-40, 96-slot hold, x 2: one wrong update more", ("sets", I("ACC-40"), "tests", t("ACC-40", kind="hold_96", noise_scale=2), "wrong_updates"), 1),
     ("ACC-85, toggle, x 1, s 0: one wrong read more", ("sets", I("ACC-85"), "tests", t("ACC-85", kind="toggle", noise_scale=1, s_stage=0), "reads_against_ideal_sequence", "wrong"), 1),
     ("SER-85, x 2, s 1: one wrong word more", ("sets", I("SER-85"), "tests", t("SER-85", noise_scale=2, s_stage=1), "wrong_words"), 1),
     ("SER-40, x 1, s 1: one wrong carry more", ("sets", I("SER-40"), "tests", t("SER-40", noise_scale=1, s_stage=1), "wrong_carries"), 1),
     ("Q3 0.85 ps, w 0.7, corrected, x 1: one wrong less", ("analogue", "Q3", q("Q3", friction_ps=0.85, w=0.7, grid="5x5", arm="A85", variant="corrected", noise_scale=1), "wrong"), -1),
     ("Q3 A85S 0.40 ps, x 2: one wrong more", ("analogue", "Q3", q("Q3", friction_ps=0.4, arm="A85S", noise_scale=2), "wrong"), 1),
     ("Q3 0.40 ps, w 0.7, uncorrected, x 1: one more in the first 8", ("analogue", "Q3", q("Q3", friction_ps=0.4, w=0.7, grid="5x5", arm="A85", variant="uncorrected", noise_scale=1), "first_8_per_point", "wrong"), 1),
     ("Q2 0.40 ps, w 0.7, sign -1, corrected, x 2: one right less", ("analogue", "Q2", q("Q2", friction_ps=0.4, w=0.7, sign_B=-1, variant="corrected", noise_scale=2), "right"), -1),
     ("Q2 0.85 ps, w 0.7, corrected, x 1: one right more near zero", ("analogue", "Q2", q("Q2", friction_ps=0.85, w=0.7, sign_B=1, variant="corrected", noise_scale=1), "near_zero", "right"), 1),
     ("Q1 0.85 ps, x 2: width 1e-5 larger", ("analogue", "Q1", q("Q1", friction_ps=0.85, noise_scale=2), "width_std_u_minus_x"), 1e-5),
     ("table W 0.7912, 0.40 ps: u[17] 1e-5 larger", ("analogue", "tables", next(i for i, x in enumerate(ORIG["analogue"]["tables"]) if x["W_over_W0"] == 0.7912 and x["friction_ps"] == 0.4 and x["arm_type"] == "A85"), "u", 17), 1e-5)]
base = both(ORIG)
print("driver's file as it is: %d lines confirmed, %d entries that differ, %d lines of the first table confirmed" % base)
bad = 0
for what, path, d in M:
    x = copy.deepcopy(ORIG)
    o, k = at(x, path)
    o[k] += d
    r = both(x)
    ok = r == (base[0] - 1, base[1] + 1, base[2] - (not what.startswith("table W")))                     # the first table shows no table Lambda(x)
    bad += not ok
    print("%s  %-68s lines confirmed %d, entries that differ %d, first table %d" % ("seen  " if ok else "MISSED", what, *r))
for p in (TMP, OUT):
    os.remove(p)
print(time.strftime("%Y-%m-%d %H:%M:%S"), "planted errors", len(M), "missed", bad)
