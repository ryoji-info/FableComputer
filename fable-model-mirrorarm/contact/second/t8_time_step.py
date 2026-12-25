# -*- coding: utf-8 -*-
"""T8, extra: is the driver's time step (m = 1751) short enough for every row of the whole plan?  Sets the rows up on the processor and asks for the m that the package's rule needs; runs nothing.
Noise sizes: Part VI's, and rule B's with the k(R) of step 2 (from the tones) and the ratio sigma_T(R)/sigma_T(0) put at 1.0 and at 1.5 (put in by hand, not known here).  About 5 minutes."""
import os, sys, time
d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, d)
import torch; torch.set_num_threads(2)
import drive_rows as DR, contact_second as C, contact_fast as CF
A0 = 0.00384; ratio = {0: 1.0, 20: 1.666, 57.2: 2.936, 100: 4.438, 150: 6.215}


def need(rows, text):
    t0 = time.time(); rr = [C.row(0, r["clock"], DR.PL["designs"][r["design"]]["bias_of_threshold"], levels=[DR.LEV[b] for b in DR.BITS[r["arm"]]], noise=r["noise"] or None, seed=r["seed"], R=r["contact"]) for r in rows]
    e = CF.FastEngine(rr, dev="cpu", m=1751); print("%-64s rows %4d  m 1751, needed %d, Newton %.1e, setting up %.1f s" % (text, len(rows), e.m_need, max(e.newton_res), time.time() - t0), flush=True)


t = DR.table(os.path.join(d, "table_example.json")); need(DR.tuning_rows(t), "tuning rows, Part VI's noise size everywhere")
for s in (1.0, 1.5):
    t = DR.table(os.path.join(d, "table_example.json")); t["noise_size"]["B"] = {DR.ck(r): A0 * (1 if r == 0 else s) * x for r, x in ratio.items()}
    need(DR.tuning_rows(t), "tuning rows, rule B with sigma_T(R)/sigma_T(0) = %.1f" % s)
    need(DR.test_rows(t, {("N", 0): 0.120, ("D", 0): 0.060, ("N", 20): 0.400, ("N", 57.2): 0.400, ("N", 100): 0.400, ("N", 150): 0.400, ("D", 57.2): 0.260}), "test rows at the strongest clocks, the same noise")
