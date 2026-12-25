# -*- coding: utf-8 -*-
"""Levels between the bits that change in every slot, against the held outputs of TC3 (tc3.json).  Processor, no noise, arm A85, both friction times.  Written 24 December 2026.   writes changing4.json
Two rows per friction time, 17 slots, lambda drawn from 0, 0.25, 0.5, 0.75, 1 (numpy default_rng(5990000001)); difference y - y(held at the same lambda) in units of M = |P1 - P0|/2 at each of the three read ends."""
import json
import os
import time

import numpy as np

import cell4 as M
import sim4
from arms4 import ARM, FR, READS

if __name__ == "__main__":
    A = ARM["A85"]; g = (0.0, 0.25, 0.5, 0.75, 1.0); held = json.load(open(os.path.join(M.HERE, "tc3.json"), encoding="utf-8")); rng = np.random.default_rng(5990000001); out = []
    lam = rng.integers(0, 5, (2, 17)); rows = [A.row(FR[fr]["clock"], lam=[g[i] for i in lam[k]], fr=fr) for fr in FR for k in range(2)]; r = sim4.run(M.Job(A.cell(), rows, "G", nslots=17)); print("lost", r["dead"].any(), "%.0f s" % r["seconds"])
    for f, fr in enumerate(FR):
        t = {e["lam"]: np.array([complex(*x) for x in e["all_read_ends"]]) for e in held if e["friction_ps"] == FR[fr]["ps"]}
        for e in range(3):
            m = abs(t[1.0][e] - t[0.0][e]) / 2; th = np.angle(t[1.0][e] - t[0.0][e]); y = r["Z"][2 * f:2 * f + 2, e, 1:]; ref = np.array([[t[g[i]][e] for i in lam[k][1:]] for k in range(2)]); d = (y - ref) / m; al = np.real(d * np.exp(-1j * th)); k = np.unravel_index(np.abs(d).argmax(), d.shape); q = dict(friction_ps=FR[fr]["ps"], read_end=READS[e], M=float(m), largest=float(np.abs(d).max()), rms=float(np.sqrt((np.abs(d) ** 2).mean())), largest_along_the_axis=float(np.abs(al).max()), change_of_level_there=[g[lam[k[0]][k[1]]], g[lam[k[0]][k[1] + 1]]], slots=int(d.size)); out.append(q); print(json.dumps(q))
    json.dump(dict(rows=out, lam=[[g[i] for i in x] for x in lam], largest_speed=r["umax"].tolist(), lowest_density=r["hmin"].tolist(), time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(M.HERE, "changing4.json"), "w", encoding="utf-8"), indent=1)
