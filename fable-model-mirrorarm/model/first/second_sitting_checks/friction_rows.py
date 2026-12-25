# -*- coding: utf-8 -*-
"""Second sitting: does a slightly larger friction in rows WITHOUT noise give the shift of the phasors that rows WITH noise show?  Processor.
M220 at the clock 0.100, both bits held, 2 slots, read of part A at 42.864; friction rate 1/tau + r with r from noise_friction.log (sheet at rest density 1, S stretch, everywhere the same).
Measured shifts: s2_shift.json (64 rows with noise, arm B, 16 slots each)."""
import json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
import cell2 as M2, cellmodel as M, msim2, msim
msim2.torch.set_num_threads(2)

R = dict(base=0.002422, fine_own=0.016617, three_own=0.039392, fine_stress=0.017118, fine_own_dt2=0.007478, fine_own_dt4=0.002976, three_own_dt2=0.018679)
g = M.Geo("mirror"); rows = [dict(form="V", fast={"TL": -0.1, "TR": 0.1}, lv0={"Si": -0.2}, lv1={"Si": 0.4}, bits=[b, b], gc=0.7258, lc=220.0) for b in (0, 1)]


def read(r):
    job = M2.Job(g, rows, nslots=2); s = msim2.MSim2(job); s.tau = 1 / (1 / s.tau + r); R_ = M.Reader(M.slot_reads(2), shape=(2, 5)); s.go(None, reader=R_); return M2.finish(job, R_)["Z"][:, 1, 1]


Z0 = read(0.0); d = (read(0.02) - Z0) / 0.02; big = (read(0.04) - Z0) / 0.04
print("without noise: Z = %s; dZ per unit of friction rate, from r = 0.02: %s, from r = 0.04: %s" % (np.round(Z0, 5), np.round(d, 4), np.round(big, 4)))
f = os.path.join(H, "..", "s2_shift.json"); m = json.load(open(f)); out = dict(Z0=[[z.real, z.imag] for z in Z0], dZ_dr=[[z.real, z.imag] for z in d], cases={})
print("| case | friction rate from the calculation | shift it gives, bit 0 | bit 1 | shift measured, bit 0 | bit 1 | measured over calculated (projection), bit 0, bit 1 |\n|---|---|---|---|---|---|---|")
for k, r in R.items():
    c = d * r; q = m.get("M220 " + k)
    if q:
        a = np.array([complex(*v) for v in q["shift"]]); p = np.real(a * np.conj(c)) / np.abs(c) ** 2
        print("| %s | %+.5f | %+.5f%+.5fi | %+.5f%+.5fi | %+.5f%+.5fi | %+.5f%+.5fi | %.2f, %.2f |" % (k, r, c[0].real, c[0].imag, c[1].real, c[1].imag, a[0].real, a[0].imag, a[1].real, a[1].imag, *p)); out["cases"][k] = dict(r=r, calculated=[[z.real, z.imag] for z in c], measured=q["shift"])
    else:
        print("| %s | %+.5f | %+.5f%+.5fi | %+.5f%+.5fi | not measured yet |" % (k, r, c[0].real, c[0].imag, c[1].real, c[1].imag))
json.dump(out, open(os.path.join(H, "friction_rows.json"), "w"), indent=1)
