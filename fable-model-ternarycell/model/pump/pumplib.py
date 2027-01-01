# -*- coding: utf-8 -*-
"""pumplib.py (lane pump, Part VIII): one pair as a clocked decision on a seed at the carrier, with two engines.
engine 'fast': pairfast.Pair (my integrator).  engine 'p4': Part IV's released model (p4_fdtd3.PairFabric), driven by my own driver.
A case: supply level V, pump p (share of the supply), pump phase th (rad), rising edge E (ps) centred at tc, falling edge Eoff centred at toff, read at tr.
Seed: current into the + pad (and its negative into the - pad), Re( S exp(i w t) ) times an envelope, S complex per run, mA.
Phasors are 2 <v exp(-i w t)> over one carrier period, w = 2 pi 1.076 rad/ps.
smaller pair (factor m): run() multiplies the seed and the noise power by m, so S is always the real current of the strip.
"""
import math
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

import p4_cellbase as cellbase
import p4_fdtd3 as fdtd3
import p4_rtdiv as rtdiv
import pairfast as pf

W, FD = pf.W, pf.FD
IV = rtdiv.variant(*cellbase.IV)
SLOT = 14.49                                                                   # the unit's slot, ps
CASE = dict(V=0.94, p=0.25, th=0.25 * math.pi, E=3.0, tc=5.0, Eoff=3.0, toff=None, tr=14.0, m=1.0, env=None, ramp=False)
HALF = np.array([1.0, -1.0]).reshape(1, 1, 2)


def case(**k):
    c = dict(CASE)
    c.update(k)
    return c


def supply(c, t):
    w = pf.window(t, c["tc"], c["toff"], c["E"], c["Eoff"])
    return c["V"] * w * (1 + c["p"] * math.cos(2 * W * t + c["th"]))


class P4Wrap:
    """Part IV's class behind the same calls (its own step: dt 2.5 fs, supply and seed at the new time)"""

    def __init__(self, B, dt=0.0025, noise=0.0, seed=1, shot=True, thermal=True, fano=1.0, **over):
        cell = dict(cellbase.CELL_F)
        cell.update(over)
        self.f = fdtd3.PairFabric(B, 1, N=4, dt=dt, iv=IV, **cell)
        self.B, self.dt = B, dt
        self.c = dict(Rb=cell["Rb"])
        if np.any(np.asarray(noise) > 0):
            self.f.enable_noise(T=353.0, fano=fano, scale=noise, seed=seed, thermal=thermal, shot=shot)

    def odd(self):
        return self.f.odd_B()[:, 0]

    def i_supply(self, v):
        return np.asarray(self.f.supply_current(np.broadcast_to(np.asarray(v, float).reshape(-1, 1), (self.B, 1))))[:, 0]


def run(c, S, noise=1.0, engine="fast", seed=1, dt=None, marks=None, power=False, record=False, prev=None, **cell):
    """S: complex seed per run (mA, of the strip).  marks: times (ps) at which the phasor of the carrier period that ends there is returned (default: c['tr']).
    returns dict(z=[marks, runs] complex phasors in V, power_mW, direct current, pump power ...)"""
    S = np.atleast_1d(np.asarray(S, complex))
    B, m = len(S), c["m"]
    marks = np.atleast_1d(np.asarray(marks if marks is not None else [c["tr"]], float))
    nz = np.asarray(noise, float) * m
    if engine == "fast":
        dt = dt or 0.005
        p = pf.Pair(B, dt=dt, noise=nz, seed=seed, **cell)
    else:
        dt = dt or 0.0025
        p = P4Wrap(B, dt=dt, noise=nz, seed=seed, **cell)
    A, Bq = S.real * m, S.imag * m
    n = int(round(marks.max() / dt))
    per = 1 / FD
    acc = np.zeros((len(marks), B), complex)
    cnt = np.zeros(len(marks))
    env = c["env"]
    E1 = np.zeros(B)
    Q1 = np.zeros(B)
    P2 = np.zeros(B, complex)
    trace = []
    for k in range(n):
        tm = (k + 0.5) * dt if engine == "fast" else (k + 1) * dt
        v = supply(c, tm)
        e = 1.0 if env is None else env(tm)
        s = (A * math.cos(W * tm) - Bq * math.sin(W * tm)) * e
        if prev is not None:
            s = s + prev(tm, m)
        if engine == "fast":
            p.step(v, s)
        else:
            p.f.step(np.full((B, 1), v), s.reshape(B, 1, 1) * HALF)
        t = (k + 1) * dt
        if power:
            i = p.i_supply(supply(c, t))
            E1 += v * i * dt
            Q1 += i * dt
        for q, mk in enumerate(marks):
            if mk - per < t <= mk + 1e-9:
                acc[q] += p.odd() * np.exp(-1j * W * t)
                cnt[q] += 1
        if record and (k + 1) % 20 == 0:
            trace.append(p.odd().copy())
    out = dict(z=2 * acc / cnt[:, None], marks=marks, dt=dt)
    if power:
        out["energy_fJ"] = E1 / m                                              # V mA ps = fJ
        out["charge_fC"] = Q1 / m
    if record:
        out["trace"] = np.array(trace)
    return out


def linear(c, engine="fast", B=2000, eps=1e-3, seed=11, dt=None, **cell):
    """the pair as a linear receiver until the read: the seed's best phase phi0 (deg), and the pair's own noise as a current at its input (mA rms on that axis).
    noise power times eps^2, seeds of eps times 0.02 mA: nothing saturates; tr must lie early enough (checked: level below 40 mV)."""
    s0 = 0.02 * eps
    zz = run(c, [s0, 1j * s0, 0.0], noise=0.0, engine=engine, dt=dt, **cell)["z"][-1]
    zn = run(c, np.zeros(B), noise=eps ** 2, engine=engine, seed=seed, dt=dt, **cell)["z"][-1]
    # axis of the growing part: direction in which the noise runs spread most
    C = np.cov(np.stack([zn.real, zn.imag]))
    w, v = np.linalg.eigh(C)
    u = v[:, 1]
    a = lambda z: z.real * u[0] + z.imag * u[1]
    g0, g1 = a(zz[0] - zz[2]) / s0 / c["m"], a(zz[1] - zz[2]) / s0 / c["m"]     # per mA of the circuit's own seed (m times the strip's)
    g = math.hypot(g0, g1)
    x = a(zn)
    sig = x.std() / g / eps / math.sqrt(1.0)
    # run() used noise eps^2 m and seeds times m ; the current at the strip that equals the noise: std / (g m) / eps
    sig = x.std() / (g * c["m"]) / eps
    return dict(phi0_deg=math.degrees(math.atan2(-g1, g0)) * -1, gain_V_per_mA=g, sigma_uA=sig * 1e3, chance=1 / math.sqrt(2 * B), level_mV=float(np.abs(zn).max() * 1e3), ratio_of_axes=float(math.sqrt(w[1] / w[0])), axis_deg=math.degrees(math.atan2(u[1], u[0])))


def axis_of(c, phi0_deg, engine="fast", dt=None, **cell):
    """phasor that a strong seed of the right sign gives without noise: the pair's axis for 'plus'"""
    z = run(c, 0.4 / c["m"] * np.exp(1j * math.radians(phi0_deg)) * np.array([1.0, -1.0]), noise=0.0, engine=engine, dt=dt, **cell)["z"][-1]
    return z[0]


def wrong_share(k, n):
    """share and exact 95 % interval"""
    from scipy.stats import beta
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return k / n, lo, hi


def F_of(k, n):
    """F for which a normal law gives this share of wrong signs (one side), with the interval"""
    from scipy.stats import norm
    s, lo, hi = wrong_share(k, n)
    f = lambda q: float(-norm.ppf(q)) if q > 0 else float("inf")
    return f(s), f(hi), f(lo)
