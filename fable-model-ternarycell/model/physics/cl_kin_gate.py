# COPY of part8/cloud/part8-cloud-model/model/kin_gate.py (the author's cloud task of 26 December 2026; SHA-256 of the original 91c4790849a495f6). Changed: the stand-ins for SciPy taken out, SciPy's own routines used; nothing else
# -*- coding: utf-8 -*-
"""kin_gate.py (ternary unit, 26 December 2026): the package's kinetic arm with its own heat (model3/physics/kin3.py, Arm3) run over several slots with a clock burst that is
switched per row and per slot.  No package file is changed: ArmG is a subclass that replaces carrier(t) and adds its own loop (a copy of Arm3.run3's loop with reads in every slot).

Slot 14.49 ps.  Burst in a slot: rises 0.1 to 1.1 ps (as in the package's single-slot runs), full until 10.60 ps, falls to 0 at 11.59 ps (Part VII: clock on 0 to 11.59 ps, read end 10.60 ps).
The carrier runs on through all slots, sin(om (t - 0.1)); gate[row, slot] multiplies it: 1 burst, 0 no burst, -1 burst with the opposite sign, other numbers other sizes.
Reads: phasor of the strip read (S) and wall read (Y) against the running carrier over the periods that end 10.60, 9.60 and 8.60 ps after the slot's start; mean electron temperature and power in the same periods.
Slot 0 of a row with gate 1 is the package's run p2_float.py ("strip held") step for step.

usage as a program: python kin_gate.py <path to model3/physics> <friction ps> <out.json> [threads]
  rows: 6 gate sequences x 2 levels (bit 0, bit 1 of Part VII) x cooling times 2.5 and 5 ps = 24 rows, 3 slots."""
import json
import math
import os
import sys
import time

import numpy as np

SLOT, T_ON, RISE, FALL0, FALL1 = 14.49, 0.1, 1.0, 10.60, 11.59
STANDIN = False


def load(phys):
    """the package's kinetic program, with SciPy's own quad and brentq (the cloud task's stand-ins are taken out)"""
    import scipy.integrate, scipy.optimize  # noqa  (must be there)
    global STANDIN
    STANDIN = False
    sys.path.insert(0, phys)
    import torch
    import kin3
    return torch, kin3


def smooth(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def make(kin3):
    EF, KB, ka = kin3.EF, kin3.KB, kin3.ka

    class ArmG(kin3.Arm3):
        def carrier(self, t):
            s = min(max(int(t // SLOT), 0), self.g.shape[1] - 1)
            loc = t - s * SLOT
            w = smooth((loc - T_ON) / RISE) * (1 - smooth((loc - FALL0) / (FALL1 - FALL0)))
            return self.g[:, s] * (w * math.sin(self.om * (t - T_ON)))

        def vstrip(self, n, t):
            """as Arm3.vstrip, but the part of the clock's voltage that a strip picks up is the mean over the arms under it (arms of one group can have clocks of opposite sign or none)"""
            l, r = self.ends(n)
            pick = self.Gm @ (self.kc * 2 * self.u1 * self.A * self.carrier(t))
            return -self.gam * (self.Gm @ l) - pick, -self.gam * (self.Gm @ r) + pick

        def runs(self, gate, f=1.0, nread=3, every=20, log=None):
            self.g = np.asarray(gate, float)
            nslot = self.g.shape[1]
            self.om, self.T_on = 2 * math.pi * f, T_ON
            dt, N, B = self.dt, self.N, self.B
            spp, sps, srd = int(round(1 / f / dt)), int(round(SLOT / dt)), int(round(FALL0 / dt))
            ns = (nslot - 1) * sps + srd
            Z = lambda: np.zeros((B, nslot, nread), complex)
            R = lambda: np.zeros((B, nslot, nread))
            Y, S, Vs, Te, Tm, Pw, S0 = Z(), Z(), Z(), R(), R(), R(), R()
            tr_t, tr_T, tr_d = [], [], []
            um, nmin, nmax = np.zeros(B), np.full(B, 9.0), np.zeros(B)
            tic = time.time()
            fl = self.fly(self.f, self.ph2)
            for s in range(ns):
                t = s * dt
                tm = t + dt / 2
                n = (fl[:, 0] - fl[:, 1]).sum((-1, -2)).double().numpy() * self.mw
                F = self.force(n, tm)
                fl = self.push(fl, F * dt / 2)
                fl, q = self.collide(fl, tm, dt)
                n2 = (fl[:, 0] - fl[:, 1]).sum((-1, -2)).double().numpy() * self.mw
                F2 = self.force(n2, tm)
                fl = self.push(fl, F2 * dt / 2)
                fl = self.fly(fl, self.ph1)
                k, loc = s // sps, s % sps
                Tmean = (q["T"] * q["n"]).sum(1) / q["n"].sum(1) * EF / KB
                if srd - nread * spp <= loc < srd:
                    j = (srd - 1 - loc) // spp
                    e1 = np.exp(1j * self.om * (tm - T_ON))
                    r = self.ref(tm)
                    y = ((n[:, -1] - r[1]) - (n[:, 0] - r[0])) / 2
                    l_, r_ = self.ends(n)
                    Y[:, k, j] += -2j * y * e1 / spp
                    S[:, k, j] += -2j * (r_ - l_) / 2 * e1 / spp
                    S0[:, k, j] += (r_ + l_) / 2 / spp
                    if self.fl:
                        vl, vr = self.vstrip(n, tm)
                        Vs[:, k, j] += -2j * (vr - vl) / 2 * e1 / spp * EF
                    Te[:, k, j] += Tmean / spp
                    Tm[:, k, j] = np.maximum(Tm[:, k, j], q["T"].max(1) * EF / KB)
                    a1, a2 = self.carrier(tm + dt / 2), self.carrier(tm - dt / 2)
                    Pw[:, k, j] += (n * self.uclk * (self.A * (a1 - a2) / dt)[:, None]).sum(1) * self.dx / spp
                if s % every == 0:
                    l_, r_ = self.ends(n)
                    tr_t.append(tm)
                    tr_T.append(Tmean.copy())
                    tr_d.append((r_ - l_) / 2)
                    u = np.abs(q["j"] / q["n"]).max(1)
                    um, nmin, nmax = np.maximum(um, u), np.minimum(nmin, n.min(1)), np.maximum(nmax, n.max(1))
                    if not np.all(np.isfinite(u)):
                        raise RuntimeError("run failed at t = %.2f ps" % t)
                if log and s % 1000 == 0:
                    log("      step %d of %d, %.0f s" % (s, ns, time.time() - tic))
            self.f = fl
            return dict(Y=Y, S=S, Vs=Vs, S0=S0, T=Te, Tmax=Tm, P=Pw * EF * ka.E * 1e16 * 1e-9 * 1e12 * self.W * 1e-9, u=um, nmin=nmin, nmax=nmax,
                        trace_t=np.array(tr_t), trace_T=np.array(tr_T).T, trace_d=np.array(tr_d).T, seconds=time.time() - tic, steps=ns)

    return ArmG


SEQ = {"on on on": (1, 1, 1), "off on on": (0, 1, 1), "off off on": (0, 0, 1), "on off on": (1, 0, 1), "on minus on": (1, -1, 1), "minus minus on": (-1, -1, 1)}


def cplx(a):
    a = np.asarray(a)
    return [cplx(v) for v in a] if a.ndim > 1 else [[float(v.real), float(v.imag)] for v in a]


if __name__ == "__main__":
    phys, tau, outp = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    torch, kin3 = load(phys)
    torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 2)
    tcs = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else [2.5, 5.0]
    seqs = SEQ if len(sys.argv) <= 6 else {k: SEQ[k] for k in sys.argv[6].split(",")}
    ArmG = make(kin3)
    rows, gate, meta = [], [], []
    for tc in tcs:
        for name, g in seqs.items():
            for lam in (0.0, 1.0):
                rows.append(dict(lam=lam, A=kin3.NOMS[tau], tc=tc))
                gate.append(g)
                meta.append(dict(seq=name, gate=list(g), lam=lam, tc=tc))
    a = ArmG(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0)
    say = lambda s: (print(s), sys.stdout.flush())
    say("friction %.2f ps, clock %.3f, %d rows, %d slots; SciPy %s" % (tau, kin3.NOMS[tau], len(rows), len(gate[0]), "replaced by quad_standin.py" if STANDIN else "present"))
    o = a.runs(gate, log=say)
    say("done: %d steps, %.0f s ; speed up to %.3f, density %.3f to %.3f" % (o["steps"], o["seconds"], o["u"].max(), o["nmin"].min(), o["nmax"].max()))
    json.dump(dict(tau=tau, clock=kin3.NOMS[tau], rows=meta, S=cplx(o["S"]), Y=cplx(o["Y"]), T=o["T"].tolist(), Tmax=o["Tmax"].tolist(), P=o["P"].tolist(), S0=o["S0"].tolist(),
                   u=o["u"].tolist(), nmin=o["nmin"].tolist(), nmax=o["nmax"].tolist(), trace_t=o["trace_t"].tolist(), trace_T=np.round(o["trace_T"], 2).tolist(),
                   trace_d=np.round(o["trace_d"], 5).tolist(), seconds=o["seconds"], steps=o["steps"], scipy_standin=STANDIN, slot=SLOT, read_end=FALL0, clock_off=FALL1), open(outp, "w"))
    say("written " + outp)
