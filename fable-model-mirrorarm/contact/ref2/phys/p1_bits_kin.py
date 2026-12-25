# -*- coding: utf-8 -*-
"""The wave for unequal bits from the kinetic equation: the cell with density 0.8 or 1.4 under the first S gate.  NOT one of the cell codes.

Small signal, no drift, no slot.  Same equation as p1_cell.py.  New here: a density step between two regions.  The step of a gate edge (5 to 10 nm)
is short against the free path between electron-electron collisions (83 nm) and is treated as smooth for the single electron: an electron keeps its
energy and its momentum along the edge, k_i sin(theta_i) = const, k_i ~ sqrt(n_i).  Electrons of the denser side that arrive too flat are reflected.
Ends of the source side:  'contact' with a share t that goes over, the same t for both bits;  'odd' = middle line of a mirrored cell (no contact).
Answer: density at the drain per density that the clock asks for at the source end (as T in p1_bits.py), D = |T_1 - T_0|.
"""
import contextlib
import io
import math
import os
import sys
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1_cell import mesh, XI, DM, P, CELL, VF, TAU, TEE, cell_kinetic, t_nom
with contextlib.redirect_stdout(io.StringIO()):
    from p4_noise import Line
    from p1_table import F_of
    from p1_kinetic import collocation, UNIT, G0

LN = [c[0] for c in CELL]
GB = [c[1] for c in CELL]


def kinetic(f, n1, left, t=1.0, T=0.0, tee=TEE, nth=20, grade=7, check=False):
    w = 2 * math.pi * f
    n = [n1, 1.0, 1.0]
    F = [F_of(v, T) for v in n]
    k = np.array([math.sqrt(v) * q for v, q in zip(n, F)])               # number of channels; density of states has the same factor
    G = np.array(GB) * k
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
    x = np.concatenate(x)
    nx = len(x)
    N = 2 * nx
    rn = np.repeat(reg, P + 1)
    M = np.zeros((N, N), complex)
    rhs = np.zeros(N, complex)
    M[np.arange(nx), np.arange(nx)] = 1 + G[rn]
    M[nx + np.arange(nx), nx + np.arange(nx)] = 1
    # families of paths: (first element, last element + 1, cos per region, weight per region)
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
        # only two levels of density occur: region 0 against regions 1 and 2 (these two have the same density)
        i0, i1 = dense[0], dense[-1]
        e0, e1 = np.where(reg == i0)[0][0], np.where(reg == i1)[0][-1] + 1
        a = math.asin(km / k[i0])
        for j in range(nth):
            th = a + (math.pi / 2 - a) * (y[j] + 1) / 2
            c = np.full(3, math.cos(th))
            fam.append((e0, e1, c, np.full(3, (math.pi / 2 - a) / 2 * wy[j] / math.pi)))
    wsum = np.zeros(3)
    for (e0, e1, c, wq) in fam:
        m = (e1 - e0) * (P + 1)
        off = e0 * (P + 1)
        A = np.zeros((2 * m, 2 * m), complex)
        B = np.zeros((2 * m, N + 1), complex)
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
                            B[r1, N] = t
                        elif e == 0 and left == "odd":
                            A[r1, m + r1] = 1
                            B[r1, N] = 2
                        else:
                            A[r1, m + r1] = -1
                    else:
                        A[r1, r1 - 1] = -1
                else:
                    A[r1, o:o + P + 1] += cc * DM[i] * 2 / el[e]
                    A[r1, r1] += kap
                    B[r1, gl] = kap * G[i_] + Gam
                    B[r1, nx + gl] = 2 * gee * cc
                if i == P:
                    A[r2, r2] = 1
                    if e == e1 - 1:
                        A[r2, r1] = -1                                   # drain end or total reflection at the step
                    else:
                        A[r2, r2 + 1] = -1
                else:
                    A[r2, m + o:m + o + P + 1] += -cc * DM[i] * 2 / el[e]
                    A[r2, r2] += kap
                    B[r2, gl] = kap * G[i_] + Gam
                    B[r2, nx + gl] = -2 * gee * cc
        S = np.linalg.solve(A, B)
        gp, gm = S[:m], S[m:]
        rr = rn[off:off + m]
        wv, cv = wq[rr][:, None], c[rr][:, None]
        M[off:off + m] -= wv * (gp[:, :N] + gm[:, :N])
        rhs[off:off + m] += (wv * (gp[:, N:] + gm[:, N:]))[:, 0]
        M[nx + off:nx + off + m] -= wv * cv * (gp[:, :N] - gm[:, :N])
        rhs[nx + off:nx + off + m] += (wv * cv * (gp[:, N:] - gm[:, N:]))[:, 0]
        for i in range(3):
            if e0 <= np.where(reg == i)[0][0] < e1:
                wsum[i] += 2 * wq[i]
    u = np.linalg.solve(M, rhs)
    m0, m1 = u[:nx], u[nx:]
    out = k[2] * m0[-1] / (k[0] / (1 + G[0]))                             # density at the drain / density that the lead asks for
    if check:
        b = np.where(rn == 1)[0][0]
        return out, wsum, k[0] * m1[b - 1], k[1] * m1[b], m1[-1], m0[0] * (1 + G[0]), k[0] * m1[0]
    return out


def fluid(n1, R, T=0.0, kind=1, f=1e12):
    """line 1: the model's speeds and masses (zero temperature); line 2: collision-dominated speeds with the Drude weight and stiffness at the temperature.
    R in ohm um at the source end; same normalization as above"""
    c = Line(n1)
    if kind == 2:
        n = [n1, 1.0, 1.0]
        F = [F_of(v, T) for v in n]
        c.s = [VF * math.sqrt((1 + GB[i] * math.sqrt(n[i]) * F[i]) / 2) for i in range(3)]
        c.l = [l / q for l, q in zip(c.l, F)]
    return c.transfer(f, R * 1e-6)[0] * c.mK(0) / c.mK(2)


if __name__ == "__main__":
    t0 = time.time()
    print("TESTS")
    for tr in (1.0, 0.552):
        a, b = kinetic(1e12, 1.0, "contact", tr), cell_kinetic(1e12, trans=tr)[0]
        print("  equal densities, t = %.3f: this solver %.5f%+.5fi ; p1_cell.py %.5f%+.5fi" % (tr, a.real, a.imag, b.real, b.imag))
    for n1 in (0.8, 1.4):
        o, ws, jl, jr, je, v0, j0 = kinetic(1e12, n1, "contact", 1.0, check=True)
        print("  n1 = %.1f: sum of the weights per region %.6f %.6f %.6f (must be 1) ; current left / right of the step %.6f ; current at the drain %.1e" % (n1, *ws, abs(jl / jr), abs(je)))
        c = [kinetic(1e12, n1, "contact", 1.0, nth=q, grade=g) for q, g in ((12, 5), (20, 7), (28, 9))]
        print("            convergence (12 angles, coarse / 20, normal / 28, fine): " + " / ".join("%.5f%+.5fi" % (v.real, v.imag) for v in c), flush=True)
    print("  hydrodynamic limit (tee 0.004 ps), no contact ('odd'): kinetic against the fluid line 2 with the same tee")
    import p4_noise
    old = p4_noise.tee, p4_noise.nu0
    p4_noise.tee, p4_noise.nu0 = 0.004e-12, VF ** 2 * 0.004e-12 / 4
    for n1 in (0.8, 1.0, 1.4):
        a, b = kinetic(1e12, n1, "odd", tee=0.004e-12, grade=11), fluid(n1, 0.0, kind=2)
        print("     n1 = %.1f: %.3f%+.3fi ; %.3f%+.3fi ; size ratio %.3f" % (n1, a.real, a.imag, b.real, b.imag, abs(a / b)))
    p4_noise.tee, p4_noise.nu0 = old
    print("  (time so far %.0f s)" % (time.time() - t0), flush=True)

    # what a density step alone costs: extra resistance at the source end that brings the fluid line 2 to the kinetic answer of the mirrored cell
    for T in (0.0, 353.0):
        print("\nT = %.0f K, 1 THz.  Sizes of the answers for bit 0 and bit 1, angle between them, D" % T)
        ideal = {}
        for name, left, tr in (("no contact (mirrored cell)", "odd", 1.0), ("perfect contact", "contact", 1.0), ("contact, t = 0.728", "contact", t_nom(100.0)),
                               ("contact, t = 0.552", "contact", t_nom(150.0)), ("contact, t = 0.445", "contact", t_nom(200.0))):
            K = [kinetic(1e12, n1, left, tr, T=T) for n1 in (0.8, 1.4)]
            if left == "odd":
                Rb = (0.0, 0.0, 0.0)
            else:
                wl = 2 * math.pi * 1e9
                Rb = []
                for v in (1.0, 0.8, 1.4):
                    Fv = F_of(v, T)
                    kv = math.sqrt(v) * Fv
                    rlo, qlo = collocation(TAU * wl, TEE * wl, G0 * kv, trans=tr, X=0.0126, nel=16)
                    Rb.append(((1 + rlo) / (1 - rlo) * (1 + 1j / (TAU * wl)) / qlo * UNIT / kv).real)
            rows = [("kinetic", K)]
            for kind in (1, 2):
                rows.append(("fluid line %d, same R" % kind, [fluid(n1, Rb[0], T, kind) for n1 in (0.8, 1.4)]))
                if left != "odd":
                    rows.append(("fluid line %d, R of each bit" % kind, [fluid(n1, Rb[1 + i], T, kind) for i, n1 in enumerate((0.8, 1.4))]))
            print("  %s: zero-frequency R at density 1 / 0.8 / 1.4 = %.1f / %.1f / %.1f ohm um" % (name, *Rb))
            for nm, (a, b) in rows:
                d = abs(b - a)
                if left == "odd":
                    ideal[nm.split(",")[0]] = d
                print("      %-30s %.3f  %.3f   %5.1f deg   D %.4f   = %5.1f %% of the same description without a contact;  D kinetic / D here %.2f" % (
                    nm, abs(a), abs(b), abs(math.degrees(np.angle(b / a))), d, 100 * d / ideal[nm.split(",")[0]], abs(K[1] - K[0]) / d), flush=True)
    print("\nD of the mirrored cell in the kinetic picture against the frequency (353 K): " + ", ".join("%.2f THz: %.2f" % (f / 1e12, abs(kinetic(f, 1.4, "odd", T=353.0) - kinetic(f, 0.8, "odd", T=353.0))) for f in (0.80e12, 0.85e12, 0.90e12, 0.95e12, 1.0e12, 1.05e12, 1.1e12)))
    print("D of the cell with a perfect contact (353 K):                                   " + ", ".join("%.2f THz: %.3f" % (f / 1e12, abs(kinetic(f, 1.4, "contact", T=353.0) - kinetic(f, 0.8, "contact", T=353.0))) for f in (0.80e12, 0.85e12, 0.90e12, 0.95e12, 1.0e12, 1.05e12, 1.1e12)))
    print("time %.0f s" % (time.time() - t0))
