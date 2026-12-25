# -*- coding: utf-8 -*-
"""Second sitting: test of the hand estimate of s39_limit.py with a small linear program that shares no code with cell.py or half.py.
Half cell 0 < x < L = 1, wave speed 1 at rest (K = 1, h = 1), closed end at x = L.  The density of the flow swings the same everywhere, h(t) = 1 + s cos(2 w t), so the flow is u(x, t) = (h'/h)(L - x): largest at the middle x = 0, where the charge comes in.
Small wave on it:  eta_t + (u eta + h v)_x = 0,   v_t + (u v + K eta)_x = - v / tau.   Middle: head kept (u v + K eta = 0) or density kept (eta = 0).  No viscosity.
Growth of the wave at the bit frequency w (quarter wave: w = pi/2, times 1 + detuning) per bit period, by power iteration.   Hand: (pi/2) s - T/(2 tau) with the head kept."""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S = [0.0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
DET = [-0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15, 0.25]
rows = [(end, s, de) for end in (1.0, 0.0) for s in S for de in DET]                         # end 1: head kept, 0: density kept
n, NP, LOSS = 160, 26, 0.6                                            # LOSS: friction T/(2 tau) per period at zero detuning
end, s, de = (np.array(v) for v in zip(*rows))
w = 0.5 * math.pi * (1 + de)
T = 2 * math.pi / w
nu = 2 * LOSS / 4.0 * np.ones(len(rows))                              # 1/tau with T = 4 at zero detuning
xf, xc, dx = np.linspace(0, 1, n + 1)[:, None], (np.arange(n)[:, None] + 0.5) / n, 1.0 / n
umax = (2 * w * s / (1 - s)).max()
steps = int(np.ceil(T.max() / (0.7 * dx / (1.2 + umax))))
dt = T / steps


def rhs(e, v, t):
    ph = 2 * w * t
    h, hd = 1 + s * np.cos(ph), -2 * w * s * np.sin(ph)
    uf, uc = hd / h * (1 - xf), hd / h * (1 - xc)
    ef = np.empty_like(v)
    ef[1:-1] = 0.5 * (e[1:] + e[:-1])
    F = np.empty_like(v)
    F[1:-1] = uf[1:-1] * ef[1:-1] + h * v[1:-1]
    F[0] = uf[0] * (-end * uf[0] * v[0]) + h * v[0]                   # density at x = 0: - end u v / K
    F[-1] = 0.0
    G = uc * 0.5 * (v[1:] + v[:-1]) + e
    G0 = (1 - end) * uf[0] * v[0]                                     # head at x = 0: 0 if it is kept, u v if the density is kept
    dv = np.empty_like(v)
    dv[1:-1] = -(G[1:] - G[:-1]) / dx - nu * v[1:-1]
    dv[0] = -(G[0] - G0) / (dx / 2) - nu * v[0]
    dv[-1] = 0.0
    return -(F[1:] - F[:-1]) / dx, dv


tic = time.time()
e = np.sin(0.5 * math.pi * xc) * np.ones(len(rows))
v = 0.7 * np.cos(0.5 * math.pi * xf) * np.ones(len(rows))
logs = []
t = np.zeros(len(rows))
with np.errstate(all="ignore"):
    for p in range(NP):
        for k in range(steps):
            a1, b1 = rhs(e, v, t)
            a2, b2 = rhs(e + 0.5 * dt * a1, v + 0.5 * dt * b1, t + 0.5 * dt)
            a3, b3 = rhs(e + 0.5 * dt * a2, v + 0.5 * dt * b2, t + 0.5 * dt)
            a4, b4 = rhs(e + dt * a3, v + dt * b3, t + dt)
            e, v, t = e + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4), v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4), t + dt
        z = np.sqrt((e ** 2).mean(0) + (v ** 2).mean(0))
        logs.append(np.log(z))
        e, v = e / z, v / z
g = np.array(logs)[-8:].mean(0)
sp = np.array(logs)[-8:].std(0)
out = [dict(end="head" if a else "density", s=float(b), detuning=float(c), rate_per_period=float(r) if np.isfinite(r) else None, spread=float(q) if np.isfinite(q) else None, flow_at_middle_over_c=float(2 * 0.5 * math.pi * (1 + c) * b)) for a, b, c, r, q in zip(end, s, de, g, sp)]
json.dump(out, open(os.path.join(HERE, "s41_uniform.json"), "w"), indent=0)
print("friction alone: -%.3f per period at zero detuning; %d cells, %d steps per period, %.0f s" % (LOSS, n, steps, time.time() - tic))
for nm in ("head", "density"):
    print("middle keeps the %s" % nm)
    for b in S:
        q = [o for o in out if o["end"] == nm and o["s"] == b]
        r = [o["rate_per_period"] for o in q]
        k = max((i for i in range(len(q)) if r[i] is not None), key=lambda i: r[i] + LOSS / (1 + DET[i]))
        print("  swing %.2f (flow at the middle %.2f c): rate at zero detuning %s, gain over friction there %s, hand %.3f; largest gain over friction %.3f at detuning %+.2f | %s" % (
            b, math.pi * b, "%+.3f" % r[3] if r[3] is not None else "fails", "%.3f" % (r[3] + LOSS) if r[3] is not None else "-", 0.5 * math.pi * b if nm == "head" else float("nan"), r[k] + LOSS / (1 + DET[k]), DET[k], " ".join("%+.2f:%s" % (c, "%+.3f" % x if x is not None else "fails") for c, x in zip(DET, r))))
