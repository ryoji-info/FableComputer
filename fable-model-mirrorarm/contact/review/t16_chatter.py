# -*- coding: utf-8 -*-
"""Review, test 16: with noise the flow at x = 0 changes its sign more often than the noise itself does (t15): around each zero the switch between "in" (two conditions) and
"out" (one condition) goes to and fro for some steps.  Does that change the numbers?  Second code, no drift, one slot.
  a) the time step as in the rows (m 1751), and half of it;
  b) the switch made with a dead band: the kind of end changes only when the flow in the inside state has passed +-1e-4 or +-1e-3 of the density unit times the velocity unit;
  c) the first code: how often its switch goes.
Rows: noise alone at 0, 57.2 and 200 ohm um (A_n of rule B), a weak clock with noise, a strong clock with noise.   Processor only."""
import os, sys, time
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
REV = os.path.dirname(os.path.abspath(__file__)); CON = os.path.dirname(REV); sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import torch
torch.set_num_threads(2)
import contact_second as S, contact_fast as SF
R3 = S.R3
DEF = [(0.0, 0, .00384, 0.0), (0.0, 57.2, .009403, 0.0), (0.0, 200, .020468, 0.0), (0.02, 57.2, .009403, 0.0), (0.32, 57.2, .009403, 0.0), (0.20, 57.2, .009403, 0.5)]          # clock, contact, noise, bias
NM = ["noise alone, 0 ohm um", "noise alone, 57.2", "noise alone, 200", "clock 0.02, 57.2", "clock 0.32, 57.2", "drift, clock 0.20, 57.2"]; B = len(DEF)
TEND = 58.58 + 1.0


class Eng(SF.FastEngine):
    band = 0.0; turns = None; mem = None

    def _end(self, H0, hi, qi, Pi, w):
        l, su, Pl, A1, rho, den = w; c = self.c
        a = torch.addcmul(c["mK"] * (H0 - hi), c["Z"], self.J - qi).div_(A1); Po = torch.addcmul(Pi, Pl, a); o = self._o
        inn = qi > 0
        if self.mem is None:
            self.mem = inn.clone(); self.turns = torch.zeros(self.B, dtype=torch.int64)
        if self.band:
            inn = torch.where(self.mem, qi > -self.band, qi > self.band)
        self.turns += (inn != self.mem).long(); self.mem = inn.clone()
        b = torch.where(inn, Po / den, o); a = torch.addcmul(a, rho, b, value=-1.0)
        return hi + a + b, torch.addcmul(torch.addcmul(qi, l, a), su, b), torch.where(inn, o, Po)


def second(m, band):
    t0 = time.time(); e = Eng([S.row(-0.2, c, j, nslot=1, noise=n, seed=70 + i, R=r) for i, (c, r, n, j) in enumerate(DEF)], dev="cpu", m=m); e.band = band
    res = e.run(TEND); Z = np.array([R3.slot_phasors(res["t"][i], res["y"][i], 1, S.RT, S.P.SLOT)[0] for i in range(B)])
    print("  second code, m %d, dead band %.0e: %d steps, %.0f s" % (m, band, res["nsteps"], time.time() - t0), flush=True); return Z, e.turns.numpy().copy(), res["um"].max(1)


out = dict(a=second(1751, 0.0), b=second(3502, 0.0), c=second(1751, 1e-4), d=second(1751, 1e-3)); z = out["a"][0]
print("\nsecond code, one slot; phasors at the five read ends")
print("| row | turns of the switch: as it is / half the step / dead band 1e-4 / 1e-3 | size of the phasors (rms) | change (rms): half the step | dead band 1e-4 | dead band 1e-3 | largest speed, four runs |")
r = lambda x: float(np.sqrt((np.abs(x) ** 2).mean()))
for i in range(B):
    print("| %s | %d / %d / %d / %d | %.4f | %.1e (%.2f %%) | %.1e (%.2f %%) | %.1e (%.2f %%) | %s |" % (NM[i], *[out[k][1][i] for k in "abcd"], r(z[i]), *sum([[r(out[k][0][i] - z[i]), 100 * r(out[k][0][i] - z[i]) / r(z[i])] for k in "bcd"], []), " ".join("%.5f" % out[k][2][i] for k in "abcd")))

# ---- first code: the same tones, how often its switch goes
import contact_first as F, g_lib as L, ha_engine as E
e = SF.FastEngine([S.row(-0.2, c, j, nslot=1, noise=n, seed=70 + i, R=r_) for i, (c, r_, n, j) in enumerate(DEF)], dev="cpu", m=1751); A, W, Ph = e.nzA.numpy(), e.nzW.numpy(), e.nzP.numpy(); Ts = 30.0
def inp(t):
    tl = t - Ts; return np.stack([(A[b][None] * np.sin(W[b][None] * tl[:, None] + Ph[b][None])).sum(1) * (tl >= -1e-9) for b in range(B)], 1)[:, :, None]
def gsw(t):
    w, _ = E.window(t - Ts, 1); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = np.array([d[0] for d in DEF])[None] * w[:, None] * np.sin(E.W0 * (t - Ts))[:, None]; return g
class CF(F.CSim):
    mem = None
    def close(self, hp, qp, Pp, H0, K, m):
        s = qp > 0
        if self.n * self.dt > Ts:
            if self.mem is not None:
                self.turns += (s != self.mem).long()[:, 0]
            self.mem = s
        return super().close(hp, qp, Pp, H0, K, m)
s = CF(99, 400, ["G1"] * B, J=[0.059611 if d[3] else 0.0 for d in DEF], sig0=np.array([[[-0.2, 0.0]]] * B), gsw=gsw, inp=inp, C=1, visc=True, dec=2, yref=True, R=[float(d[1]) for d in DEF], form="density", ends="wave", graph=False, **L.mat([True] * B, B)); s.turns = torch.zeros(B, dtype=torch.int64)
t0 = time.time(); s.run(int(np.ceil((Ts + TEND) / s.dt))); t, y = s.series(); Z1 = np.array([L.ph(t, y[:, :, 0], E.W0, Ts + q, 1) for q in S.RT]).T * np.exp(1j * E.W0 * Ts)
print("\nfirst code with the same tones (%d steps, %.0f s): turns of the switch, and difference of the phasors from the second code (rms)" % (s.n, time.time() - t0))
for i in range(B):
    print("| %s | %d | %.1e (%.2f %%) |" % (NM[i], s.turns[i], r(Z1[i] - z[i]), 100 * r(Z1[i] - z[i]) / r(z[i])))
