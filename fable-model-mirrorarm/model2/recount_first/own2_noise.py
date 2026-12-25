# -*- coding: utf-8 -*-
"""own2_noise.py - rows with thermal noise from my own program (own2.py, own random numbers), beside the stored rows of the first code.
For each set, nominal clock, noise scale 1, 17 slots: a noise-free pair and <pairs> pairs with noise.
Asks: is the spread of the read with the clock on really below the noise at rest, by how much; are speed and lowest density of the rows
those of the stored rows (the lowest density depends strongly on the smoothing length); F and wrong outputs by my reader.
usage: own2_noise.py <pairs> <sigma in nm> <set> [<set> ...]      (sigma 15 = the plan; 0.5 = practically not smoothed)"""
import json
import os
import sys
import time

import numpy as np

import own2 as O
import own2_nf as N
import reader2 as R

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first", "rows")
BITS = np.array([R.A_BITS, R.B_BITS])


def ratio_numbers(Z, arms, Z0):
    """rms per quadrature of the deviation from the noise-free row, slot by slot, per read end and bit (slots 1..16)"""
    out = np.zeros((5, 2))
    d = np.array([z - Z0[a] for z, a in zip(Z, arms)])[:, :, 1:]
    b = BITS[np.array(arms)][:, 1:]
    for i in range(5):
        for bit in (0, 1):
            x = d[:, i][b == bit]
            out[i, bit] = np.sqrt((np.abs(x) ** 2).mean() / 2)
    return out


if __name__ == "__main__":
    pairs, sigma = int(sys.argv[1]), float(sys.argv[2])
    res = {}
    for name in sys.argv[3:]:
        v = N.values(name)
        c = N.NOM[name]
        rows = [(0, c, 0), (1, c, 0)] + [(a, c, 1.0) for _ in range(pairs) for a in (0, 1)]
        seed = 70000 + 1000 * list(N.NOM).index(name) + int(round(10 * sigma))
        r = O.run(rows=rows, bits=(R.A_BITS, R.B_BITS), npp=400, nslots=17, seed=seed, sigma=sigma, **v)
        Z = r["Z"]
        arms = [q[0] for q in rows]
        own = ratio_numbers(Z[2:], arms[2:], Z[:2])
        # the stored rows of the first code: same clock, scale 1, smoothed noise
        job, st = R.load(os.path.join(FIRST, "test_%s_c%.3f.json" % (name, c)))
        s1 = [q for q in st if q["desc"]["noise_scale"] == 1]
        nf = N.stored(name, c)
        fa = [0 if q["desc"]["arm"] == "A" else 1 for q in s1]
        first = ratio_numbers(np.array([q["Z"] for q in s1]), fa, np.array([q["Z"] for q in nf]))
        rowsd = lambda k: dict(Z=Z[k], ok=np.ones((5, 17), bool), umax=float(r["umax"][k]), hmin=float(r["hmin"][k]), lost=False, desc=dict(pair=(k - 2) // 2))
        prs = [(rowsd(2 + 2 * k), rowsd(3 + 2 * k)) for k in range(pairs)]
        ends, j = R.tune((rowsd(0), rowsd(1)), prs)
        jf = [i for i, e in enumerate(R.READ_ENDS) if abs(e - {"M220-M-85": 42.864, "MC2-M-85": 42.864, "M220-G-85": 42.864, "MC2-G-85": 38.864, "A85-G-85": 38.864, "A40-G-40": 42.864, "MC2-G-40": 42.864}[name]) < 1e-6][0]
        cn = ends[jf]["count"]
        uo, ho = r["umax"][2:], r["hmin"][2:]
        uf, hf = np.array([q["umax"] for q in s1]), np.array([q["hmin"] for q in s1])
        q = lambda x: "%.4f %.4f %.4f" % (np.min(x), np.median(x), np.max(x))
        print("== %s clock %.3f, sigma %.1f nm, %d own rows, %d stored rows, %.0f s, %s" % (name, c, sigma, 2 * pairs, len(s1), r["seconds"], time.strftime("%H:%M:%S")))
        for i, e in enumerate(R.READ_ENDS):
            print("   read end %.3f: rms per quadrature x 1000, bit 0 / 1: own %.3f / %.3f, first code %.3f / %.3f; own over first %.3f / %.3f"
                  % (e, 1e3 * own[i, 0], 1e3 * own[i, 1], 1e3 * first[i, 0], 1e3 * first[i, 1], own[i, 0] / first[i, 0], own[i, 1] / first[i, 1]))
        print("   lowest density of a row with noise, min median max: own %s | first code %s" % (q(ho), q(hf)))
        print("   largest speed of a row with noise, min median max: own %s | first code %s" % (q(uo), q(uf)))
        print("   F SUM/CARRY/OR at read end %.3f, own %d pairs: %.2f / %.2f / %.2f, wrong %s of %d (chance of F about %.1f %%)"
              % (R.READ_ENDS[jf], pairs, cn["F"]["SUM"], cn["F"]["CARRY"], cn["F"]["OR"], cn["wrong"], cn["slots_read"], 100 / np.sqrt(2 * cn["slots_read"])), flush=True)
        res[name] = dict(clock=c, sigma=sigma, pairs=pairs, seed=seed, read_ends=R.READ_ENDS, own_rms=own.tolist(), first_rms=first.tolist(), F=cn["F"], wrong=cn["wrong"], slots=cn["slots_read"],
                         own_hmin=ho.tolist(), own_umax=uo.tolist(), first_hmin=hf.tolist(), first_umax=uf.tolist(), umax_noise_free=float(r["umax"][:2].max()), hmin_noise_free=float(r["hmin"][:2].min()))
        json.dump(res, open(os.path.join(HERE, "own2_noise_%s_s%g.json" % ("_".join(sys.argv[3:4]), sigma)), "w"), indent=1)
