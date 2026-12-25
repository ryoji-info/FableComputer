# -*- coding: utf-8 -*-
"""Tests the reading part of rows2_first.py without a run (numpy only): the stored rows of control/source_rows/first.json and first_next.json (this code, no contact, form "density") are put into
result files under the driver's names, read by the driver, and compared with the numbers that Part VI's package stores for them (source_rows/read.json)."""
import copy, json, os, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows2_first as F
SR = os.path.join(F.PACK, "control", "source_rows"); want = json.load(open(os.path.join(SR, "read.json"), encoding="utf-8"))["first"]; tmp = tempfile.mkdtemp(prefix="read_")
S = {"D": ([s for s in F.SETS if s.name == "D_R0_B"][0], 0.060), "C": ([s for s in F.SETS if s.name == "N_R0_B"][0], 0.140), "N": ([s for s in F.SETS if s.name == "N_R0_B"][0], 0.120)}
out = {k: dict(job=dict(rows=[]), Zre=[], Zim=[], umax=[], dead=[], slow0=[], slow1=[]) for k in ("tune", "test")}
for f in ("first.json", "first_next.json"):
    d = json.load(open(os.path.join(SR, f), encoding="utf-8"))
    for i, r in enumerate(d["job"]["rows"]):
        g, arm, rest = r["tag"].split("_", 2); s, clk = S[g]; m = 0 if rest == "nf" else 1 if rest[0] == "t" else int(rest[1]); o = out["test" if rest[0] == "n" and rest != "nf" else "tune"]
        o["job"]["rows"].append(s.row("test" if rest[0] == "n" and rest != "nf" else "tune", "%s_%s_%s" % (s.group(clk), arm, rest), arm, clk, r["noiseA"], r["seed"], m, 0 if rest == "nf" else int(rest.split("_")[-1].lstrip("t"))))
        for k in ("Zre", "Zim", "umax", "dead", "slow0", "slow1"):
            o[k].append(d[k][i])
for k, o in out.items():
    json.dump(o, open(os.path.join(tmp, k + "_0.json"), "w"))
ch = F.choose(tmp, [s for s in F.SETS if s.R == 0]); Dt, D = F.results("tune", tmp), F.results("test", tmp); bad = n = 0; T3 = lambda x: [x[k] for k in F.OUT3]


def same(what, a, b, tol=1e-9):
    global bad, n
    n += 1; ok = np.allclose(np.array(a, float), np.array(b, float), atol=tol, rtol=0); bad += not ok
    if not ok:
        print("DIFFERENT", what, a, b)


for des, (s, clk) in S.items():
    c = copy.deepcopy([c for c in ch if c["name"] == s.name][0]); print("%s: the rule chooses %.3f %s" % (c["name"], c["chosen_clock"], c["chosen_note"])); c["chosen_clock"] = clk; x = F.best_of(c); w = want[des]["density"]
    same(des + " read end", x["read_end"], w["t_r"]); same(des + " sizes", [x["size0"], x["size1"]], w["sizes"]); same(des + " angle", x["angle_deg"], w["dphase"]); same(des + " unequal", x["wave_unequal"], w["unequal"])
    same(des + " margins", T3(x["margin"]), w["margins"]); same(des + " F", T3(x["F"]), w["F_tune"]); same(des + " wrong", T3(x["wrong_tuning"]), w["wrong_tune"]); same(des + " speeds", [x["speed_noise_free"], x["speed_thermal"]], [w["umax_nf"], w["umax_tune"]])
    for m, k, b in zip((1, 2, 3, 4), (20, 10, 32, 32), w["test"]):
        q = F.count(Dt, D, c, "n%d" % m, k)
        for y, z in ((q["slots"], b["n"]), (T3(q["wrong"]), b["wrong"]), (T3(q["lowest_right"]), b["lowest"]), (T3(q["F"]), b["F"]), (q["speed"], b["umax"])):
            same("%s test %d x" % (des, m), y, z)
print("numbers of the driver's reading compared with source_rows/read.json: %d, different: %d" % (n, bad)); shutil.rmtree(tmp)
