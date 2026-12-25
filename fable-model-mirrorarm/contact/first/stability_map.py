# -*- coding: utf-8 -*-
"""Is the source end stable for every contact?  The step of contact_first.py is linearised numerically about a uniform flow in a uniform cell (K of an S stretch, friction and
viscosity on): every one of the 3 (N + 1) values of the state is changed a little in a row of its own, two steps are made (one in each order of the differences), and the
eigenvalues of the resulting matrix give the growth of every disturbance the grid can hold.  Growth is given per time unit: ln(largest |eigenvalue|) / (2 dt).
Physical growth rates of this cell are at most a few tenths per time unit (drift above its threshold); a numerical instability is of the order of 1/dt = 200.
For comparison "slaved": the density at x = 0 from the current of the same stage, h = H0 - z (q - J), without the wave relation; everything else the same.
The matrix cannot see the switch between inflow and outflow; T6 and the held states test that.  Processor."""
import json, math, os
os.environ["HA_DEVICE"] = "cpu"
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
E, G, torch = C.E, C.G, C.torch; HERE = os.path.dirname(os.path.abspath(__file__))
E.CELLS["U1"] = ([357.402], [0.361032]); E.PEDGE_CELL["U1"] = 10.0; G.G0STRETCH["U1"] = (2.335892654940178,)
RS = [0, 10, 57.2, 100, 150, 200, 300, 500, 1000, 1e4]; US = [-0.40, -0.30, -0.20, -0.10, -0.02, 0.02, 0.10, 0.20, 0.30, 0.40]; N = 60; npp = 400 * (N + 1) // 100


class Slaved(C.CSim):
    def close(self, hp, qp, Pp, H0, K, m):
        return H0 - self.Zs / (m * K) * (qp - self.Jr), qp, torch.where(qp > 0, torch.zeros_like(Pp), Pp)


def growth(cls, u, R):
    M = N + 1; B = 3 * M; eps = 1e-6
    sim = cls(N, npp, ["U1"] * B, J=[u] * B, C=1, visc=True, yref=True, R=[R] * B, ends="wave", **C.L.mat([True] * B, B))
    z = float(sim.Zs[0, 0]) / (1.0 * 0.361032)
    h, q, P = torch.ones_like(sim.h), torch.full_like(sim.q, u), torch.zeros_like(sim.Pi)
    for k in range(B):
        (h, q, P)[k // M][k, 0, 1 + k % M] += eps
    S = sim.level(None, None); x = torch.zeros((B, 1), dtype=G.DT)
    if True:
        h[..., 1] = 1.0 - z * (q[..., 1] - u) if cls is C.CSim else h[..., 1]
    sim.ends_after(h, q, P)
    h0 = [f.clone() for f in (h, q, P)]
    for fwd in (True, False):
        h, q, P = sim.step(h, q, P, S, S, x, x, fwd)
    n = slice(1, N + 2)
    J = np.concatenate([((f[:, 0, n] - b) / eps).numpy() for f, b in ((h, 1.0), (q, u), (P, 0.0))], 1).T          # column k: answer to a change of value k
    lam = np.abs(np.linalg.eigvals(J)).max()
    return math.log(lam) / (2 * sim.dt)


out = {}
for name, cls in (("the source end of this test", C.CSim), ("slaved density, for comparison", Slaved)):
    print("\n%s: largest growth per time unit (%d grid cells, dt = %.5f)\n| fluid speed at the end | %s |" % (name, N, E.TP / npp, " | ".join("%g" % R for R in RS)))
    for u in US:
        g = [growth(cls, u, R) for R in RS]; out["%s, %.2f" % (name, u)] = g
        print("| %+.2f | %s |" % (u, " | ".join("%+.2f" % v if abs(v) < 10 else "**%+.0f**" % v for v in g)), flush=True)
json.dump(dict(contacts=RS, growth=out), open(os.path.join(HERE, "stability_map.json"), "w"), indent=1)
