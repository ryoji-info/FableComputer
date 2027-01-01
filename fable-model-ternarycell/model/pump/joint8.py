# COPY of part8\cloud\part8-cloud-rtd-pair\rtd-pair\runs-joint\scripts\joint.py (record of the author's cloud task), made 2026-12-27 for lane pump. CHANGED: this line; the two module folders (my copies p7arm and p4pkg) and the thread count;
# NEW: an arm may have 'mult' [B], the number of arms in the same state that hang on the same pair (their currents and fixed capacitances count mult times), so that a tap of several ternary cells or a clock line of several cells can be run with one arm per state;
# NEW: an arm may have 'even' (0 or 1): the voltage common to the two ends of the pair (its direct part and the pump at twice the carrier) then acts on the electrodes too, one way (no current back into the pair);
# NEW: a pair may have 'more_windows' (further on-times) and 'seedc_later' (its reference current from a given time on), so that one pair takes several thresholds one after another.
# -*- coding: utf-8 -*-
"""The arm of Part VII (kinetic program of the package, kin3.Arm3) and the pair of Part IV (its own integrator,
fdtd3.PairFabric) stepped together.  My program (27 December 2026); neither package file is changed.

What is joined.
  The arm keeps its equations.  Its top layer has four electrodes: the two halves of the clock gate and the two read strips.
  In the package the clock halves carry a given voltage and a strip is held or follows its own charge.  Here each electrode
  may also hang on the end of a pair, and then
     - its voltage is the pair's (the difference of the pair's two ends, +V on the right electrode, -V on the left one,
       times a ratio alpha for a divider), and it acts on the sheet exactly as in the package
       (clock gate: potential energy -(topf/2) cov V ; strip: -(1/2) pst V);
     - the charge that the sheet calls onto the electrode flows through the pair's end:
         strip:  a source of C_src = 0.18642 fF with the open voltage V_oc = -gam0 (strip mean of n - n_rest) + kc0 V_clockgate,
                 gam0 = 123.519 mV per unit of density, kc0 = 0.20562 (package, p2_field.json, strip 46 nm, slit 8 nm, one arm);
                 current into the pair's end C_src dV_oc/dt, with C_src counted as part of the pad's capacitor;
         clock gate half: charge Q = C_fix V + Q_img, Q_img = W sum_x p(x) e (n - n_rest) (1/2 + gp/6) dx  (the package's
                 formula kin_ft.Arm.gate, instantaneous); current into the pair's end - dQ_img/dt, C_fix counted in the pad.
  The pair is Part IV's cell F retimed from 1.076 to 1.000 THz (every capacitance, inductance and the diode delay x 1.076).
  A pair with every impedance x m is run as the same equations with its outside currents x m and its noise power x m.
  Only the difference of the pair's two ends acts on the arm; the part common to both ends is left out (my choice).

Time stepping.  Arm: its own Strang step of dt_a = 0.005 ps.  Pair: two steps of dt_a / 2 per arm step.  Per arm step:
  density n at the middle of the step -> sources (time derivatives by the last three values) -> pair to the middle of
  the step -> electrode voltages for the arm's forces -> pair to the end of the step -> arm's step.

Units here: V, mA, fF, ps; densities in 1e12 per cm^2.
"""
import math
import os
import sys
import time

import numpy as np

ARM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7arm")
PKG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4pkg")
sys.path.insert(0, ARM)
sys.path.insert(0, PKG)
sys.dont_write_bytecode = True
import torch

torch.set_num_threads(int(os.environ.get("FC_THREADS", "2")))
import kin_ft as kf
from kin3 import NOMS, Arm3
import cellbase
import fdtd3
import rtdiv

EF = kf.EF                                   # eV: volts per unit of the arm's potential energy
QE = 1.602176634e-19
C0 = 3.32 * 8.8541878128e-12 / 5e-9          # F/m^2, as in kin_ft.Arm.gate
WID = 0.686e-6
C_SRC = 0.18642                              # fF, strip of one arm as a source (p2_field.json)
GAM0 = 0.123519                              # V per unit of density under the strip, strip open
KC0 = 0.20562                                # share of the clock gate's voltage on the open strip
RET = 1.076                                  # the pair retimed to 1.000 THz
W1 = 2 * math.pi


class ArmE(Arm3):
    """kin3.Arm3 with its four top electrodes driven from outside (volts)"""

    def __init__(self, lam, tau, tc=2.5, dt=0.005, dx=5.0, dp=0.25):
        rows = [dict(lam=float(v), A=0.0) for v in lam]
        super().__init__(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=dp, dt=dt, dx=dx, tc=tc)
        we = 10.0 / 2 / math.atanh(0.8)
        hR = 0.5 * (1 + np.tanh(self.x / we))
        self.pR, self.pL = self.cov * hR, self.cov * (1 - hR)              # the clock gate's halves as gates
        gp = (self.topf - 1) * 3
        dA = self.dx * 1e-9 * WID
        self.wimg = (0.5 + gp / 6) * QE * 1e16 * dA * 1e15                  # fC on the top layer per unit of density in a cell
        cfx = C0 * (0.5 - gp / 6) * dA * 1e15                               # fF per cell
        self.CgRR, self.CgRL = float((self.pR * self.pR * cfx).sum()), float((self.pR * self.pL * cfx).sum())
        z = np.zeros(self.B)
        self.VgR, self.VgL, self.VsR, self.VsL = z + 0, z + 0, z + 0, z + 0
        self.om, self.T_on, self.rise, self.T_off = W1, 0.1, 1.0, 1e9       # only for the package's carrier()

    def potential(self, n, t):
        U = self.G / 2 * (n - self.npl)
        U = U - (self.topf / 2) * (self.pR * self.VgR[:, None] + self.pL * self.VgL[:, None]) / EF
        return U - 0.5 * self.pst * np.where(self.x > 0, self.VsR[:, None], self.VsL[:, None]) / EF

    def dens(self, fl):
        return (fl[:, 0] - fl[:, 1]).sum((-1, -2)).double().numpy() * self.mw

    def qimg(self, n):
        d = n - self.neq
        return (d * (self.pL * self.wimg)).sum(1), (d * (self.pR * self.wimg)).sum(1)      # fC, left and right clock gate half

    def begin(self):
        self.fs = self.fly(self.f, self.ph2)

    def advance(self, tm):
        dt = self.dt
        n = self.dens(self.fs)
        F = self.force(n, tm)
        fl = self.push(self.fs, F * dt / 2)
        fl, q = self.collide(fl, tm, dt)
        n2 = self.dens(fl)
        F2 = self.force(n2, tm)
        fl = self.push(fl, F2 * dt / 2)
        self.fs = self.fly(fl, self.ph1)
        return q


def retimed_cell():
    p = dict(cellbase.CELL_F)
    for k in ("cd", "Cp", "Lodd", "Cb", "tau_d"):
        p[k] = p[k] * RET
    p["s"] = p["s"] / RET
    return p


def rc(x, e):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(x / e + 0.5, 0.0, 1.0))


def clock_carrier(t, T_on=0.1, rise=1.0, T_off=1e9):
    """the package's clock: smooth rise over 1 ps, sine from T_on (kin_ft.Arm.carrier)"""
    if t >= T_off:
        return 0.0
    s = min(max((t - T_on) / rise, 0.0), 1.0)
    return s * s * (3 - 2 * s) * math.sin(W1 * (t - T_on))


def run(B, tau, arms, pairs, T_end, noise=None, seed=5, tc=2.5, dt=0.005, sub=2, fano=1.0, log=None, keep=None):
    """B rows (independent systems).  arms: list of dict, one per arm of a row:
         lam [B]: level of the S gates (0 = bit 0, 1 = bit 1)
         clock [B]: size of a given clock on its gate halves (the package's A; 0 = none), clock_sign [B] (+1 / -1), clock_off
         gate: None or (pair index, alpha [B] or number): the gate halves hang on that pair
         strip: None (held at 0), ("load", fF) for the package's passive strip, ("node", fF) for the same through this program's
                node equation (a test), or (pair index, alpha)
       pairs: list of dict: m [B], V, pump, theta [B] (pump phase, rad), ton [B], edge, toff,
              seed [B] (mA at the strip's scale, i.e. before x m; signed), seed_ph (deg), seed_t0, seed_t1, seed_tau
       noise: None or [B] of 0/1 (Part IV's noise in the pairs of that row)
       keep: None or a slice of arm steps to keep traces for (default: all)
    Returns traces per arm step and what is needed to read them."""
    na, npair = len(arms), len(pairs)
    as_b = lambda v: np.broadcast_to(np.asarray(v, float), (B,)).copy()
    arm = None
    if na:
        lam = np.concatenate([as_b(a["lam"]) for a in arms])
        arm = ArmE(lam, tau, tc=tc, dt=dt, dx=float(os.environ.get("FC_DX", 5.0)), dp=float(os.environ.get("FC_DP", 0.25)))      # NEW: a coarser grid by the environment (lane physics' t_grid8: dx 7.3 nm, dp 1/3 give the step within 1 %)
    Vg0 = [2 * arm.u1 * EF * as_b(a.get("clock", 0.0)) * as_b(a.get("clock_sign", 1.0)) for a in arms]   # volts, peak, right half
    sl = [slice(k * B, (k + 1) * B) for k in range(na)]
    fab = None
    if npair:
        par = retimed_cell()
        m = np.stack([as_b(p.get("m", 1.0)) for p in pairs], 1)                 # [B, npair]
        cel = np.zeros((B, npair))                                              # fixed capacitance of the electrodes on a pair's end (fF, unscaled)
        for a in arms:
            if a.get("gate"):
                cel[:, a["gate"][0]] += as_b(a.get("mult", 1.0)) * as_b(a["gate"][1]) ** 2 * (arm.CgRR - arm.CgRL)
            st = a.get("strip")
            if st and not isinstance(st[0], str):
                cel[:, st[0]] += as_b(a.get("mult", 1.0)) * as_b(st[1]) ** 2 * C_SRC
        cel = cel + np.stack([as_b(p.get("cadd", 0.0)) for p in pairs], 1)       # an electrode's fixed capacitance given by hand (the pair alone with the strip's current prescribed)
        cext = np.stack([as_b(p.get("cext", 0.0)) for p in pairs], 1)           # further capacitance on a pair's end, to be taken out of its own capacitor (the sheet's part of a gate; fF, unscaled)
        keep_tuned = np.stack([as_b(p.get("tuned", 1.0)) for p in pairs], 1)
        cp = par["Cp"] - keep_tuned * m * (cel + cext)
        if cp.min() < 0:
            raise ValueError("the electrodes are larger than the pair's own capacitor: %s" % cp.min())
        par = dict(par, Cp=cp[..., None] + np.zeros((B, npair, 2)))
        for k_ in ("RL", "Lodd"):
            if any(k_ + "_x" in p for p in pairs):
                par[k_] = par[k_] * np.stack([as_b(p.get(k_ + "_x", 1.0)) for p in pairs], 1)
        fab = fdtd3.PairFabric(B, npair, N=4, dt=dt / sub, iv=rtdiv.variant(*cellbase.IV), CpadB=(m * cel)[..., None] + np.zeros((B, npair, 2)), **par)
        fab.noise = None
        if noise is not None:
            fab.enable_noise(T=353.0, fano=fano, scale=as_b(noise)[:, None] * m, seed=seed)
        half = np.array([1.0, -1.0]).reshape(1, 1, 2)
    ns = int(round(T_end / dt))
    nk = ns
    f4 = np.float32
    tr = dict(t=np.zeros(nk), S=np.zeros((nk, na, B), f4), Sev=np.zeros((nk, na, B), f4), Te=np.zeros((nk, na, B), f4), Vp=np.zeros((nk, npair, B), f4), Ve=np.zeros((nk, npair, B), f4),
              Vg=np.zeros((nk, na, B), f4), Vs=np.zeros((nk, na, B), f4), Voc=np.zeros((nk, na, B)), Ioc=np.zeros((nk, na, B)), Pg=np.zeros((nk, na, B), f4), Ps=np.zeros((nk, na, B), f4), Isup=np.zeros((nk, npair, B), f4), Iel=np.zeros((nk, npair, B), f4))
    hist = []                                     # last values of the sources: dict per step
    vmid_prev = [np.zeros((npair, B)), np.zeros((npair, B))]
    stripnode = {k: np.zeros(B) for k, a in enumerate(arms) if a.get("strip") and a["strip"][0] == "node"}
    umax, nmin, nmax = np.zeros(na * B), np.full(na * B, 9.0), np.zeros(na * B)
    if na:
        arm.begin()
    tic = time.time()
    for s in range(ns):
        t = s * dt
        tm = t + dt / 2
        if na:
            n = arm.dens(arm.fs)
            l, r = arm.ends(n)
            qL, qR = arm.qimg(n)
        # --- voltages of the clock gates at tm: given ones exactly, pair-driven ones by extrapolation of the pair's last two values
        vext = 2 * vmid_prev[1] - vmid_prev[0] if npair else None          # [npair, B]
        VgR = np.zeros((na, B))
        for k, a in enumerate(arms):
            if a.get("gate"):
                VgR[k] = as_b(a["gate"][1]) * vext[a["gate"][0]]
            else:
                VgR[k] = Vg0[k] * clock_carrier(tm, T_off=a.get("clock_off", 1e9))
        src = dict(voc=np.zeros((0, B)), qim=np.zeros((0, B))) if not na else dict(voc=np.stack([0.5 * ((-GAM0 * r[sl[k]] + KC0 * VgR[k]) - (-GAM0 * l[sl[k]] - KC0 * VgR[k])) for k in range(na)]),      # odd part of the strips' open voltage
                   qim=np.stack([0.5 * (qR[sl[k]] - qL[sl[k]]) for k in range(na)]))                                               # odd part of the gate halves' image charge
        hist.append(src)
        if len(hist) > 3:
            hist.pop(0)

        def ddt(key):
            if len(hist) == 3:
                return (3 * hist[2][key] - 4 * hist[1][key] + hist[0][key]) / (2 * dt)
            if len(hist) == 2:
                return (hist[1][key] - hist[0][key]) / dt
            return 0.0 * hist[0][key]
        dvoc, dqim = ddt("voc"), ddt("qim")                                 # V/ps and fC/ps = mA
        if na:
            tr["Voc"][s], tr["Ioc"][s] = src["voc"], C_SRC * dvoc             # the strips' open voltage (odd part) and the current they would give a held end
        # --- the pairs
        vmid = np.zeros((npair, B))
        if npair:
            iB = np.zeros((B, npair, 2))
            iel = np.zeros((npair, B))
            for k, a in enumerate(arms):
                if a.get("gate"):
                    p_, al = a["gate"][0], as_b(a["gate"][1])
                    iel[p_] += -al * as_b(a.get("mult", 1.0)) * dqim[k]
                st = a.get("strip")
                if st and not isinstance(st[0], str):
                    p_, al = st[0], as_b(st[1])
                    iel[p_] += al * as_b(a.get("mult", 1.0)) * C_SRC * dvoc[k]
            for j in range(sub):
                tt = t + (j + 1) * dt / sub
                vclk = np.zeros((B, npair))
                for p_, pr in enumerate(pairs):
                    w_ = rc(tt - as_b(pr["ton"]), pr.get("edge", 3.0)) - rc(tt - as_b(pr.get("toff", 1e9)), pr.get("edge", 3.0))
                    for on_, off_ in pr.get("more_windows", ()):                     # NEW: further on-times of the same pair (a ladder in time)
                        w_ = w_ + rc(tt - on_, pr.get("edge", 3.0)) - rc(tt - off_, pr.get("edge", 3.0))
                    vclk[:, p_] = pr.get("V", 0.94) * w_ * (1.0 + pr.get("pump", 0.25) * np.cos(2 * W1 * tt + as_b(pr.get("theta", math.pi / 4))))
                    sd = as_b(pr.get("seed", 0.0))
                    env = 0.0
                    if pr.get("seed_t0", 0.0) <= tt < pr.get("seed_t1", 1e9):
                        env = 1.0 - math.exp(-(tt - pr.get("seed_t0", 0.0)) / pr.get("seed_tau", 0.5))
                    dr = pr.get("drive")
                    sc = pr.get("seedc")
                    for t_sw, sc_ in pr.get("seedc_later", ()):                      # NEW: the reference current from time t_sw on
                        if tt >= t_sw:
                            sc = sc_
                    #                                    # a second given current as a phasor (mA): Re[sc exp(i w t)], same envelope
                    cur = (iel[p_] + (dr[s] if dr is not None else 0.0) + (env * (np.asarray(sc) * np.exp(1j * W1 * tt)).real if sc is not None else 0.0) + sd * env * np.cos(W1 * tt + np.radians(as_b(pr.get("seed_ph", 0.0))))) * m[:, p_]
                    iB[:, p_, :] = cur[:, None] * half[0]
                fab.step(vclk, iB)
                if j == sub // 2 - 1:
                    vmid = np.asarray(fab.odd_B()).T.copy()                 # [npair, B] at tm
                    isup = np.asarray(fab.supply_current(vclk)).T.copy()
                    vev = np.asarray(fab.even_B()).T.copy()
            vmid_prev = [vmid_prev[1], vmid]
        # --- electrode voltages for the arm's step
        for k, a in enumerate(arms):
            vg = (as_b(a["gate"][1]) * vmid[a["gate"][0]]) if a.get("gate") else VgR[k]
            ev_ = float(a.get("even", 0.0))                                    # NEW: share of the pair's common voltage (direct part and pump) that reaches the electrodes
            eg = as_b(a["gate"][1]) * vev[a["gate"][0]] * ev_ if (a.get("gate") and ev_) else 0.0
            arm.VgR[sl[k]], arm.VgL[sl[k]] = vg + eg, -vg + eg
            st = a.get("strip")
            voc = -GAM0 * 0.5 * (r[sl[k]] - l[sl[k]]) + KC0 * vg            # odd part, with the gate's present voltage
            if not st:
                vs = np.zeros(B)
            elif st[0] == "load":                                       # the package's passive strip: each strip follows its own charge
                rt = C_SRC / (C_SRC + st[1])
                vs = voc * rt
                arm.VsR[sl[k]], arm.VsL[sl[k]] = (-GAM0 * r[sl[k]] + KC0 * vg) * rt, (-GAM0 * l[sl[k]] - KC0 * vg) * rt
            elif st[0] == "load_odd":
                vs = voc * C_SRC / (C_SRC + st[1])
            elif st[0] == "node":
                stripnode[k] = stripnode[k] + dt * C_SRC * dvoc[k] / (C_SRC + st[1])
                vs = stripnode[k]
            else:
                vs = as_b(st[1]) * vmid[st[0]]
            es = as_b(st[1]) * vev[st[0]] * ev_ if (st and not isinstance(st[0], str) and ev_) else 0.0
            if not (st and st[0] == "load"):
                arm.VsR[sl[k]], arm.VsL[sl[k]] = vs + es, -vs + es
            tr["Vg"][s, k], tr["Vs"][s, k] = vg, vs
            tr["S"][s, k], tr["Sev"][s, k] = 0.5 * (r[sl[k]] - l[sl[k]]), 0.5 * (r[sl[k]] + l[sl[k]])
            tr["Pg"][s, k] = 2 * vg * dqim[k]                                             # power into the two gate halves through the image charge (mW); the fixed capacitance takes none on average
            tr["Ps"][s, k] = -2 * vs * C_SRC * dvoc[k]                                    # power into the two strips from their circuit (mW): V x (C dV/dt - C dV_oc/dt), the first part averages to zero
        if na:
            q = arm.advance(tm)
            Te = (q["T"] * q["n"]).sum(1) / q["n"].sum(1) * EF / kf.KB
            for k in range(na):
                tr["Te"][s, k] = Te[sl[k]]
        if npair:
            tr["Vp"][s], tr["Ve"][s], tr["Isup"][s], tr["Iel"][s] = vmid, vev, isup, iel
        tr["t"][s] = tm
        if na and s % 20 == 0:
            u = np.abs(q["j"] / q["n"]).max(1)
            umax = np.maximum(umax, u)
            nmin, nmax = np.minimum(nmin, n.min(1)), np.maximum(nmax, n.max(1))
            if not np.all(np.isfinite(u)):
                raise RuntimeError("run failed at t = %.2f ps" % t)
        if log and s and s % log == 0:
            print("      %.2f ps, %.0f s" % (t, time.time() - tic), flush=True)
    tr.update(seconds=time.time() - tic, dt=dt)
    if na:
        tr.update(umax=umax.reshape(na, B), nmin=nmin.reshape(na, B), nmax=nmax.reshape(na, B), CgRR=arm.CgRR, CgRL=arm.CgRL, u1=arm.u1)
    return tr


def phasor(t, x, t0, t1, f=1.0):
    """x(t) = Re[z exp(i w t)] fitted over [t0, t1): z = 2 <x exp(-i w t)> (the window should hold whole periods)"""
    msk = (t >= t0) & (t < t1)
    e = np.exp(-1j * W1 * f * t[msk])
    return 2 * (x[msk] * e.reshape((-1,) + (1,) * (x.ndim - 1))).mean(0)


def deg(z):
    return np.degrees(np.angle(z))


def pk(t, x, t0, t1):
    """the package's phasor: x = |S| sin(w (t - 0.1) - arg S) over [t0, t1): S = -2j <x exp(i w (t - 0.1))>"""
    msk = (t >= t0) & (t < t1)
    e = np.exp(1j * W1 * (t[msk] - 0.1))
    return -2j * (x[msk] * e.reshape((-1,) + (1,) * (x.ndim - 1))).mean(0)


def sliding(t, x, f=1.0):
    """phasor of the last period at every step: x(t) ~ Re[z exp(i w t)] over (t - 1/f, t]"""
    dt = t[1] - t[0]
    n1 = int(round(1.0 / f / dt))
    e = np.exp(-1j * W1 * f * t).reshape((-1,) + (1,) * (x.ndim - 1))
    c = np.cumsum(x * e, 0)
    z = np.zeros_like(c)
    z[n1:] = 2 * (c[n1:] - c[:-n1]) / n1
    return z


def fstat(t, z_ref0, z_ref1, z0, z1):
    """decision variable along the axis between the two noise-free rows; z_ref [steps], z0, z1 [steps, rows].
    Returns per step: half distance of the noise-free rows d, means and spreads of the rows with noise, F = distance of the means / sum of the spreads"""
    mid, dif = 0.5 * (z_ref0 + z_ref1), z_ref0 - z_ref1
    u = dif / np.maximum(np.abs(dif), 1e-30)
    x0 = ((z0 - mid[:, None]) * np.conj(u)[:, None]).real
    x1 = ((z1 - mid[:, None]) * np.conj(u)[:, None]).real
    m0, m1, s0, s1 = x0.mean(1), x1.mean(1), x0.std(1, ddof=1), x1.std(1, ddof=1)
    return dict(d=np.abs(dif) / 2, m0=m0, m1=m1, s0=s0, s1=s1, F=(m0 - m1) / (s0 + s1), wrong0=(x0 < 0).mean(1), wrong1=(x1 > 0).mean(1))
