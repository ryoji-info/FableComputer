# -*- coding: utf-8 -*-
"""Stage B: what stage A's build lacks for B2 and B3.  Written 24 December 2026.  Uses card3.py and sim3.py; their files are not changed, the text of the card's program is changed in memory.
Only through common\\with_gpu.py (the functions that use the card).

1. The source end of a quarter cell.  Row key "end":  "density"  the contact law h + Z_s (q - J)/(m K) = H0 at all times, and P = 0 while fluid flows in (stage A, B1);
                                                     "pressure" law M, R = 0 (stage A);   "both"  the contact law and P = 0 at all times (the control of Part V's source_end\\forms.py, form both_end)
   width > 0: the change between fluid flowing in and out is spread over the fluid speeds -width ... +width (forms.py, width).  Needed for very small waves: a wave also moves the moment at which the stress at the end
   is set to zero, and with a sharp change a wave of 1e-6 does not move it by a whole time step.
2. Engine: a compiled program that stays on the card, for many short runs of the same rows.
3. pumped(...)   the state that repeats itself with the pump (0.5 ps), without a 1-THz wave, also where such a wave would grow: after the start the mean of the state and the state half a carrier period later is taken again
                 and again (a 1-THz wave changes its sign in that time and drops out), then Newton steps with the matrix.
4. matrix(...)   THE EXACT RATE.  Every number of that state is changed by +-1e-6; the differences after one pump period (0.5 ps) are the matrix that carries a small wave on.  Its eigenvalues z: rate ln|z|/0.5 ps, frequency
                 angle(z)/(2 pi 0.5 ps), known up to whole multiples of 2 THz: a 1-THz wave has z on the negative side.
5. follow(...)   THE RATE FROM PHASORS.  A small wave on the pumped state, period by period: the state plus and minus 1e-6 times the wave runs one carrier period, half the difference is the wave after it; it is scaled back to
                 its size at the start of every period, and the factor is kept.  Phasor of the 1-THz part at the read end(s) per period, times all factors so far."""
import ctypes as ct
import math
import time

import numpy as np

import card3
import cell3 as M
import sim3
from cell3 import NU0, PS, TC, TEE, TP, VF2, W0, ZU

MODES = {"density": 0, "pressure": 1, "both": 2}


def _swap(src, a, b):
    assert src.count(a) == 1, (src.count(a), a[:80])
    return src.replace(a, b)


_S = _swap(card3.SRC, "#define JC (MIR ? (NN-1)/2 : 0)\n", "#define JC (MIR ? (NN-1)/2 : 0)\n#ifndef WID_\n#define WID_ 0.0\n#endif\n")
_S = _swap(_S, "press = rp[1] > 0.5;", "press = (int)(rp[1] + 0.5);")
_S = _swap(_S, """  if (qp > 0) {
    const double pr = Pl / Ps, a = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr)), b = -(Pp + Pl * a) / Ps, q = qp + lf * a + ls * b;
    *ho = H0 - z * (q - J); *qo = q; *Po = 0.0;
  } else {
    double x = r / (1 + z * lf);
    if (press) for (int i = 0; i < 4; i++) {""", """  const double wo = press == 2 ? 0.0 : WID_ > 0 ? fmin(1.0, fmax(0.0, 0.5 - u / (2 * WID_))) : (qp > 0 ? 0.0 : 1.0);      // share of the form for fluid that flows out
  double h1 = 0, q1 = 0, h2 = 0, q2 = 0, P2 = 0;
  if (wo < 1) {
    const double pr = Pl / Ps, a = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr)), b = -(Pp + Pl * a) / Ps, q = qp + lf * a + ls * b;
    h1 = H0 - z * (q - J); q1 = q;
  }
  if (wo > 0) {
    double x = r / (1 + z * lf);
    if (press) for (int i = 0; i < 4; i++) {""")
_S = _swap(_S, """    const double q = qp + lf * x;
    *ho = press ? hp + x : H0 - z * (q - J); *qo = q; *Po = Pp + Pl * x;
  }
""", """    const double q = qp + lf * x;
    h2 = press ? hp + x : H0 - z * (q - J); q2 = q; P2 = Pp + Pl * x;
  }
  if (wo <= 0) { *ho = h1; *qo = q1; *Po = 0.0; } else if (wo >= 1) { *ho = h2; *qo = q2; *Po = P2; } else { *ho = wo * h2 + (1 - wo) * h1; *qo = wo * q2 + (1 - wo) * q1; *Po = wo * P2; }
""")
card3.SRC = _S
WIDTH = [0.0]                                                         # for the processor's twin


def close_end(law, hp, qp, Pp, H0, K, m, Es, Zs, J, press):
    """sim3.close_end with the forms and the width of this file (written for the comparison card against processor)"""
    mode = np.asarray(press).astype(int); u = qp / hp; lf, ls, Pl, Ps = sim3.entering(law, hp, u, K, m, Es); z = Zs / (m * K); r = H0 - hp - z * (qp - J); x = r / (1 + z * lf); p1 = mode == 1
    if p1.any():
        y = x
        for _ in range(4):
            Hc = H0 - z * (qp + lf * y - J); y = y - (0.5 * K * (hp + y) ** 2 - Pp - Pl * y - 0.5 * K * Hc ** 2) / (K * (hp + y) - Pl + K * Hc * z * lf)
        x = np.where(p1, y, x)
    q2 = qp + lf * x; h2 = np.where(p1, hp + x, H0 - z * (q2 - J)); P2 = Pp + Pl * x
    pr = Pl / Ps; a = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr)); q1 = qp + lf * a - ls * (Pp + Pl * a) / Ps; h1 = H0 - z * (q1 - J)
    w = np.clip(0.5 - u / (2 * WIDTH[0]), 0, 1) if WIDTH[0] > 0 else (qp <= 0).astype(float); w = np.where(mode == 2, 0.0, w)
    return w * h2 + (1 - w) * h1, w * q2 + (1 - w) * q1, w * P2


sim3.close_end = close_end


def make_job(cell, rows, law, **kw):
    """cell3.Job with the third form of the source end"""
    j = M.Job(cell, [dict(r, end="density") if r.get("end") == "both" else r for r in rows], law, **kw); j.press = np.array([MODES[r.get("end", "density")] for r in rows]); j.ends = [r.get("end", "density") for r in rows]
    return j


def steady(cell, rows, law, npp, dec=None, ramp=6.0):
    """job with a steady pump (raised cosine of `ramp` units from t = 0, then constant)"""
    return make_job(cell, [dict(r, bits=None) for r in rows], law, nslots=1, npp=npp, dec=dec or 2 * npp // 400, env="steady", ramp=ramp, reads=[1e9], tend=2.0)


class Engine:
    """rows idx (default all) of a job on the card; go(state, n0, nsteps) as often as wanted.  nt: steps per start; records: (h - h_ref at the right end, at the left end, h in the middle / source) every job.dec steps; batch: rows per start"""
    def __init__(self, job, idx=None, width=0.0, nt=None, records=True, batch=2048):
        import torch
        self.torch, self.job = torch, job; idx = np.arange(job.B) if idx is None else np.asarray(idx); self.B, self.nt, self.batch, self.records = len(idx), nt or job.npp, batch, records; g = job.cell
        assert self.nt % 2 == 0 and self.nt % job.dec == 0 and not job.has_noise; self.dec = job.dec if records else self.nt; self.nr = self.nt // self.dec
        d = dict(card3.defines(job, self.nr), DEC=self.dec, WID_=repr(float(width))); self.pr = card3.Program(d); self.pr.load(); dev = lambda v, t=torch.float64: torch.tensor(np.ascontiguousarray(v), dtype=t, device="cuda"); self.dev = dev; ix = torch.tensor(idx, device="cuda")
        self.GE = dev(np.concatenate([g.f[None], job.WL])); self.RP = dev(np.stack([job.formV.astype(float), job.press.astype(float), job.R / ZU, job.aV, job.J, 1 / job.tau, job.kappa * VF2 / 2], 1))[ix]
        self.RX = dev(np.concatenate([job.RV, np.stack([job.Gc, job.aF, job.aP, job.aI], 1)], 1))[ix]; self.LV = dev(job.LV)[ix]; self.ZT, self.GW = dev(M.ZT), dev(job.gw); self.SD = torch.zeros((self.B, 2), dtype=torch.int32, device="cuda")

    def go(self, state, n0, nsteps):
        """state: numpy (B, 3, NN) or a tensor on the card (changed in place).  Returns dict(state tensor, umax, hmin, dead: step of a loss or 0, t, y)"""
        torch = self.torch; ST = state if torch.is_tensor(state) else self.dev(state); assert ST.shape[0] == self.B and nsteps % self.nt == 0; um, hm, dead = np.zeros(self.B), np.full(self.B, 9.0), np.zeros(self.B); T_, Y_ = [], []
        for k0 in range(0, nsteps, self.nt):
            n = n0 + k0; T, k, w = self.job.tables(n, self.nt + 1); TB, KB = self.dev(np.concatenate([T, w[:, None]], 1)), self.dev(k, torch.int32); ys = []
            for a in range(0, self.B, self.batch):
                b = min(self.B, a + self.batch); Y = torch.zeros((b - a, self.nr, 5), dtype=torch.float64, device="cuda"); OUT = torch.zeros((b - a, 4), dtype=torch.float64, device="cuda")
                self.pr.start(b - a, self.job.cell.NN, [self.GE, self.RP[a:b], self.RX[a:b], self.LV[a:b], self.SD[a:b], TB, KB, self.ZT, self.GW, ST[a:b], Y, OUT, ct.c_int(self.nt), ct.c_uint(n)])
                o = OUT.cpu().numpy(); um[a:b] = np.fmax(um[a:b], o[:, 0]); hm[a:b] = np.fmin(hm[a:b], o[:, 1]); dead[a:b] = np.where((dead[a:b] == 0) & (o[:, 3] > 0), o[:, 3], dead[a:b])
                if self.records:
                    ys.append(Y[:, :, 2:].cpu().numpy())
            if self.records:
                T_.append((n + np.arange(0, self.nt, self.dec)) * self.job.dt); Y_.append(np.concatenate(ys).transpose(1, 0, 2))
        return dict(state=ST, umax=um, hmin=hm, dead=dead, t=np.concatenate(T_) if T_ else None, y=np.concatenate(Y_) if Y_ else None)


def phasor(t, y, w=W0):
    """records of whole carrier periods, y = Im(Z exp(i w t)), mean taken off; y (time, ...)"""
    return 2j / len(t) * np.tensordot(np.exp(-1j * w * t), y - y.mean(0), axes=(0, 0))


def basis(cell, parity=None):
    """unit changes of the state (n, 3, NN); parity of a mirrored cell "odd": h and P odd, w even (the wave that is read); None: all numbers"""
    NN, E = cell.NN, []
    if cell.mirror and parity:
        c = (NN - 1) // 2; sg = -1.0 if parity == "odd" else 1.0
        for k, s in ((0, sg), (1, -sg), (2, sg)):
            for i in range(0, c + (1 if s > 0 else 0)):
                v = np.zeros((3, NN)); v[k, i] = 1.0; v[k, NN - 1 - i] = s if i != c else 1.0; E.append(v)
    else:
        for k in range(3):
            for i in range(NN):
                v = np.zeros((3, NN)); v[k, i] = 1.0; E.append(v)
    return np.array([v for v in E if not v[1, -1]])                   # no flow through a closed end


def matrix(job, S, n0, width=0.0, parity=None, eps=1e-6, group=None):
    """(rows, n, n) matrices of one pump period (npp steps from n0) about the states S (rows, 3, NN), in the basis E; and E"""
    E = basis(job.cell, parity); n = len(E); F = E.reshape(n, -1); lsq = np.linalg.pinv(F.T); group = group or max(1, 16000 // (2 * n)); out = []
    for a in range(0, len(S), group):
        ids = np.arange(a, min(len(S), a + group)); idx = np.repeat(ids, 2 * n); eng = Engine(job, idx, width, records=False); torch = eng.torch; e = eng.dev(eps * E); s = eng.dev(S[ids])
        st = torch.cat([torch.cat([s[i][None] + e, s[i][None] - e]) for i in range(len(ids))]); st = eng.go(st, n0, job.npp)["state"].reshape(len(ids), 2, n, -1); D = ((st[:, 0] - st[:, 1]) / (2 * eps)).cpu().numpy()
        out += [lsq @ d.T for d in D]; del eng, st, e, s; torch.cuda.empty_cache()
    return out, E


def pumped(job, width=0.0, parity=None, start=None, mean_steps=40, newton=6, tol=1e-10, log=False):
    """the states (rows, 3, NN) that repeat themselves after half a carrier period, at the step n0 (a multiple of 2 npp).  parity: of the waves that the Newton steps leave out ("odd" waves are not in the pumped state of a
    mirrored cell: the Newton steps use the even ones).  Returns dict(S, n0, residual, umax and hmin over one carrier period, lost, umax_start: largest speed of a plain run from rest over ten periods)"""
    npp = job.npp; n0 = 2 * npp * int(math.ceil(max(job.ramp, 1e-9) / TC)); eng = Engine(job, None, width, records=False); s = job.start(0) if start is None else np.array(start)
    first = eng.go(job.start(0), 0, 20 * npp); um0, lost0 = first["umax"], first["dead"] > 0
    if start is None:
        s = eng.go(s, 0, n0)["state"].cpu().numpy()
    half = lambda s: eng.go(s.copy(), n0, npp)["state"].cpu().numpy(); hist = []
    with np.errstate(all="ignore"):
        for i in range(mean_steps):
            s = 0.5 * (s + half(s))
        for i in range(newton + 1):
            r = half(s) - s; res = np.abs(r).reshape(len(s), -1).max(1); hist.append(res); bad = ~np.isfinite(res); todo = np.nonzero(~bad & (res > tol))[0]
            if log:
                print("   Newton %d: residual %s" % (i, np.array2string(res, precision=1)), flush=True)
            if i == newton or not len(todo):
                break
            A, E = matrix_of(job, s, todo, n0, width, "even" if parity else None); F = E.reshape(len(E), -1); lsq = np.linalg.pinv(F.T)
            for k, a in zip(todo, A):
                if np.isfinite(a).all():
                    # a closed cell keeps its charge: one direction of (1 - a) is empty and is cut off (rcond), so that the charge stays that of the rest state
                    y = lsq @ r[k].reshape(-1); dx = np.linalg.lstsq(np.eye(len(a)) - a, y, rcond=1e-6 if job.cell.mirror else 1e-12)[0]; s[k] = s[k] + (dx @ F).reshape(s[k].shape)
    u = eng.go(s.copy(), n0, 2 * npp); lost = bad | (u["dead"] > 0)
    return dict(S=s, n0=n0, residual=res, umax=u["umax"], hmin=u["hmin"], lost=lost, umax_start=um0, lost_from_rest=lost0, residuals=np.array(hist))


def matrix_of(job, S, which, n0, width, parity):
    """matrix() for some rows of a job only"""
    sub = pick(job, which); return matrix(sub, S[which], n0, width, parity)


def pick(job, which):
    """the rows `which` of a job as a job of their own (arrays only)"""
    import copy
    j = copy.copy(job); which = np.asarray(which); j.B = len(which); j.rows = [job.rows[i] for i in which]
    for k in ("RV", "LV", "Gc", "aF", "aP", "aI", "aV", "tau", "J", "R", "gc", "kappa", "scale", "Wd", "seed", "formV", "press"):
        setattr(j, k, getattr(job, k)[which])
    return j


def rates(A, top=6):
    """eigenvalues of the matrix of one pump period: list of (rate per ps, frequency in THz between 0 and 1: known up to its sign and up to whole multiples of 2 THz), least damped first"""
    z = np.linalg.eigvals(A); z = z[np.argsort(-np.abs(z))][:top]; return [(float(math.log(max(abs(x), 1e-300)) / TP / PS), float(abs(np.angle(x)) / math.pi)) for x in z]


def wave_rate(r, lo=0.5):
    """of the list of rates(): the least damped wave with a frequency nearer to 1 THz than to 0 or 2 THz"""
    w = [x for x in r if x[1] > lo]
    return w[0] if w else (None, None)


def follow(job, S, n0, periods=40, width=0.0, eps=1e-6, odd=False, shape=None):
    """Z (rows, periods): phasor at 1 THz of the small wave over each carrier period, for a wave that starts with the density h_s sin(pi x / 2 L) (times one); lnf (rows, periods): natural log of the factor taken out before each period"""
    c = job.cell; B = len(S); eng = Engine(job, np.repeat(np.arange(B), 2), width); d = np.zeros((B, 3, c.NN)); shape = np.sin(math.pi / 2 * c.x / c.L) if shape is None else shape; d[:, 0] = shape * (1.0 + job.LV[:, 0] @ job.WL); lf = np.zeros(B); Z, L = [], []
    with np.errstate(all="ignore"):
        for k in range(periods):
            f = np.sqrt((d ** 2).reshape(B, -1).mean(1)); lf = lf + np.log(f); d = d / f[:, None, None]; L.append(lf.copy()); s = np.stack([S + eps * d, S - eps * d], 1).reshape(2 * B, 3, c.NN); r = eng.go(s, n0, 2 * job.npp); st = r["state"].cpu().numpy().reshape(B, 2, 3, c.NN)
            d = (st[:, 0] - st[:, 1]) / (2 * eps); y = r["y"].reshape(len(r["t"]), B, 2, 3); y = (y[:, :, 0] - y[:, :, 1]) / (2 * eps); y = 0.5 * (y[..., 0] - y[..., 1]) if odd else y[..., 0]; Z.append(phasor(r["t"], y) * np.exp(lf))
    return np.array(Z).T, np.array(L).T


def slope(Z, a, b):
    """rate per ps from the phasors of the carrier periods a ... b - 1 (from 0): straight line through ln|Z|"""
    y = np.log(np.abs(Z[a:b])); return float(np.polyfit(np.arange(a, b) * TC * PS, y, 1)[0])


if __name__ == "__main__":                                           # compiles only (no graphics processor needed)
    for law in "MG":
        for kind in ("quarter", "mirror"):
            c = M.Cell(kind); j = steady(c, [dict(form="P", fast=[dict(electrode="S1" if kind == "quarter" else "Si", THz=2, a=0.1)], end="both" if kind == "quarter" else "density")], law, 400); t = time.time(); p = card3.Program(dict(card3.defines(j, 200), WID_="0.01")); print(law, kind, "compiled in %.1f s, %d bytes" % (time.time() - t, len(p.bin)), p.log.strip()[:2000])
