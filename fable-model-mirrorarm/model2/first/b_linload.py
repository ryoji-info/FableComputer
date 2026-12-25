# -*- coding: utf-8 -*-
"""Stage B: test of the wire load of b_load.py against an independent linear calculation in the frequency domain.  Written 24 December 2026.
   b_linload.py            processor: the linear answer of the unpumped cell to a steady odd 1-THz input (this part uses none of the time-stepping code)
   b_linload.py card       the same answer from the time-stepping program (through common\\with_gpu.py), input 0.002, steady for 100 time units, laws M and G, 236 and 472 cells                   writes b_linload.json

Linear equations at rest (laws M and G are the same there), h_s uniform, m = sqrt(h_s), s = i w0, amplitudes ~ exp(s t), nu = nu0/(1 + s tau_ee):
   s h + q' = 0 ,   (s + 1/tau) q = P' - m phi' ,   phi = m K(x) h - V(x) ,   P = nu q'      ->      (s + 1/tau) q = [ (nu + m^2 K/s) q' + m V ]'
Ends: closed: q = 0.  Wire: phi - P/m = (Z + 1/(s X)) I, I = flow out of the sheet (the end carries no viscous stress, so the potential plus the stress of the fluid next to it is balanced by the wire).
Second form for comparison: phi = (Z + 1/(s X)) I (the density next to the end, stress not counted).
Output: odd part of the wire's potential U = I/(s X), times (1 - t_S)/K_S(1), per input; closed ends: odd part of h at the ends (h - h_ref, no fast voltage there but the input's own: y = h - V/(m K))."""
import json
import os
import sys
import time

import numpy as np

import b_closed as Q
import cell3 as M
from cell3 import HERE, NU0, TEE, W0, ZU

BL = Q.block("law_G_loaded"); X0 = float(BL["load"]["capacitance_in_model_units_X"]); R0 = float(BL["load"]["series_resistance_ohm_um"])


def linear(n, ends="stress", X=X0, R=R0, w=W0):
    """n cells over the whole sheet; returns the output per unit input (complex, y = Im(Z exp(i w t)) for the input sin(w t))"""
    ln = BL["half_lengths_nm"]; c = M.Cell("mirror", (ln["Si"], ln["gap"], ln["So"]), BL["stack_nm"], N=n); hs = 1.0 + BL["levels"]["T"]; m = np.sqrt(hs); s = 1j * w; nu = NU0 / (1 + s * TEE); K = c.K(np.full(c.NN, hs)); V = (c.W["SoR"] - c.W["SoL"]) * c.KS1
    dx = c.dx; Km, Vm = 0.5 * (K[1:] + K[:-1]), 0.5 * (V[1:] + V[:-1]); g = (nu + m * m * Km / s) / dx; A = np.zeros((c.NN, c.NN), complex); b = np.zeros(c.NN, complex); a = s + 1 / M.TAU["85"]
    for i in range(c.NN):                                             # balance of the momentum over the cell of node i (half cells at the ends); Pi = g (q[i+1] - q[i]) + m V at the middles
        v = dx if 0 < i < c.NN - 1 else dx / 2; A[i, i] += a * v
        if i < c.NN - 1:
            A[i, i] += g[i]; A[i, i + 1] -= g[i]; b[i] += m * Vm[i]
        if i > 0:
            A[i, i] += g[i - 1]; A[i, i - 1] -= g[i - 1]; b[i] -= m * Vm[i - 1]
    if ends == "closed":
        for i in (0, -1):
            A[i] = 0; A[i, i] = 1; b[i] = 0
        q = np.linalg.solve(A, b); h = -np.array([(q[1] - q[0]) / dx, (q[-1] - q[-2]) / dx]) / s; y = h - V[[0, -1]] / (m * K[[0, -1]]); return (y[1] - y[0]) / 2
    Zw = R / ZU + 1 / (s * X)                                         # Pi(L) = P - m phi: with phi - P/m = Zw q(L): Pi(L) = - m Zw q(L);  Pi(-L) = + m Zw q(-L)
    if ends == "stress":
        A[-1, -1] += m * Zw; A[0, 0] += m * Zw
    else:                                                             # phi = Zw I alone: Pi(L) = P(L) - m Zw q(L), P(L) = nu q'(L), q' from phi: q' = -s h, h = (phi + V)/(m K)
        for i, sg in ((-1, 1.0), (0, -1.0)):
            r = -nu * s / (m * K[i]); A[i, i] += m * Zw - r * Zw; b[i] += sg * r * V[i]
    q = np.linalg.solve(A, b); U = np.array([-q[0], q[-1]]) / (s * X); return (U[1] - U[0]) / 2 * (1 - c.tS) / c.KS1


def pole(n, ends, rate, f):
    """free odd wave of the cell at rest near the given rate (per ps) and frequency (THz): zero of 1/linear, secant steps"""
    g = lambda s: 1 / linear(n, ends, w=s / 1j); a = (rate + 2j * np.pi * f) * M.PS; b = a * (1 + 1e-3); fa, fb = g(a), g(b)
    for _ in range(60):
        if abs(b - a) < 1e-13 * abs(b) or fb == fa:
            break
        a, b, fa = b, b - fb * (b - a) / (fb - fa), fb; fb = g(b)
    ok = np.isfinite(b) and abs(g(b)) < 1e-7 * abs(g(b * (1 + 1e-3))); return (float(b.real / M.PS), float(abs(b.imag) / (2 * np.pi) / M.PS)) if ok else (np.nan, np.nan)      # only where the search has ended at a zero


if __name__ == "__main__":
    out = dict(linear={})
    for e in ("stress", "density", "closed"):
        z = [linear(n, e) for n in (236, 472, 1888)]; out["linear"][e] = [[float(abs(x)), float(np.degrees(np.angle(x)))] for x in z]; print("linear, ends %-8s: size and angle on 236, 472, 1888 cells: %s" % (e, "  ".join("%.4f %+.2f" % tuple(x) for x in out["linear"][e])), flush=True)
    out["free_waves"] = {}
    for e in ("stress", "closed"):
        L = []
        for r0, f0 in ((-0.9, 0.843), (-0.9, 0.6), (-0.8, 1.2), (-0.8, 1.6), (-0.8, 2.4), (-0.9, 3.2), (-1.0, 4.0), (-1.2, 5.2)):
            r = pole(236, e, r0, f0)
            if np.isfinite(r[0]) and not any(abs(r[0] - x[0]) + abs(r[1] - x[1]) < 1e-3 for x in L):
                L.append(r)
        L.sort(key=lambda x: -x[0]); out["free_waves"][e] = L; print("free odd waves at rest, ends %-7s 236 cells (rate per ps, THz; folded to 0 ... 1): %s" % (e, "  ".join("%.4f %.3f (%.3f)" % (a, b, abs((b + 1) % 2 - 1)) for a, b in L)), flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "card":
        import b_load as L
        import card3
        out["time"] = []
        for k in (1, 2):
            c, row, d, npp = Q.build("law_G_loaded", k); fast = [dict(electrode="SoR", THz=1, a=0.002), dict(electrode="SoL", THz=1, a=-0.002)]
            for law in "MG":
                for ends in ("wire", "closed"):
                    reads = [60.0, 80.0, 100.0]; job = M.Job(c, [dict(row(0.0), fast=fast)], law, nslots=1, npp=npp, dec=npp // 200, env="steady", reads=reads, tend=101.0); job = L.load(job) if ends == "wire" else job; r = card3.run(job, chunk=2 * npp); z = r["Y"][0] / 0.002 * (L.factor(c) if ends == "wire" else 1.0)
                    out["time"].append(dict(law=law, cells=c.N, ends=ends, reads=reads, size=np.abs(z).tolist(), angle_deg=np.degrees(np.angle(z)).tolist())); print("time stepping, law %s, %d cells, %-6s: size and angle at t = 60, 80, 100: %s" % (law, c.N, ends, "  ".join("%.4f %+.2f" % (abs(x), np.degrees(np.angle(x))) for x in z)), flush=True)
        out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "b_linload.json"), "w"), indent=1)
