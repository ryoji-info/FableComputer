# -*- coding: utf-8 -*-
"""Tests T2 to T7 of the plan's section 2 with the step of card3.py.  Written 24 December 2026.   usage (only through with_gpu.py): tests3.py t2 t3 t4 t5 t6 t7 ...   writes t2.json ... ; prints the numbers.
Seeds of T5: 3,800,000,000 + 1,000 job + row."""
import json
import math
import os
import sys
import time

import numpy as np

import cell3 as M
from arms3 import ARMS, BITS

import card3

HERE = M.HERE
B0, B1 = {"S1": -0.2}, {"S1": 0.4}
SI = {0: {"Si": -0.2}, 1: {"Si": 0.4}}
save = lambda name, d: json.dump(d, open(os.path.join(HERE, name + ".json"), "w"), indent=1)
cx = lambda z: [float(np.real(z)), float(np.imag(z))]


def pencil(t, y, keep=6):
    """sum of damped waves y = Re sum a exp(s t) by the matrix pencil: list of (rate, frequency, size at t[0]), largest first; t evenly spaced"""
    y = np.asarray(y, float); n = len(y); L = n // 2; H = np.lib.stride_tricks.sliding_window_view(y, L + 1); U, S, Vh = np.linalg.svd(H, full_matrices=False); k = min(keep, int((S > 1e-9 * S[0]).sum())); Vh = Vh[:k]
    z = np.linalg.eigvals(np.linalg.pinv(Vh[:, :-1].T) @ Vh[:, 1:].T); a = np.linalg.lstsq(z[None] ** np.arange(n)[:, None], y.astype(complex), rcond=None)[0]; s = np.log(z) / (t[1] - t[0])
    out = [(float(v.real), float(v.imag / 2 / math.pi), float(2 * abs(b))) for v, b in zip(s, a) if v.imag > 1e-9]
    return sorted(out, key=lambda x: -x[2])


def t2():
    """small waves: clock 0.002, levels held"""
    out = []
    for name, cell, rows in (("mirror M0, no contact, form V", M.Cell("mirror"), [dict(form="V", fast={"TL": -0.002, "TR": 0.002}, lv0={"Si": a}, bits=[0] * 3) for a in (0.0, -0.2, 0.4)]),
                             ("quarter, ideal source end, form P", M.Cell("quarter"), [dict(form="P", fast={"T": 0.002}, lv0={"S1": a}, bits=[0] * 3) for a in (0.0, -0.2, 0.4)]),
                             ("quarter, ideal source end, form V", M.Cell("quarter"), [dict(form="V", fast={"T": 0.002}, lv0={"S1": a}, bits=[0] * 3) for a in (0.0, -0.2, 0.4)])):
        r = {law: card3.run(M.Job(cell, rows, law, nslots=3)) for law in "MG"}
        for k, a in enumerate((0.0, -0.2, 0.4)):
            m, g = r["M"]["Z"][k], r["G"]["Z"][k]; big = np.abs(m).max(); e = dict(cell=name, level=a, answer_M=float(abs(m[1, 2]) / 0.002), answer_G=float(abs(g[1, 2]) / 0.002), largest_difference_over_largest_phasor=float(np.abs(m - g).max() / big), at_42_864=float(abs(m[1, 2] - g[1, 2]) / abs(m[1, 2])))
            out.append(e); print(json.dumps(e), flush=True)
    print("T2 passed (within 0.001):", all(e["largest_difference_over_largest_phasor"] < 1e-3 for e in out)); save("t2", out)


def t3():
    """the drift: gain of a small clock, threshold, the design D held"""
    q = M.Cell("quarter"); q0 = M.Cell("quarter", edge=0.0); out = dict(gain=[], threshold=[], design_D=[])
    # gain of a small 1-THz clock, form P, held for 300 units
    lv = (0.0, -0.2, 0.4)
    for law in "MG":
        for cell, lab in ((q, 10), (q0, 0)):
            for form in "PV":
                Js = (0.0, 0.05975) + ((0.08365,) if law == "M" else (0.1442,)); rows = [dict(form=form, fast={"T": 0.0005}, lv0={"S1": a}, J=J, bits=[0]) for a in lv for J in Js]
                r = card3.run(M.Job(cell, rows, law, nslots=1, env="steady", reads=[270.0, 299.0], tend=300.0)); z = np.abs(r["Y"]).reshape(3, len(Js), 2)
                for k, a in enumerate(lv):
                    e = dict(law=law, k_edge_nm=lab, form=form, level=a, answer_without_drift=float(z[k, 0, 1] / 0.0005), gain_dB={"%.5f" % J: float(20 * math.log10(z[k, i, 1] / z[k, 0, 1])) for i, J in enumerate(Js) if i}, settled=float(np.abs(z[k, :, 1] / z[k, :, 0] - 1).max())); out["gain"].append(e); print(json.dumps(e), flush=True)
    # threshold: free wave from a small disturbance of the steady flow
    for law, Js in (("M", (0.105, 0.110, 0.115, 0.120, 0.125, 0.130)), ("G", (0.17, 0.18, 0.19, 0.20, 0.21, 0.22, 0.23))):
        for cell, lab in ((q, 10), (q0, 0)):
            job = M.Job(cell, [dict(J=J, lv0={"S1": a}, bits=[0]) for a in (0.0, -0.2, 0.4) for J in Js], law, nslots=1, env="steady", reads=[10.0], tend=160.0, dec=8); s = job.start(); s[:, 0] += 1e-6 * np.sin(math.pi / 2 * cell.x / cell.L) * s[:, 0]
            # with a level the uniform flow is not the steady one: settle first without a disturbance, then take the difference of two runs
            a = card3.run(job, state=s, keep=True); b = card3.run(job, state=job.start(), keep=True); t = np.concatenate([x[0] for x in a["rec"]]); y = np.concatenate([x[1][:, :, 2] for x in a["rec"]]) - np.concatenate([x[1][:, :, 2] for x in b["rec"]]); use = t > 60.0
            for k, lev in enumerate((0.0, -0.2, 0.4)):
                g = []
                for i, J in enumerate(Js):
                    f = pencil(t[use][::6], y[use, k * len(Js) + i][::6])[0]; g.append((f[0], f[1]))
                gr = np.array([x[0] for x in g]); up = np.nonzero((gr[:-1] < 0) & (gr[1:] >= 0))[0]; th = None if not len(up) else float(Js[up[0]] - gr[up[0]] * (Js[up[0] + 1] - Js[up[0]]) / (gr[up[0] + 1] - gr[up[0]]))
                e = dict(law=law, k_edge_nm=lab, level=lev, J=list(Js), growth_per_unit=[float(x) for x in gr], THz=[float(x[1] / M.F0) for x in g], threshold=th, umax=[float(x) for x in a["umax"][k * len(Js):(k + 1) * len(Js)]]); out["threshold"].append(e); print(json.dumps(e), flush=True)
    # design D held in its two bit states, form P, clock 0.060, third slot
    for law in "MG":
        for cell, lab in ((q, 10), (q0, 0)):
            r = card3.run(M.Job(cell, [dict(form="P", fast={"T": 0.06}, lv0=l, J=J, bits=[0] * 3) for J in (0.05975, 0.0) for l in (B0, B1)], law, nslots=3))
            for k, J in enumerate((0.05975, 0.0)):
                a, b = r["Y"][2 * k, :, 2], r["Y"][2 * k + 1, :, 2]; za, zb = r["Z"][2 * k, :, 2], r["Z"][2 * k + 1, :, 2]
                e = dict(law=law, k_edge_nm=lab, J=J, sizes=[float(abs(a[1])), float(abs(b[1]))], angle_deg=float(np.degrees(np.angle(b[1] / a[1]))), wave_unequal=[float(abs(x)) for x in b - a], wave_unequal_read_15=[float(abs(x)) for x in zb - za], umax=[float(x) for x in r["umax"][2 * k:2 * k + 2]], hmin=[float(x) for x in r["hmin"][2 * k:2 * k + 2]]); out["design_D"].append(e); print(json.dumps(e), flush=True)
    save("t3", out)


def t4():
    out = []
    for edge in (10.0, 0.0):
        for f in (1, 2):
            c = M.Cell("mirror", edge=edge, N=198 * f)
            for law in "MG":
                cl = (0.02, 0.06, 0.12); r = card3.run(M.Job(c, [dict(form="V", fast={"TL": -a, "TR": a}, bits=[0] * 3) for a in cl], law, nslots=3, npp=400 * f, dec=2 * f)); two = r["two"]
                for k, a in enumerate(cl):
                    z1, e2, ey, y1 = r["Z"][k, 1, 2], two["E"][k, 1, 2], two["EY"][k, 1, 2], r["Y"][k, 1, 2]
                    e = dict(law=law, k_edge_nm=edge, cells=c.N, clock=a, first=float(abs(z1)), second_even=float(abs(e2)), R2=float(abs(e2) / abs(z1) ** 2), R2_with_part_VI_read=float(abs(ey) / abs(y1) ** 2), odd_part_of_the_second=float(abs(two["Z"][k, 1, 2])), umax=float(r["umax"][k]), hmin=float(r["hmin"][k])); out.append(e); print(json.dumps(e), flush=True)
    f = os.path.join(HERE, "..", "design", "law_reference.json"); print("design\\law_reference.json:", os.path.exists(f)); save("t4", out)


def t5():
    """noise at rest: rows without a clock, level 0; phasors over one carrier period every third period"""
    lin = {(e["cell"], e["k_edge_nm"], e["kappa"], e["sigma_nm"]): e["rms_1um"][-1] for e in json.load(open(os.path.join(HERE, "lin3.json")))["noise"]}; out = []; nj = 0
    B, tend = 128, 900.0; reads = np.arange(60.0, tend - 1, 3 * M.TC)
    for name, kind, kw in (("quarter R 0", "quarter", {}), ("quarter R 150", "quarter", dict(R=150.0)), ("mirror M0 c220", "mirror", dict(gc=0.7258, lc=220.0, kappa=0.45))):
        for f, sig, scale, law in ((1, 15.0, 0.25, "M"), (2, 15.0, 0.25, "M"), (1, 15.0, 1.0, "M"), (2, 15.0, 1.0, "M"), (1, 15.0, 1.0, "G"), (2, 15.0, 1.0, "G"), (1, 0.0, 0.25, "M")):
            c0 = M.Cell(kind); c = M.Cell(kind, N=f * c0.N); rows = [dict(kw, noise=scale, W=0.686, seed=3800000000 + 1000 * nj + k) for k in range(B)]; nj += 1
            r = card3.run(M.Job(c, rows, law, nslots=1, npp=400 * f, dec=2 * f, sigma=sig, env="steady", reads=reads, tend=tend), two=False); z = r["Z"][~r["dead"]]; v = np.abs(z) ** 2 / 2; rms = math.sqrt(v.mean()); per_row = v.mean(1); err = float(per_row.std(ddof=1) / math.sqrt(len(per_row)) / v.mean() / 2)
            want = lin[(name, 10.0, kw.get("kappa", 0.0), sig)] / math.sqrt(0.686) * scale
            e = dict(cell=name, law=law, cells=c.N, sigma_nm=sig, noise_scale=scale, rms=rms, linear=want, ratio=rms / want, chance=err, rms_as_1um_scale_1=rms / scale * math.sqrt(0.686), rows_lost=int(r["dead"].sum()), hmin=float(np.nanmin(r["hmin"])), umax=float(r["umax"].max()), seconds=r["seconds"]); out.append(e); print(json.dumps(e), flush=True)
    save("t5", out)


def t6():
    """free odd wave of the mirrored arm, law M and G: rest, small odd disturbance, records of the two ends"""
    out = []; C = dict(gc=0.7258, lc=220.0); cases = (("no contact", {}), ("c220, kappa 0", dict(C)), ("c220, kappa 0.45", dict(C, kappa=0.45)), ("c220, kappa 1", dict(C, kappa=1.0)))
    for law in "MG":
        for edge in (10.0, 0.0):
            for f in (1, 2):
                c = M.Cell("mirror", edge=edge, N=198 * f)
                for sh in (False, True):                              # rows without a contact are run apart (no shunt in the program)
                    cs = [x for x in cases if bool(x[1]) == sh]; job = M.Job(c, [dict(k) for _, k in cs], law, nslots=1, npp=400 * f, dec=4 * f, env="steady", reads=[10.0], tend=45.0); s = job.start(); s[:, 0] += 1e-5 * np.sin(math.pi / 2 * c.x / c.L)
                    r = card3.run(job, state=s, keep=True, two=False); t = np.concatenate([x[0] for x in r["rec"]]); y = np.concatenate([(x[1][:, :, 2] - x[1][:, :, 3]) / 2 for x in r["rec"]]); use = (t > 14) & (t < 44)          # later than 14 units: the waves of higher order are gone (first run, with t > 4: t5t6t7.log)
                    for k, (nm, _) in enumerate(cs):
                        p = pencil(t[use][::10], y[use, k][::10], 6); e = dict(law=law, contact=nm, k_edge_nm=edge, cells=c.N, rate_per_ps=p[0][0] / M.PS, THz=p[0][1] / M.F0, next_wave=[p[1][0] / M.PS, p[1][1] / M.F0, p[1][2] / p[0][2]] if len(p) > 1 else None); out.append(e); print(json.dumps(e), flush=True)
    save("t6", out)


def t7():
    """charge (round 1's test 4): six slots, bits 0 1 0 1 1 0, clock 0.180, form V; change of the charge against the current through the contact, summed over the run"""
    out = []; bits = [0, 1, 0, 1, 1, 0]; a = ARMS["M220"]
    for law in "MG":
        for sig in (15.0, 0.0):
            for name, k in (("none", dict(gc=0.0, lc=0.0, kappa=0.0)), ("c50", dict(gc=0.1650, lc=50.0)), ("c220", dict(gc=0.7258, lc=220.0))):
                rows = [dict(a.row(0.18, bits, **k)), dict(a.row(0.18, bits, noise=1.0, seed=3890000000 + len(out), **k))]; job = M.Job(a.cell(), rows, law, nslots=6, sigma=sig); r = card3.run(job); dx = job.cell.dx
                Q = lambda h: (h[:, 1:-1].sum(1) + 0.5 * (h[:, 0] + h[:, -1])) * dx; s0 = job.start(); d = Q(r["state"][:, 0]) - Q(s0[:, 0]); tot = Q(s0[:, 0])
                e = dict(law=law, contact=name, sigma_nm=sig, change_of_charge=[float(x) for x in d], through_the_contact=[float(x) for x in r["qin"]], difference_over_charge=[float(x) for x in (d - r["qin"]) / tot], steps=job.nsteps, umax=[float(x) for x in r["umax"]], hmin=[float(x) for x in r["hmin"]], lost=r["dead"].tolist()); out.append(e); print(json.dumps(e), flush=True)
    save("t7_charge", out)


if __name__ == "__main__":
    for w in sys.argv[1:]:
        t = time.time(); print("====", w, time.strftime("%H:%M:%S")); globals()[w](); print("%s: %.0f s" % (w, time.time() - t), flush=True)
