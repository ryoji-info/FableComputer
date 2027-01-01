# COPY of part7\model3\physics\kin3.py (Part VII's kinetic program), made 2026-12-27 for lane pump; nothing changed except this line.
# -*- coding: utf-8 -*-
"""kin3.py (physics check of round 3, 24 December 2026): round 2's kin_ft.py (unchanged copy beside this file) with what round 3 adds.  Processor, torch.
 - levels between the bits: a row has "lam" (0 = bit 0, 1 = bit 1); Si = -0.20 + 1.20 lam, So = 1.00 - 0.80 lam; extra friction under the contact for the density there (a85.loss);
 - collision time 0.083 ps x (353 K / T_e)^power (power 1: the measured law; 0: held), local, as in round 2's q3_linT.py;
 - the arm with strips, A85S: the clock's profile on each half is multiplied by an edge (tanh, 10 nm, 10 to 90 %) centred strip + slit before the end; both lengths are given in nm as they are in the run (already scaled);
 - strip read: mean of n - n_rest over the last "strip" nm at each end, odd part of the two ends, phasor per period (no part of the clock taken off);
 - a strip that is not held ("float"): V_strip(t) = - gam x (weighted mean over the arms under the same strip of the strip mean of n - n_rest) + kc x V_clock of the clock gate beside it.
   It acts on the sheet under it like a top gate (half of its voltage).  gam in mV per unit of density, kc without unit: both from the field calculation, for the load wanted.
   Rows with the same "group" lie under the same strip; "weight" = share of the arms of that group that this row stands for (sum 1 in a group).
Everything else (equations, grid, splitting) is kin_ft.Arm."""
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_ft as kf
from a85 import A85, loss

ka = kf.ka
EF, KB = kf.EF, kf.KB
NOM = {0.85: 0.185, 0.40: 0.255}                                             # A85
NOMS = {0.85: 0.260, 0.40: 0.375}                                            # A85S (amendment A3)
WID = 0.686e-6


def lev(lam):
    return A85["si"][0] + lam * (A85["si"][1] - A85["si"][0]), A85["so"][0] + lam * (A85["so"][1] - A85["so"][0])


class Arm3(kf.Arm):
    def __init__(self, rows, scale=1.0, tau=0.85, T=353.0, power=1.0, strip=None, W=686.0, clock_short=None, tee=ka.TEE, **kw):
        rr = []
        for q in rows:
            si, so = lev(q["lam"])
            rr.append(dict(q, si=si, so=so, X=loss(1 + si, W=W, T=T, tau=q.get("tau", tau), tee=tee).real))
        super().__init__(rr, A85["len"], scale, A85["lc"], tau=tau, T=T, W=W, tee=tee, **kw)
        self.q, self.power, self.tee0, self.strip, self.W = rr, power, tee, strip, W
        we = 10.0 / 2 / math.atanh(0.8)
        self.cov = np.ones(self.N)                                           # share of the top gate that is clock gate
        st = strip[0] if strip else 60.0 * scale
        cs = sum(strip) if clock_short is None and strip else (clock_short or 0.0)
        if cs:
            self.cov = 0.5 * (1 - np.tanh((np.abs(self.x) - (self.L - cs)) / we))
            self.uclk = self.uclk * self.cov
        lo, hi = np.abs(self.x) - self.dx / 2, np.abs(self.x) + self.dx / 2
        c = np.clip(hi - np.maximum(lo, self.L - st), 0, None)
        c[c < 1e-9] = 0
        self.wr, self.wl = np.where(self.x > 0, c, 0) / c[self.x > 0].sum(), np.where(self.x < 0, c, 0) / c[self.x < 0].sum()
        self.pst = 0.5 * (1 + np.tanh((np.abs(self.x) - (self.L - st)) / we))  # profile of the strip as a gate
        g = [q.get("group") for q in rr]
        self.fl = any(v is not None for v in g)
        if self.fl:
            names = sorted(set(g))
            self.Gm = np.zeros((self.B, self.B))
            for i in range(self.B):
                for j in range(self.B):
                    if g[i] == g[j]:
                        self.Gm[i, j] = rr[j]["weight"]
            for nm in names:
                s = sum(q["weight"] for q in rr if q["group"] == nm)
                assert abs(s - 1) < 1e-9, nm
            self.gam = np.array([q["gam"] for q in rr]) * 1e-3 / EF           # in E_F per unit of density
            self.kc = np.array([q.get("kc", 0.0) for q in rr])

    def drift(self, n, Pi, e):
        b, T, z = super().drift(n, Pi, e)
        if self.power:
            self.tee = self.tee0 * (self.th0 / T) ** self.power
        return b, T, z

    def ends(self, n):
        d = n - self.neq
        return d @ self.wl, d @ self.wr

    def vstrip(self, n, t):
        """voltage of the strips (left, right) in units of E_F / e, positive attracts electrons"""
        l, r = self.ends(n)
        vc = 2 * self.u1 * self.A * self.carrier(t)                           # clock voltage on the right half; the left half has the opposite sign
        return -self.gam * (self.Gm @ l) - self.kc * vc, -self.gam * (self.Gm @ r) + self.kc * vc

    def potential(self, n, t):
        U = super().potential(n, t)
        if self.fl:
            vl, vr = self.vstrip(n, t)
            U = U - 0.5 * self.pst * np.where(self.x > 0, vr[:, None], vl[:, None])
        return U

    def gate(self, o):
        """peak voltage of the clock (V) and the 1-THz current of the right clock gate (A): as in kin_ft, with the share of the top gate that is clock gate"""
        C0, W = 3.32 * 8.8541878128e-12 / 5e-9, self.W * 1e-9
        Vg = 2 * self.u1 * EF * self.A
        gp = (self.topf - 1) * 3
        r = self.x > 0
        sig = (C0 * Vg[:, None] * self.cov * (1 / 2 - gp / 6) + ka.E * 1e16 * o["H1"] * (1 / 2 + gp / 6)) * self.cov
        return Vg, -1j * self.om * 1e12 * sig[:, r].sum(1) * self.dx * 1e-9 * W

    def run3(self, T_end=10.6, T_on=0.1, rise=1.0, T_off=1e9, f=1.0, check=20, trace=None):
        """kin_ft.Arm.run with the strip read; returns phasors per period (wall read Y, strip read S, strip voltage Vs), temperatures, power, profiles of the last two periods"""
        self.om, self.T_on, self.rise, self.T_off = 2 * math.pi * f, T_on, rise, T_off
        dt, N, B = self.dt, self.N, self.B
        ns, spp = int(round(T_end / dt)), int(round(1 / f / dt))
        nper = ns // spp
        s0 = ns - nper * spp
        Z = lambda: np.zeros((B, nper), complex)
        Y, S, Vs, E2, Sl, Sr = Z(), Z(), Z(), Z(), Z(), Z()
        S0 = np.zeros((B, nper))
        H1, H2, H0 = [np.zeros((B, N), complex) for _ in range(3)]
        Te, Tm, Pw = np.zeros((B, nper)), np.zeros((B, nper)), np.zeros((B, nper))
        Tx = np.zeros((B, N))
        bm, nmin, nmax, um = np.zeros(B), np.full(B, 9.0), np.zeros(B), np.zeros(B)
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
            k = (s - s0) // spp
            if trace is not None:
                l, r = self.ends(n)
                trace.append((tm, (r - l) / 2, (q["T"] * q["n"]).sum(1) / q["n"].sum(1) * EF / KB))
            if s >= s0:
                r = self.ref(tm)
                y = ((n[:, -1] - r[1]) - (n[:, 0] - r[0])) / 2
                e1 = np.exp(1j * self.om * (tm - T_on))
                Y[:, k] += -2j * y * e1 / spp
                l_, r_ = self.ends(n)
                S[:, k] += -2j * (r_ - l_) / 2 * e1 / spp
                Sl[:, k] += -2j * l_ * e1 / spp
                Sr[:, k] += -2j * r_ * e1 / spp
                S0[:, k] += (r_ + l_) / 2 / spp
                if self.fl:
                    vl, vr = self.vstrip(n, tm)
                    Vs[:, k] += -2j * (vr - vl) / 2 * e1 / spp * EF
                E2[:, k] += (n[:, 0] + n[:, -1]) / 2 * 2 * e1 * e1 / spp
                Te[:, k] += (q["T"] * q["n"]).sum(1) / q["n"].sum(1) / spp * EF / KB
                Tm[:, k] = np.maximum(Tm[:, k], q["T"].max(1) * EF / KB)
                a1, a2 = self.carrier(tm + dt / 2), self.carrier(tm - dt / 2)
                Pw[:, k] += (n * self.uclk * (self.A * (a1 - a2) / dt)[:, None]).sum(1) * self.dx / spp
                if k >= nper - 2:
                    H0 += n / (2 * spp)
                    H1 += n * (-2j * e1) / (2 * spp)
                    H2 += n * 2 * e1 * e1 / (2 * spp)
                    Tx += q["T"] * EF / KB / (2 * spp)
            if s % check == 0:
                u = np.abs(q["j"] / q["n"]).max(1)
                um, bm = np.maximum(um, u), np.maximum(bm, np.abs(q["b"]).max(1))
                nmin, nmax = np.minimum(nmin, n.min(1)), np.maximum(nmax, n.max(1))
                if not np.all(np.isfinite(u)):
                    raise RuntimeError("run failed at t = %.2f ps" % t)
        self.f = fl
        o = dict(Y=Y, S=S, Sl=Sl, Sr=Sr, S0=S0, Vs=Vs, even2=np.abs(E2[:, -2:].mean(1)), T=Te, Tmax=Tm, P=Pw * EF * ka.E * 1e16 * 1e-9 * 1e12 * self.W * 1e-9, u=um, b=bm, nmin=nmin, nmax=nmax, H0=H0.real, H1=H1, H2=H2, Tx=Tx,
                 t_end=[(s0 + (k + 1) * spp) * dt for k in range(nper)], seconds=time.time() - tic)
        o["Vg"], o["I"] = self.gate(o)
        return o


def deg(z):
    return np.degrees(np.angle(z))
