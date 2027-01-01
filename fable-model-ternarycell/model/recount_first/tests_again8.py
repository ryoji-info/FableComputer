# -*- coding: utf-8 -*-
"""Recount of the first code: the driver's engine tests repeated with rows and code of my own (one thread).
usage: tests_again8.py start | old | slow | grid | fine ...      each writes tests_again_<name>.json

  start   the held arm with no burst whose lowest density differed by 4.7e-12 in rerun8.py: run once from time 0 and once from just before the first burst
  old     plan 2.7 (i): 12 stored rows of Part VII's sets HS (kind P, g = 1), others than the driver's six, with Part VII's random numbers
  slow    6 stored rows with noise through sim8.py (Part VII's step).  The random numbers are drawn here by my own lines from numpy's SFC64 and smoothed
          by sim8.py itself, so nothing of fast8.py takes part
  grid    plan 2.7 (iii): step and axis from held arms on 214, 428 and 642 cells, and the step carried on to fine cells
  fine    4 stored rows of the addition 'fine' (428 cells, half the time step)"""
import os

for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "1"
import json
import sys
import time
import types

import numpy as np

import arms8 as A
import cell8 as M
import fast8

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first", "rows")
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3", "first", "rows")
load = lambda p: json.load(open(p, encoding="utf-8"))
yy = lambda r: np.array(r["y_re"]) + 1j * np.array(r["y_im"])


def engine(r):
    return A.row(r["kind"], r["levels"], r["g"], "0.85" if r["friction_ps"] == 0.85 else "0.40", eps=r["eps"], noise=r["noise_scale"], seed=r["seed"] or 0, clock=r["clock"])


def save(name, d):
    d = dict(d, made_by="recount", time=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(d, open(os.path.join(HERE, "tests_again_%s.json" % name), "w", encoding="utf-8"), indent=1)
    print(name, json.dumps({k: v for k, v in d.items() if k != "rows"}), flush=True)


def start():
    r = load(os.path.join(ROWS, "T0-85", "d_1.json"))["rows"][0]
    out = {}
    for s in ("zero", "burst"):
        q = fast8.run(A.job([engine(r)], nslots=4), start=s, every=True)
        out["density_difference_started_at_" + s] = float(abs(q["hmin"][0] - r["hmin"]))
        out["output_difference_started_at_" + s] = float(np.abs(q["S"][0] - yy(r)).max())
    save("start", dict(row="T0-85/d_1.json row 0: arm P at H, g = 0 in every slot, no noise", **out))


def old():
    rng = np.random.default_rng(715)
    used = {"HS-85_c0.260_tune_nf_g0_a", "HS-85_c0.260_random_n1_g9_a", "HS-85_c0.260_random_n2_g3_b", "HS-40_c0.375_tune_nf_g1_b", "HS-40_c0.375_random_n1_g20_b", "HS-40_c0.375_random_n2_g33_b"}
    rows, want = [], []
    for fr, clk in (("85", 0.26), ("40", 0.375)):
        for f in ("tune", "random1", "random2"):
            d = load(os.path.join(OLD, "%s_HS-%s.json" % (f, fr)))
            ok = [i for i, r in enumerate(d["rows"]) if r["clock"] == clk and r["tag"] not in used and r["W_over_W0"] == 1.0 and not d["lost"][i]]
            for i in rng.choice(ok, 2, replace=False):
                r = d["rows"][int(i)]
                x = A.row("P", r["levels"], [1.0] * 17, "0.85" if fr == "85" else "0.40", noise=r["noise_scale"], seed=r["seed"] or 0)
                same = all(x[q] == r[q] for q in ("form", "fast", "lv0", "lv1", "gc", "lc", "kappa", "tau", "W"))
                rows.append(x)
                want.append((r["tag"], r["noise_scale"], np.array(d["y_re"][int(i)]) + 1j * np.array(d["y_im"][int(i)]), d["umax"][int(i)], d["hmin"][int(i)], same))
    q = fast8.run(A.job(rows), "philox", start="zero", every=True)
    L = [dict(row=t, noise_scale=n, y=float(np.abs(q["S"][k] - y).max()), speed=float(abs(q["umax"][k] - u)), density=float(abs(q["hmin"][k] - h)), same_arm=s) for k, (t, n, y, u, h, s) in enumerate(want)]
    save("old", dict(what="stored rows of Part VII's sets HS, other rows than the driver's", number=len(L), largest_difference_of_an_output=max(x["y"] for x in L), of_speed=max(x["speed"] for x in L),
                     of_density=max(x["density"] for x in L), same_arm_in_all=all(x["same_arm"] for x in L), seconds=round(q["seconds"], 1), rows=L))


def slow():
    import sim8
    rng = np.random.default_rng(716)
    pick = []
    for s, w in (("R-OO-85", "test_n1"), ("R-SG-40", "test_n2"), ("S-SG-85", "test_n2"), ("B2-OO-40", "test_n1"), ("A8-40", "test_n1"), ("S-SG-40", "test_n1")):
        files = sorted(f for f in os.listdir(os.path.join(ROWS, s)) if f.startswith(w))
        f = files[int(rng.integers(len(files)))]
        i = int(rng.integers(32))
        pick.append((s + "/" + f, i, load(os.path.join(ROWS, s, f))["rows"][i]))
    job = A.job([engine(r) for _, _, r in pick])
    places = job.cell.NN + 2 * job.NX
    kernel = np.concatenate([job.gw[:0:-1], job.gw])

    class Own(sim8.Sim):
        gens = None

        def noise(self, p):
            j = self.job
            if self.gens is None:
                self.gens, self.calls = [np.random.Generator(np.random.SFC64(int(s))) for s in j.seed], 0
            assert self.n == self.calls * j.hold                 # one draw for every interval of 8 steps, in order
            self.calls += 1
            z = np.stack([g.standard_normal((3, places)) for g in self.gens])
            s = [np.stack([np.convolve(z[b, i], kernel, mode="valid") for b in range(j.B)]) for i in range(3)]
            r2 = self.h / p["m"]
            F = s[0] * j.aF * np.sqrt((self.itau + self.kf / p["m"]) * r2)
            return s[2] * j.aI, F / r2, s[1] * j.aP * np.sqrt(r2), np.zeros(j.B)

    t0 = time.time()
    s = Own(job)
    R = M.Reader(job.reads, shape=(job.B, job.NY))
    s.go(None, (R,))
    q = M.finish(job, R)
    L = [dict(file=f, i=i, kind=r["kind"], noise_scale=r["noise_scale"], y=float(np.abs(q["S"][k, :3] - yy(r)).max()), speed=float(abs(s.umax[k] - r["umax"])), density=float(abs(s.hmin[k] - r["hmin"]))) for k, (f, i, r) in enumerate(pick)]
    save("slow", dict(what="stored rows with noise through sim8.py, random numbers drawn here", number=len(L), largest_difference_of_an_output=max(x["y"] for x in L), of_speed=max(x["speed"] for x in L),
                      of_density=max(x["density"] for x in L), seconds=round(time.time() - t0, 1), rows=L))


def grid():
    drv = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first", "test_grid.json"))["friction"]
    out = []
    for fr in ("0.85", "0.40"):
        st = []
        for k in (1, 2, 3):
            q = fast8.run(A.job([A.row(kd, lv * 4, [1.0] * 4, fr) for kd in "PN" for lv in "HL"], nslots=4, k=k), every=True)
            y = dict(zip(("PH", "PL", "NH", "NL"), q["S"][:, 1, 3]))
            S = ((y["PH"] + y["NL"]) - (y["PL"] + y["NH"])) / 2
            st.append((float(abs(S)), float(np.degrees(np.angle(S)))))
        a, b, c = (x[0] for x in st)
        fine = c + (c - b) * (1 / 9) / (1 / 4 - 1 / 9)           # error as the square of the cell, from the two finer grids
        p = [e for e in np.arange(1.0, 3.0, 0.001) if (a - b) / (b - c) <= (1 - 2.0 ** -e) / (2.0 ** -e - 3.0 ** -e)]
        order = float(p[0]) if p else None                       # the order that all three grids together show
        fine2 = c - (b - c) * 3.0 ** -order / (2.0 ** -order - 3.0 ** -order) if order else None
        d = [x for x in drv if x["friction_ps"] == float(fr)][0]
        out.append(dict(friction_ps=float(fr), step=[x[0] for x in st], theta_deg=[x[1] for x in st], step_on_fine_cells=fine, coarse_too_large_percent=100 * (a / fine - 1), order_shown_by_three_grids=order,
                        step_on_fine_cells_with_that_order=fine2, largest_difference_from_the_driver=max([abs(x[0] - g["step"]) for x, g in zip(st, d["grids"])] + [abs(fine - d["step_carried_on_to_fine_cells"])])))
    save("grid", dict(what="step on 214, 428, 642 cells", friction=out))


def fine():
    src = open(os.path.join(HERE, "fast8.py"), encoding="utf-8").read()
    for a, b in (("(job.hold == 8 or not job.has_noise)", "(job.hold == 16 or not job.has_noise)"), ("if not (n & 7):", "if not (n & 15):"), ("assert chunk % (8 * self.NI) == 0", "assert chunk % (16 * self.NI) == 0")):
        assert src.count(a) == 1
        src = src.replace(a, b)
    F = types.ModuleType("fine_engine")
    exec(compile(src, "fast8.py for 428 cells", "exec"), F.__dict__)
    rng = np.random.default_rng(717)
    pick = []
    for fr in ("0.85", "0.40"):
        f = "%s_g%02d.json" % (fr, int(rng.integers(1, 5)))
        R = load(os.path.join(ROWS, "fine", f))["rows"]
        for i in rng.choice(32, 2, replace=False):
            pick.append((f, int(i), R[int(i)]))
    q = F.run(A.job([engine(r) for _, _, r in pick], k=2), "numpy", start="zero", every=True)
    L = [dict(file="fine/" + f, i=i, y=float(np.abs(q["S"][k] - yy(r)).max()), speed=float(abs(q["umax"][k] - r["umax"])), density=float(abs(q["hmin"][k] - r["hmin"]))) for k, (f, i, r) in enumerate(pick)]
    save("fine", dict(what="stored rows of the addition 'fine' run again", number=len(L), largest_difference_of_an_output=max(x["y"] for x in L), of_speed=max(x["speed"] for x in L), of_density=max(x["density"] for x in L),
                      seconds=round(q["seconds"], 1), rows=L))


if __name__ == "__main__":
    for w in sys.argv[1:]:
        t = time.time()
        globals()[w]()
        print("%s took %.0f s" % (w, time.time() - t), flush=True)
