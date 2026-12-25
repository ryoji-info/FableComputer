# -*- coding: utf-8 -*-
"""R4: the kinetic calculation of the physics check with the clock where Part VI has it (reference subagent, second part, 23 December 2026).

The solver is the function `kinetic` of physics/p1_bits_kin.py (copy in phys/), with one thing added: a potential U(x) of the top gate.
  g = shift of the Fermi surface + potential energy;  <shift> = M0;  potential energy = G M0 + U  (G = C_q/C)
  (1 + G) M0 + U = <g> ;   c dg/dx + kap g = kap (G M0 + U) + Gam M0 + 2 gee c M1
An electron that crosses the edge of a gate keeps g and its momentum along the edge, as before.
Feeds, solved together:
  'lead'      the lead swings, the gates rest (the physics check's feed); answer: density at the drain per density that the lead asks for at the source end
  'uniform'   the lead rests, the top gate asks for the same swing of the density at every point (Part VI): U = -(1 + G)/k in every stretch, k = channels ~ sqrt(n) F
  'voltage'   the lead rests, one gate voltage: U the same over both S stretches (C_t/C = 1/2) and 4/3 of it in the gap (2/3); size: a swing 1 at density 1 over an S gate
  'no b1'     as 'uniform', without the clock's force at the drain end of the gap
  'no b0'     as 'uniform', without the clock's force at the edge of the bit gate
The answers of the gate-fed cases are h - h_ref at the drain.
Beside it the simpler line with the same contacts, fed in the same ways: kind 1 = speeds of the model (Part I, Eq. 1), kind 2 = speeds for frequent collisions, with the temperature.
353 K, 1 THz.  The measured (zero-frequency) contact resistance of each bit is set to R1 n^(-a) by the share t of the electrons that go over, as in p1_bits_kin2.py.

usage: python kin_gate.py test | python kin_gate.py run"""
import contextlib
import io
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "phys"))
with contextlib.redirect_stdout(io.StringIO()):
    from p1_cell import mesh, XI, DM, P, CELL, VF, TAU, TEE
    from p4_noise import Line
    from p1_table import F_of
    from p1_kinetic import collocation, UNIT, G0
    import p1_bits_kin as OLD
    import p4_noise

LN, GB = [c[0] for c in CELL], [c[1] for c in CELL]
FEEDS = ("lead", "uniform", "voltage", "no b1", "no b0")
WL = 2 * math.pi * 1e9


def potentials(k, G, kS1, GS1):
    """U per region for every feed, and the swing of h_ref at the drain end"""
    u = [-(1 + g) / q for g, q in zip(G, k)]                                             # same swing of the density everywhere
    v = -(1 + GS1) / kS1
    U = {"lead": (0, 0, 0), "uniform": tuple(u), "voltage": (v, 4 / 3 * v, v), "no b1": (u[0], u[1], u[1]), "no b0": (u[1], u[1], u[2])}
    return U, {q: -U[q][2] * k[2] / (1 + G[2]) for q in U}


def kinetic(f, n1, t=1.0, T=0.0, tee=TEE, nth=20, grade=7, left="contact", feeds=FEEDS, const=None):
    """answers for all feeds.  const: a constant potential instead of the feeds (a test)"""
    w = 2 * math.pi * f
    n = [n1, 1.0, 1.0]
    F = [F_of(v, T) for v in n]
    k = np.array([math.sqrt(v) * q for v, q in zip(n, F)])
    G = np.array(GB) * k
    Uall, wL = potentials(k, G, F_of(1.0, T), GB[0] * F_of(1.0, T))
    if const is not None:
        feeds, Uall, wL = ("const",), {"const": (const,) * 3}, {"const": 0.0}
    U = np.array([Uall[q] for q in feeds], float).T                                      # [region, feed]
    lead = np.array([1.0 if q == "lead" else 0.0 for q in feeds])
    nf = len(feeds)
    gee, gam0 = 1 / (tee * w), 1 / (TAU * w)
    Gam = gee + gam0
    kap = Gam - 1j
    x, reg, el = [], [], []
    x0 = 0.0
    for i in range(3):
        ed = mesh(LN[i] * 1e-9 * w / VF, 0.6, grade)
        for a, b in zip(ed[:-1], ed[1:]):
            x.append(x0 + a + (b - a) * (XI + 1) / 2)
            reg.append(i)
            el.append(b - a)
        x0 += LN[i] * 1e-9 * w / VF
    reg = np.array(reg)
    ne = len(el)
    nx = ne * (P + 1)
    N = 2 * nx
    rn = np.repeat(reg, P + 1)
    M = np.zeros((N, N), complex)
    rhs = np.zeros((N, nf), complex)
    M[np.arange(nx), np.arange(nx)] = 1 + G[rn]
    M[nx + np.arange(nx), nx + np.arange(nx)] = 1
    rhs[:nx] -= U[rn]
    y, wy = np.polynomial.legendre.leggauss(nth)
    km = k.min()
    fam = []
    for j in range(nth):
        th, wt = (y[j] + 1) * math.pi / 4, wy[j] / 4
        ky = km * math.sin(th)
        c = np.sqrt(1 - (ky / k) ** 2)
        fam.append((0, ne, c, wt * km * math.cos(th) / (k * c)))
    dense = np.where(k > km * (1 + 1e-9))[0]
    if len(dense):
        i0, i1 = dense[0], dense[-1]
        e0, e1 = np.where(reg == i0)[0][0], np.where(reg == i1)[0][-1] + 1
        a = math.asin(km / k[i0])
        for j in range(nth):
            th = a + (math.pi / 2 - a) * (y[j] + 1) / 2
            fam.append((e0, e1, np.full(3, math.cos(th)), np.full(3, (math.pi / 2 - a) / 2 * wy[j] / math.pi)))
    for (e0, e1, c, wq) in fam:
        m = (e1 - e0) * (P + 1)
        off = e0 * (P + 1)
        A = np.zeros((2 * m, 2 * m), complex)
        B = np.zeros((2 * m, N + nf), complex)
        for e in range(e0, e1):
            i_ = reg[e]
            cc = c[i_]
            o = (e - e0) * (P + 1)
            for i in range(P + 1):
                r1, r2 = o + i, m + o + i
                gl = off + o + i
                if i == 0:
                    A[r1, r1] = 1
                    if e == e0:
                        if e == 0 and left == "contact":
                            A[r1, m + r1] = -(1 - t)
                            B[r1, N:] = t * lead
                        elif e == 0 and left == "odd":
                            A[r1, m + r1] = 1
                            B[r1, N:] = 2 * lead
                        else:
                            A[r1, m + r1] = -1
                    else:
                        A[r1, r1 - 1] = -1
                else:
                    A[r1, o:o + P + 1] += cc * DM[i] * 2 / el[e]
                    A[r1, r1] += kap
                    B[r1, gl] = kap * G[i_] + Gam
                    B[r1, nx + gl] = 2 * gee * cc
                    B[r1, N:] = kap * U[i_]
                if i == P:
                    A[r2, r2] = 1
                    if e == e1 - 1:
                        A[r2, r1] = -1
                    else:
                        A[r2, r2 + 1] = -1
                else:
                    A[r2, m + o:m + o + P + 1] += -cc * DM[i] * 2 / el[e]
                    A[r2, r2] += kap
                    B[r2, gl] = kap * G[i_] + Gam
                    B[r2, nx + gl] = -2 * gee * cc
                    B[r2, N:] = kap * U[i_]
        S = np.linalg.solve(A, B)
        gp, gm = S[:m], S[m:]
        rr = rn[off:off + m]
        wv, cv = wq[rr][:, None], c[rr][:, None]
        M[off:off + m] -= wv * (gp[:, :N] + gm[:, :N])
        rhs[off:off + m] += wv * (gp[:, N:] + gm[:, N:])
        M[nx + off:nx + off + m] -= wv * cv * (gp[:, :N] - gm[:, :N])
        rhs[nx + off:nx + off + m] += wv * cv * (gp[:, N:] - gm[:, N:])
    u = np.linalg.solve(M, rhs)
    end = k[2] * u[nx - 1]                                                               # density at the drain
    out = {}
    for j, q in enumerate(feeds):
        out[q] = complex(end[j] / (k[0] / (1 + G[0]))) if q == "lead" else complex(end[j] - wL[q])
    return out


def line(n1, R, T=0.0, kind=1, f=1e12):
    """the simpler line with the same feeds; potentials e_j in series at x = 0, b0, b1.  R in ohm um"""
    c = Line(n1)
    Fs = [1.0] * 3
    if kind == 2:
        n = [n1, 1.0, 1.0]
        Fs = [F_of(v, T) for v in n]
        c.s = [VF * math.sqrt((1 + GB[i] * math.sqrt(n[i]) * Fs[i]) / 2) for i in range(3)]
        c.l = [l / q for l, q in zip(c.l, Fs)]
    mK = [c.mK(i) for i in range(3)]
    one = Line(1.0)
    if kind == 2:
        one.s, one.l = [c.s[2]] * 3, [c.l[2]] * 3
    v = one.mK(0)
    asked = {"uniform": tuple(mK), "voltage": (v, 4 / 3 * v, v), "no b1": (mK[0], mK[1], mK[1]), "no b0": (mK[1], mK[1], mK[2])}
    M = [np.array(c.abcd(i, f, p4_noise.LEN[i])).reshape(2, 2) for i in range(3)]
    J1, J2 = M[0], M[0] @ M[1]
    A = J2 @ M[2]
    r = R * 1e-6
    VL = 1 / (A[0, 0] + r * A[1, 0])
    out = {"lead": complex(VL * mK[0] / mK[2])}
    for q, p in asked.items():
        e = p[0] + (J1[0, 0] + r * J1[1, 0]) * (p[1] - p[0]) + (J2[0, 0] + r * J2[1, 0]) * (p[2] - p[1])
        out[q] = complex((e * VL - p[2]) / mK[2])
    return out


def Rdc(t, n, T):
    k = math.sqrt(n) * F_of(n, T)
    r, q = collocation(TAU * WL, TEE * WL, G0 * k, trans=t, X=0.0126, nel=16)
    return ((1 + r) / (1 - r) * (1 + 1j / (TAU * WL)) / q * UNIT / k).real


def fm(v):
    return "%.5f%+.5fi" % (v.real, v.imag)


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "test":
        print("TEST 1  feed 'lead' of this copy against p1_bits_kin.kinetic (353 K): " + " ; ".join("n1 %.1f t %.2f: %.1e" % (n1, t, abs(kinetic(1e12, n1, t, 353.0)["lead"] / OLD.kinetic(1e12, n1, "contact", t, T=353.0) - 1)) for n1, t in ((0.8, 0.66), (1.4, 0.525))), flush=True)
        for n1 in (0.8, 1.4):
            F0 = F_of(n1, 353.0)
            k0 = math.sqrt(n1) * F0
            a, b = kinetic(1e12, n1, 0.6, 353.0, const=-1.0)["const"], kinetic(1e12, n1, 0.6, 353.0)["lead"] * k0 / (1 + GB[0] * k0)
            print("TEST 2  the same gate potential at every point must act like the lead: n1 %.1f: %s ; %s (distance %.1e)" % (n1, fm(a), fm(b), abs(a / b - 1)), flush=True)
        for n1 in (0.8, 1.4):
            a = [kinetic(1e12, n1, 0.6, 353.0, nth=q, grade=g) for q, g in ((12, 5), (20, 7), (28, 9))]
            print("TEST 3  finer grid, n1 %.1f: " % n1 + " | ".join("%s: %s" % (q, " / ".join(fm(v[q]) for v in a)) for q in FEEDS[:3]), flush=True)
        # hydrodynamic limit: collisions between electrons every 0.004 ps; mirrored cell (no contact) against the line with the speeds for frequent collisions
        old = p4_noise.tee, p4_noise.nu0
        p4_noise.tee, p4_noise.nu0 = 0.004e-12, VF ** 2 * 0.004e-12 / 4
        for n1 in (0.8, 1.4):
            a, b = kinetic(1e12, n1, 1.0, 0.0, tee=0.004e-12, grade=11, left="odd"), line(n1, 0.0, kind=2)
            print("TEST 4  very frequent collisions, no contact, n1 %.1f, kinetic against the line of kind 2: " % n1 + " | ".join("%s: %s ; %s (size %.3f)" % (q, fm(a[q]), fm(b[q]), abs(a[q] / b[q])) for q in FEEDS), flush=True)
        a = {n1: (kinetic(1e12, n1, 1.0, 0.0, tee=0.004e-12, grade=11), None) for n1 in (0.8, 1.4)}
        # contact in this limit: the extrapolated length 0.8183 m vF/(n e^2)
        b = {n1: line(n1, 0.8183 * UNIT / math.sqrt(n1), kind=2) for n1 in (0.8, 1.4)}
        for q in FEEDS:
            d = [abs(a[1.4][0][q] - a[0.8][0][q]), abs(b[1.4][q] - b[0.8][q])]
            print("TEST 5  the same with a perfect contact (0.8183 m vF/(n e^2)): %-8s bit 0 %s ; %s | bit 1 %s ; %s | D %.4f ; %.4f" % (q, fm(a[0.8][0][q]), fm(b[0.8][q]), fm(a[1.4][0][q]), fm(b[1.4][q]), *d), flush=True)
        p4_noise.tee, p4_noise.nu0 = old
        print("time %.0f s" % (time.time() - t0))
        sys.exit()
    T = 353.0
    out = dict(note="R4: kinetic cell and simpler line with the clock at the lead or through the top gate; meaning: kin_gate.py", T=T, rows=[])
    print("perfect contact at 353 K: %.1f / %.1f / %.1f ohm um under density 0.8 / 1 / 1.4" % tuple(Rdc(1.0, n, T) for n in (0.8, 1.0, 1.4)), flush=True)
    base = {}
    for R1, exps in ((65.0, (0.5,)), (80.0, (0.0, 0.26, 0.5)), (100.0, (0.0, 0.26, 0.5)), (114.1, (0.0, 0.26, 0.5)), (150.0, (0.0, 0.1, 0.2, 0.26, 0.3, 0.4, 0.5, 0.6)), (200.0, (0.0, 0.26, 0.5))):
        for a in exps:
            Rb = [R1 * n ** -a for n in (0.8, 1.4)]
            try:
                tb = [min(1.0, brentq(lambda t: Rdc(t, n, T) - R, 0.05, 1.02, xtol=1e-5)) for n, R in zip((0.8, 1.4), Rb)]
            except ValueError:
                print("R1 %g a %g: not reachable by any contact" % (R1, a), flush=True)
                continue
            K = [kinetic(1e12, n, t, T) for n, t in zip((0.8, 1.4), tb)]
            row = dict(R=R1, a=a, R_bit=Rb, open_share=tb, D={})
            for name, z in (("kinetic", K), ("line 1", [line(n, R) for n, R in zip((0.8, 1.4), Rb)]), ("line 2", [line(n, R, T, 2) for n, R in zip((0.8, 1.4), Rb)])):
                for q in FEEDS:
                    d = abs(z[1][q] - z[0][q])
                    row["D"]["%s|%s" % (name, q)] = d
                    if a == 0:
                        base[R1, name, q] = d
                    row.setdefault("sizes", {})["%s|%s" % (name, q)] = [abs(z[0][q]), abs(z[1][q]), float(np.degrees(np.angle(z[1][q] / z[0][q])))]
            row["ratio"] = {k: (v / base[(R1, *k.split("|"))] if (R1, *k.split("|")) in base else None) for k, v in row["D"].items()}
            out["rows"].append(row)
            json.dump(out, open(os.path.join(HERE, "kin_gate.json"), "w"), indent=1)
            print("R1 %5.1f a %.2f (%.1f / %.1f, open share %.3f / %.3f)" % (R1, a, *Rb, *tb))
            for q in FEEDS:
                print("     %-8s " % q + " | ".join("%s: %.3f %.3f %+5.1f deg D %.4f (%s)" % (nm, *row["sizes"]["%s|%s" % (nm, q)], row["D"]["%s|%s" % (nm, q)], "-" if row["ratio"]["%s|%s" % (nm, q)] is None else "%.2f" % row["ratio"]["%s|%s" % (nm, q)])
                                                    for nm in ("kinetic", "line 1", "line 2")), flush=True)
    print("time %.0f s" % (time.time() - t0))
