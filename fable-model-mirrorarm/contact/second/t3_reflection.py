# -*- coding: utf-8 -*-
"""T3  Reflection at the contact.  A uniform cell with the stiffness of an S stretch, without friction, viscosity, drift and gate shifts.  A small smooth
pulse runs into the source end; the reflected over the incoming amplitude is compared with the theory.

Theory.  Small waves on the rest density h = 1:  running out of the cell (towards smaller x) the density A carries the current -c A, running into it the
density B carries +c B, with c = sqrt(K h).  At x = 0 the density is A + B and the current c (B - A).  The contact asks for
      m K (A + B) = - Z c (B - A)      ->      B/A = (Z c - m K)/(Z c + m K) = (Z - Z0)/(Z + Z0),    Z0 = m K / c = m K / sqrt(K h).
Sign: the ratio of the DENSITIES is -1 at Z = 0 (the density at the end is held), 0 at Z = Z0 (all is absorbed) and +1 for a very large Z (the current
through the end is held).  The ratio of the currents has the opposite sign.

Reading.  After the pulse has come back to the place where it started, the part that runs into the cell, (h - 1 + q/c)/2, is compared with the pulse as
it was sent, by its size along the pulse's own shape (projection) and by its area; the part still running out, (h - 1 - q/c)/2, should be gone.
usage: python t3_reflection.py          (processor, about a minute)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C
RATIOS = [0.0, 0.2, 0.5, 1.0, 2.0, 5.0, 1e3]          # Z/Z0; the last one is beyond the brief: nearly a closed end
A, WIDTH = 1e-4, 0.045                                 # height of the pulse; its Gaussian width in length units (the cell is 0.62 long)
K = C.P.G1()["K_S"]; c0 = math.sqrt(K); L = C.P.G1()["L_nm"] / C.P.L_NM; Z0 = K / c0
print("stiffness %.6f, wave speed %.5f, wave impedance %.5f = %.2f ohm um" % (K, c0, Z0, Z0 * C.ZU))


def run(n, face="mid", ratios=RATIOS, A=A):
    B = len(ratios); dx = L / n; m = int(math.ceil(C.TP / (0.4 * dx / (1.2 * c0)))); dt = C.TP / m; x = (np.arange(n) + 0.5) * dx; x0 = 0.4 * L
    T = lambda a: torch.tensor(np.asarray(a, float)); on = lambda v: T(np.full(B, v)); g = np.exp(-0.5 * ((x - x0) / WIDTH) ** 2)
    e = C.Ends(B, R=[r * Z0 * C.ZU for r in ratios], face=[face] * B); hs = T(np.ones((B, n))); KK = hs * K
    e.now = {}; mK, Z = e.contact(on(1.0), on(K)); h = T(np.tile(1 + A * g, (B, 1))); q = T(np.tile(-c0 * A * g, (B, 1)))
    vis = (torch.zeros(B, n + 1, dtype=torch.float64), on(0.0), on(C.TEE_353)); z = torch.zeros(B, n, dtype=torch.float64); one = on(1.0)
    steps = int(round(2 * x0 / c0 / dt))
    for _ in range(steps):
        e.now = dict(H0m=one, mK=mK, Z=Z)
        h, q = C.step_contact(h, q, hs, one, z, on(0.0), KK, on(K), on(0.0), one, on(dx), on(dt), on(1e30), vis, e)
    y, w = h.numpy() - 1, q.numpy() / c0; inn, out = 0.5 * (y + w), 0.5 * (y - w)      # running in, running out; the pulse now stands at c0 t - x0
    s = np.exp(-0.5 * ((x - (c0 * steps * dt - x0)) / WIDTH) ** 2)
    return [dict(cells=n, face=face, ratio=r, theory=(r - 1) / (r + 1), by_shape=float((inn[i] * s).sum() / (A * (s * s).sum())), by_area=float(inn[i].sum() / (A * g.sum())),
                 left_over=float(np.abs(out[i]).max() / A), misfit=float(np.abs(inn[i] - A * (r - 1) / (r + 1) * s).max() / A)) for i, r in enumerate(ratios)]


out = []
for n, f in ((120, "mid"), (240, "mid"), (480, "mid"), (240, "start")):
    rr = run(n, f); out += rr
    print("\n%d grid cells, state at x = 0 from the %s of the step" % (n, "middle" if f == "mid" else "start"))
    print("  Z/Z0     theory    by shape  (difference)    by area   (difference)   largest misfit of the reflected pulse   left running out")
    for r in rr:
        print("  %-7g %+.5f   %+.5f  (%+.5f)     %+.5f  (%+.5f)    %.5f                               %.5f" % (r["ratio"], r["theory"], r["by_shape"], r["by_shape"] - r["theory"], r["by_area"], r["by_area"] - r["theory"], r["misfit"], r["left_over"]))
json.dump(out, open(os.path.join(HERE, "raw", "t3.json"), "w"), indent=1)
m = {n: max(abs(r["by_shape"] - r["theory"]) for r in out if r["cells"] == n and r["face"] == "mid") for n in (120, 240, 480)}
print("\nlargest difference from the theory (by shape): %.5f on 120, %.5f on 240, %.5f on 480 grid cells" % (m[120], m[240], m[480]))
print("\nthe height of the pulse (240 grid cells, by area; the theory is for a very small one): difference from the theory at Z/Z0 = 0, 1, 5")
for a in (1e-3, 1e-4, 1e-5, 1e-6):
    rr = run(240, "mid", [0.0, 1.0, 5.0], A=a)
    print("  height %.0e:  %+.1e  %+.1e  %+.1e" % ((a,) + tuple(r["by_area"] - r["theory"] for r in rr)))
