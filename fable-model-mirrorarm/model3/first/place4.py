# -*- coding: utf-8 -*-
"""Where and when the largest speed and the lowest density of the noise-free tuning rows stand, at every clock of a set.  Written 24 December 2026.
The card's program keeps the two values of a row, not their places.  So the row that holds the extreme of a set and clock runs once more on the processor (sim4.py), with place and time kept.
usage: place4.py [set ...]      default: every set whose tuning file is there.   writes place4.json (all sets) or place4_<sets>.json
The run is also a check of the card: value against value, and the outputs y of all 17 slots."""
import json
import os
import sys
import time

import numpy as np

import cell4 as M
import rows4 as R
import sim4


class Look(sim4.Sim):
    """sim4.Sim that keeps, for every row, node and step of the largest |u| and of the lowest h (looked at where go looks: at the start of a step)"""

    def __init__(self, job):
        super().__init__(job); B = job.B; self.b = np.arange(B); self.U, self.H = np.zeros(B), np.full(B, 9.0); self.iu, self.nu, self.ih, self.nh = (np.zeros(B, int) for _ in range(4)); self.hu, self.uh = np.zeros(B), np.zeros(B)
        self.Hx = np.full((B, job.cell.NN), 9.0); self.Ux = np.zeros((B, job.cell.NN))

    def step(self, p0, p1):
        s = sim4.speed_g(self.w, self.h)[0]; a = np.abs(s); b = self.b; i = a.argmax(1); m = a[b, i] > self.U
        self.U[m], self.iu[m], self.nu[m], self.hu[m] = a[b, i][m], i[m], self.n, self.h[b, i][m]
        i = self.h.argmin(1); m = self.h[b, i] < self.H; self.H[m], self.ih[m], self.nh[m], self.uh[m] = self.h[b, i][m], i[m], self.n, s[b, i][m]
        self.Hx = np.minimum(self.Hx, self.h); self.Ux = np.maximum(self.Ux, a); super().step(p0, p1)


def region(x, strip):
    a = abs(x); s = "under the inner S gate" if a < 240 else "in the gap" if a < 300 else "under the outer S gate"
    return s + (", over the contact" if a <= 80 else "") + (", under the strip" if strip and a > 325 else ", in the slit" if strip and a > 315 else "")


if __name__ == "__main__":
    names = sys.argv[1:] or [s.name for s in R.SETS if os.path.exists(os.path.join(R.ROWS, "tune_%s.json" % s.name))]; out = []
    for arm in ("A85", "A85S"):
        pick = []
        for s in (R.BY[n] for n in names):
            if s.arm.name != arm:
                continue
            d = R.load(R.ROWS, "tune_%s.json" % s.name)
            for c in s.clocks:
                k = [i for i, r in enumerate(d["rows"]) if r["clock"] == c and r["noise_scale"] == 0]; assert len(k) == R.NG * s.n; iu, ih = max(k, key=lambda i: d["umax"][i]), min(k, key=lambda i: d["hmin"][i])
                pick += [(s, c, "largest speed", iu, d), (s, c, "lowest density", ih, d)]
        if not pick:
            continue
        rows = [d["rows"][i] for _, _, _, i, d in pick]; job = M.Job(pick[0][0].arm.cell(), [dict({q: r[q] for q in R.PHYS}, lam=r["levels"], noise=0.0, seed=0) for r in rows], "G", nslots=R.NS); g = job.cell; rd = M.Reader(job.reads, shape=(job.B, job.NY)); sim = Look(job); sim.go(None, (rd,)); y = M.finish(job, rd)[pick[0][0].arm.out][:, :3]
        for b, (s, c, what, i, d) in enumerate(pick):
            sp = what == "largest speed"; node, n = (sim.iu[b], sim.nu[b]) if sp else (sim.ih[b], sim.nh[b]); t = n * job.dt - job.Tset; k = int(t // M.SLOT); x = float(g.x[node] * M.LU); lev = rows[b]["levels"]; hs = 1.0 + job.levels(n)[b] @ job.WL; stored = d["umax" if sp else "hmin"][i]; mine = float(sim.U[b] if sp else sim.H[b])
            mirror = float((sim.Ux if sp else sim.Hx)[b, g.N - node]); yy = np.array(d["y_re"][i]) + 1j * np.array(d["y_im"][i])
            e = dict(set=s.name, clock=c, what=what, row=rows[b]["tag"], value_card=stored, value_processor=mine, x_nm=x, region=region(x, g.strip), slot=k, time_in_the_slot=float(t - k * M.SLOT), bit_of_the_slot=lev[k] if 0 <= k < R.NS else None, bit_before=lev[k - 1] if k > 0 else None, bit_after=lev[k + 1] if k + 1 < R.NS else None, rest_density_there=float(hs[node]), density_there=float(sim.hu[b] if sp else sim.H[b]), speed_there=float(sim.U[b] if sp else abs(sim.uh[b])), extreme_at_the_mirrored_place=mirror, largest_difference_of_y=float(np.abs(y[b] - yy).max()))
            out.append(e); print(json.dumps(e), flush=True)
        print("%s: %d rows, %.0f s" % (arm, job.B, sim.seconds), flush=True)
    f = os.path.join(M.HERE, "place4.json" if not sys.argv[1:] else "place4_%s.json" % "_".join(names)); json.dump(dict(what="places of the largest speed and the lowest density of the noise-free tuning rows; x from the middle of the arm, time in units of 0.24735 ps", rows=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(f, "w", encoding="utf-8"), indent=1); print(os.path.basename(f), "largest difference of a value %.1e, of an output %.1e" % (max(abs(e["value_card"] - e["value_processor"]) for e in out), max(e["largest_difference_of_y"] for e in out)))
