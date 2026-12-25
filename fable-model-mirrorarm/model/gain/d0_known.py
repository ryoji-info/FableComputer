# -*- coding: utf-8 -*-
"""D0: known numbers.  usage: d0_known.py <b9|swing|onset> <m>
b9     Table B9 of Part VI, column "density" (and "pressure"): held bit states, clock on the whole top gate (form P), third slot, read end 38.864
swing  the stored held states of contact/ref2/held_swing_N.json (contact 57.2 and 150 ohm um, law 0, form P and form V), read end 42.864
onset  Part V's pump onset on 2/2/2 (forms both, pressure, density): start of 0.002, pump at full depth from the start, growth of the drain carrier from 200 to 315 time units"""
import json
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cell import *

torch.set_num_threads(1)
what, m = sys.argv[1], int(sys.argv[2])
fn = os.path.join(HERE, "d0_%s_m%d.json" % (what, m))
SETTLE = 150.0


def phasor(ts, y, tend, w0=2 * math.pi * F0):
    """Part VI's read: y = Im(Z exp(i w0 t)) over the carrier period that ends at tend; t is the program's time (carrier phase from t = 0)"""
    T0 = 2 * math.pi / w0
    tt = tend - T0 + (np.arange(2000) + 0.5) * T0 / 2000
    e = np.exp(-1j * w0 * tt)
    return np.array([2j * np.mean(np.interp(tt, ts, y[:, i]) * e) for i in range(y.shape[1])])


def slots(rows, reads, m, nslot=3, dt_factor=0.75):
    T0 = 1 / F0
    c = Run("quarter", rows, m, dt_factor=dt_factor, envs={"slot": lambda t: window(t - SETTLE, nslot)})
    if not any(r.get("J", 0) for r in rows):
        c.t0 = math.floor(SETTLE / T0) * T0
    nper = int(math.ceil((SETTLE + (nslot - 1) * SLOT + max(reads) - c.t0) / T0)) + 1
    r = c.go(nper, every=5, keep=True, harm=(1,), log=20)
    Z = np.array([phasor(r["ts"], r["raw"]["R"], SETTLE + (nslot - 1) * SLOT + e) for e in reads]).T
    # largest speed up to the last read
    k = int((SETTLE + (nslot - 1) * SLOT + max(reads) - c.t0) / T0) + 1
    return Z, r["umax"][:k].max(0), r


if what == "b9":
    known = {"control, bit 0": (0.515, 0.386, 0.506, 0.360), "control, bit 1": (0.561, 0.304, 0.551, 0.296), "final design, bit 0": (0.423, 0.356, 0.423, 0.351), "final design, bit 1": (0.352, 0.252, 0.345, 0.247)}
    st = [("control, bit 0", 0.0, 0.140, -0.20), ("control, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.05975, 0.060, -0.20), ("final design, bit 1", 0.05975, 0.060, 0.40)]
    rows = [dict(form="P", J=J, src=f, lev={"S1": s}, dr=[("T", 1, A, 0.0, "slot")], name=nm) for f in ("density", "pressure") for nm, J, A, s in st]
    Z, u, r = slots(rows, [38.864], m)
    out = []
    for i, w in enumerate(rows):
        k = known[w["name"]][0 if w["src"] == "density" else 2:][:2]
        out.append(dict(state=w["name"], source=w["src"], wave=float(abs(Z[i, 0])), phase=float(np.degrees(np.angle(Z[i, 0]))), speed=float(u[i]), table_wave=k[0], table_speed=k[1]))
        print("%-20s %-8s wave %.4f (Table B9, third program at 400 cells: %.3f), speed %.4f (%.3f)" % (w["name"], w["src"], abs(Z[i, 0]), k[0], u[i], k[1]), flush=True)
    print("%d cells, %d steps per period, %.0f s" % (21 * m, r["npp"], r["seconds"]))
    json.dump(dict(cells=21 * m, npp=r["npp"], rows=out), open(fn, "w"), indent=1)

elif what == "swing":
    sto = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref2", "held_swing_N.json")))["rows"]
    pick = [s for s in sto if s["law"] == 0.0 and s["R"] in (57.2, 150.0)]
    rows = [dict(form="P" if s["swing"] == "uniform" else "V", R=s["R"], src="density", lev={"S1": lv}, dr=[("T", 1, s["clock"], 0.0, "slot")]) for s in pick for lv in (-0.20, 0.40)]
    Z, u, r = slots(rows, [42.864], m)
    out = []
    for i, s in enumerate(pick):
        a, b = Z[2 * i, 0], Z[2 * i + 1, 0]
        out.append(dict(R=s["R"], form=rows[2 * i]["form"], clock=s["clock"], size0=float(abs(a)), size1=float(abs(b)), unequal=float(abs(b - a)), speed=float(max(u[2 * i:2 * i + 2])),
                        stored_size0=s["size0"], stored_size1=s["size1"], stored_unequal=s["unequal"], stored_speed=s["speed"]))
        o = out[-1]
        print("R %5.1f form %s clock %.2f: sizes %.5f %.5f (stored %.5f %.5f), unequal %.5f (%.5f, ratio %.4f), speed %.4f (%.4f)" % (
            o["R"], o["form"], o["clock"], o["size0"], o["size1"], s["size0"], s["size1"], o["unequal"], s["unequal"], o["unequal"] / s["unequal"], o["speed"], s["speed"]), flush=True)
    print("%d cells, %d steps per period, %.0f s" % (21 * m, r["npp"], r["seconds"]))
    json.dump(dict(cells=21 * m, npp=r["npp"], rows=out), open(fn, "w"), indent=1)

elif what == "onset":
    ps = [round(0.1375 + 0.0025 * i, 4) for i in range(7)] + [round(0.1430 + 0.0005 * i, 4) for i in range(11)]
    ps = sorted(set(ps))
    rows = [dict(stack=(2, 2, 2), len=PART5, form=fm, src=f, seed=0.002, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")], p=p) for fm, f in (("P", "both"), ("P", "pressure"), ("P", "density"), ("V", "both"), ("V", "density")) for p in ps]
    c = Run("quarter", rows, m, dt_factor=0.75)
    r = c.go(79, every=5, log=20)
    Z = np.abs(r["Z"]["R"][1])
    tp = (np.arange(79) + 0.5) / F0
    k = (tp >= 200) & (tp <= 315)
    out = dict(cells=21 * m, npp=r["npp"], onsets={}, rows=[])
    rate = np.array([np.polyfit(tp[k], np.log(Z[k, i]), 1)[0] for i in range(len(rows))])
    for i, w in enumerate(rows):
        out["rows"].append(dict(form=w["form"], source=w["src"], p=w["p"], rate=float(rate[i]), umax=float(r["umax"][:, i].max()), umax_end=float(r["umax"][-1, i])))
    for fm, f in (("P", "both"), ("P", "pressure"), ("P", "density"), ("V", "both"), ("V", "density")):
        j = [i for i, w in enumerate(rows) if w["form"] == fm and w["src"] == f]
        g, p = rate[j], np.array([rows[i]["p"] for i in j])
        x = [i for i in range(len(p) - 1) if g[i] < 0 <= g[i + 1]]
        on = float(p[x[0]] - g[x[0]] * (p[x[0] + 1] - p[x[0]]) / (g[x[0] + 1] - g[x[0]])) if x else None
        out["onsets"]["%s %s" % (fm, f)] = on
        print("form %s, source end '%s': onset %s; rates %s" % (fm, f, on, " ".join("%.4f:%+.4f" % (a, b) for a, b in zip(p, g))), flush=True)
    print("%d cells, %d steps per period, %.0f s" % (21 * m, r["npp"], r["seconds"]))
    json.dump(out, open(fn, "w"), indent=1)
