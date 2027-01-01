# -*- coding: utf-8 -*-
"""Addition of the second sitting: the noise of a cell on a grid twice as fine (428 cells, half the time step), R-SG rows at noise scale 1.  Not in the plan; used for no count of a set.  Written 27 December 2026.
The engine is fast8.py with three named replacements (a random number is held for 16 steps of half the length, so for the same time as in the sets); each old text has to be there exactly once.
Groups are made as those of R-SG (same draws and rules: sets8.data with its own seeds): cells 1 to 16, resident weights, sign input, 17 slots.  Seeds of the rows: 28,000,000,000 + 100,000,000 set (1: 0.85 ps, 2: 0.40 ps) + 1,000 group + 2 cell + kind; trits and inputs: 38,000,000,000 + 100,000,000 set + 1,000 group.
usage: fine8.py test            two short rows with noise against sim8.py on the same fine grid (Part VII's random numbers) -> fine8_test.json
       fine8.py run a-b         groups a to b at both friction times with three processes -> rows\\fine\\<friction>_g<group>.json
       fine8.py read            axis and step from held arms on the fine grid, spread of a cell and of rows -> fine8.json"""
import json
import math
import os
import sys
import time
import types

import numpy as np

import fast8
import reader8 as R
import rows8 as W
import sets8 as T
from rows8 import A, HERE, now

SWAP = (("(job.hold == 8 or not job.has_noise)", "(job.hold == 16 or not job.has_noise)"), ("if not (n & 7):", "if not (n & 15):"), ("assert chunk % (8 * self.NI) == 0", "assert chunk % (16 * self.NI) == 0"))
src = open(os.path.join(HERE, "fast8.py"), encoding="utf-8").read()
for a, b in SWAP:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
FINE = types.ModuleType("fine8_engine"); exec(compile(src, "fast8.py with three replacements", "exec"), FINE.__dict__)
SETNO = {"0.85": 1, "0.40": 2}; FOLDER = os.path.join(W.ROWS, "fine")


def group(fr, g):
    r = np.random.default_rng(38000000000 + 100000000 * SETNO[fr] + 1000 * g); t = r.integers(-1, 2, 16); b = r.integers(0, 2, (16, 16)); zero = 0; out = []
    for c in range(16):
        high = zero % 2 == 0; zero += t[c] == 0
        for i, k in enumerate("PN"):
            hi = bool(T.at_high(k, t[c], high)); out.append(W.spec("fine-" + fr, "fine_n1", k, ("H" if hi else "L") * 17, [1.0] + [float(2 * x - 1) for x in b[c]], fr, group=g, cell=c + 1, trit=[int(t[c])] * 17, zero=("high" if high else "low") if t[c] == 0 else None, input=[None] + [int(x) for x in b[c]], noise=1, seed=28000000000 + 100000000 * SETNO[fr] + 1000 * g + 2 * (c + 1) + i))
    return out


def task(x):
    fr, g = x; f = os.path.join(FOLDER, "%s_g%02d.json" % (fr, g))
    if os.path.exists(f):
        return "%s is there already" % f
    sp = group(fr, g); rows = []; secs = 0.0
    for part in (sp[:16], sp[16:]):
        job = A.job([W.engine_row(s) for s in part], k=2); r = FINE.run(job, "numpy", every=True); secs += r["seconds"]
        for n, s in enumerate(part):
            rows.append(dict({q: v for q, v in s.items() if not q.startswith("_")}, y_re=W.num(r["S"][n].real), y_im=W.num(r["S"][n].imag), umax=W.num(r["umax"][n]), hmin=W.num(r["hmin"][n]), lost=bool(np.isfinite(r["dead_t"][n])), lost_at=None))
    W.dump(dict(what="arm rows on 428 cells, addition of the second sitting (fine8.py)", engine=dict(W.ENGINE, program="fine8.py: fast8.py with three replacements", sha256={p: W.sha(os.path.join(HERE, p))[:16] for p in ("fine8.py", "fast8.py", "cell8.py", "arms8.py")}, seconds_of_one_thread=round(secs, 1)), job=dict(cells=428, dt=job.dt, hold_steps=16, read_ends=A.READS, noise_numbers=fast8.GENERATOR), time=now(), rows=rows), f)
    return "%s fine %s group %d: %.0f s of one thread (%.1f s per row), lost %d, largest speed %.4f, lowest density %.4f" % (now(), fr, g, secs, secs / 32, sum(r["lost"] for r in rows), max(r["umax"] for r in rows), min(r["hmin"] for r in rows))


def test():
    import sim8
    rows = [A.row("P", "HHH", [1, -1, 1], "0.85", noise=1.0, seed=29000000101), A.row("N", "HLL", [1, 1, -1], "0.40", noise=1.0, seed=29000000102)]; t0 = time.time(); a = FINE.run(A.job(rows, nslots=3, k=2), "philox", start="zero", every=True); t1 = time.time(); b = sim8.run(A.job(rows, nslots=3, k=2)); m = float(np.abs(a["S"] - b["S"][:, :3]).max()); u = float(np.abs(a["umax"] - b["umax"]).max()); h = float(np.abs(a["hmin"] - b["hmin"]).max())
    d = dict(passed=bool(max(m, u, h) < 1e-12), detail="two rows of three slots with noise on 428 cells, fine8.py's engine against sim8.py with the same random numbers: largest difference of an output %.1e, speed %.1e, density %.1e" % (m, u, h), seconds=[t1 - t0, time.time() - t1], time=now()); W.dump(d, os.path.join(HERE, "fine8_test.json"), indent=1); print(d)


def read():
    out = []
    for fr in A.FR:
        grid = [x for x in W.jload(HERE, "test_grid.json")["friction"] if x["friction_ps"] == A.FR[fr]["ps"]][0]["grids"][1]; assert grid["cells"] == 428; ax = R.axis({k: complex(*v) for k, v in grid["a"].items()}); fs = sorted(f for f in os.listdir(FOLDER) if f.startswith(fr)); rows = [r for f in fs for r in W.load(os.path.join(FOLDER, f))["rows"]]; by = {(r["group"], r["cell"], r["kind"]): r for r in rows}; G = sorted({r["group"] for r in rows}); assert len(rows) == 32 * len(G)
        y = np.array([[by[g, c, k]["y"][A.RE, 1:] for k in "PN"] for g in G for c in range(1, 17)]); t = np.array([by[g, c, "P"]["trit"][1:] for g in G for c in range(1, 17)]); q = np.array([by[g, c, "P"]["g"][1:] for g in G for c in range(1, 17)]); per = []
        for K in (1, 2, 4, 8, 16):
            r = R.count(y, t, q, ax, K); per.append(dict(K=K, reads=r["reads"], rms_v_minus_c=r["rms"], F_plain_from_rms=0.5 / r["rms"], wrong_plain=r["wrong_plain"], wrong_parity=r["wrong_parity"]))
        coarse = [s for s in W.jload(HERE, "extra8.json")["pooled"] if s["set"] == "R-SG-" + {"0.85": "85", "0.40": "40"}[fr] and s["noise_scale"] == 1][0]; n = per[0]["reads"]; d = dict(friction_ps=A.FR[fr]["ps"], cells=428, groups=len(G), step=ax["step"], theta_deg=math.degrees(ax["theta"]), per_K=per, rows_lost=sum(r["lost"] for r in rows), speed=max(r["umax"] for r in rows), density_min=min(r["hmin"] for r in rows), cell_on_214_cells=coarse["cell"], ratio_to_214_cells=per[0]["rms_v_minus_c"] / coarse["cell"], chance_of_the_ratio=math.sqrt(1 / (2 * n) + coarse["chance"] ** 2)); out.append(d); print(json.dumps(d))
    W.dump(dict(code="first", made_by="driver, second sitting", what=__doc__, time=now(), friction=out), os.path.join(HERE, "fine8.json"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        a, b = (int(x) for x in sys.argv[2].split("-")); todo = [(fr, g) for g in range(a, b + 1) for fr in A.FR]; print(now(), len(todo), "groups", flush=True)
        with ProcessPoolExecutor(3) as ex:
            for x in as_completed([ex.submit(task, t) for t in todo]):
                print(x.result(), flush=True)
    else:
        globals()[sys.argv[1]]()
