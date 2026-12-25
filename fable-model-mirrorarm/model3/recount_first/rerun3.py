# -*- coding: utf-8 -*-
"""rerun3.py - stored arm rows run again on the processor with the driver's own module (first\\cell4.py, sim4.py; imported, never changed).
The physical input is typed here from the plan: law, lengths, stack, edges, contact, friction time, exchange, clock of the set, width of the arm, noise
scale of the file's batch, smoothing. From the row files come only the seed, the level of every slot and, to be compared, the stored output.
The random numbers of that module depend only on the seed, the step and the place, so a row with noise comes out the same if and only if it was run with
the same width, noise scale, clock and so on.

usage: rerun3.py short <part> <parts>     sample of every file, first 5 slots
       rerun3.py long <part> <parts>      a few rows over all their slots
       rerun3.py speed"""
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
sys.path.insert(0, HERE)
sys.path.insert(0, FIRST)
import cell4 as M  # noqa: E402
import sim4  # noqa: E402
import reader3 as R  # noqa: E402

TAU = {0.85: 3.4359, 0.40: 1.6169}
CLOCK = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
LV0, LV1 = {"Si": -0.20, "SoL": 1.00, "SoR": 1.00}, {"Si": 1.00, "SoL": 0.20, "SoR": 0.20}
TUNING = {"HS-85": (0.236, 0.260, 0.267), "HS-40": (0.338, 0.375, 0.380)}


def cell(arm):
    return M.Cell("mirror", (240.0, 60.0, 85.0), (5.0, 5.0, 5.0), None, 10.0, strip=60.0 if arm == "A85S" else 0.0, slit=10.0 if arm == "A85S" else 0.0)


def plan_row(arm, fr, clock, width, scale, seed, lam, **other):
    r = dict(form="V", fast={"TL": -clock, "TR": clock}, lv0=LV0, lv1=LV1, lam=list(lam), tau=TAU[fr], gc=0.5279 / width, lc=160.0, kappa=0.45, noise=float(scale), W=0.686 * width, seed=int(seed))
    r.update(other)
    return r


def file_facts(folder, f):
    """what the plan says about a file, from its name alone: arm, friction time, widths by arm number"""
    arm = "A85S" if ("HS" in f or "Q3S" in f) else "A85"
    fr = 0.85 if re.search(r"[-_]85", f) else 0.40
    m = re.search(r"_w(0\.\d)", f)
    widths = {"0.7": (1.2088, 0.7912), "0.5": (1.0, 1.0)}[m.group(1)] if m else (1.0,) * 7
    return arm, fr, widths


def all_files():
    return [("rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "rows")))] + [("c2_rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "c2_rows")))]


def sample():
    """[(folder, file, row number)]: from every file and every kind of row in it (clock, noise scale, kind, s_stage) two rows with noise and one without"""
    out = []
    for folder, f in all_files():
        rows = R.Rows(os.path.join(FIRST, folder, f))
        kinds = {}
        for k, r in enumerate(rows.desc):
            kinds.setdefault((r["clock"], r["noise_scale"], r["kind"], r.get("s_stage"), r.get("twin_of_scale")), []).append(k)
        for key in sorted(kinds, key=str):
            ks = kinds[key]
            n = max(rows.desc[k]["arm_number"] for k in ks) + 1
            g = (7 * len(out) + 3) % (len(ks) // n)                                    # some group, not always the first
            grp = ks[g * n:g * n + n]
            pick = grp if (n <= 3 and key[1]) else [grp[0], grp[-1]] if key[1] else [grp[len(out) % n]]
            out += [(folder, f, k) for k in pick]
    return out


def build(chosen, nslots):
    """jobs: one for each arm type; returns [(job, [(folder, file, row number, Rows)])]"""
    cache = {}
    by = {}
    for folder, f, k in chosen:
        if f not in cache:
            cache[f] = R.Rows(os.path.join(FIRST, folder, f))
        rows = cache[f]
        r = rows.desc[k]
        arm, fr, widths = file_facts(folder, f)
        clock = r["clock"] if f.startswith("tune_HS") else CLOCK[arm, fr]              # the three tuning clocks of the strip arm are the row's label
        if f.startswith("tune_HS"):
            assert clock in TUNING["HS-85" if fr == 0.85 else "HS-40"]
        lam = r["levels"][:nslots]
        by.setdefault(arm, ([], []))
        by[arm][0].append(plan_row(arm, fr, clock, widths[r["arm_number"]], r["noise_scale"], r["seed"], lam))
        by[arm][1].append((folder, f, k, rows))
    return [(arm, rs, who) for arm, (rs, who) in by.items()]


def go(chosen, nslots, batch, tag):
    out = []
    for arm, rs, who in build(chosen, nslots):
        c = cell(arm)
        for a in range(0, len(rs), batch):
            t0 = time.time()
            n = nslots
            job = M.Job(c, rs[a:a + batch], "G", npp=400, nslots=n, dec=2, sigma=15.0, carry=True)
            steps = int(np.ceil((150.0 + (n - 1) * 58.58 + 47.5) / job.dt))            # to just behind the last read end 46.864 of the last slot
            r = sim4.run(job, nsteps=steps)
            Y = r["S"] if arm == "A85S" else r["Z"]                                    # strip read or wall read: (row, read end, slot)
            for i, (folder, f, k, rows) in enumerate(who[a:a + batch]):
                st = rows.y[k][:, :n]
                d = float(np.abs(Y[i][:3, :n] - st).max())
                q = rows.desc[k]
                out.append(dict(file=f, tag=q["tag"], noise_scale=q["noise_scale"], width=q["W_over_W0"], clock=q["clock"], slots=n, largest_difference=d, largest=float(np.abs(st).max())))
                if n == rows.slots:
                    out[-1]["umax"], out[-1]["hmin"] = [float(r["umax"][i]), rows.umax[k]], [float(r["hmin"][i]), rows.hmin[k]]
            w = max(out[-len(rs[a:a + batch]):], key=lambda z: z["largest_difference"])
            print("%s %-5s rows %d to %d, %d slots: largest difference of an output %.2e (%s); %.0f s; %s" % (tag, arm, a, a + len(rs[a:a + batch]) - 1, n, w["largest_difference"], w["tag"], time.time() - t0, time.strftime("%H:%M:%S")), flush=True)
            json.dump(out, open(os.path.join(HERE, "rerun3_%s.json" % tag), "w"), indent=1)
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "speed":
        S = sample()
        print("sample:", len(S), "rows from", len({f for _, f, _ in S}), "files")
        for arm, rs, who in build(S[:64], 5):
            job = M.Job(cell(arm), rs, "G", npp=400, nslots=5, dec=2, sigma=15.0, carry=True)
            t0 = time.time()
            sim4.run(job, nsteps=400)
            print(arm, len(rs), "rows: %.3f ms per step" % ((time.time() - t0) / 400 * 1e3), "steps for 5 slots", int(np.ceil((150.0 + 4 * 58.58 + 47.5) / job.dt)))
    elif mode == "short":
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        S = sample()
        mine = [s for i, s in enumerate(S) if i % parts == part]
        print("short part %d of %d: %d of %d rows, start %s" % (part, parts, len(mine), len(S), time.strftime("%H:%M:%S")), flush=True)
        go(mine, 5, 48, "short_%d" % part)
    elif mode == "wrong":
        """six rows with noise, each with one wrong input at a time: how far does the output move from the stored one?"""
        six = [("rows", "tune_HS-40.json", "HS-40_c0.375_tune_n1_g2_a"), ("c2_rows", "c2_Q3_85_w0.7_cor.json", "Q3_85_w0.7_cor_n1_g5_A"), ("c2_rows", "c2_Q3_85_w0.7_cor.json", "Q3_85_w0.7_cor_n1_g5_B"),
               ("rows", "random1_G3-85.json", "G3-85_c0.185_random_n1_g9_p"), ("c2_rows", "c2_loop_SER-40.json", None), ("c2_rows", "c2_Q3S_85_w0.7_cor.json", "Q3S_85_w0.7_cor_n1_g3_A")]
        S = []
        for folder, f, tag in six:
            d = R.Rows(os.path.join(FIRST, folder, f))
            k = [i for i, r in enumerate(d.desc) if (r["tag"] == tag if tag else (r["noise_scale"] == 2 and r["arm"] == "c" and r["s_stage"] == 1))][0]
            S.append((folder, f, k))
        cases = [("as the plan says", {}), ("noise 1 % larger", dict(noise=1.01)), ("noise of another width (W 21 % larger, g_c kept)", dict(W=1.2088)), ("g_c 1 % larger", dict(gc=1.01)), ("friction time 1 % longer", dict(tau=1.01)),
                 ("clock 0.5 % larger", dict(clock=1.005)), ("exchange kappa 0.50", dict(kappa=0.50 / 0.45)), ("next seed", dict(seed=1)), ("level of slot 2 off by 0.01", dict(lam=0.01))]
        for arm, rs, who in build(S, 5):
            big = []
            for name, ch in cases:
                for r in rs:
                    q = dict(r)
                    for a, v in ch.items():
                        if a == "clock":
                            q["fast"] = {e: x * v for e, x in r["fast"].items()}
                        elif a == "seed":
                            q["seed"] = r["seed"] + v
                        elif a == "lam":
                            l = list(r["lam"])
                            l[2] = l[2] + v if l[2] + v <= 1 else l[2] - v
                            q["lam"] = l
                        else:
                            q[a] = r[a] * v
                    big.append(q)
            job = M.Job(cell(arm), big, "G", npp=400, nslots=5, dec=2, sigma=15.0, carry=True)
            r = sim4.run(job, nsteps=int(np.ceil((150.0 + 4 * 58.58 + 47.5) / job.dt)))
            Y = r["S"] if arm == "A85S" else r["Z"]
            for i, (name, _) in enumerate(cases):
                d = [float(np.abs(Y[i * len(rs) + j][1, 1:] - who[j][3].y[who[j][2]][1, 1:5]).max()) for j in range(len(rs))]
                print("%-5s %-50s largest difference from the stored output, slots 1 to 4: %s" % (arm, name, "  ".join("%.1e" % x for x in d)), flush=True)
            print("      rows:", [w[3].desc[w[2]]["tag"] for w in who], time.strftime("%H:%M:%S"), flush=True)
            # the smoothing length belongs to the whole job
            rs = [dict(q, lam=q["lam"][:3]) for q in rs]
            job = M.Job(cell(arm), rs, "G", npp=400, nslots=3, dec=2, sigma=14.5, carry=True)
            r = sim4.run(job, nsteps=int(np.ceil((150.0 + 2 * 58.58 + 47.5) / job.dt)))
            Y = r["S"] if arm == "A85S" else r["Z"]
            print("%-5s %-50s largest difference from the stored output, slots 1 to 2: %s" % (arm, "smoothing 14.5 nm", "  ".join("%.1e" % float(np.abs(Y[j][1, 1:] - who[j][3].y[who[j][2]][1, 1:3]).max()) for j in range(len(rs)))), flush=True)
            if arm == "A85S":
                for st, sl in ((59.0, 10.0), (60.0, 11.0)):
                    c = M.Cell("mirror", (240.0, 60.0, 85.0), (5.0, 5.0, 5.0), None, 10.0, strip=st, slit=sl)
                    job = M.Job(c, rs, "G", npp=400, nslots=3, dec=2, sigma=15.0, carry=True)
                    Y = sim4.run(job, nsteps=int(np.ceil((150.0 + 2 * 58.58 + 47.5) / job.dt)))["S"]
                    print("%-5s %-50s largest difference from the stored output, slots 1 to 2: %s" % (arm, "strip %.0f nm, slit %.0f nm" % (st, sl), "  ".join("%.1e" % float(np.abs(Y[j][1, 1:] - who[j][3].y[who[j][2]][1, 1:3]).max()) for j in range(len(rs)))), flush=True)
    elif mode == "list":
        """the unusual rows of every_row3.json, first 5 slots"""
        want = {(u["file"], u["tag"]) for u in json.load(open(os.path.join(HERE, "every_row3.json")))["unusual"]}
        S = []
        for folder, f in all_files():
            if any(a == f for a, _ in want):
                rows = R.Rows(os.path.join(FIRST, folder, f))
                S += [(folder, f, k) for k, r in enumerate(rows.desc) if (f, r["tag"]) in want]
        assert len(S) == len(want)
        print("list: %d rows, start %s" % (len(S), time.strftime("%H:%M:%S")), flush=True)
        go(S, 5, 48, "list")
    elif mode == "long":
        """rows over all their slots: one row with noise of each kind; the hold of 96 slots"""
        which = sys.argv[2]
        S = sample()
        full = {17: [], 25: [], 97: []}
        seen = set()
        for folder, f, k in S:
            rows = R.Rows(os.path.join(FIRST, folder, f))
            r = rows.desc[k]
            kind = (rows.slots, f.split("_")[1][:2] if f.startswith("c2_") else f[:4], r["friction_ps"], r["noise_scale"] > 0, "40" in f)
            if kind in seen:
                continue
            seen.add(kind)
            full[rows.slots].append((folder, f, k))
        go(full[int(which)], int(which), 48, "long_%s" % which)
    print("done", time.strftime("%H:%M:%S"), flush=True)
