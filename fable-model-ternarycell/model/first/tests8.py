# -*- coding: utf-8 -*-
"""Tests of PLAN8, 2.7, before any counted row.  Written 27 December 2026.
usage: tests8.py old | engines | grid | hand ...      each writes test_<name>.json and prints its numbers
  old       (i)   stored arm rows of Part VII's round 3 (sets HS-85, HS-40; kind P, g = 1 in every slot), without noise and with noise at scale 1 and 2, all 17 slots, through fast8.py with Part VII's random numbers
  engines         fast8.py against sim8.py (Part VII's step with the clock factor added): both kinds, factors 1, 0, -1 and between, levels that change, lengths of -2 % and +2 %, noise 0, 1, 2; and the end state
  grid      (iii) step and axis from held arms on 214, 428 and 642 cells
  hand      (iv)  a read of one cell made by hand (plain complex numbers from the row file) against the driver's reader
The mirror test (ii) is part (a) of T0 (t0_8.py)."""
import cmath
import json
import math
import os
import sys
import time

import numpy as np

import reader8 as R
import rows8 as W
from rows8 import A, HERE, M, fast8, now

OLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "part7", "model3", "first", "rows"))


def save(name, d):
    W.dump(dict(d, time=now(), engine=W.ENGINE), os.path.join(HERE, "test_%s.json" % name), indent=1); print("test_%s.json" % name, now(), flush=True)


def old():
    pick = [("tune_HS-85.json", "HS-85_c0.260_tune_nf_g0_a"), ("random1_HS-85.json", "HS-85_c0.260_random_n1_g9_a"), ("random2_HS-85.json", "HS-85_c0.260_random_n2_g3_b"), ("tune_HS-40.json", "HS-40_c0.375_tune_nf_g1_b"), ("random1_HS-40.json", "HS-40_c0.375_random_n1_g20_b"), ("random2_HS-40.json", "HS-40_c0.375_random_n2_g33_b")]; rows, want = [], []
    for f, tag in pick:
        d = json.load(open(os.path.join(OLD, f), encoding="utf-8")); k = [r["tag"] for r in d["rows"]].index(tag); r = d["rows"][k]; fr = "%.2f" % r["friction_ps"]
        x = A.row("P", r["levels"], [1.0] * 17, fr, noise=r["noise_scale"], seed=r["seed"]); assert all(x[q] == r[q] for q in ("form", "fast", "lv0", "lv1", "gc", "lc", "kappa", "tau", "W")) and x["lam"] == r["levels"]; rows.append(x); want.append((np.array(d["y_re"][k]) + 1j * np.array(d["y_im"][k]), d["umax"][k], d["hmin"][k]))
    out = []; r = fast8.run(A.job(rows), "philox", every=True); print("%.0f s for %d rows with Part VII's random numbers" % (r["seconds"], len(rows)))
    for n, ((f, tag), (y, u, h)) in enumerate(zip(pick, want)):
        e = dict(file=f, row=tag, noise_scale=rows[n]["noise"], largest_difference_of_y=float(np.abs(r["S"][n] - y).max()), largest_speed=[float(r["umax"][n]), u], lowest_density=[float(r["hmin"][n]), h]); e["speed_and_density_to_the_stored_digits"] = bool(abs(e["largest_speed"][0] - u) < 1e-11 and abs(e["lowest_density"][0] - h) < 1e-11); out.append(e); print(json.dumps(e), flush=True)
    m = max(e["largest_difference_of_y"] for e in out); ok = m < 2e-12 and all(e["speed_and_density_to_the_stored_digits"] for e in out); save("old", dict(what="stored rows of Part VII's sets HS once more (stored with 12 digits)", largest_difference=m, passed=bool(ok), rows=out)); print("largest difference %.1e, passed %s" % (m, ok))


def engines():
    import sim8
    out = []; t0 = time.time()
    for eps, rows in ((0.0, [A.row("P", "HHHH", [1, 0, -1, 1], "0.85"), A.row("N", "HLHL", [1, -1, 0, 1], "0.40"), A.row("P", "LHLL", [1, 0.35, -1, -0.6], "0.85", noise=1.0, seed=29000000001), A.row("N", "LLHL", [1, 0.3, -0.7, 0], "0.40", noise=2.0, seed=29000000002)]),
                      (0.02, [A.row("P", "LLH", [1, -1, 1], "0.85", eps=0.02), A.row("N", "HHL", [1, 1, -1], "0.40", eps=0.02, noise=1.0, seed=29000000003)]), (-0.02, [A.row("N", "LLH", [1, -1, 1], "0.85", eps=-0.02), A.row("P", "HHL", [1, 1, -1], "0.40", eps=-0.02, noise=1.0, seed=29000000004)])):
        n = len(rows[0]["g"]); a = fast8.run(A.job(rows, eps=eps, nslots=n), "philox", start="zero", every=True); b = sim8.run(A.job(rows, eps=eps, nslots=n)); c = fast8.run(A.job(rows, eps=eps, nslots=n), "philox")
        e = dict(eps=eps, rows=len(rows), slots=n, **{"largest_difference_" + k: float(np.abs(a[k] - b[k][:, :3]).max()) for k in ("S", "Sr", "Sl", "SE")}, largest_speed=float(np.abs(a["umax"] - b["umax"]).max()), lowest_density=float(np.abs(a["hmin"] - b["hmin"]).max()),
                 speed_from_every_second_step=float(np.abs(c["umax"] - b["umax"]).max()), density_from_every_second_step=float(np.abs(c["hmin"] - b["hmin"]).max()), S_with_the_settings_of_the_sets=float(np.abs(c["S"] - b["S"][:, :3]).max())); out.append(e); print(json.dumps(e), "%.0f s" % (time.time() - t0), flush=True)
    m = max(v for e in out for k, v in e.items() if k.startswith("largest") or k in ("lowest_density", "S_with_the_settings_of_the_sets")); save("engines", dict(what="fast8.py against sim8.py", largest_difference=m, passed=bool(m < 1e-12), cases=out)); print("largest difference %.1e" % m)


def grid():
    out = []
    for fr in A.FR:
        res = []
        for k in (1, 2, 3):
            job = A.job([A.row(q, lv * 4, [g] * 4, fr) for q in "PN" for lv in "HL" for g in (1.0, -1.0)], nslots=4, k=k); r = fast8.run(job, every=True); y = r["S"][:, A.RE, 3]; i = iter(y); a = {q + lv: ((next(i)) - next(i)) / 2 for q in "PN" for lv in "HL"}; x = R.axis(a); one = {q + lv: complex(y[4 * m + 2 * n]) for m, q in enumerate("PN") for n, lv in enumerate("HL")}; x1 = R.axis(one)
            res.append(dict(cells=214 * k, step=x1["step"], theta_deg=float(np.degrees(x1["theta"])), step_from_both_signs=x["step"], a={q: [v.real, v.imag] for q, v in one.items()}, zeros={q: list(v) for q, v in x1["zeros"].items()}, speed=float(r["umax"].max()), density_min=float(r["hmin"].min()), seconds=r["seconds"]))
        f = [x["step"] for x in res]; fine = f[2] + (f[2] - f[1]) * (1 / 9) / (1 / 4 - 1 / 9); e = dict(friction_ps=A.FR[fr]["ps"], grids=res, step_carried_on_to_fine_cells=fine, coarse_over_fine=f[0] / fine - 1, second_grid_over_fine=f[1] / fine - 1); out.append(e)
        print("%s ps: step %s on 214, 428, 642 cells, axis %s deg; carried on to fine cells %.5f; 214 cells %+.2f %%, 428 cells %+.2f %%; largest speed %s, lowest density %s" % (fr, ", ".join("%.5f" % v for v in f), ", ".join("%.3f" % x["theta_deg"] for x in res), fine, 100 * e["coarse_over_fine"], 100 * e["second_grid_over_fine"], ", ".join("%.4f" % x["speed"] for x in res), ", ".join("%.4f" % x["density_min"] for x in res)), flush=True)
    save("grid", dict(what="step and axis from held arms (third counted slot, g = +1) on three grids; the time step goes with the cells", friction=out))


def hand():
    """one cell of weight +1 at 0.40 ps, noise scale 1, random signs; the axis from four held arms; every number of the hand read is taken from the row file and handled with Python's own complex numbers"""
    f = os.path.join(W.ROWS, "tests", "hand_1.json"); rng = np.random.default_rng(39000000099); b = rng.integers(0, 2, 16); g = [1.0] + [float(2 * x - 1) for x in b]; sp = [W.spec("tests", "hand", k, lv * 17, g, "0.40", group=1, cell=1, trit=[1] * 17, noise=1, seed=29000000010 + i, tag="cell %s%s" % (k, lv), input=[None] + [int(x) for x in b]) for i, (k, lv) in enumerate((("P", "H"), ("N", "L")))]
    if not os.path.exists(f):
        W.save(f, W.run(sp))
    raw = json.load(open(f, encoding="utf-8"))["rows"]; held = {r["tag"]: r for n in W.files("T0-40", "a") for r in json.load(open(n, encoding="utf-8"))["rows"]}; y = lambda r, k: complex(r["y_re"][1][k], r["y_im"][1][k]); a = {q: y(held["held %s g+1" % q], 3) for q in R.STATES}
    S = (a["PH"] + a["NL"] - a["PL"] - a["NH"]) / 2; th = math.atan2(S.imag, S.real); s = math.hypot(S.real, S.imag); rows = []
    for k in range(1, 17):
        z = y(raw[0], k) + y(raw[1], k); v = (z.real * math.cos(th) + z.imag * math.sin(th)) / s; c = 1 * int(raw[0]["g"][k]); up = math.floor(v + 0.5); par = min((m for m in range(-5, 6) if m % 2 == 1), key=lambda m: abs(m - v)); rows.append((v, c, up, par))
    d = W.load(f)["rows"]; Y = np.array([[r["y"][A.RE] for r in d]])[:, :, 1:]; ax = R.axis(a); r = R.count(Y, [[1] * 16], [d[0]["g"][1:]], ax, 1); big = max(abs(r["v"][0, i] - rows[i][0]) for i in range(16)); same = all(int(r["c"][0, i]) == rows[i][1] and (int(R.plain(r["v"])[0, i]) == rows[i][2]) and int(R.parity(r["v"], r["n"])[0, i]) == rows[i][3] for i in range(16))
    out = dict(what="a cell of weight +1 at 0.40 ps, noise scale 1, 16 slots", v_by_hand=[x[0] for x in rows], count=[x[1] for x in rows], plain=[x[2] for x in rows], parity=[x[3] for x in rows], largest_difference_of_v=float(big), counts_and_decoded_the_same=bool(same), passed=bool(big < 1e-12 and same)); save("hand", out); print("v by hand:", [round(x[0], 4) for x in rows], "counts", [x[1] for x in rows], "difference %.1e, same %s" % (big, same))


if __name__ == "__main__":
    for w in sys.argv[1:]:
        t = time.time(); print("====", w, now(), flush=True); globals()[w](); print("%s: %.0f s" % (w, time.time() - t), flush=True)
