# -*- coding: utf-8 -*-
"""T4  Power balance of a held cell without drift, driven all the time by the clock through the top gate, with a contact at the source end.

The momentum equation times the mass and the fluid speed, integrated over the cell (m = mass factor, phi = m K (h - h_ref), h_ref = h_s + a(t), J = 0, q(L) = 0):
      d/dt [kinetic + stored energy]  =  G + F + M - R - V - P,         means over whole carrier periods of the settled state: left side 0
  G = integral of m K a dh/dt              power that the clock feeds in through the gates
  R = integral of m q^2/(h tau)            friction loss
  V = - integral of m u dPi/dx             viscous loss, the work at the source end (m u Pi there, only while fluid flows out) included
  P = - q phi at x = 0 = Z q(0)^2          loss in the contact (contact law without noise: phi(0) = - Z q(0))
  F = m q u^2/2 at x = 0                   kinetic energy that the fluid carries in through the end      } of third order in the wave; the brief's
  M = integral of (dm/dx) q u^2/2          left over by the model where the mass changes along the cell  } balance G = R + V + P leaves them out
Each term is summed over every time step as the program has it: G, P, F at the middle of the step, R, V, M from the state at its start.  What does not close is the loss of
the scheme itself.
usage: python t4_power.py [grid cells ...]        (processor; default 240 480)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C
CASES = [(R, A, s) for R in (0.0, 57.2, 200.0) for A in (0.01, 0.140) for s in (-0.20, 0.40)]
SETTLE, PERIODS = 80.0, 4


class Budget(C.Engine):
    on = False

    def step(self, j):
        if not self.on:
            return super().step(j)
        h, q, t, Pf = self.h.clone(), self.q.clone(), self.t.clone(), self.Pf.clone()
        Hs = super().step(j)
        m = torch.sqrt(Hs); K = self._prof[1]; dx = self.dxt; hb, qb, Pb = self.ends.now["face"]; m0 = torch.sqrt(self._prof[2]); u = q / h; ub = qb / hb
        a = self.clock(t + 0.5 * self.dt) * self.c_tg; Pn = torch.cat([Pb[:, None], Pf[:, 1:]], 1)
        dm = torch.zeros_like(m); dm[:, 1:-1] = 0.5 * (m[:, 2:] - m[:, :-2])
        S = [a * (m * K * (self.h - h)).sum(1) * dx / self.dt, (m * q * u).sum(1) * dx / C.TAU, -(m * u * (Pn[:, 1:] - Pn[:, :-1])).sum(1), self._prof[5] * qb * qb,
             0.5 * m0 * qb * ub * ub, 0.5 * (dm * q * u * u).sum(1), m0 * ub * Pb, qb * qb]
        self.sums = [x + y for x, y in zip(self.sums, S)]; self.count += 1
        return Hs


def run(n):
    t0 = time.time(); e = Budget([C.row(s, A, 0.0, nslot=1, win=False, R=R) for R, A, s in CASES], dev="cpu", ncell=n, m=1751 * n // 240)
    per = 2 * e.m; first = int(np.ceil(SETTLE / (C.R3.BLK * e.dt))) * C.R3.BLK
    for i in range(first):
        e.step(i % C.R3.BLK)
    out = []; e.on = True; prev = None
    for k in range(PERIODS):                                                    # period by period, to see whether the state is settled
        e.sums = [torch.zeros(e.B, dtype=torch.float64)] * 8; e.count = 0
        for i in range(per):
            e.step((first + k * per + i) % C.R3.BLK)
        now = np.array([(x / e.count).numpy() for x in e.sums]); change = None if prev is None else np.abs(now[0] / prev[0] - 1).max(); prev = now
    G, R, V, P, F, M, Ve, q2 = now
    print("\n%d grid cells, m %d; power of the clock in the last carrier period against the one before: changes by at most %.1e; %.0f s" % (n, e.m, change, time.time() - t0))
    print("  contact  clock  level |  clock feeds in |  friction  viscous (of it at the end)  contact | sum of losses / fed in - 1 | with the two third-order terms F, M")
    for i, (R_, A, s) in enumerate(CASES):
        loss = R[i] + V[i] + P[i]
        out.append(dict(cells=n, contact=R_, clock=A, level=s, G=G[i], friction=R[i], viscous=V[i], viscous_end=Ve[i], contact_loss=P[i], F=F[i], M=M[i], mean_q0_squared=q2[i], brief=loss / G[i] - 1, full=loss / (G[i] + F[i] + M[i]) - 1))
        print("  %6.1f  %.3f  %+.2f |  %.6e  |  %5.2f %%   %5.2f %% (%+.2f %%)          %5.2f %% |  %+.3f %%                 |  %+.3f %%     (F %+.2f %%, M %+.2f %%)" % (
            R_, A, s, G[i], 100 * R[i] / G[i], 100 * V[i] / G[i], 100 * Ve[i] / G[i], 100 * P[i] / G[i], 100 * out[-1]["brief"], 100 * out[-1]["full"], 100 * F[i] / G[i], 100 * M[i] / G[i]), flush=True)
    return out


res = []
for n in [int(a) for a in sys.argv[1:]] or [240, 480]:
    res += run(n)
    json.dump(res, open(os.path.join(HERE, "raw", "t4.json"), "w"), indent=1, default=float)
