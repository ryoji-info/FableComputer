import os; import sys, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tests3 as T, cell3 as C
a = [T.zread("t3b_" + l)[3]["y"][6:9, 2] for l in "MG"]; b = [T.zread("t2q_" + l)[3]["y"][:3, 2] for l in "MG"]
for i, lev in enumerate(T.CLKS):
    e = [100 * np.abs(y[1][i] - y[0][i]) / np.abs(y[0][i]) for y in (b, a)]; print("quarter cell, clock 0.002, level %+.2f: law G against law M, 240 cells %.4f / %.4f %%, 480 cells %.4f / %.4f %%" % (lev, e[0][:3].max(), e[0].max(), e[1][:3].max(), e[1].max()))
import glob, json, os
S = set(); n = 0
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "model", "second", "rows*", "*.json")):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as ex:
        print("not read", f, ex); continue
    for r in (d.get("rows", []) if isinstance(d, dict) else []):
        if isinstance(r, dict) and r.get("seed") is not None: S.add(int(r["seed"])); n += 1
import drive3 as D
mine = {r["seed"] for r in D.stored().values() if r["seed"] is not None}; print("round 1's second code: %d rows with a seed, %d different, from %d to %d; common with mine (%d, from %d to %d): %d" % (n, len(S), min(S), max(S), len(mine), min(mine), max(mine), len(S & mine)))
