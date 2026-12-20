# -*- coding: utf-8 -*-
"""Orchestrator's own check for Part VI, round 1 (not one of the two study codes).

A linear, frequency-domain (transfer-matrix) form of the model of BRIEF3, Section 4:
piecewise-uniform stretches, drift current J, friction 1/tau, and the viscous loss
taken as an added damping nu_eff k0^2 (first order; the two study codes carry the
viscous stress in full).  Source: density clamp (drive).  Drain: current clamp.

Per stretch (rest density hs, stiffness K, drift u0 = J/hs, c^2 = K hs), waves
exp(i k x - i w t) obey
    W (W + i g) = c^2 k^2,   W = w - u0 k,   g = 1/tau + nu_c k0^2
with dq = (w/k) dh.  Across a step: dq continuous and  u0 du + K dh  continuous
(the momentum equation divided by h), du = (dq - u0 dh)/hs.

Units: the model units of Part V (speed 2.3312e6 m/s, length 576.62 nm, time 0.24735 ps).
"""
import cmath
import json
import math
import sys

import numpy as np

F0 = 0.247350
W0 = 2 * math.pi * F0
TAU = 3.4359
NU0 = 0.01544
TAU_EE = 0.3356
LU_NM = 576.62            # length unit, nm
SU = 2.3312e6             # speed unit, m/s
VF = 1.0e6 / SU           # Fermi velocity in speed units (0.429)

# Eq. (1) of Part I: s = v_F (1+g)/sqrt(1+2g), g = 2 e^2 k_F d / (pi eps0 eps_z hbar v_F)
E = 1.602176634e-19
EPS0 = 8.8541878128e-12
HBAR = 1.054571817e-34
EPSZ = 3.32
N0 = 1.0e16               # rest density, m^-2


def speed_eq1(d_eff_nm, hs=1.0):
    """Plasmon speed in speed units for an effective gate distance (parallel plates in parallel)."""
    kf = math.sqrt(math.pi * N0 * hs)
    g = 2 * E * E * kf * d_eff_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * 1.0e6)
    return (1.0e6 * (1 + g) / math.sqrt(1 + 2 * g)) / SU


def par(*d):
    return 1.0 / sum(1.0 / x for x in d)


def stiffness(d_eff_nm, hs=1.0):
    """K of a stretch with rest density hs, so that sqrt(K hs) is the Eq. (1) speed at that density."""
    return speed_eq1(d_eff_nm, hs) ** 2 / hs


def cell_g0(sig1=0.0, sig2=0.0, stack=(2.0, 2.0, 2.0), lens_nm=(109.967, 68.936, 109.967)):
    """Stretches (length, K, hs) of the dual-stacked cell: S stretch, gap, S stretch."""
    dt, ds, db = stack
    d_s = par(dt, ds)                 # top gate and S gate
    d_g = par(dt, ds + db)            # top gate and back gate
    out = []
    for ln, d, sg in ((lens_nm[0], d_s, sig1), (lens_nm[1], d_g, 0.0), (lens_nm[2], d_s, sig2)):
        hs = 1.0 + sg
        out.append((ln / LU_NM, stiffness(d, hs), hs))
    return out


def cell_gi():
    return [(1.0, 1.0, 1.0)]


def modes(w, J, K, hs, visc, tau=TAU):
    u0 = J / hs
    c2 = K * hs
    g = 1.0 / tau
    if visc:
        k0 = (w.real if isinstance(w, complex) else w) / math.sqrt(c2)
        nu_c = NU0 / (1 - 1j * w * TAU_EE)
        g = g + nu_c * k0 * k0
    a = u0 * u0 - c2
    b = -u0 * (2 * w + 1j * g)
    c = w * (w + 1j * g)
    disc = cmath.sqrt(b * b - 4 * a * c)
    k1 = (-b + disc) / (2 * a)
    k2 = (-b - disc) / (2 * a)
    return k1, k2


MEXP = 0.0   # mass exponent at a step: 0 = the model as written (K dh continuous);
             # 0.5 = graphene's mass m* ~ sqrt(n) (m* K dh continuous, the electrochemical potential)


def system(w, J, cell, visc, tau=TAU):
    """Matrix M and right side r of the linear system for the mode amplitudes (unit clamp drive)."""
    n = len(cell)
    M = np.zeros((2 * n, 2 * n), dtype=complex)
    r = np.zeros(2 * n, dtype=complex)
    ks = [modes(w, J, K, hs, visc, tau) for (_, K, hs) in cell]
    # source clamp: dh = 1 at the left end of stretch 0 (local coordinate 0)
    M[0, 0] = 1.0
    M[0, 1] = 1.0
    r[0] = 1.0
    row = 1
    for i in range(n - 1):
        L, K, hs = cell[i]
        L2, K2, hs2 = cell[i + 1]
        u0, u02 = J / hs, J / hs2
        for m in range(2):
            k = ks[i][m]
            ph = cmath.exp(1j * k * L)
            M[row, 2 * i + m] = (w / k) * ph                                  # dq
            M[row + 1, 2 * i + m] = hs ** MEXP * (u0 * (w / k - u0) / hs + K) * ph   # m (u0 du + K dh)
            k = ks[i + 1][m]
            M[row, 2 * (i + 1) + m] = -(w / k)
            M[row + 1, 2 * (i + 1) + m] = -(hs2 ** MEXP) * (u02 * (w / k - u02) / hs2 + K2)
        row += 2
    L, K, hs = cell[-1]
    for m in range(2):
        k = ks[-1][m]
        M[row, 2 * (n - 1) + m] = (w / k) * cmath.exp(1j * k * L)             # drain: dq = 0
    return M, r, ks


def response(w, J, cell, visc, tau=TAU):
    """Drain density per unit clamp drive (complex; time dependence exp(-i w t))."""
    M, r, ks = system(w, J, cell, visc, tau)
    a = np.linalg.solve(M, r)
    L = cell[-1][0]
    return a[-2] * cmath.exp(1j * ks[-1][0] * L) + a[-1] * cmath.exp(1j * ks[-1][1] * L)


def eigen(J, cell, visc, w_start=None, tau=TAU):
    """Complex eigenfrequency near the carrier (secant search on det M)."""
    def det(w):
        M, _, _ = system(w, J, cell, visc, tau)
        return np.linalg.det(M)
    w0 = complex(W0, -0.1) if w_start is None else w_start
    w1 = w0 * (1 + 1e-3)
    f0, f1 = det(w0), det(w1)
    for _ in range(200):
        if f1 == f0:
            break
        w2 = w1 - f1 * (w1 - w0) / (f1 - f0)
        w0, f0 = w1, f1
        w1, f1 = w2, det(w2)
        if abs(w1 - w0) < 1e-13 * abs(w1):
            break
    return w1


def threshold(cell_of_J, visc, lo=0.0, hi=None, tau=TAU):
    """Current at which the growth rate (Im w) is zero; cell_of_J(J) returns the cell."""
    def gr(J):
        return eigen(J, cell_of_J(J), visc, tau=tau).imag
    if hi is None:
        hi = 0.05
        while gr(hi) < 0 and hi < 2.0:
            hi *= 1.3
    a, b = lo, hi
    fa, fb = gr(a), gr(b)
    if fa > 0 or fb < 0:
        return None
    for _ in range(80):
        m = 0.5 * (a + b)
        fm = gr(m)
        if fm < 0:
            a = m
        else:
            b = m
    return 0.5 * (a + b)


def db(x):
    return 20 * math.log10(abs(x))


def deg(z):
    return math.degrees(cmath.phase(z))


def main():
    out = {}
    print("== speeds (Eq. 1) ==")
    for name, d in (("S stretch 2/2", par(2, 2)), ("gap 2/(2+2)", par(2, 4)), ("Part I, 10 nm", 10.0)):
        s = speed_eq1(d)
        print(f"  {name:16s} d_eff={d:.3f} nm  s={s:.6f} units = {s/VF:.4f} v_F   K={s*s:.6f}")

    for cname, base in (("GI", lambda: cell_gi()), ("G0", lambda: cell_g0())):
        cell = base()
        tq = sum(L / math.sqrt(K * hs) for L, K, hs in cell)
        print(f"\n== cell {cname}: {[(round(L,6), round(K,6), hs) for L,K,hs in cell]}")
        print(f"  one-way time {tq:.5f}; quarter period {1/(4*F0):.5f}")
        for visc in (False, True):
            tag = "viscous(1st order)" if visc else "inviscid"
            Jth = threshold(lambda J: base(), visc)
            c_s = math.sqrt(cell[0][1] * cell[0][2])
            w_th = eigen(Jth, cell, visc)
            print(f"  [{tag}] J_th={Jth:.6f}  M_th={Jth/c_s:.6f}  f_eig/f0={w_th.real/W0:.5f}")
            rec = {"J_th": Jth, "M_th": Jth / c_s, "f_eig_over_f0": w_th.real / W0}
            for fr in (0.0, 0.5, 0.7, 0.9):
                w = eigen(fr * Jth, cell, visc)
                rec[f"rate_{fr}"] = w.imag
                print(f"     J={fr:.1f} J_th: eigen f/f0={w.real/W0:.5f}  growth rate={w.imag:+.6f} per unit time")
            H0 = response(W0, 0.0, cell, visc)
            H7 = response(W0, 0.7 * Jth, cell, visc)
            print(f"     CW at carrier: J=0  |H|={abs(H0):.4f} arg={deg(H0):+.2f} deg ;  0.7 J_th |H|={abs(H7):.4f} arg={deg(H7):+.2f} deg ;  regen gain {db(H7/H0):+.3f} dB")
            rec.update({"H0": abs(H0), "H7": abs(H7), "regen_dB": db(H7 / H0), "ph0": deg(H0), "ph7": deg(H7)})
            line = []
            for fr in (0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10):
                H = response(fr * W0, 0.7 * Jth, cell, visc)
                line.append(f"{fr:.2f}:{abs(H):.3f}/{deg(H):+.1f}")
            print("     resonance at 0.7 J_th (f/f0:|H|/deg): " + "  ".join(line))
            # peak of the resonance curve
            fs = np.linspace(0.85, 1.15, 601)
            mag = [abs(response(f * W0, 0.7 * Jth, cell, visc)) for f in fs]
            ip = int(np.argmax(mag))
            half = [f for f, m in zip(fs, mag) if m >= mag[ip] / math.sqrt(2)]
            print(f"     peak |H|={mag[ip]:.4f} at f/f0={fs[ip]:.4f}; -3 dB width {half[-1]-half[0]:.4f} of f0")
            u0 = 0.7 * Jth
            print(f"     drift at 0.7 J_th: {u0:.5f} units = {u0/VF:.4f} v_F ; slowest wave against drift: {(c_s-u0)/VF:.4f} v_F")
            rec.update({"drift_vF": u0 / VF, "slow_wave_vF": (c_s - u0) / VF})
            out[f"{cname}_{'visc' if visc else 'inv'}"] = rec

    # S-gate control on G0 (viscous, fixed current 0.7 J_th of the unshifted cell)
    Jth = threshold(lambda J: cell_g0(), True)
    Jw = 0.7 * Jth
    Href = response(W0, Jw, cell_g0(), True)
    print(f"\n== Q6: static S-gate shifts on G0 (viscous 1st order), J = 0.7 J_th = {Jw:.6f} ==")
    q6 = {}
    cases = [("both", s, s) for s in (-0.2, -0.1, -0.05, 0.05, 0.1, 0.2)] + \
            [("source", s, 0.0) for s in (-0.1, 0.1)] + [("drain", 0.0, s) for s in (-0.1, 0.1)]
    for nm, s1, s2 in cases:
        cell = cell_g0(s1, s2)
        H = response(W0, Jw, cell, True)
        gr = eigen(Jw, cell, True).imag
        print(f"  {nm:6s} s1={s1:+.2f} s2={s2:+.2f}: {db(H/Href):+7.3f} dB  {deg(H/Href):+8.2f} deg  growth rate {gr:+.5f}{'  ABOVE THRESHOLD' if gr > 0 else ''}")
        q6[f"{nm}_{s1:+.2f}_{s2:+.2f}"] = {"dB": db(H / Href), "deg": deg(H / Href), "rate": gr}
    out["Q6"] = q6

    print("\n== map G(s1, s2) in dB against the unshifted cell (rows s1 source-side, columns s2 drain-side); '*' above threshold ==")
    sg = [round(-0.4 + 0.1 * i, 2) for i in range(9)]
    print("        " + "".join(f"{s:+8.2f}" for s in sg))
    gmap, pmap = [], []
    for s1 in sg:
        rowg, rowp, txt = [], [], []
        for s2 in sg:
            cell = cell_g0(s1, s2)
            H = response(W0, Jw, cell, True)
            gr = eigen(Jw, cell, True).imag
            rowg.append(None if gr > 0 else db(H / Href))
            rowp.append(None if gr > 0 else deg(H / Href))
            txt.append("       *" if gr > 0 else f"{db(H/Href):+8.2f}")
        gmap.append(rowg)
        pmap.append(rowp)
        print(f"  {s1:+.2f} " + "".join(txt))
    print("\n== map of the phase shift in degrees ==")
    print("        " + "".join(f"{s:+8.2f}" for s in sg))
    for s1, rowp in zip(sg, pmap):
        print(f"  {s1:+.2f} " + "".join("       *" if p is None else f"{p:+8.1f}" for p in rowp))
    out["map"] = {"sigma": sg, "dB": gmap, "deg": pmap, "J": Jw, "J_th": Jth}

    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
