# -*- coding: utf-8 -*-
"""own2_nf.py - noise-free rows with my own program (own2.py) against the stored rows of the first code.
Values from the plan (arms of plan2_values.json and design_choice2.json), not from the row files.
usage: own2_nf.py <slots> <factor of the cells> <factor of the steps> <case> <set> [<set> ...]
case: plan | law | tau | kappa0 | kappa1 | round1 (leaving fluid leaves its momentum)"""
import json
import os
import sys
import time

import numpy as np

import own2 as O
import reader2 as R

M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda *p: json.load(open(os.path.join(M2, *p), encoding="utf-8"))
V, D = J("common", "plan2_values.json"), J("design", "design_choice2.json")
ARMS = {k: v for k, v in V["arms"].items() if isinstance(v, dict)}
for a in D["arms"]:
    ARMS[a["name"]] = a
CELLS = {"M220": 198, "MC2": 230, "A85": 214, "A40": 214}                                        # 3.6 nm, as ROWS.md says; the plan leaves the grid to each code
NOM = {"M220-M-85": 0.140, "MC2-M-85": 0.130, "M220-G-85": 0.140, "MC2-G-85": 0.190, "A85-G-85": 0.185, "A40-G-40": 0.255, "MC2-G-40": 0.270}


def values(name):
    arm, law, fr = name.split("-")
    a = ARMS[arm]
    lv = a["levels"]
    return dict(lengths=[a["lengths_nm"][k] for k in ("inner_S", "gap", "outer_S")], lv0=lv["bit0"], lv1=lv["bit1"], gc=a["contact"]["g_c"], lc=a["contact"]["l_c_nm"],
                tau=V["friction_times"][fr]["tau"], law=law, kappa=0.45, N=CELLS[arm])


def stored(name, clock):
    job, rows = R.load(os.path.join(M2, "first", "rows", "tune_%s.json" % name))
    q = {r["desc"]["arm"]: r for r in rows if r["desc"]["noise_scale"] == 0 and abs(r["desc"]["clock"] - clock) < 1e-9}
    return [q["A"], q["B"]]


def wave(Z, i, ns):                                                                              # Z: A and B, read end, slot
    un = [k for k in range(1, ns) if R.A_BITS[k] != R.B_BITS[k]]
    return np.abs(Z[0][i][un] - Z[1][i][un]).mean()


if __name__ == "__main__":
    ns, fN, fT, case = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    for name in sys.argv[5:]:
        v = values(name)
        kw = {}
        if case == "law":
            v["law"] = "G" if v["law"] == "M" else "M"
        if case == "tau":
            v["tau"] = V["friction_times"]["40" if name.endswith("85") else "85"]["tau"]
        if case in ("kappa0", "kappa1"):
            v["kappa"] = float(case[-1])
        if case == "round1":
            kw["carry"] = False
        N = int(round(v.pop("N") * fN / 2) * 2)
        c = NOM[name]
        r = O.run(rows=[(0, c, 0), (1, c, 0)], bits=(R.A_BITS, R.B_BITS), N=N, npp=int(400 * fT), nslots=ns, dec=int(4 * fT), **v, **kw)
        st = stored(name, c)
        S = np.array([q["Z"][:, 1:ns] for q in st])
        Z = r["Z"][:, :, 1:]
        d = np.abs(Z - S) / np.abs(S)
        ratio = (Z / S)[:, :2]
        w = [wave(r["Z"], i, ns) for i in range(5)]
        w0 = [wave([q["Z"] for q in st], i, ns) for i in range(5)]
        print("%-10s %-7s %4d cells, %d slots: largest |own/first - 1| at 38.864, 42.864: %.4f %.4f, median %.4f | own/first in size %.4f, in angle %+.2f deg | wave at 38.9, 42.9, 46.9: own %.4f %.4f %.4f, first %.4f %.4f %.4f | speed %.4f (first %.4f) density %.4f (first %.4f) | %.0f s %s"
              % (name, case, N, ns, d[:, 0].max(), d[:, 1].max(), np.median(d[:, :2]), np.abs(ratio).mean(), np.degrees(np.angle(ratio.mean())), w[0], w[1], w[2], w0[0], w0[1], w0[2],
                 r["umax"].max(), max(q["umax"] for q in st), r["hmin"].min(), min(q["hmin"] for q in st), r["seconds"], time.strftime("%H:%M:%S")), flush=True)
