# -*- coding: utf-8 -*-
"""Review, test 6: the first code takes the waves at x = 0 from short formulas (one Newton step for the fast wave, one repetition for the slow one).
How far are they off at the speeds of the rows, and what does it change?  The same noisy, switched rows run twice in one batch:
once as contact_first.py has it, once with the exact waves (closed form of contact_second.speeds).  Two slots, the first code's own noise.  Processor only."""
import math, os, sys, time
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review")
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import torch
torch.set_num_threads(2)
import contact_first as F
import contact_second as S
import g3_row, g2_row, g_lib as L, ha_engine as E

# ---- the formulas alone, against the speed of the flow in units of the wave speed sqrt(K h + k)
k = S.NU0_353 / S.TEE_353
class Fake: pass
o = Fake(); o.r_k = torch.tensor([[k]], dtype=torch.float64)
print("short formulas of contact_first.waves against the exact waves; K h = 0.33 (bit 0 near rest)")
print("| u | fast speed exact, error | slow speed exact, error | stress of the fast wave exact, error | stress of the slow wave exact, error |")
for u in (-0.40, -0.30, -0.20, -0.10, -0.02, 0.02, 0.10, 0.20, 0.30, 0.386, 0.43):
    for c2 in (0.33,):
        h = torch.tensor([[1.0]], dtype=torch.float64); q = h * u; K = torch.tensor([[c2]], dtype=torch.float64)
        w = [float(x) for x in F.CSim.waves(o, h, q, K)]
        l, g = [float(x) for x in S.speeds(torch.tensor([u], dtype=torch.float64), torch.tensor([c2 + k - u * u], dtype=torch.float64), k)]
        s = -k * u / (l * g); Pl, Ps = k * (u / l - 1), -k - l * g
        print("| %+.3f | %.4f, %+.1e | %+.4f, %+.1e | %+.4f, %+.1e | %.4f, %+.1e |" % (u, l, w[2] - l, s, w[3] - s, Pl, w[4] - Pl, Ps, w[5] - Ps))

# ---- in rows
NSL, Tset = 2, 150.0; LEV = (-0.20, 0.40); J1 = 0.05975
CASES = [("N", 0, .12, .0038, (0, 1)), ("N", 0, .14, .0152, (1, 0)), ("D", 0, .06, .0038, (0, 1)), ("D", 0, .06, .0152, (0, 1)), ("N", 20, .20, .005868, (1, 0)), ("N", 20, .26, .005868, (0, 1)), ("N", 20, .40, .005868, (1, 0)),
         ("N", 57.2, .32, .009305, (0, 1)), ("N", 57.2, .40, .01861, (1, 0)), ("D", 57.2, .20, .01861, (0, 1)), ("D", 57.2, .26, .009305, (1, 0)), ("D", 150, .32, .01669, (0, 1)), ("N", 150, .40, .03338, (0, 1))]
R = [dict(d=c[0], R=float(c[1]), clk=c[2], nA=c[3], bits=c[4], seed=900 + i, exact=x) for x in (0, 1) for i, c in enumerate(CASES)]; B = len(R); n = len(CASES)
clk = np.array([r["clk"] for r in R]); LV = np.array([[LEV[b] for b in r["bits"]] for r in R]); nA = np.array([r["nA"] for r in R]); CPH = np.array([np.exp(1j * g2_row.tone_phases(r["seed"])) for r in R]).T
def sig(t):
    out = np.repeat(LV[:, 0][None], len(t), axis=0); tl = t - Tset
    for j in range(1, NSL):
        out += g3_row.edge_w(tl, (j - 1) * E.SLOT + 54.0, 6.0, "E6")[:, None] * (LV[:, j] - LV[:, j - 1])[None]
    return np.stack([out, np.zeros_like(out)], -1)[:, :, None, :]
def gsw(t):
    w, _ = E.window(t - Tset, NSL); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = clk[None] * w[:, None] * np.sin(E.W0 * t)[:, None]; return g
inp = lambda t: ((np.exp(1j * 2 * np.pi * np.outer(t, g3_row.NF)) @ CPH).imag * (nA / 16.0)[None])[:, :, None]


class XSim(F.CSim):
    def waves(self, h, q, K):
        w = super().waves(h, q, K); u, c2 = w[0], w[1]; k = self.r_k
        l, g = S.speeds(u, c2 + k - u * u, k); s = -k / (l * g)
        x = (u, c2, l, s * u, k * (u / l - 1.0), -k - l * g)
        self.u0 = torch.maximum(self.u0, u[:, 0].abs()); self.h0 = torch.minimum(self.h0, h[:, 0])
        rel = lambda a, b: ((a - b) / b).abs()[:, 0]
        self.err = torch.maximum(self.err, torch.stack([rel(w[2], x[2]), torch.where(u > 0, w[3] - x[3], 0 * u).abs()[:, 0], (w[4] - x[4]).abs()[:, 0], torch.where(u > 0, rel(w[5], x[5])[:, None], 0 * u)[:, 0]], 1))
        return [torch.where(self.ex, a, b) for a, b in zip(x, w)]


sim = XSim(99, 400, ["G1"] * B, J=[J1 if r["d"] == "D" else 0.0 for r in R], sig0=np.stack([LV[:, 0], 0 * LV[:, 0]], -1)[:, None, :], sig=sig, gsw=gsw, inp=inp, C=1, visc=True, dec=2, noiseA=0.0, yref=True,
           R=[r["R"] for r in R], form="density", ends="wave", **L.mat([True] * B, B))
sim.ex = torch.tensor([[bool(r["exact"])] for r in R]); sim.u0 = torch.zeros(B, dtype=torch.float64); sim.h0 = torch.ones(B, dtype=torch.float64) * 9; sim.err = torch.zeros((B, 4), dtype=torch.float64)
t0 = time.time(); sim.run(int(math.ceil((Tset + NSL * E.SLOT + 1.0) / sim.dt))); t, y = sim.series(); y = y[:, :, 0]
print("\n%d rows, %d steps, %.0f s, dead %s" % (B, sim.n, time.time() - t0, sim.dead.tolist()))
Z = np.array([[L.ph(t, y, E.W0, Tset + j * E.SLOT + r_, 1) for r_ in S.RT] for j in range(NSL)]); Z = np.moveaxis(Z, 2, 0); um = sim.umax_np()[:, 0]
print("| row | largest speed, lowest density at x = 0 | error of the short formulas on the way: fast speed (relative), slow speed, stress fast, stress slow (relative) | wave, short formulas (slots 0, 1; read end 42.864) | largest change of a phasor with the exact waves | largest speed short / exact |")
for i, c in enumerate(CASES):
    a, b = Z[i], Z[i + n]
    print("| %s %g clock %.2f noise %.4f bits %s | %.3f, %.3f | %.1e, %.1e, %.1e, %.1e | %.4f %.4f | %.1e (%.2f %%) | %.4f / %.4f |" % (c[0], c[1], c[2], c[3], "".join(map(str, c[4])), sim.u0[i], sim.h0[i], *sim.err[i].tolist(), abs(a[0, 1]), abs(a[1, 1]), np.abs(a - b).max(), 100 * (np.abs(a - b) / np.abs(a).max()).max(), um[i], um[i + n]))
