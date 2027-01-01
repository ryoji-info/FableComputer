# -*- coding: utf-8 -*-
"""g_t1.py (lane design, second sitting, part G1): tests of the row program on the card (g_leap8.py) before any counted row.
Usage: python g_t1.py <part> [...]
 gen    the random numbers: Philox known answers, moments, no correlation between neighbours, fields, refreshes and rows
 free   every row without noise that the first sitting stored in free8_*.npz (100 and 200 cells per half, both friction times): made on the processor by leap8.py in 64 bit; again on the card, 64 bit and 32 bit
 qd     every row of q_d_85.npz and q_d_40.npz (levels, clock sizes, widths, lengths a little off)
 noise  rows with noise: the SAME raw random numbers in leap8.py on the processor (64 bit, run here) and on the card (64 bit)
 sp     the same rows with noise (the card's own random numbers) in 64 and in 32 bit
 time   seconds per job against the number of rows
Every part writes card\\g_t1_<part>.json."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "card")
import g_leap8 as gl                                                                # noqa
from leap8 import H, L, READS3, row                                                 # noqa

part = sys.argv[1]
T = json.load(open(os.path.join(HERE, "tables8.json")))
LV = {"H": H, "L": L}
res = dict(part=part, started=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__.split("\n")[0])


def save():
    res["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(res, open(os.path.join(OUT, "g_t1_%s.json" % part), "w"), indent=1)


def rows_free(ps, m):
    """rows of free8.py from their stored description"""
    out = []
    for q in m:
        g, k = q["g"], q.get("lev")
        if q["group"] == "change":
            lv = [LV[k[0]], LV[k[0]], LV[k[1]], LV[k[1]]]
        elif q["group"] == "inner":
            lv = (q["si"], q["o"], q["o"])
        elif q["group"] == "trim":
            lv = (LV[k][0] + q["d"], LV[k][1], LV[k][2])
        else:
            lv = LV[k]
        out.append(row(ps, lv, g, q["kind"], q["eps"]))
    return out


if part == "gen":
    import ctypes as C
    d = gl.dev()
    base = dict(REAL="float", NREAL="float", M=200, NRD=1, KW=11, NOISY=1, HOLD=2, EVERY=4, CA=60, CB=140, GS="1.0f", GG="1.0f", S2="1.0f", VF2="1.0f", IV2="1.0f", DT="1.0f", E1="1.0f", CKLIST="{0,0,0,0,0,0,0,0,0,0,0,0}")
    mod = gl.program(base)
    kat = np.array([[0] * 6, [0xffffffff] * 6, [0x243f6a88, 0x85a308d3, 0x13198a2e, 0x03707344, 0xa4093822, 0x299f31d0]], np.uint32)
    want = np.array([[0x6627e8d5, 0xe169c58d, 0xbc57ac4c, 0x9b00dbd8], [0x408f276d, 0x41c83b0e, 0xa20bc7c6, 0x6d5451fd], [0xd16cfe09, 0x94fdcceb, 0x5001e420, 0x24126ea1]], np.uint32)
    a, b = d.up(kat), d.alloc(48)
    d.launch(d.func(mod, "philoxtest"), 3, 1, a, b)
    d.sync()
    got = d.down(b, (3, 4), np.uint32)
    res["philox_known_answers_equal"] = bool((got == want).all())
    print("Philox 4x32-10, three known answers:", res["philox_known_answers_equal"], [["%08x" % x for x in r] for r in got], flush=True)
    B, nk = 4096, 200
    key = np.stack([np.full(B, 7), np.arange(B)], 1).astype(np.uint32)
    kb, zb = d.up(key), d.alloc(B * 384 * 4)
    f = d.func(mod, "rawtest")
    S = np.zeros(5)
    prev, cc, n = None, np.zeros(4), 0
    big = 0.0
    tail = np.zeros(3)
    for k in range(nk):
        d.launch(f, B, 96, C.c_int(k), kb, zb)
        d.sync()
        z = d.down(zb, (B, 384), np.float32).astype(float)
        S += [z.sum(), (z ** 2).sum(), (z ** 3).sum(), (z ** 4).sum(), (z ** 6).sum()]
        n += z.size
        big = max(big, np.abs(z).max())
        tail += [(np.abs(z) > x).sum() for x in (3, 4, 5)]
        cc[0] += (z[:, 1:] * z[:, :-1]).mean() / nk
        cc[1] += (z[:, :128] * z[:, 128:256]).mean() / nk
        cc[2] += (z[1:] * z[:-1]).mean() / nk
        if prev is not None:
            cc[3] += (z * prev).mean() / (nk - 1)
        prev = z
    m = S / n
    from scipy.special import ndtr
    e = 1 / math.sqrt(n)
    res["moments"] = dict(numbers=n, mean=m[0], mean_in_chance_errors=m[0] / e, second=m[1], second_in_chance_errors=(m[1] - 1) / (math.sqrt(2) * e), third_in_chance_errors=m[2] / (math.sqrt(15) * e), fourth=m[3], fourth_in_chance_errors=(m[3] - 3) / (math.sqrt(96) * e),
                          sixth=m[4], sixth_in_chance_errors=(m[4] - 15) / (math.sqrt(10170) * e), largest=big, share_above_3_4_5=[float(x) / n for x in tail], normal_share=[float(2 * ndtr(-x)) for x in (3, 4, 5)])
    res["correlations"] = dict(neighbour_numbers=cc[0], field_to_field=cc[1], row_to_row=cc[2], refresh_to_refresh=cc[3], chance_error=e)
    print("moments of %d numbers: %s" % (n, res["moments"]))
    print("correlations (chance error %.1e): %s" % (e, res["correlations"]))
elif part == "free":
    res["cases"] = []
    for ps, q in ((0.85, "85"), (0.40, "40")):
        for N in (100, 200):
            z = np.load(os.path.join(HERE, "free8_%s_%d.npz" % (q, N)))
            m0, m1 = json.loads(str(z["meta0"])), json.loads(str(z["meta1"]))
            s = T["%.2f_%d" % (ps, N)]["step"]
            gr = z["gr"]
            sets = [("equal arms", rows_free(ps, m0), z["y0"], z["u0"], z["h0"]), ("random clock sizes", [row(ps, H, gr), row(ps, L, gr)], z["yr"], None, None), ("other lengths and trims", rows_free(ps, m1), z["y1"], z["u1"], z["h1"])]
            for nm, rows, y, u, h in sets:
                for real in ("double", "float"):
                    r = gl.run(rows, N=N, real=real)
                    dy = np.abs(r["y"] - y)
                    c = dict(friction_ps=ps, cells_per_half=N, rows_what=nm, rows=len(rows), slots=y.shape[1], number_format="64 bit" if real == "double" else "32 bit", largest_difference_steps=float(dy.max() / s), rms_difference_steps=float(np.sqrt((dy ** 2).mean()) / s),
                             kinds="".join(sorted({x["kind"] for x in rows})), clock_factors=len({float(v) for x in rows for v in x["g"]}), lengths=len({x["eps"] for x in rows}), steps_per_period=r["npp"], seconds=r["seconds"], lost=int(np.isfinite(r["dead"]).sum()))
                    if u is not None:
                        c.update(largest_difference_of_speed=float(np.abs(r["umax"] - u).max()), largest_difference_of_density=float(np.abs(r["hmin"] - h).max()))
                    res["cases"].append(c)
                    print("%.2f ps, %d cells, %-24s %4d rows of %2d slots, %s: largest difference of y %.2e steps (rms %.2e)%s; %.1f s" % (
                        ps, N, nm, len(rows), y.shape[1], c["number_format"], c["largest_difference_steps"], c["rms_difference_steps"], "" if u is None else ", of the speed %.1e, of the density %.1e" % (c["largest_difference_of_speed"], c["largest_difference_of_density"]), r["seconds"]), flush=True)
                    save()
elif part == "qd":
    res["cases"] = []
    for ps, q in ((0.85, "85"), (0.40, "40")):
        z = np.load(os.path.join(HERE, "q_d_%s.npz" % q))
        s = T["%.2f_100" % ps]["step"]
        rows = []
        for m in json.loads(str(z["meta"])):
            a, b, c = LV[m["lev"]]
            d, nm = m["d"], m["name"]
            lv = dict(base=(a, b, c), inner=(a + d, b, c), outer_both=(a, b + d, c + d), outer_left=(a, b + d, c), outer_right=(a, b, c + d), all_three=(a + d, b + d, c + d), clock=(a, b, c), width=(a, b, c), eps=(a + d, b, c))[nm]
            g = 1 + d if nm == "clock" else 1.0
            rows.append(row(ps, lv, [g, g], eps=m["eps"], width=d if nm == "width" else 0.0))
        r = gl.run(rows, reads=((42.864, 1),))
        dy = np.abs(r["y"][:, 1, 0] - z["y"])
        c = dict(friction_ps=ps, rows=len(rows), largest_difference_steps=float(dy.max() / s), largest_difference_of_speed=float(np.abs(r["umax"].max(1) - z["umax"]).max()), largest_difference_of_density=float(np.abs(r["hmin"].min(1) - z["hmin"]).max()), steps_per_period=r["npp"], seconds=r["seconds"])
        res["cases"].append(c)
        print("%.2f ps, rows of q_d (levels, clock, width, length), %d rows, 64 bit: largest difference of y %.2e steps, of the speed %.1e, of the density %.1e; %.1f s" % (ps, len(rows), c["largest_difference_steps"], c["largest_difference_of_speed"], c["largest_difference_of_density"], r["seconds"]), flush=True)
elif part in ("noise_cpu", "noise"):
    # rows of 3 slots (a weight that changes, clock factors, both kinds, two noise scales, three lengths): the raw numbers of leap8.py's generator
    def nrows(ps):
        o = []
        for eps in (-0.01, 0.0, 0.01):
            o += [row(ps, H, [1, -1, 0.5], "P", eps, scale=1.0), row(ps, L, [1, 0, -1], "N", eps, scale=2.0), row(ps, [H, L, L], [1, 1, 1], "P", eps, scale=1.0), row(ps, [L, H, L], [1, -0.3, -1], "N", eps, scale=1.0, width=0.02)]
        return o
    f = os.path.join(OUT, "g_t1_noise_cpu.npz")
    if part == "noise_cpu":
        import torch
        from leap8 import run8
        torch.set_num_threads(1)
        o = {}
        for ps in (0.85, 0.40):
            r = run8(nrows(ps), seed=4711, dtype=torch.float64)
            o.update({"y_%.2f" % ps: r["y"], "u_%.2f" % ps: r["umax"], "h_%.2f" % ps: r["hmin"]})
            r0 = run8([dict(x, scale=0.0) for x in nrows(ps)], dtype=torch.float64)
            o["y0_%.2f" % ps] = r0["y"]
            print("processor, %.2f ps: %d rows, 3 slots, %.0f s and %.0f s" % (ps, len(nrows(ps)), r["seconds"], r0["seconds"]), flush=True)
        np.savez(f, **o)
        sys.exit()
    import torch
    from core import smooth_matrix                                                  # noqa
    z = np.load(f)
    res["cases"] = []
    for ps in (0.85, 0.40):
        rows = nrows(ps)
        nr = int(gl.Prof(rows, 100, 1.0, 2).nraw.max())
        gen = torch.Generator()
        gen.manual_seed(4711)
        raw = torch.empty((3 * nr, len(rows)), dtype=torch.float64)

        def rawfun(k0, k1):
            a = np.empty((k1 - k0, 3 * nr, len(rows)))
            for k in range(k1 - k0):
                a[k] = raw.normal_(generator=gen).numpy()
            return a
        r = gl.run(rows, rawfun=rawfun, rawnr=nr, chunk=400)
        s = T["%.2f_100" % ps]["step"]
        d = np.abs(r["y"] - z["y_%.2f" % ps]) / s
        nz = np.abs(z["y_%.2f" % ps] - z["y0_%.2f" % ps]) / s
        c = dict(friction_ps=ps, rows=len(rows), slots=3, largest_difference_steps=float(d.max()), rms_of_the_noise_itself_steps=float(np.sqrt((nz ** 2).mean())), largest_difference_of_speed=float(np.abs(r["umax"] - z["u_%.2f" % ps]).max()), largest_difference_of_density=float(np.abs(r["hmin"] - z["h_%.2f" % ps]).max()))
        res["cases"].append(c)
        print("%.2f ps, the same raw random numbers on the processor (leap8.py, 64 bit) and on the card (64 bit), %d rows of 3 slots: largest difference of y %.2e steps (the noise itself: rms %.3f steps), of the speed %.1e, of the density %.1e" % (
            ps, len(rows), c["largest_difference_steps"], c["rms_of_the_noise_itself_steps"], c["largest_difference_of_speed"], c["largest_difference_of_density"]), flush=True)
elif part == "sp":
    from sets8 import draw, SETS
    res["cases"] = []
    for ps, nm in ((0.85, "R-SG-85"), (0.40, "R-SG-40")):
        for sc in (1.0, 2.0):
            rows = []
            for gr in range(2):
                d = draw(nm, 9, gr)
                for c in range(16):
                    for a in (0, 1):
                        rows.append(dict(row(ps, np.where(d["hi"][c, a][:, None] == 1, np.array(H)[None], np.array(L)[None]), d["g"][c], "PN"[a], scale=sc), key=(990000 + int(sc), 1000 * gr + 2 * c + a)))
            R = {k: gl.run(rows, **kw) for k, kw in dict(d=dict(), f=dict(real="float"), ff=dict(real="float", fast=True)).items()}
            s = T["%.2f_100" % ps]["step"]
            c = dict(friction_ps=ps, noise_scale=sc, rows=len(rows), slots=17)
            for k, w in (("f", "32_bit"), ("ff", "32_bit_fast_mathematics")):
                e = np.abs(R[k]["y"] - R["d"]["y"]) / s
                c[w] = dict(largest_difference_steps=float(e.max()), rms_difference_steps=float(np.sqrt((e ** 2).mean())), seconds=R[k]["seconds_card"])
            c["seconds_64_bit"] = R["d"]["seconds_card"]
            res["cases"].append(c)
            print(json.dumps(c), flush=True)
            save()
elif part == "time":
    from sets8 import draw
    res["cases"] = []
    nm, ps = "R-SG-85", 0.85
    for real, fast, sizes in (("double", False, (32, 512, 2048, 4096)), ("float", False, (32, 512, 2048, 8192)), ("float", True, (2048, 8192))):
        for B in sizes:
            rows = []
            for gr in range(B // 32):
                d = draw(nm, 9, gr)
                for c in range(16):
                    for a in (0, 1):
                        rows.append(dict(row(ps, np.where(d["hi"][c, a][:, None] == 1, np.array(H)[None], np.array(L)[None])[:2], d["g"][c][:2], "PN"[a], scale=1.0), key=(980000, 1000 * gr + 2 * c + a)))
            st = {}
            r = gl.run(rows, real=real, fast=fast, stats=st)
            us = 1e6 * r["seconds_card"] / r["steps"] / B
            c = dict(number_format=real, fast=fast, rows=B, steps=r["steps"], seconds_card=r["seconds_card"], microseconds_per_row_and_step=us, seconds_for_a_group_of_17_slots=us * 1e-6 * 32 * 161710, **st)
            res["cases"].append(c)
            print("%s%s, %5d rows, %d steps: %.1f s on the card (prepared in %.1f s), %.4f us per row and step: a group of 32 rows of 17 slots takes %.2f s; registers %d, shared %d bytes" % (real, " fast" if fast else "", B, r["steps"], r["seconds_card"], st["prepare"], us, c["seconds_for_a_group_of_17_slots"], st["registers"], st["shared_bytes"]), flush=True)
            save()
save()
print("done", time.strftime("%H:%M:%S"))
