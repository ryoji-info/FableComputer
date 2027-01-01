# -*- coding: utf-8 -*-
"""t_noise_fdt.py: test of the noise of the strip read AT 1 THz, arm at rest (clock off, 353 K, level sets H and L, lengths x 0.76), against the fluctuation-dissipation theorem with the program's own response.
 1. response: no noise; a short, weak kick by a potential - F(t) w(x), w = +-1/2 on the two strips; d(t) = half the difference of the strips' mean densities.  chi(f) = d(f) / F(f).
 2. theorem: spectral density of d (two-sided) S(f) = kT / (pi f) Im chi(f) / (n0 W L_strip) ; read over one period: variance of each quadrature of the phasor = 2 x integral of S(f) sinc^2((f - 1 THz) x 1 ps) ; and <d^2> = integral of S.
 3. noise: rows with thermal noise at rest, the same phasors as in p2_noise8.py, and d(t) itself.
This tests the noise together with the dynamics of the arm, at the frequency of the read.  usage: python t_noise_fdt.py <friction ps> [rows per level] [T_end]"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8

k8.torch.set_num_threads(1)
tau = float(sys.argv[1])
R = int(sys.argv[2]) if len(sys.argv) > 2 else 10
T_end = float(sys.argv[3]) if len(sys.argv) > 3 else 20.6
t2 = {0.85: "85", 0.40: "40"}[tau]
H, L = (1.0, 0.2), (-0.2, 1.0)
grid = dict(dx=7.3, dt=0.005, dp=1 / 3)
Ls = 45.6
# 1. response
a = k8.Arm8([dict(lam=H, A=0.0), dict(lam=L, A=0.0)], tau=tau, **grid)
a.env, a.om = (lambda t: np.zeros(2)), 2 * math.pi
prof = Ls * (a.wr - a.wl) / 2 / a.dx                                           # +-1/2 on the strips
F0, tk = 0.02, 0.1                                                             # size (E_F) and length (ps) of the kick
base = a.potential
now = [0.0]
a.potential = lambda n, t: base(n, t) - (F0 if t < tk else 0.0) * prof
fl = a.fly(a.f, a.ph2)
ns = int(round(16.0 / a.dt))
d = np.zeros((2, ns))
for s in range(ns):
    tm = (s + 0.5) * a.dt
    n = a.dens(fl)
    l_, r_ = a.ends(n)
    d[:, s] = (r_ - l_) / 2
    fl = a.push(fl, a.force(n, tm) * a.dt / 2)
    fl, q = a.collide(fl, tm, a.dt)
    n2 = a.dens(fl)
    fl = a.push(fl, a.force(n2, tm) * a.dt / 2)
    fl = a.fly(fl, a.ph1)
tt = (np.arange(ns) + 0.5) * a.dt
f = np.linspace(0.02, 12.0, 1200)
E = np.exp(2j * np.pi * f[:, None] * tt[None])
D = (d[:, None, :] * E[None]).sum(-1) * a.dt
Fk = np.array([F0 * a.dt * np.exp(2j * np.pi * v * tt[tt < tk]).sum() for v in f])
chi = D / Fk[None]
n0WLs = 1e16 * a.W * 1e-9 * Ls * 1e-9
S = a.th0 / (np.pi * f)[None] * chi.imag / n0WLs                                # two-sided, 1/THz
df = f[1] - f[0]
var_d = 2 * S.sum(1) * df
sc = lambda x: np.sinc(x) ** 2
var_q = 2 * (S * (sc(f - 1.0) + sc(f + 1.0))[None]).sum(1) * df
print("friction %.2f ps, arm at rest, strips %.1f nm, rest of the response after 16 ps %.1e of its largest value" % (tau, Ls, np.abs(d[:, -200:]).max() / np.abs(d).max()))
print("   theorem: rms of d %.5f (H), %.5f (L) ; each quadrature of the phasor of one period at 1 THz %.5f, %.5f" % (*np.sqrt(var_d), *np.sqrt(var_q)), flush=True)
# 3. noise
b = k8.Arm8([dict(lam=lv, A=0.0) for lv in (H, L) for _ in range(R)], tau=tau, noise=1.0, seed=5, **grid)
B = 2 * R
b.env, b.om = (lambda t: np.zeros(B)), 2 * math.pi
fl = b.fly(b.f, b.ph2)
ns = int(round(T_end / b.dt))
burn, spp = int(round(5.6 / b.dt)), int(round(1.0 / b.dt))
dd = np.zeros((B, ns))
t0 = time.time()
for s in range(ns):
    tm = (s + 0.5) * b.dt
    n = b.dens(fl)
    l_, r_ = b.ends(n)
    dd[:, s] = (r_ - l_) / 2
    fl = b.push(fl, b.force(n, tm) * b.dt / 2)
    fl, q = b.collide(fl, tm, b.dt)
    n2 = b.dens(fl)
    fl = b.push(fl, b.force(n2, tm) * b.dt / 2)
    fl = b.fly(fl, b.ph1)
x = dd[:, burn:]
t = (np.arange(burn, ns) + 0.5) * b.dt
m = x.shape[1] // spp
ph = -2j * (x[:, :m * spp] * np.exp(2j * np.pi * t[:m * spp])[None]).reshape(B, m, spp).mean(2)
out = dict(tau=tau, rows_per_level=R, periods=m, theorem=dict(rms_d=np.sqrt(var_d).tolist(), rms_quadrature=np.sqrt(var_q).tolist()), noise={}, seconds=time.time() - t0, written=time.strftime("%Y-%m-%d %H:%M:%S"))
for i, nm in enumerate("HL"):
    y, z = x[i * R:(i + 1) * R], ph[i * R:(i + 1) * R]
    v = (y ** 2).mean(1)
    q = ((z.real ** 2 + z.imag ** 2) / 2).mean(1)
    f1 = lambda u: (math.sqrt(u.mean()), 0.5 * u.std(ddof=1) / math.sqrt(len(u)) / u.mean())
    rd, rq = f1(v), f1(q)
    out["noise"][nm] = dict(rms_d=rd[0], rel_error_d=rd[1], rms_quadrature=rq[0], rel_error_quadrature=rq[1], ratio_d=rd[0] / math.sqrt(var_d[i]), ratio_quadrature=rq[0] / math.sqrt(var_q[i]))
    print("   level set %s, %d rows x %d periods: rms of d %.5f +- %.0f %% (over the theorem %.3f) ; quadrature of the phasor %.5f +- %.0f %% (over the theorem %.3f)" % (nm, R, m, rd[0], 100 * rd[1], rd[0] / math.sqrt(var_d[i]), rq[0], 100 * rq[1], rq[0] / math.sqrt(var_q[i])))
print("   (fluid, arm as modelled, at rest, lane design's adj8: 0.00621 and 0.00661 at 0.85 ps, 0.00615 and 0.00639 at 0.40 ps ; times 1 / root(0.76) = 1.147 for the shorter arm)   %.0f s" % (time.time() - t0))
json.dump(out, open(os.path.join(HERE, "t_noise_fdt_%s.json" % t2), "w"), indent=1)
