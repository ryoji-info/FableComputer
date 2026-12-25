# -*- coding: utf-8 -*-
"""Linear fluid line of a mirrored arm with abrupt gate edges, in the variables of kin_arm.py (same regions, same drives, same answer).  Own program, 23 December 2026.

kind 'model'  the plan's fluid: wave speed of Part I's Eq. (1), s = v_F (1 + g)/sqrt(1 + 2 g), zero-temperature mass, friction 0.85 ps, viscosity v_F^2 tee/4 with memory tee
kind 'hydro'  the fluid that the kinetic equation becomes for very frequent collisions: s^2 = v_F^2 (1 + G)/2, density of states at the temperature T, friction also on the stress
Per region:  v M1' = B g0 - C ,  B = i w/(1+G) - gam_c ,  C = i w U/(1+G) ;   V = g0 + S ,  S = <nu cos 2 theta> = - v M1'/(2 Gs) ;   V' = - (2/v) z M1 ,  z = 1/tau + extra - i w
(corrected 21:45: the first version had V = g0 + 2 S, twice the viscosity).  mom=True: electrons that leave through the side contact take their momentum with them (rate gam_c added to z and Gs), as in the
kinetic equation; mom=False: the plan's shunt, which takes no momentum.
V and k M1 are continuous at the joints.  Odd wave: V(0) = 0; even wave: M1(0) = 0; closed end: M1(L) = 0.  Answer: k g0(L)/(1 + G) = h(L) - h_ref(L)."""
import math

import numpy as np

from kin_arm import E, F_of, G_G, G_S, HBAR, TAU, TEE, VF, arm


def consts(regs, T, kind):
    n = np.array([r["n"] for r in regs])
    GB = np.array([r["GB"] for r in regs])
    if kind == "hydro":
        k = np.sqrt(n) * np.array([F_of(float(v), T) for v in n])
        G = GB * k
        k1 = F_of(1.0, T)
        return k, G, -(1 + G_S * k1) / k1
    k = np.sqrt(n)
    g = GB * k
    G = 2 * (1 + g) ** 2 / (1 + 2 * g) - 1                               # effective 1 + G = 2 s^2/v_F^2
    return k, G, -2 * (1 + G_S) ** 2 / (1 + 2 * G_S)


def solve(regs, f, left="odd", T=353.0, kind="model", tau=TAU, tee=TEE, drives=("V",), extra=None, full=False, mom=False):
    w = 2 * math.pi * f
    k, G, u1 = consts(regs, T, kind)
    nr = len(regs)
    xt = np.zeros(nr, complex) if extra is None else np.asarray(extra, complex)
    if kind == "hydro":
        gc = np.array([r["gc"] for r in regs])
    else:                                                                # the plan's shunt uses the same conductance; density of states of the model: T = 0
        gc = np.array([r["gc"] * F_of(r["n"], T) for r in regs])
    out, prof = [], []
    for d in drives:
        U = np.array([u1 * r["top"] if d == "V" else -(1 + G[i]) / k[i] if d == "P" else u1 * r[d.lower()] for i, r in enumerate(regs)])
        # state (V, I = k M1); linear in the unknown at x = 0: columns [unknown, constant]
        V, I = (np.array([0.0, 0.0], complex), np.array([1.0, 0.0], complex)) if left == "odd" else (np.array([1.0, 0.0], complex), np.array([0.0, 0.0], complex))
        keep = []
        for i, r in enumerate(regs):
            pm = gc[i] if mom else 0.0
            z = 1 / tau + xt[i] + pm - 1j * w
            Gs = 2 * (1 / tee - 1j * w + (1 / tau + xt[i] + pm if kind == "hydro" else 0))      # factor 2: V = g0 - v M1'/(2 rate)
            B = 1j * w / (1 + G[i]) - gc[i]
            C = 1j * w * U[i] / (1 + G[i])
            beta = B / (1 - B / Gs)
            a, b = 2 * z / VF, beta / VF
            g = np.sqrt(-a * b)
            sh = np.array([0.0, C / B])
            Vs, M1 = V - sh, I / k[i]
            keep.append((Vs, M1, a, b, g, sh, B, C, Gs))
            L = r["L"]
            V = Vs * np.cosh(g * L) - a / g * M1 * np.sinh(g * L) + sh
            I = k[i] * (M1 * np.cosh(g * L) + b / g * Vs * np.sinh(g * L))
        c = -I[1] / I[0]                                                 # M1(L) = 0
        VL = V[0] * c + V[1]
        B, C, Gs = keep[-1][6:]
        g0 = (VL - C / Gs) / (1 - B / Gs)
        out.append(k[-1] * g0 / (1 + G[-1]))
        if full:
            pr = []
            for i, (Vs, M1, a, b, g, sh, B, C, Gs) in enumerate(keep):
                xx = np.linspace(0, regs[i]["L"], 60)
                v = (Vs[0] * c + Vs[1]) * np.cosh(g * xx) - a / g * (M1[0] * c + M1[1]) * np.sinh(g * xx) + C / B
                m = (M1[0] * c + M1[1]) * np.cosh(g * xx) + b / g * (Vs[0] * c + Vs[1]) * np.sinh(g * xx)
                g0x = (v - C / Gs) / (1 - B / Gs)
                pr.append((xx + sum(r["L"] for r in regs[:i]), k[i] * (g0x - U[i]) / (1 + G[i]), k[i] * m))
            prof.append(pr)
    return (np.array(out), prof) if full else np.array(out)


def speeds(regs, T, kind):
    k, G, u1 = consts(regs, T, kind)
    return np.sqrt((1 + G) / 2)
