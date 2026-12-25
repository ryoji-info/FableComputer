# -*- coding: utf-8 -*-
"""What a metal contact is to a gated graphene plasmon at 1 THz: reflection of the wave from the linear Boltzmann equation.

Written from scratch for question P1 (it does not use the earlier kin.py).  Two independent methods:

  WH   exact Wiener-Hopf formula, for a sheet whose electrons lose momentum at the rate 1/tau and do not collide with each other;
  COL  direct solution for any collision times: discrete angles, high-order collocation on a graded mesh, and at the far end the
       condition "incoming wave plus r times the outgoing wave".

Units: speed v_F = 1, time 1/omega, length v_F/omega (159 nm at 1 THz).  Time factor exp(-i t), so an inductance has a NEGATIVE imaginary part.
  g(x, theta) = shift of the Fermi surface + potential energy of an electron (electrochemical shift)
  c dg/dx + kap g = (kap G + Gam) M0 + 2 gee c M1 ,   kap = Gam - i ,  Gam = gee + 1/tau ,  G = C_q/C (quantum over gate capacitance)
  M0 = <shift> = <g>/(1+G)  (density),  M1 = <cos g>  (current)
  contact at x = 0:  g(cos > 0) = (1 - t) g(-cos)      the metal stands at AC ground, a share t of the electrons goes over
Result: r = M0(outgoing)/M0(incoming), extrapolated to x = 0, and z = (1 + r)/(1 - r) = impedance of the contact over that of the wave.
The wave's own impedance, "potential" 2<cos^2 g> over current, is  Zw = (1 + i/tau)/q  in units of m v_F/(n e^2) = 72.817 ohm um.
"""
import math
import sys
import numpy as np

UNIT = 72.8172                    # m v_F / (n e^2) at 1e12 per cm^2, ohm um
G0 = 2.33562                      # C_q/C for two gates 5 nm away, eps 3.32, 1e12 per cm^2 (p2_ballistic.py)


# ---------------------------------------------------------------- wave of the sheet
def dispersion(q, tau, tee, G):
    gee = 1 / tee if tee else 0.0
    Gam = gee + 1 / tau
    kap = Gam - 1j
    a = kap * G + Gam
    I0 = 1 / np.sqrt(kap * kap + q * q)
    return (1 + G) - a * I0 - 2 * gee / q * (1 - kap * I0) / (1j * q)


def mode(tau, tee, G):
    q = (1 + 0.5j / tau) / ((1 + G) / math.sqrt(1 + 2 * G))
    for _ in range(200):
        f = dispersion(q, tau, tee, G)
        d = 1e-6
        q1 = q - f / ((dispersion(q + d, tau, tee, G) - dispersion(q - d, tau, tee, G)) / (2 * d))
        if abs(q1 - q) < 1e-14:
            return q1
        q = q1
    return q


def mode_g(q, c, sgn, tau, tee, G):
    """g(c) of the wave with M0 = 1 running in direction sgn"""
    gee = 1 / tee if tee else 0.0
    Gam = gee + 1 / tau
    kap = Gam - 1j
    k = sgn * q
    return (kap * G + Gam + 2 * gee * c / k) / (kap + 1j * k * c)


# ---------------------------------------------------------------- method WH (tee = infinity, t = 1)
def wiener_hopf(tau, G, w=1.0):
    """r at a perfect contact; w allows omega -> 0 (then kap = 1/tau - i w)"""
    kap = 1 / tau - 1j * w
    a = kap * G + 1 / tau
    b = a / (1 + G)
    q = np.sqrt(b * b - kap * kap)
    if q.imag < 0 or (q.imag == 0 and q.real < 0):
        q = -q
    # ln T+(q) = q/(pi i) Int_0^inf ln T(s)/(s^2 - q^2) ds along the ray s = u exp(-i alpha), T = G(s)(s^2+kap^2)/(s^2-q^2)
    al = 0.6
    ph = np.exp(-1j * al)
    x = np.linspace(-34, 34, 400001)                                 # u = exp(x)
    u = np.exp(x)
    s = u * ph
    T = (1 - b / np.sqrt(kap * kap + s * s)) * (s * s + kap * kap) / (s * s - q * q)
    L = np.log(np.abs(T)) + 1j * np.unwrap(np.angle(T))
    L -= 1j * 2 * np.pi * np.round(L[-1].imag / (2 * np.pi))
    I = np.trapezoid(L / (s * s - q * q) * s, x)
    lnT = q / (1j * np.pi) * I
    r = -2 * (1j * kap - q) / (1j * kap + q) * np.exp(2 * lnT)
    return r, q


# ---------------------------------------------------------------- method COL
def lobatto(p):
    x = np.cos(np.pi * np.arange(p, -1, -1) / p)                      # start from Chebyshev points
    P = np.zeros((p + 1, p + 1))
    for _ in range(100):
        P[:, 0], P[:, 1] = 1, x
        for k in range(2, p + 1):
            P[:, k] = ((2 * k - 1) * x * P[:, k - 1] - (k - 1) * P[:, k - 2]) / k
        dx = (x * P[:, p] - P[:, p - 1]) / ((p + 1) * P[:, p])
        x = x - dx
        if abs(dx).max() < 1e-15:
            break
    D = np.zeros((p + 1, p + 1))
    for i in range(p + 1):
        for j in range(p + 1):
            if i != j:
                D[i, j] = P[i, p] / P[j, p] / (x[i] - x[j])
    D[0, 0], D[p, p] = -p * (p + 1) / 4, p * (p + 1) / 4
    return x, D


def collocation(tau, tee, G, trans=1.0, X=6.0, nel=14, p=7, nth=20, ratio=0.5, profile=False, om=1.0):
    """trans: number or function of cos.  Returns r, q and, on request, the profile."""
    gee = 1 / tee if tee else 0.0
    Gam = gee + 1 / tau
    kap = Gam - 1j * om
    q = mode(tau, tee, G)
    y, wy = np.polynomial.legendre.leggauss(nth)
    th, wt = (y + 1) * np.pi / 4, wy * np.pi / 4
    c, wt = np.cos(th), wt / np.pi                                    # <f> = sum wt (f(c) + f(-c))
    edges = np.concatenate([[0.0], X * ratio ** np.arange(nel - 1, -1, -1)])
    # split the last, longest elements evenly
    e2 = [0.0]
    for a, b in zip(edges[:-1], edges[1:]):
        n = max(1, int(math.ceil((b - a) / 0.75)))
        e2 += list(a + (b - a) * np.arange(1, n + 1) / n)
    edges = np.array(e2)
    xi, D = lobatto(p)
    ne = len(edges) - 1
    x = np.concatenate([edges[e] + (edges[e + 1] - edges[e]) * (xi + 1) / 2 for e in range(ne)])
    nx = len(x)
    # eliminate the angles one by one: g_j = A_j S + b_j, S = (M0, M1) at the nodes
    aa = kap * G + Gam
    N = 2 * nx + 1                                                    # unknowns M0, M1, r
    M = np.zeros((N, N), complex)
    rhs = np.zeros(N, complex)
    M[np.arange(nx), np.arange(nx)] = 1 + G
    M[nx + np.arange(nx), nx + np.arange(nx)] = 1
    tr = trans(c) if callable(trans) else np.full(nth, float(trans))
    for j in range(nth):
        # unknowns of this angle: g+ (nx), g- (nx)
        L = np.zeros((2 * nx, 2 * nx), complex)
        R = np.zeros((2 * nx, N), complex)                            # right side: linear in (M0, M1, r)
        R0 = np.zeros(2 * nx, complex)
        for e in range(ne):
            h = edges[e + 1] - edges[e]
            o = e * (p + 1)
            for i in range(p + 1):
                # right movers: the first node of an element is given by the one before
                row = o + i
                if i == 0:
                    L[row, row] = 1
                    if e == 0:
                        L[row, nx + row] = -(1 - tr[j])
                    else:
                        L[row, row - 1] = -1
                else:
                    L[row, o:o + p + 1] += c[j] * D[i] * 2 / h
                    L[row, row] += kap
                    R[row, row] = aa
                    R[row, nx + row] = 2 * gee * c[j]
                row2 = nx + o + i
                if i == p:
                    L[row2, row2] = 1
                    if e == ne - 1:                                   # far end: incoming wave + r outgoing wave
                        R0[row2] = mode_g(q, -c[j], -1, tau, tee, G) * np.exp(-1j * q * X)
                        R[row2, N - 1] = mode_g(q, -c[j], +1, tau, tee, G) * np.exp(1j * q * X)
                    else:
                        L[row2, row2 + 1] = -1
                else:
                    L[row2, nx + o:nx + o + p + 1] += -c[j] * D[i] * 2 / h
                    L[row2, row2] += kap
                    R[row2, o + i] = aa
                    R[row2, nx + o + i] = -2 * gee * c[j]
        sol = np.linalg.solve(L, np.concatenate([R, R0[:, None]], 1))
        gp, gm = sol[:nx], sol[nx:]
        M[:nx] -= wt[j] * (gp[:, :N] + gm[:, :N])
        rhs[:nx] += wt[j] * (gp[:, N] + gm[:, N])
        M[nx:2 * nx] -= wt[j] * c[j] * (gp[:, :N] - gm[:, :N])
        rhs[nx:2 * nx] += wt[j] * c[j] * (gp[:, N] - gm[:, N])
    # closure for r: density at the far end = incoming + r outgoing
    M[N - 1, nx - 1] = 1
    M[N - 1, N - 1] = -np.exp(1j * q * X)
    rhs[N - 1] = np.exp(-1j * q * X)
    u = np.linalg.solve(M, rhs)
    r = u[-1]
    if not profile:
        return r, q
    return r, q, x, u[:nx], u[nx:2 * nx]


def report(name, r, q, tau, G, F=1.0, ohm_model=102.0):
    """F = <|E|>/E_F: all impedances of the sheet scale with 1/F when the temperature is above zero"""
    z = (1 + r) / (1 - r)
    Zw = (1 + 1j / tau) / q
    Za = z * Zw * UNIT / F
    # the same reflection in the fluid model of Part VI: wave impedance 102.0 (1 + i/tau)/(q_model s), q_model s = sqrt(1 + i/tau)
    Zm = z * ohm_model * np.sqrt(1 + 1j / tau)
    print("%-46s speed %.4f vF | r %.4f%+.4fi, |r|^2 %.3f | z %.4f%+.4fi | contact %.1f%+.1fi ohm um | in Part VI's model %.1f%+.1fi" % (
        name, (1 / q).real if False else 1 / q.real, r.real, r.imag, abs(r) ** 2, z.real, z.imag, Za.real, Za.imag, Zm.real, Zm.imag), flush=True)
    return z, Za, Zm


if __name__ == "__main__":
    w = 2 * math.pi
    tau, tee = 0.85 * w, 0.083009 * w
    print("tests")
    # 1. zero-frequency limit of WH: extrapolated length of the 2D Milne problem
    for ww in (1e-2, 1e-3, 1e-4):
        # sheet without gates' stiffness effect: at omega -> 0 the density follows diffusion; z Zw -> R
        r, q = wiener_hopf(1.0, G0, ww)
        z = (1 + r) / (1 - r)
        Zw = (ww + 1j) / q                                            # units m vF/(n e^2)
        print("  WH, omega tau = %.0e: contact / (m vF/n e^2) = %.5f%+.5fi   (2D Milne length 0.8183)" % (ww, (z * Zw).real, (z * Zw).imag))
    # 2. WH against COL where both apply
    for t_ps in (0.15, 0.3, 0.85):
        r1, q1 = wiener_hopf(t_ps * w, G0)
        r2, q2 = collocation(t_ps * w, None, G0, X=8.0 if t_ps < 0.8 else 24.0)
        print("  tau %.2f ps, no e-e collisions: r WH %.5f%+.5fi, COL %.5f%+.5fi, q %.5f%+.5fi / %.5f%+.5fi" % (t_ps, r1.real, r1.imag, r2.real, r2.imag, q1.real, q1.imag, q2.real, q2.imag), flush=True)
    # 3. weak-coupling limit: soft gate, fast wave: reflection loss -> 16/(3 pi) vF/s in first order; what comes out exactly?
    for G in (50.0, 200.0, 1000.0):
        r1, q1 = wiener_hopf(200.0 * w, G)
        s = 1 / q1.real
        print("  fast wave s = %.2f vF: loss 1-|r|^2 = %.4f = %.3f vF/s   (first order 16/(3 pi) = 1.698; 4 x 0.8183 = 3.273)" % (s, 1 - abs(r1) ** 2, (1 - abs(r1) ** 2) * s))
    print("\nconvergence of COL at Part VI's values (tau 0.85 ps, tee 0.083 ps, 1 THz)")
    for kw in (dict(X=4.0, nth=12, p=6), dict(X=6.0, nth=20, p=7), dict(X=6.0, nth=32, p=7), dict(X=8.0, nth=20, p=9, nel=18)):
        r, q = collocation(tau, tee, G0, **kw)
        report("  " + str(kw), r, q, tau, G0)
