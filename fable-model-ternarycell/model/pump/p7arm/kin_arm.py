# COPY of part7\model3\physics\kin_arm.py (Part VII's kinetic program), made 2026-12-27 for lane pump; nothing changed except this line.
# -*- coding: utf-8 -*-
"""Linear Boltzmann equation of the electrons in a mirrored arm (or a quarter cell), for question P1.  Own program, 23 December 2026.

Same equation and meaning as contact\\physics\\p1_bits_kin.py (which knows two densities only); written new so that
  - every stretch may have its own density (any level on any S gate), and the inner stretch may be cut at the end of a side contact;
  - the frequency may be complex, so that a resonance is found as a pole;
  - a side contact is an exchange of electrons with a lead at rest, at the rate gam_c(x): an electron that leaves takes its momentum with it, one that
    enters has none on average.

Units: nm, ps, v_F = 1000 nm/ps.  Time factor exp(-i w t).
  nu(x, theta)  shift of the Fermi surface (in units of E_F/2 at 1e12 per cm^2, so that density/n0 = k M0, k = sqrt(n) F(n, T))
  Phi = G M0 + U : potential energy (own field of the charge between the gates, G = C_q/C; U = field of the driven gates)
  g = nu + Phi :  v c dg/dx + (kap + gam_c) g = kap Phi + Gam M0 + 2 gee c M1 ,   Gam = gee + 1/tau ,  kap = Gam - i w ,  M0 = <nu>, M1 = <c nu>
At an edge between two densities an electron keeps g and its momentum along the edge (k_y); if the next stretch has no room for this k_y it is reflected.
Ends:  x = 0  'odd' g+ = - g-  |  'even' g+ = g-  |  ('contact', t): g+ = (1 - t) g- + t lead ;   x = L  'mirror' g- = g+  or 'diffuse'.
"""
import math
import os
import sys

import numpy as np

E, KB, HBAR, EPS0 = 1.602176634e-19, 1.380649e-23, 1.054571817e-34, 8.8541878128e-12
VF = 1000.0                                                             # nm/ps
TAU, TEE = 0.85, 0.083009                                               # ps
G_S, G_G = 2.33562, 3.1146                                              # C_q/C at density 1 (T = 0): over an S stretch, over the gap (values of contact\physics)
P = 7


def lobatto(p):
    x = np.cos(np.pi * np.arange(p, -1, -1) / p)
    V = np.zeros((p + 1, p + 1))
    for _ in range(100):
        V[:, 0], V[:, 1] = 1, x
        for k in range(2, p + 1):
            V[:, k] = ((2 * k - 1) * x * V[:, k - 1] - (k - 1) * V[:, k - 2]) / k
        d = (x * V[:, p] - V[:, p - 1]) / ((p + 1) * V[:, p])
        x = x - d
        if abs(d).max() < 1e-15:
            break
    D = np.zeros((p + 1, p + 1))
    for i in range(p + 1):
        for j in range(p + 1):
            if i != j:
                D[i, j] = V[i, p] / V[j, p] / (x[i] - x[j])
    D[0, 0], D[p, p] = -p * (p + 1) / 4, p * (p + 1) / 4
    return x, D


XI, DM = lobatto(P)


def mu_of(n, T):
    """chemical potential over E_F(n) of graphene at net density n (1e12 per cm^2), temperature T"""
    from scipy.integrate import quad
    from scipy.optimize import brentq
    EF = HBAR * 1e6 * math.sqrt(math.pi * n * 1e16)
    b = KB * T / EF

    def net(m):
        f = lambda x: x / (1 + math.exp(min(700.0, x - m / b))) - x / (1 + math.exp(min(700.0, x + m / b)))
        return 2 * b * b * quad(f, 0, 60 + abs(m / b), limit=400)[0] - 1
    return brentq(net, 0.0, 1.5, xtol=1e-12)


_F = {}


def F_of(n, T):
    """<|E|>/E_F: density of states and number of channels against zero temperature"""
    if T == 0:
        return 1.0
    if (n, T) not in _F:
        EF = HBAR * 1e6 * math.sqrt(math.pi * n * 1e16)
        b = KB * T / EF
        x = mu_of(n, T) / (2 * b)
        _F[n, T] = 2 * b * (abs(x) + math.log1p(math.exp(-2 * abs(x))))
    return _F[n, T]


def mesh(L, hmax, grade):
    half = L / 2
    ed = [0.0] + list(half * 0.45 ** np.arange(grade - 1, -1, -1))
    out = [0.0]
    for a, b in zip(ed[:-1], ed[1:]):
        n = max(1, int(math.ceil((b - a) / hmax)))
        out += list(a + (b - a) * np.arange(1, n + 1) / n)
    out = np.array(out)
    return np.concatenate([out, L - out[-2::-1]])


def arm(lengths, si, so, lc=0.0, Rc=150.0, W=686.0, T=353.0, scale=1.0, exchange=1.0):
    """regions of the right half of a mirrored arm.  lengths: inner S, gap, outer S (nm); si, so: levels; lc: length of the side contact (nm, whole arm)
    exchange rate gam_c = 2/(Rc W e^2 D): with density of states D, so that the conductance is that of the plan's shunt, 2 lc/Rc for the whole arm"""
    a, g, o = [v * scale for v in lengths]
    out = []
    n1, n2 = 1 + si, 1 + so
    kF = math.sqrt(math.pi * 1e16)
    D1 = 2 * kF / (math.pi * HBAR * 1e6)                                # states per J and m^2 at density 1, T = 0
    if lc > 0:
        h = min(lc * scale / 2, a - 1e-6)
        gc = 2 / (Rc * 1e-6 * W * 1e-9 * E * E * D1 * math.sqrt(n1) * F_of(n1, T)) * 1e-12 * exchange      # 1/ps
        out.append(dict(L=h, n=n1, GB=G_S, top=1.0, si=1.0, so=0.0, gc=gc))
        out.append(dict(L=a - h, n=n1, GB=G_S, top=1.0, si=1.0, so=0.0, gc=0.0))
    else:
        out.append(dict(L=a, n=n1, GB=G_S, top=1.0, si=1.0, so=0.0, gc=0.0))
    out.append(dict(L=g, n=1.0, GB=G_G, top=4 / 3, si=0.0, so=0.0, gc=0.0))
    out.append(dict(L=o, n=n2, GB=G_S, top=1.0, si=0.0, so=1.0, gc=0.0))
    return out


def solve(regs, f, left="odd", right="mirror", T=353.0, tau=TAU, tee=TEE, nth=16, grade=6, hmax=95.0, drives=("V",), full=False, extra=None, iso=False):
    """f in THz (may be complex).  drives: 'V' top gate, one voltage (form V); 'P' the same swing of the density everywhere; 'Si', 'So' voltages on the S gates;
    'lead' (only with a contact at x = 0).  Every drive has size 1: a swing 1 of the density asked for over an S stretch at density 1.
    extra: list of additional momentum loss rates per region (1/ps, may be complex; the density is kept).
    iso: the side contact takes density only (rate gam_c on M0 + Phi); the momentum it takes is then given by extra.
    Returns for each drive the answer h(L) - h_ref(L) [density in units of n0], and with full=True the profiles."""
    w = 2 * math.pi * f
    nr = len(regs)
    n = np.array([r["n"] for r in regs])
    F = np.array([F_of(float(v), T) for v in n])
    k = np.sqrt(n) * F
    G = np.array([r["GB"] for r in regs]) * k
    k1 = F_of(1.0, T)
    u1 = -(1 + G_S * k1) / k1                                            # potential energy that asks for a swing 1 over an S stretch at density 1
    gee = 1 / tee if tee else 0.0
    Gam0 = gee + 1 / tau
    xt = np.zeros(nr, complex) if extra is None else np.asarray(extra, complex)
    U = []
    for d in drives:
        if d == "V":
            U.append([u1 * r["top"] for r in regs])
        elif d == "P":
            U.append([-(1 + g) / q for g, q in zip(G, k)])
        elif d in ("Si", "So"):
            U.append([u1 * r[d.lower()] for r in regs])
        else:
            U.append([0.0] * nr)
    U = np.array(U).T.reshape(nr, len(drives))
    lead = np.array([1.0 if d == "lead" else 0.0 for d in drives])
    nd = len(drives)
    # mesh
    x, reg, el, x0 = [], [], [], 0.0
    for i, r in enumerate(regs):
        ed = mesh(r["L"], hmax, grade)
        for a, b in zip(ed[:-1], ed[1:]):
            x.append(x0 + a + (b - a) * (XI + 1) / 2)
            reg.append(i)
            el.append(b - a)
        x0 += r["L"]
    reg, el = np.array(reg), np.array(el)
    ne, Q = len(el), P + 1
    x = np.concatenate(x)
    nx = ne * Q
    rn = np.repeat(reg, Q)
    gc = np.array([r["gc"] for r in regs])
    Gam = Gam0 + xt
    kap = Gam - 1j * w                                                   # per region
    aa = kap * G + Gam                                                   # source from M0
    kU = kap.copy()
    if iso:
        aa = aa - gc * (1 + G)
        kU = kU - gc
    M = np.zeros((2 * nx, 2 * nx), complex)
    rhs = np.zeros((2 * nx, nd), complex)
    M[np.arange(nx), np.arange(nx)] = 1 + G[rn]
    M[nx + np.arange(nx), nx + np.arange(nx)] = 1
    rhs[:nx] -= U[rn]
    # k_y intervals between the distinct k; per interval the runs of allowed stretches
    ks = sorted(set(np.round(k, 12)))
    y, wy = np.polynomial.legendre.leggauss(nth)
    lo = 0.0
    fams = []
    for hi in ks:
        ta = math.asin(lo / hi) if lo > 0 else 0.0
        ok = k > lo + 1e-9
        runs, s = [], None
        for i in range(nr + 1):
            if i < nr and ok[i]:
                s = i if s is None else s
            elif s is not None:
                runs.append((s, i))
                s = None
        for j in range(nth):
            th = ta + (math.pi / 2 - ta) * (y[j] + 1) / 2
            ky = hi * math.sin(th)
            dk = hi * math.cos(th) * (math.pi / 2 - ta) / 2 * wy[j]
            c = np.where(ok, np.sqrt(np.maximum(1 - (ky / k) ** 2, 1e-300)), 1.0)
            if True:
                same = np.abs(k - hi) < 1e-9
                c = np.where(same, math.cos(th), c)
            wt = np.where(ok, dk / (math.pi * k * c), 0.0)
            for r0, r1 in runs:
                fams.append((r0, r1, c, wt))
        lo = hi
    wsum = np.zeros(nr)
    I = np.eye(Q)
    for r0, r1, c, wt in fams:
        wsum[r0:r1] += 2 * wt[r0:r1]
        es = np.where((reg >= r0) & (reg < r1))[0]
        e0, m = es[0], len(es) * Q
        off = e0 * Q
        rr = reg[es]
        cc, kk = c[rr] * VF, (kap if iso else kap + gc)[rr]
        A = (cc * 2 / el[es])[:, None, None] * DM[None] + kk[:, None, None] * I[None]
        A[:, 0, :] = 0
        A[:, 0, 0] = 1
        B = np.linalg.inv(A)                                             # right movers: g = B [g_in, s_1 .. s_P]
        # left movers: mirror image of the element (nodes reversed)
        Rp = np.zeros((m, m), complex)
        Rm = np.zeros((m, m), complex)
        pp, pm = np.zeros(m, complex), np.zeros(m, complex)
        fl = np.zeros(m, complex)
        tr = 1.0 + 0j
        for q in range(len(es)):
            o = q * Q
            b = B[q]
            Rp[o:o + Q] = np.outer(b[:, 0], fl)
            Rp[o:o + Q, o + 1:o + Q] += b[:, 1:]
            pp[o:o + Q] = b[:, 0] * tr
            fl = b[P, 0] * fl
            fl[o + 1:o + Q] += b[P, 1:]
            tr = tr * b[P, 0]
        rho_p, tau_p = fl, tr
        fl = np.zeros(m, complex)
        tr = 1.0 + 0j
        for q in range(len(es) - 1, -1, -1):
            o = q * Q
            b = B[q][::-1, ::-1]                                          # node i of the left mover = node P-i; column P is the inflow
            Rm[o:o + Q] = np.outer(b[:, P], fl)
            Rm[o:o + Q, o:o + P] += b[:, :P]
            pm[o:o + Q] = b[:, P] * tr
            fl = b[0, P] * fl
            fl[o:o + P] += b[0, :P]
            tr = tr * b[0, P]
        rho_m, tau_m = fl, tr
        # ends
        sg, ld = 1.0, 0.0
        if r0 == 0:
            if left == "odd":
                sg = -1.0
            elif left == "even":
                sg = 1.0
            else:
                sg, ld = 1 - left[1], left[1]
        se = 1.0                                                          # x = L: mirror
        den = 1 - sg * se * tau_p * tau_m
        # g+(0) = sg g-(0) + ld lead ;  g-(L) = se g+(L)
        # g-(0) = rho_m s- + tau_m g-(L) ;  g+(L) = rho_p s+ + tau_p g+(0)
        # g+(0) = [sg rho_m s- + sg se tau_m rho_p s+ + ld lead]/den ;  g-(L) = se (rho_p s+ + tau_p g+(0))
        a1 = sg * se * tau_m * rho_p / den                                # g+(0) from s+
        a2 = sg * rho_m / den                                             # g+(0) from s-
        b1 = se * (rho_p + tau_p * a1)                                    # g-(L) from s+
        b2 = se * tau_p * a2
        gpp = Rp + np.outer(pp, a1)                                       # g+ from s+
        gpm = np.outer(pp, a2)
        gmp = np.outer(pm, b1)
        gmm = Rm + np.outer(pm, b2)
        rl = rn[off:off + m]
        s0 = aa[rl]
        s1 = 2 * gee * c[rl]
        sU = kU[rl][:, None] * U[rl]
        w0 = wt[rl][:, None]
        w1 = (wt * c)[rl][:, None]
        S0, S1 = (gpp + gmp), (gpm + gmm)
        D0, D1_ = (gpp - gmp), (gpm - gmm)
        sl = slice(off, off + m)
        sl1 = slice(nx + off, nx + off + m)
        M[sl, sl] -= w0 * (S0 + S1) * s0[None]
        M[sl, sl1] -= w0 * (S0 - S1) * s1[None]
        rhs[sl] += w0 * ((S0 + S1) @ sU)
        M[sl1, sl] -= w1 * (D0 + D1_) * s0[None]
        M[sl1, sl1] -= w1 * (D0 - D1_) * s1[None]
        rhs[sl1] += w1 * ((D0 + D1_) @ sU)
        if ld:
            g0 = ld * lead / den
            vp, vm = np.outer(pp, g0), np.outer(pm, se * tau_p * g0)
            rhs[sl] += w0 * (vp + vm)
            rhs[sl1] += w1 * (vp - vm)
    u = np.linalg.solve(M, rhs)
    m0, m1 = u[:nx], u[nx:]
    ref = -U * (k / (1 + G))[:, None]                                    # density asked for, per region and drive
    out = k[-1] * m0[-1] - ref[-1]
    if not full:
        return out
    return out, dict(x=x, reg=rn, h=k[rn][:, None] * m0, q=k[rn][:, None] * m1, ref=ref, wsum=wsum, k=k, G=G, g0=m0 * (1 + G[rn])[:, None] + U[rn])


def pole(fun, z0, dz=0.01, n=30, tol=1e-6):
    """Muller's method on 1/fun: complex frequency (THz) of a resonance near z0"""
    zs = [z0 - dz, z0 + dz * 0.7j, z0]
    fs = [1 / fun(z) for z in zs]
    for _ in range(n):
        z2, z1, z = zs[-3:]
        f2, f1, f0 = fs[-3:]
        h1, h0 = z1 - z2, z - z1
        d1, d0 = (f1 - f2) / h1, (f0 - f1) / h0
        a = (d0 - d1) / (h0 + h1)
        b = a * h0 + d0
        s = np.sqrt(b * b - 4 * a * f0 + 0j)
        dd = b + s if abs(b + s) > abs(b - s) else b - s
        zn = z - 2 * f0 / dd
        zs.append(zn)
        fs.append(1 / fun(zn))
        if abs(zn - z) < tol:
            break
    return zs[-1]


if __name__ == "__main__":
    import time
    t0 = time.time()
    MAIN = (136.056, 85.290, 136.056)
    print("T1  main lengths, bit under the inner S gate only, against the stored output p1_bits_kin.out ('no contact (mirrored cell)', feed of the lead = form P)")
    known = {(0.0, -0.2): 3.501, (0.0, 0.4): 4.655, (353.0, -0.2): 2.927, (353.0, 0.4): 4.143}
    for T in (0.0, 353.0):
        a = []
        for s in (-0.2, 0.4):
            r = arm(MAIN, s, 0.0, T=T)
            v, pr = solve(r, 1.0, "odd", T=T, drives=("P",), full=True)
            # the earlier number is the density at the end itself per density that the lead asks for under the inner gate, with the lead swinging: h/href + 1
            k, G = pr["k"], pr["G"]
            a.append(v[0])
            print("   T %3.0f level %+.1f: h - h_ref = %.4f%+.4fi, size %.4f ; weights %s ; stored size %.3f   %.1f s" % (T, s, v[0].real, v[0].imag, abs(v[0]), np.array2string(pr["wsum"], precision=9), known[T, s], time.time() - t0), flush=True)
