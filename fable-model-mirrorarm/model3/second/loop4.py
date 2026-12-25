# -*- coding: utf-8 -*-
"""For the sets of PLAN3.md, 2.3 (stored state): arm rows on the card whose level in slot k+1 is set after the read of slot k.

    k = Loop(rows, nslot)                     rows: arms4.spec(...) of ONE arm type; lam must hold a level for every slot (the levels of slots that are set later are only place holders; slot 0 must be right)
    out = k.run(stage)                        stage(s, Y) is called at the read end of every slot s = 0 ... nslot-1; Y [row][read end 38.864, 42.864] = output y of slot s (strip read for A85S); it returns
                                              {row number: level lambda for slot s+1} (or {} or None)
    out: the rows of arms4.run_rows (same keys), lam = the levels that were really set
How it works.  The kernel can stop after any record block of 32 steps (0.037 time units) and go on from the stored state (fields, stress, states of the random generator), and it takes the levels of a slot from
a table on the card (LV) at the start of every launch.  So the run is cut at the first block that ends at least one block after the read end 42.864 of slot s; the phasor of slot s is fitted from the records;
the table is changed for slot s+1; the run goes on.  The edge to the new level begins at 51.0, so the change comes 8.1 units before it is used.  The tables of the wall read (rest density, stiffness and swing at the
walls of the new slot) are changed too.  Nothing of the kernel is changed.
Test: loop4.py test (through with_gpu.py): a loop that hands over, slot by slot, the levels of given rows must give the same outputs as those rows run in one go.
Subagent "second" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import math
import os
import sys
import time

import numpy as np

import arms4 as A

READ = 42.864


class Loop:
    def __init__(self, rows, nslot=A.NSLOT):
        import torch
        torch.set_num_threads(2); torch.set_grad_enabled(False)
        import cell4 as C, cell4_gpu as G
        self.torch, self.C = torch, C; self.rows, self.nslot = [dict(r, lam=list(r["lam"])) for r in rows], nslot; assert len({r["arm_type"] for r in rows}) == 1 and all(len(r["lam"]) == nslot for r in rows)
        self.g = g = A.geometry(rows[0]["arm_type"]); self.k = G.Kernel3(g, [A.model_row(r) for r in rows], nslot=nslot); assert self.k.parts == 1; tb = self.k.T; every = [dict(zip(tb.geo.gates, v)) for v in self._corners(tb)]; assert g.m_need(every) <= tb.m, "time step"
        self.L = np.array(tb.L)

    def _corners(self, tb):
        """the two bit levels as rows of the level table (every level between them needs a time step between theirs)"""
        out = []
        for x in (0.0, 1.0):
            v = np.zeros(len(tb.geo.gates))
            for gate, l in A.levels([x]).items():
                v[tb.geo.gates.index(gate)] = l[0]
            out.append(v)
        return out

    def set(self, i, slot, lam):
        """level of row i in this slot: the table on the host, the values at the walls for the read"""
        tb = self.k.T; C = self.C; self.rows[i]["lam"][slot] = float(lam); lev = {gate: l[0] for gate, l in A.levels([lam]).items()}
        for gate, v in lev.items():
            j = tb.geo.gates.index(gate); self.L[i, j, slot] = v
            if slot == tb.nl - 1:
                self.L[i, j, tb.nl] = v
        hs, K = tb.geo.rest(lev)
        for e, c in ((0, -1), (1, 0)):
            tb.hw[i, slot, e], tb.kw[i, slot, e] = hs[c], K[c]; tb.sw[i, slot, e] = tb.GP[:, i, c] + tb.GV[:, i, c] / (math.sqrt(hs[c]) * K[c])

    def advance_to(self, block, per_launch=0.12):
        k = self.k; torch = self.torch
        while k.done < block:
            n = min(self.step, block - k.done); t0 = time.time(); k.advance(n); torch.cuda.synchronize(); s = time.time() - t0
            if n == self.step:
                self.step = int(max(1, min(4 * self.step, n * per_launch / max(s, 1e-4), 512)))

    def record(self, a, b):
        """records of the blocks a ... b-1 as run() gives them"""
        k = self.k; o = k.merge(k.out[a:b].cpu().numpy()); return dict(o, t=(np.arange(a, b) + 1) * self.C.BLK * k.dt, dt=k.dt)

    def run(self, stage, log=None):
        C, k, tb = self.C, self.k, self.k.T; tic = time.time(); self.step = 1; k.begin(self.nslot * C.SLOT + 1.0); db = C.BLK * k.dt; per = int(math.ceil(C.T0 / db)); names = ("strip",) if self.g.nstrip else ("y",)
        for s in range(self.nslot):
            end = min(k.nb, int(math.ceil((s * C.SLOT + READ) / db)) + 1); self.advance_to(end); o = self.record(max(0, end - 2 * per - 4), end); Y = C.output(C.reads(o, tb, self.nslot, names=names, ends=A.ENDS[:2], slots=(s,))[names[0]], self.g)[:, s]
            new = stage(s, Y) or {}
            if s + 1 < self.nslot and new:
                for i, x in new.items():
                    self.set(i, s + 1, x)
                k.par[0].copy_(self.torch.tensor(self.L, dtype=self.torch.float64, device=k.dev))
        self.advance_to(k.nb); o = self.record(0, k.nb); tb.L = self.L; d = A.outputs(o, tb, self.g, self.rows[0]["arm_type"], self.nslot); tl = C.lost_at(o); um, lo = C.extremes(o, tl); out = []
        for j, r in enumerate(self.rows):
            lost = bool(np.isfinite(tl[j])); out.append(dict(r, lost=lost, lost_at=float(tl[j]) if lost else None, umax=float(um[j]), density_min=float(lo[j]), **{n: v[j] for n, v in d.items()}))
        self.info = dict(arm_type=self.rows[0]["arm_type"], cells=self.g.n, rows=len(out), m=tb.m, dt=k.dt, nsteps=k.nb * C.BLK, seconds=time.time() - tic); return out

    def close(self):
        self.k.close()


def test():
    """a loop that is handed the levels slot by slot against the same rows in one go; 6 slots, noise, both friction times, both arm types, levels at the bits and between them"""
    rng = np.random.default_rng(6900010000); worst = 0.0
    for arm, clk in (("A85", {0.85: 0.185, 0.40: 0.255}), ("A85S", {0.85: 0.260, 0.40: 0.375})):
        X = [A.spec(arm, [float(v) for v in (rng.integers(0, 2, 6) if i % 2 else np.round(rng.random(6), 3))], f, clk[f], scale=1, seed=6900010001 + 10 * i + (f == 0.40) + 5 * (arm == "A85S")) for i in range(8) for f in (0.85, 0.40)]
        one, info = A.run_rows(X, nslot=6); blind = [dict(r, lam=[r["lam"][0]] + [0.0] * 5) for r in X]; seen = {}

        def stage(s, Y):
            seen[s] = Y.copy(); return {i: X[i]["lam"][s + 1] for i in range(len(X))} if s < 5 else None
        k = Loop(blind, 6); two = k.run(stage); A.say(arm, "loop: %.0f s for %d rows; in one go: %.0f s" % (k.info["seconds"], len(X), info[0]["seconds"])); k.close()
        for i, (a, b) in enumerate(zip(one, two)):
            assert a["lam"] == b["lam"]; e = max(float(np.abs(a[n] - b[n]).max()) for n in ("y", "y_right", "y_left") + (("y_wall",) if arm == "A85S" else ())); e = max(e, abs(a["umax"] - b["umax"]), abs(a["density_min"] - b["density_min"]), max(float(np.abs(seen[s][i] - a["y"][s, :2]).max()) for s in range(6))); worst = max(worst, e)
    A.say("loop against one go: largest difference of an output, a read inside the loop, a speed or a density: %.1e: %s (limit 1e-9)" % (worst, "PASSED" if worst < 1e-9 else "FAILED")); return worst < 1e-9


if __name__ == "__main__":
    sys.exit(0 if test() else 3)
