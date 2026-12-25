# -*- coding: utf-8 -*-
"""Claim 1 (second sitting): a closed pumped cell in time, whole cell, nothing linearised (finite differences, s2_fd3.py).
The pump is switched on slowly; the pumped state settles; then a small odd wave is put in, and its size at the ends is followed: growth per ps, where it stops, largest speed.
With 'noise': the cell with thermal noise (plan 1.4, 0.686 um) instead of a seed.
usage: s2_grow.py <cell: 13 numbers with commas | file:json:index> <scales,...> <cells per half> <periods> [seed amplitude=0.001] [name=x] [noise=0] [rows=1] [ramp=12] [settle=24] [ft=1] [filt=0.004]"""
import json
import os
import sys

from s2_fd3 import *

HERE = os.path.dirname(os.path.abspath(__file__))


def get(src):
    if src.startswith("file:"):
        _, fn, i = src.split(":")
        c = json.load(open(os.path.join(HERE, fn)))["best"][int(i)]["cell"]
    else:
        c = [float(v) for v in src.split(",")]
    return [round(v, 1) for v in c[:6]] + [round(c[6], 3), round(c[7], 3), round(c[8]), round(c[9], 3), round(c[10]), round(c[11], 3), round(c[12])]


if __name__ == "__main__":
    c = get(sys.argv[1])
    ss, N, per = [float(v) for v in sys.argv[2].split(",")], int(sys.argv[3]), int(sys.argv[4])
    o = dict(a.split("=") for a in sys.argv[5:])
    amp, name, noise, B = float(o.get("seed", 1e-3)), o.get("name", "x"), int(o.get("noise", 0)), int(o.get("rows", 1))
    ramp, settle, ft, filt = float(o.get("ramp", 12)), int(o.get("settle", 24)), float(o.get("ft", 1)), float(o.get("filt", 0.004))
    print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[2:]), "| cell", " ".join("%g" % v for v in c), flush=True)
    cell = dict(stack=tuple(c[:3]), len=tuple(c[3:6]), lev={"T": c[6]}, form="V", tau=TAU * ft)
    dr = [(e, 2, a, ph) for e, a, ph in (("Si", c[7], c[8]), ("So", c[9], c[10]), ("T", c[11], c[12])) if a]
    rows = [dict(cell, dr=[(e, k, a * s, ph, "cw") for e, k, a, ph in dr]) for s in ss for _ in range(B)]
    env = {"cw": lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * max(t, 0) / ramp))}
    if noise:
        from s2_load_noise import FDNoise

        class F(FDNoise):
            def f(self, y, t):                                                         # closed cell: no wires
                q = FD3.f(self, y, t)
                h = y[0]
                q[1] = q[1] + self.nq / np.sqrt(0.5 * (h[1:] + h[:-1]))
                q[2] = q[2] + self.nP * np.sqrt(h)
                return q

            def step1(self):
                g = self.rng.standard_normal
                self.nq = self.aq * (self.Mf @ g((self.nr, self.B)))
                self.nP = self.aP * (self.Mc @ g((self.nr, self.B)))
                FD3.step1(self)
        F.zl = np.zeros(len(rows))
        d = F(rows, N=N, envs=env, filt=filt, seed=int(o.get("nseed", 1)))
    else:
        d = FD3(rows, N=N, envs=env, filt=filt)
    xi = d.xc / d.L
    tic, out = time.time(), []
    e2 = np.exp(-1j * W0 * d.dt * np.arange(d.npp))[:, None]
    for k in range(per):
        if k == settle and not noise:
            d.y[0] = d.y[0] + amp * np.sin(0.5 * np.pi * xi) / d.K
        um, hm, ys = np.zeros(d.B), np.full(d.B, 9.0), []
        for i in range(d.npp):
            l, r = d.wall_y()
            ys.append(0.5 * (r - l))
            if i % 4 == 0:
                um, hm = np.maximum(um, d.speed().max(0)), np.minimum(hm, d.y[0].min(0))
            if i % 16 == 0:
                d.check()
            d.step1()
        z = 2j * (np.array(ys) * e2).mean(0)
        out.append((z, um, hm))
        if (k % 10 == 9 or k == per - 1 or k in (settle, settle + 5)) and B <= 4:
            print("   period %3d: " % (k + 1) + "   ".join("x%g odd wave %.2e at %4.0f deg, speed %.3f, density %.3f%s" % (ss[j // B], abs(z[j]), np.degrees(np.angle(z[j])), um[j], hm[j], " LOST" if not np.isnan(d.dead[j]) else "") for j in range(d.B)), flush=True)
    Z = np.array([q[0] for q in out])
    U, H = np.array([q[1] for q in out]), np.array([q[2] for q in out])
    for j in range(0, d.B, B):
        a = np.abs(Z[:, j:j + B])
        if noise:
            w = Z[per // 2:, j:j + B]
            print("   x%g with noise: rms size of the odd wave %.4f (periods %d to %d), largest speed %.3f, median of the rows' largest speeds %.3f, lost rows %d" % (ss[j // B], math.sqrt((np.abs(w) ** 2).mean()), per // 2, per, U[:, j:j + B].max(), np.median(U[per // 2:, j:j + B].max(0)), int((~np.isnan(d.dead[j:j + B])).sum())))
        else:
            k1, k2 = settle + 6, min(settle + 16, per - 1)
            print("   x%g: growth between periods %d and %d: %+.4f per ps;  end: size %.4f, speed %.3f, density %.3f" % (ss[j // B], k1, k2, math.log(a[k2, 0] / a[k1, 0]) / (k2 - k1) if a[k1, 0] > 0 and a[k2, 0] > 0 else float("nan"), a[-1, 0], U[-3:, j].max(), H[-3:, j].min()))
    json.dump(dict(cell=c, scales=ss, N=N, seed=amp, noise=noise, rows=B, size=np.abs(Z).tolist(), angle=np.degrees(np.angle(Z)).tolist(), speed=U.tolist(), density=H.tolist(), npp=d.npp), open(os.path.join(HERE, "s2_grow_%s.json" % name), "w"))
    print("   %d steps per period, %.0f s" % (d.npp, time.time() - tic))
