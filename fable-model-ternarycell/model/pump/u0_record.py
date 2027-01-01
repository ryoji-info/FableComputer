# -*- coding: utf-8 -*-
"""u0_record.py (lane pump, U0): stored cases of the cloud record run again.
A. with copies of the record's own programs (cl_pairread.py around Part IV's integrator, cl_second_read.py around the package's fourth code, cl_latch.py, cl_latch_static.py), same arguments, same seeds: compared with the stored outputs number by number.
B. the same questions with my own integrator (pairfast) and my own reader: the record's timing (pair's edge centred at 8 ps, burst that ends at 11.59 ps, 1.7 ps of build-up), other random numbers, more runs.
usage: python u0_record.py A|B
written: u0_record_A.json / u0_record_B.json"""
import json
import math
import os
import subprocess
import sys
import time

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cloud", "part8-cloud-rtd-pair", "rtd-pair", "runs-rtd", "out")
PKG = os.path.join(HERE, "p4pkg")
T0 = time.time()

if sys.argv[1] == "A":
    os.makedirs(os.path.join(HERE, "rec"), exist_ok=True)
    res = [r for r in json.load(open(os.path.join(HERE, "u0_record_A.json"))) if "failed" not in r] if "more" in sys.argv else []                   # 'more': go on after a stop
    done = [r["case"] for r in res]
    for name, prog in (("s1_d0", "cl_pairread.py"), ("s2_noshot", "cl_pairread.py"), ("s2_p35", "cl_pairread.py"), ("s2_e12", "cl_pairread.py"), ("s3_p45", "cl_pairread.py"), ("b1_m5_amps", "cl_pairread.py"), ("t0", "cl_pairread.py"),
                       ("second_design", "cl_second_read.py"), ("second_p35", "cl_second_read.py"),
                       ("latch_n_held", "cl_latch.py"), ("latch_n_cc03", "cl_latch.py"), ("latch_n_cc01", "cl_latch.py"), ("latch_1thz_divided", "cl_latch.py")):
        if name in done or ("more" in sys.argv and name in ("b1_m5_amps", "second_p35")):                                                             # left out in the second start: 6 min each, and their question is in job B
            continue
        old = json.load(open(os.path.join(REC, name + ".json")))
        a = {k: v for k, v in old["args"].items() if k not in ("pkg", "code", "out")}
        new_f = os.path.join(HERE, "rec", name + ".json")
        cmd = [sys.executable, "-B", "-X", "utf8", os.path.join(HERE, prog), ("code=" if "second" in prog else "pkg=") + PKG, "out=" + new_f] + ["%s=%s" % kv for kv in a.items()]
        t1 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
        if p.returncode:
            print(name, "FAILED", p.stderr[-800:], flush=True)
            res.append(dict(case=name, failed=p.stderr[-800:]))
            continue
        new = json.load(open(new_f))
        if "rows" in old:
            big = 0.0
            n = 0
            for x, y in zip(old["rows"], new["rows"]):
                for k in x:
                    if k == "seconds":
                        continue
                    u, v = np.atleast_1d(np.asarray(x[k], float)), np.atleast_1d(np.asarray(y[k], float))
                    if k.startswith("ref_phase"):
                        d = np.abs((u - v + 180) % 360 - 180)
                        d = np.where(np.asarray(x["ref_level_mV"]) > 0.01, d, 0.0)
                    else:
                        d = np.abs(u - v)
                    big = max(big, float(d.max()))
                    n += len(u)
            s = [dict(uA=x["amp_uA"], runs=x["nruns"], record=x["wrong"][-1], here=y["wrong"][-1]) for x, y in zip(old["rows"], new["rows"])]
            r = dict(case=name, program=prog, args=a, numbers_compared=n, largest_difference=big, wrong=s, seconds=time.time() - t1)
            print("%-16s %4d numbers, largest difference %.3g ; wrong at the end: %s ; %.0f s" % (name, n, big, " | ".join("%g uA %.4f / %.4f of %d" % (q["uA"], q["record"], q["here"], q["runs"]) for q in s), time.time() - T0), flush=True)
        else:
            s = [dict(case=x["case"], record=[x["v_end"], x.get("wrong"), x["t_after_edge_centre"], x["power_mW"]], here=[y["v_end"], y.get("wrong"), y["t_after_edge_centre"], y["power_mW"]]) for x, y in zip(old["cases"], new["cases"])]
            big = max(abs(u - v) for q in s for u, v in zip(q["record"], q["here"]) if u is not None and u == u)
            r = dict(case=name, program=prog, args=a, largest_difference=big, cases=s, seconds=time.time() - t1)
            print("%-16s largest difference %.3g ; %s ; %.0f s" % (name, big, " | ".join("%s: wrong %s / %s, %.2f ps, %.2f mW" % (q["case"][:34], q["record"][1], q["here"][1], q["here"][2], q["here"][3]) for q in s), time.time() - T0), flush=True)
        res.append(r)
        json.dump(res, open(os.path.join(HERE, "u0_record_A.json"), "w"), indent=1)
    p = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, "cl_latch_static.py"), "pkg=" + PKG], capture_output=True, text=True, cwd=HERE)
    old = open(os.path.join(REC, "latch_static.txt"), encoding="utf-8").read().split("\n")
    new = p.stdout.split("\n")
    same = sum(a.rstrip() == b.rstrip() for a, b in zip(old, new))
    print("latch_static: %d of %d lines equal" % (same, len(old)))
    res.append(dict(case="latch_static", lines_equal=same, lines=len(old)))
    json.dump(res, open(os.path.join(HERE, "u0_record_A.json"), "w"), indent=1)

if sys.argv[1] == "B":
    import pairfast as pf
    import pumplib as pl
    env = lambda t: (1.0 - math.exp(-t / 1.7)) if t < 11.59 else (1.0 - math.exp(-11.59 / 1.7)) * math.exp(-(t - 11.59) / 1.7)
    rows = []

    def count(name, uA, n, tr, dph=0.0, seed=1, dt=None, block=8000, cell=None, tc=8.0, **ck):
        cell = cell or {}
        c = pl.case(tc=tc, tr=tr, env=env, **ck)
        ref = pl.run(c, uA * 1e-3 * np.exp(1j * math.radians(dph)) * np.array([1.0, -1.0]), noise=0.0, dt=dt, **cell)["z"][-1]
        k = 0
        lev = 0.0
        for a in range(0, n, block):
            s = np.where(np.arange(block) % 2 == 0, 1.0, -1.0)
            z = pl.run(c, uA * 1e-3 * s * np.exp(1j * math.radians(dph)), noise=1.0, seed=seed * 1000 + a // block, dt=dt, **cell)["z"][-1]
            k += int(((z * np.conj(np.where(s > 0, ref[0], ref[1]))).real < 0).sum())
            lev += float(np.abs(z).mean())
        nn = (n + block - 1) // block * block
        sh, lo, hi = pl.wrong_share(k, nn)
        f, f0, f1 = pl.F_of(k, nn)
        r = dict(name=name, uA=uA, m=c["m"], wrong=k, runs=nn, share=sh, interval=[lo, hi], F=f, F_interval=[f0, f1], sigma1_uA=uA * math.sqrt(c["m"]) / f if 0 < f < 50 else None, reference_mV=float(abs(ref[0]) * 1e3), mean_level_mV=lev / (nn / block) * 1e3)
        rows.append(r)
        print("%-44s m %.0f %5.1f uA: %5d of %6d wrong = %7.4f %% (%.4f to %.4f) ; F %.2f ; sigma for m = 1 %s uA ; %.0f mV ; %.0f s" % (name, c["m"], uA, k, nn, 100 * sh, 100 * lo, 100 * hi, f, "%.1f" % r["sigma1_uA"] if r["sigma1_uA"] else "-", r["mean_level_mV"], time.time() - T0), flush=True)
        json.dump(dict(what=__doc__.split("\n")[0], rows=rows), open(os.path.join(HERE, "u0_record_B.json"), "w"), indent=1)

    count("standard (record 0.0082 to 0.0120)", 40, 24000, 19.0, seed=1)
    count("pump 35 % (record 0.0032 to 0.0063)", 40, 24000, 21.0, seed=2, dph=10.0, p=0.35)
    count("supply 0.91 V (record 0.0085)", 40, 16000, 20.0, seed=3, V=0.91)
    count("supply 0.97 V (record 0.0067)", 40, 16000, 18.0, seed=4, V=0.97)
    count("pump 15 % (record 0.0110)", 40, 16000, 20.0, seed=5, p=0.15)
    count("pump 45 % (record 0.1108, 12 mV)", 40, 16000, 22.0, seed=6, p=0.45)
    for E, tr, rec, s in ((0.75, 18.0, "0.0060", 7), (1.5, 18.0, "0.0067", 8), (6.0, 19.0, "0.0147", 9), (12.0, 24.0, "0.0570", 10)):
        count("edge %.2f ps (record %s)" % (E, rec), 40, 16000, tr, seed=s, E=E)
    for d, rec, s in ((15, "0.0092", 11), (-15, "0.0122", 12), (-30, "0.0260", 13)):
        count("seed's phase %+d degrees (record %s)" % (d, rec), 40, 16000, 16.0, seed=s, dph=float(d))
    count("seed's phase +45 degrees (record 0.0425)", 40, 16000, 15.0, seed=14, dph=45.0)
    count("seed's phase +90 degrees (record 0.4410)", 40, 16000, 15.0, seed=15, dph=90.0)
    for x, rec, s in ((0.8, "0.0103", 16), (1.2, "0.0083", 17)):
        count("damping times %.1f (record %s)" % (x, rec), 40, 16000, 19.0, seed=s, cell=dict(RL=pf.CELL["RL"] * x))
    for tc, rec, s in ((5.0, "0.0067", 18), (3.0, "0.0073", 19)):
        count("supply edge at %.0f ps (record %s)" % (tc, rec), 40, 16000, tc + 11.0, seed=s, tc=tc)
    count("m 5 (record 0.0021 of 48,000)", 22, 48000, 17.0, seed=20, m=5.0)
    count("m 5, pump 35 % (record 1 of 80,000)", 28, 240000, 16.0, seed=21, m=5.0, dph=10.0, p=0.35)
    # sharper tank, smaller diodes
    count("damping x 0.5, diodes x 0.5 (record: no level)", 40, 8000, 34.0, seed=22, cell=dict(RL=pf.CELL["RL"] * 0.5, area=0.125, Cd=pf.CELL["Cd"] * 0.5, Cp=pf.CELL["Cp"] + pf.CELL["Cd"] * 0.5, rho=pf.CELL["rho"] * 2))
    # level against time after the centre of the supply's edge (record: 76 / 126 / 163 mV after 5 / 6 / 7 ps for 40 uA)
    out = {}
    for uA in (40.0, 400.0):
        c = pl.case(tc=8.0, tr=18.0, env=env)
        mk = [8.0 + x for x in (2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0, 7.6, 8.0, 9.0, 10.0)]
        z = pl.run(c, [uA * 1e-3], noise=0.0, marks=mk)["z"][:, 0]
        out["%g uA" % uA] = {"%.1f ps" % (m - 8.0): float(abs(v) * 1e3) for m, v in zip(mk, z)}
        print("level after the centre of the edge, %g uA (one carrier period that ends there): " % uA + ", ".join("%s %.0f mV" % kv for kv in out["%g uA" % uA].items()), flush=True)
    json.dump(dict(what=__doc__.split("\n")[0], rows=rows, level_against_time=out), open(os.path.join(HERE, "u0_record_B.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"), "%.0f s" % (time.time() - T0))
