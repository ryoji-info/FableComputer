# -*- coding: utf-8 -*-
"""G3: threshold of the drift and small-signal gain, level 0, with every correction of the ends on and off.  Subagent "gap", 23 December 2026.

With drift and a small signal fluid always flows in at x = 0.  Then two conditions are right, and the number of conditions cannot matter.  Without drift the flow turns in every
period, and it matters.  Both statements are tested here.
Fed at the source end as in Table 1 of Part VI (a small wave added to the density at x = 0), carrier frequency.  Answer = size of the drain density per unit of the wave.
Gain = answer with drift over the answer without, in dB.

first code: rates of decay at J = 0.118 and 0.120 as gain/code/ha/g_growth.py finds them (99 cells, 750 steps per half carrier period, 80 units), zero by a straight line;
            answers with g_lib.cw (150 units at rest, 250 with the wave of 0.002).
second code: linearised full step, as phase/code/p6core.Lin does it (Newton steady state, finite differences, eigenvalues), with the step of the variant;
            without drift and with one condition the answer is not linear in the wave, so there a run in time with a wave of 0.002 (80 units).

usage: gap_small.py first [cells npp] | second [cells] | second_time [cells] | grids
       -> small_first_<cells>.json, small_second_<cells>.json, small_second_time_<cells>.json, small_grids.json"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np                                                              # noqa: E402

FBIAS = (0.0, 0.5, 0.7)


def put(name, obj):
    fn = os.path.join(HERE, name); json.dump(obj, open(fn + ".tmp", "w"), indent=1); os.replace(fn + ".tmp", fn); print("stored", fn, flush=True)


def first(N=99, npp=750):
    import gap_first as A
    G, L = A.G, A.C.L; A.torch.set_num_threads(2); used = G.GSim; t0 = time.time()
    V = [dict(number=n, zero=z, mirror=m) for n in ("two", "one", "pressure") for z in (False, True) for m in ("even", "mass")]
    out = dict(cells=N, npp=npp, rows=[])
    G.GSim = A.GapSim
    try:
        J2 = (0.118, 0.120); A.FLAGS[:] = [v for v in V for _ in J2]
        r = L.growth("G1", N, npp, [dict(J=J, visc=True) for _ in V for J in J2], T=80.0)
        for i, v in enumerate(V):
            a, b = r["rate"][2 * i], r["rate"][2 * i + 1]
            out["rows"].append(dict(v, rate_0118=float(a), rate_0120=float(b), threshold=float(J2[0] - a * (J2[1] - J2[0]) / (b - a))))
        print("rates: %.0f s" % (time.time() - t0), flush=True)
        J3 = [f * 0.1195 for f in FBIAS]; A.FLAGS[:] = [v for v in V for _ in J3]
        c = L.cw("G1", N, npp, [dict(J=J, visc=True, A=0.002) for _ in V for J in J3])
        for i, v in enumerate(V):
            z = c["Z"][3 * i:3 * i + 3] / 0.002; zm = c["Zm"][3 * i:3 * i + 3] / 0.002
            out["rows"][i].update(answer=[[x.real, x.imag] for x in z], settle=[float(abs(x - y) / abs(x)) for x, y in zip(z, zm)], gain_dB=[20 * math.log10(abs(x) / abs(z[0])) for x in z])
        out["seconds"] = time.time() - t0
    finally:
        G.GSim = used
    put("small_first_%d.json" % N, out)
    for x in out["rows"]:
        print("%-9s zero %-5s mirror %-4s threshold %.5f  answers %.4f %.4f %.4f  gain %.3f %.3f dB" % (x["number"], x["zero"], x["mirror"], x["threshold"], *[abs(complex(*z)) for z in x["answer"]], *x["gain_dB"][1:]))


def variant_step(v):
    """the step of a variant with the arguments of the package's step; EXTRA is added to the density H0 at the middle of the step (only the state "mid" uses it)"""
    import torch
    import gap_second as S
    C = S.C

    def f(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):
        n = h.shape[0]; one = lambda x: [x] * n
        if vis is None:
            z = torch.zeros_like(J); vis = (torch.zeros(n, h.shape[1] + 1, dtype=h.dtype), z, z + C.TEE_353)
        if v["place"] != "x0":
            return S.step_ghost(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, S.Ghost(n, place=one(v["place"]), drain=one(v["drain"])))
        c = C.Ends(n, form=one("both_end"), drain=one("published" if v["drain"] == "outside" else "end"), face=one(v["time"])); mK, Z = c.contact(hs0, K0)
        c.now = dict(H0m=H0 if EXTRA[0] is None else H0 + EXTRA[0], mK=mK, Z=Z)
        return C.step_contact(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, c)
    return f


EXTRA = [None]


def second(cells=240):
    import torch
    import gap_second as S
    torch.set_num_threads(2); P, VH = S.P, S.VH; used = VH.step_RMp; cell = P.G1(); t0 = time.time()
    V = [dict(place=p, drain=d, time="-") for p in ("outside", "mirror") for d in ("outside", "end")] + [dict(place="x0", drain=d, time=t) for d in ("outside", "end") for t in ("start", "mid")]
    out = dict(cells=cells, rows=[])
    try:
        for v in V:
            VH.step_RMp = variant_step(v); EXTRA[0] = None
            Jt, br, _ = P.threshold(cell, True, Jlo=0.112, Jhi=0.126, ncell=cells); ans = []
            for f in FBIAS:
                Ln = P.Lin(cell, f * 0.119222, visc=True, ncell=cells); U = Ln.steady(); eps = 1e-7; UU = torch.cat([U, U], 0); s = torch.tensor([eps, -eps], dtype=torch.float64)
                EXTRA[0] = -s; a = Ln.phi(UU, sC=s); b1 = ((a[0] - a[1]) / (2 * eps)).numpy()                       # the wave at the start of the step only
                EXTRA[0] = s; a = Ln.phi(UU); b2 = ((a[0] - a[1]) / (2 * eps)).numpy(); EXTRA[0] = None               # at its middle only
                z = np.exp(1j * P.W0 * Ln.dt); X = np.linalg.solve(z * np.eye(Ln.N) - Ln.A, b1 + b2 * np.exp(0.5j * P.W0 * Ln.dt)); ans.append(complex(X[Ln.n - 1]))
            out["rows"].append(dict(v, threshold=Jt, bracket=br, answer=[[x.real, x.imag] for x in ans], gain_dB=[20 * math.log10(abs(x) / abs(ans[0])) for x in ans]))
            print("%-8s drain %-8s time %-6s threshold %.6f  answers %.4f %.4f %.4f  gain %.3f %.3f dB   (%.0f s)" % (v["place"], v["drain"], v["time"], Jt, *[abs(x) for x in ans], *out["rows"][-1]["gain_dB"][1:], time.time() - t0), flush=True)
    finally:
        VH.step_RMp = used
    out["seconds"] = time.time() - t0; put("small_second_%d.json" % cells, out)


def second_time(cells=240, T=80.0):
    """answers without drift (and one with drift as a check) from runs in time, for the variants with one condition"""
    import torch
    import gap_second as S
    torch.set_num_threads(2); C, R3 = S.C, S.R3; out = dict(cells=cells, rows=[]); t0 = time.time()
    one = lambda x, f=0.0: dict(C.row(0.0, 0.002, f, nslot=2, win=False, mode="clamp"), **x)
    g = [dict(place="outside", number=n, drain=d, ghostq="speed") for n in ("two", "one") for d in ("outside", "end")]
    x = [dict(place="x0", number=n, drain=d, time=t) for n in ("two", "one", "pressure") for d, t in (("outside", "start"), ("end", "mid"))]
    for v, mk in ((g, lambda r: S.GhostEngine(r, dev="cpu", ncell=cells)), (x, lambda r: S.x0_engine(r, cells))):
        eng = mk([one(a) for a in v]); res = eng.run(T); per = 1 / S.C.F0
        for i, a in enumerate(v):
            t, y = res["t"][i], res["y"][i]; z = [R3.fitZ(t, y, e - per, e) / 0.002 for e in (T - 0.1 - 5 * per, T - 0.1)]
            out["rows"].append(dict(a, answer0=[z[1].real, z[1].imag], settle=float(abs(z[1] - z[0]) / abs(z[1])), umax=float(res["um"][i].max()), bad=bool(res["bad"][i])))
            print(a, "answer %.4f, settle %.1e" % (abs(z[1]), out["rows"][-1]["settle"]), flush=True)
    out["seconds"] = time.time() - t0; put("small_second_time_%d.json" % cells, out)


def grids():
    """thresholds on finer grids: first code 199 cells (published, stress exactly zero, mirror, both), second code 480 cells (published, every end right)"""
    import torch
    import gap_first as A
    import gap_second as S
    torch.set_num_threads(2); t0 = time.time(); out = dict(first=[], second=[])
    G, L = A.G, A.C.L; used = G.GSim; V = [dict(number="two", zero=z, mirror=m) for z in (False, True) for m in ("even", "mass")]; J2 = (0.118, 0.120)
    G.GSim = A.GapSim
    try:
        A.FLAGS[:] = [v for v in V for _ in J2]; r = L.growth("G1", 199, 1500, [dict(J=J, visc=True) for _ in V for J in J2], T=80.0)
    finally:
        G.GSim = used
    for i, v in enumerate(V):
        a, b = r["rate"][2 * i], r["rate"][2 * i + 1]; out["first"].append(dict(v, cells=199, threshold=float(J2[0] - a * (J2[1] - J2[0]) / (b - a)))); print(out["first"][-1], "%.0f s" % (time.time() - t0), flush=True)
    P, VH = S.P, S.VH; step = VH.step_RMp
    try:
        for v in (dict(place="outside", drain="outside", time="-"), dict(place="x0", drain="end", time="mid")):
            VH.step_RMp = variant_step(v); EXTRA[0] = None; Jt, br, _ = P.threshold(P.G1(), True, Jlo=0.112, Jhi=0.126, ncell=480)
            out["second"].append(dict(v, cells=480, threshold=Jt)); print(out["second"][-1], "%.0f s" % (time.time() - t0), flush=True)
    finally:
        VH.step_RMp = step
    out["seconds"] = time.time() - t0; put("small_grids.json", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("first", "second", "second_time", "grids"):
        sys.exit(__doc__)
    dict(first=first, second=second, second_time=second_time, grids=grids)[a[0]](*[int(x) for x in a[1:]])
