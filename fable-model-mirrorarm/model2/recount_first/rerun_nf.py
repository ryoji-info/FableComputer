# -*- coding: utf-8 -*-
"""rerun_nf.py - noise-free rows run again on the processor with the driver's own module (first\\cell3.py, sim3.py; imported,
never changed), from my own reading of the plan (law, friction time, kappa, contact, levels, lengths typed or taken from
plan2_values.json / design_choice2.json, NOT from the row files), and compared with the stored noise-free rows.

usage: rerun_nf.py all <part> <parts>      every noise-free row of every set, 17 slots
       rerun_nf.py wrong                    nominal clock, first 3 slots, with one wrong value at a time (law, friction time, kappa,
                                            contact, form, edge, rule of the contact): how far the stored rows are from it"""
import json
import os
import sys
import time

import numpy as np

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, FIRST)
import cell3 as M                                                                 # noqa: E402
import sim3                                                                       # noqa: E402
import reader2 as R                                                               # noqa: E402

M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda p: json.load(open(p, encoding="utf-8"))
V = J(os.path.join(M2, "common", "plan2_values.json"))
D = J(os.path.join(M2, "design", "design_choice2.json"))
arms = {k: v for k, v in V["arms"].items() if isinstance(v, dict)}
for a in D["arms"]:
    arms[a["name"]] = a
TAU = {k: v["tau"] for k, v in V["friction_times"].items()}


def plan_sets():
    out = {}
    for s in V["sets_stage_A"]:
        if s["name"] == "A85-G-40":
            continue
        a = arms[s["arm"]]
        cl = s["clocks"] if isinstance(s["clocks"], list) else a["clocks"]
        nom = s["nominal"] if not isinstance(s["nominal"], str) else D["nominal_clocks"].get(s["name"], a.get("nominal_clock"))
        c = a["contact"]
        out[s["name"]] = dict(kind="mirror", lengths=[a["lengths_nm"][k] for k in ("inner_S", "gap", "outer_S")], law=s["law"], clocks=cl, nominal=nom,
                              row=dict(form="V", lv0=a["levels"]["bit0"], lv1=a["levels"]["bit1"], tau=TAU[s["friction"]], gc=c["g_c"], lc=c["l_c_nm"], kappa=0.45),
                              fast=lambda x: {"TL": -x, "TR": x}, folder="rows")
    for n, law, clk, Jd in (("P6N-M", "M", 0.120, 0.0), ("P6N-G", "G", 0.120, 0.0), ("P6D-M", "M", 0.060, 0.05975), ("P6D-G", "G", 0.060, 0.05975)):
        out[n] = dict(kind="quarter", lengths=[136.056, 85.290, 136.056], law=law, clocks=[clk], nominal=clk,
                      row=dict(form="P", lv0={"S1": -0.20}, lv1={"S1": 0.40}, tau=TAU["85"], J=Jd, end="density"), fast=lambda x: {"T": x}, folder="b_rows")
    return out


SETS = plan_sets()


def make(s, clocks, nslots=17, law=None, edge=10.0, carry=True, **kw):
    cell = M.Cell(s["kind"], s["lengths"], (5.0, 5.0, 5.0), None, edge)
    row = dict(s["row"], **{k: v for k, v in kw.items() if k != "form"})
    if "form" in kw:
        row["form"] = kw["form"]
    rows = [dict(row, fast=s["fast"](c), bits=(R.A_BITS if a == "A" else R.B_BITS)[:nslots]) for c in clocks for a in "AB"]
    return M.Job(cell, rows, law or s["law"], npp=400, nslots=nslots, dec=2, carry=carry)


def stored(name, clocks):
    job, rows = R.load(os.path.join(FIRST, SETS[name]["folder"], "tune_%s.json" % name))
    out = []
    for c in clocks:
        for a in "AB":
            r = [r for r in rows if r["desc"]["clock"] == c and r["desc"]["arm"] == a and r["desc"]["noise_scale"] == 0]
            assert len(r) == 1
            out.append(r[0])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "all":
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for i, (name, s) in enumerate(SETS.items()):
            if i % parts != part:
                continue
            t0 = time.time()
            job = make(s, s["clocks"])
            r = sim3.run(job)
            st = stored(name, s["clocks"])
            dz = max(float(np.abs(r["Z"][k] - q["Z"]).max()) for k, q in enumerate(st))
            big = max(float(np.abs(q["Z"]).max()) for q in st)
            du = max(abs(r["umax"][k] - q["umax"]) for k, q in enumerate(st))
            dh = max(abs(r["hmin"][k] - q["hmin"]) for k, q in enumerate(st))
            print("%-10s %2d rows, 17 slots, 5 read ends, %d cells: largest difference of a phasor %.2g (largest phasor %.3f), of umax %.2g, of hmin %.2g; %.0f s, %s"
                  % (name, len(st), job.cell.N, dz, big, du, dh, time.time() - t0, time.strftime("%H:%M:%S")), flush=True)
    elif sys.argv[1] == "wrong":
        n = 3
        for name, s in SETS.items():
            st = stored(name, [s["nominal"]])
            other = "G" if s["law"] == "M" else "M"
            tau2 = TAU["40"] if s["row"]["tau"] == TAU["85"] else TAU["85"]
            cases = [("as the plan says", {}), ("law " + other, dict(law=other)), ("friction time %.4f" % tau2, dict(tau=tau2))]
            if s["kind"] == "mirror":
                cases += [("kappa 0", dict(kappa=0.0)), ("kappa 1", dict(kappa=1.0)), ("no contact", dict(gc=0.0, lc=0.0)), ("contact 50 nm (g_c 0.1650)", dict(gc=0.1650, lc=50.0)),
                          ("clock in form P", dict(form="P")), ("sharp edge of K", dict(edge=0.0)), ("leaving fluid leaves its momentum (round 1)", dict(carry=False))]
            else:
                cases += [("clock in form V", dict(form="V")), ("sharp edge of K", dict(edge=0.0)), ("no drift" if s["row"]["J"] else "drift 0.05975", dict(J=0.0 if s["row"]["J"] else 0.05975)),
                          ("20 ohm um in the path", dict(R=20.0))]
            for label, kw in cases:
                t0 = time.time()
                job = make(s, [s["nominal"]], nslots=n, **kw)
                n0 = 0 if s["row"].get("J") else int(149.0 / job.dt) // 16 * 16                 # without a drift h = h_s is the state at rest: start shortly before slot 0
                r = sim3.run(job, nsteps=job.nsteps - n0, n0=n0)
                a = r["Z"][:, 1, 1:]                                              # read end 42.864, slots 1 ... n - 1
                b = np.array([q["Z"][1, 1:n] for q in st])
                print("%-10s %-46s largest difference of a phasor %.2e of its size | speed %.4f, stored %.4f (all 17 slots)  %.0f s"
                      % (name, label, float((np.abs(a - b) / np.abs(b)).max()), r["umax"].max(), max(q["umax"] for q in st), time.time() - t0), flush=True)
