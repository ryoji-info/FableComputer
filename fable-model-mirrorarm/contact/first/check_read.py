# -*- coding: utf-8 -*-
"""Tests the reading part of rows_first.py without a run: the stored rows of control/source_rows/first.json and first_next.json (this code, no contact, form "density") are put
into the driver's result files under the driver's names, read by the driver, and compared with the numbers that Part VI's package stores for them (source_rows/read.json).
numpy only."""
import json, os, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows_first as F
SR = os.path.join(F.PACK, "control", "source_rows"); want = json.load(open(os.path.join(SR, "read.json"), encoding="utf-8"))["first"]
tmp = tempfile.mkdtemp(prefix="read_"); tf = os.path.join(tmp, "table.json")
json.dump(dict(A_n={"0": 0.0038}, sets=[["N", 0, "B"], ["D", 0, "B"]]), open(tf, "w")); T = F.Table(tf)
new = {"D": "D_R0_B_c0.060", "C": "N_R0_B_c0.140", "N": "N_R0_B_c0.120"}; out = {k: dict(job=dict(rows=[]), Zre=[], Zim=[], umax=[], dead=[], slow0=[], slow1=[]) for k in ("tune", "test")}
for f in ("first.json", "first_next.json"):
    d = json.load(open(os.path.join(SR, f), encoding="utf-8"))
    for i, r in enumerate(d["job"]["rows"]):
        g, rest = r["tag"].split("_", 1); o = out["test" if rest.split("_")[1].startswith("n") and rest.split("_")[1] != "nf" else "tune"]
        o["job"]["rows"].append(dict(r, tag=new[g] + "_" + rest))
        for k in ("Zre", "Zim", "umax", "dead", "slow0", "slow1"):
            o[k].append(d[k][i])
for k, o in out.items():
    json.dump(o, open(os.path.join(tmp, k + "_0.json"), "w"))
choice = F.choose(T, tmp); tab = json.load(open(os.path.join(tmp, "choice.json")))["tuning"]; bad = n = 0


def same(what, a, b, tol=1e-9):
    global bad, n
    n += 1; ok = np.allclose(np.array(a, float), np.array(b, float), atol=tol, rtol=0); bad += not ok
    if not ok:
        print("DIFFERENT", what, a, b)


for des, d, clk in (("D", "D", 0.060), ("C", "N", 0.140), ("N", "N", 0.120)):
    x = [q for q in tab if q["design"] == d and q["clock"] == clk][0]; w = want[des]["density"]
    same(des + " read end", x["t_r"], w["t_r"]); same(des + " sizes", x["sizes"], w["sizes"]); same(des + " angle", x["dphase"], w["dphase"]); same(des + " unequal", x["unequal"], w["unequal"])
    same(des + " margins", [x["axes"][k] for k in ("m_S", "m_C", "m_O")], w["margins"]); same(des + " F", x["F"], w["F_tune"]); same(des + " wrong", x["wrong"], w["wrong_tune"]); same(des + " speeds", [x["umax_nf"], x["umax_tune"]], [w["umax_nf"], w["umax_tune"]])
    res = F.count(T, tmp, [x])
    for a, b in zip(res, w["test"]):
        for k in ("n", "wrong", "lowest", "F", "umax"):
            same("%s test %d x %s" % (des, b["noise"], k), a[k], b[k])
    assert len(res) == len(w["test"]) == 4
print("\nnumbers of the driver's reading compared with source_rows/read.json: %d, different: %d" % (n, bad)); shutil.rmtree(tmp)
