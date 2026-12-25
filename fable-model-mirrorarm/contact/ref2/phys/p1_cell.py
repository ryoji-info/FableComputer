# -*- coding: utf-8 -*-
"""Kinetic equation on a line made of several regions, for question P1.  Small signal, no drift.  NOT one of the cell codes.

  A  a line with the lengths and gates of the cell, a metal contact at the source end, a mirror at the drain end, driven by the lead:
     the answer at the drain against the same line in the fluid picture with a series resistance (the plan's law)
  B  measured (zero-frequency) contact resistance at 353 K against the number that goes into the plan's law
  C  a junction in front of the metal (doping of the wrong sign), a density step (doping of the right sign)
  D  an ungated access gap between the metal and the first gate edge
  E  a top contact that overlaps the sheet: capacitance and transfer length
  F  a metal contact at the drain end that carries no 1-THz current ("floating"): what an ideal current clamp leaves out

Equation in each region (units v_F = 1, omega = 1; f = shift of the Fermi surface, g = f + potential energy, <f> = M0, <cos f> = M1):
   c dg/dx + (kap + Gm) g = (kap G + Gam) M0 + 2 gee c M1 ,   Gm = rate of tunnelling to a metal above the sheet at AC ground
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p1_kinetic import lobatto, mode, mode_g, UNIT, G0

GGAP = 3.1146                                                            # C_q/C over the gap between the two S gates
VF = 1.0e6
TAU, TEE = 0.85e-12, 0.083009e-12
NTH, P = 20, 7
XI, DM = lobatto(P)


def mesh(L, hmax, grade=7):
    """elements of a region of length L, graded towards both ends"""
    half = L / 2
    ed = [0.0] + list(half * 0.45 ** np.arange(grade - 1, -1, -1))
    out = [0.0]
    for a, b in zip(ed[:-1], ed[1:]):
        n = max(1, int(math.ceil((b - a) / hmax)))
        out += list(a + (b - a) * np.arange(1, n + 1) / n)
    out = np.array(out)
    return np.concatenate([out, L - out[-2::-1]])


def solve(regions, left, right, tl=1.0, emf=1.0, wave=None, grade=7):
    """regions: list of dicts L, G, tau, tee, Gm (all in units v_F = omega = 1).
    left:  'contact' (transmission tl(c), lead shifted by emf) or 'mirror'
    right: 'mirror' | 'metal' (absorbs, returns a shift V that makes the net current zero) | 'wave' (incoming wave of the last region + r outgoing)"""
    y, wy = np.polynomial.legendre.leggauss(NTH)
    th, wt = (y + 1) * np.pi / 4, wy / 4
    c = np.cos(th)
    x, reg, el = [], [], []
    x0 = 0.0
    for k, R in enumerate(regions):
        ed = mesh(R["L"], 0.6, grade)
        for a, b in zip(ed[:-1], ed[1:]):
            x.append(x0 + a + (b - a) * (XI + 1) / 2)
            reg.append(k)
            el.append(b - a)
        x0 += R["L"]
    ne = len(el)
    x = np.concatenate(x)
    nx = len(x)
    N = 2 * nx + 1
    M = np.zeros((N, N), complex)
    rhs = np.zeros(N, complex)
    par = []
    for R in regions:
        gee = 1 / R["tee"] if R.get("tee") else 0.0
        Gam = gee + 1 / R["tau"]
        kap = Gam - 1j
        par.append((gee, kap + R.get("Gm", 0.0), kap * R["G"] + Gam))
    Gn = np.repeat([regions[k]["G"] for k in reg], P + 1)
    M[np.arange(nx), np.arange(nx)] = 1 + Gn
    M[nx + np.arange(nx), nx + np.arange(nx)] = 1
    X = x0
    if right == "wave":
        RR = regions[-1]
        q = mode(RR["tau"], RR.get("tee"), RR["G"])
    flux = np.zeros(N, complex)
    flux0 = 0j
    for j in range(NTH):
        A = np.zeros((2 * nx, 2 * nx), complex)
        B = np.zeros((2 * nx, N), complex)
        b0 = np.zeros(2 * nx, complex)
        t = tl(c[j]) if callable(tl) else tl
        for e in range(ne):
            gee, k2, aa = par[reg[e]]
            o = e * (P + 1)
            for i in range(P + 1):
                r1 = o + i
                if i == 0:
                    A[r1, r1] = 1
                    if e == 0:
                        if left == "contact":
                            A[r1, nx + r1] = -(1 - t)
                            b0[r1] = t * emf
                        else:
                            A[r1, nx + r1] = -1
                    else:
                        A[r1, r1 - 1] = -1
                else:
                    A[r1, o:o + P + 1] += c[j] * DM[i] * 2 / el[e]
                    A[r1, r1] += k2
                    B[r1, r1] = aa
                    B[r1, nx + r1] = 2 * gee * c[j]
                r2 = nx + o + i
                if i == P:
                    A[r2, r2] = 1
                    if e == ne - 1:
                        if right == "mirror":
                            A[r2, r1] = -1
                        elif right == "metal":
                            B[r2, N - 1] = 1
                        else:
                            b0[r2] = mode_g(q, -c[j], -1, RR["tau"], RR.get("tee"), RR["G"]) * np.exp(-1j * q * (X - wave))
                            B[r2, N - 1] = mode_g(q, -c[j], +1, RR["tau"], RR.get("tee"), RR["G"]) * np.exp(1j * q * (X - wave))
                    else:
                        A[r2, r2 + 1] = -1
                else:
                    A[r2, nx + o:nx + o + P + 1] += -c[j] * DM[i] * 2 / el[e]
                    A[r2, r2] += k2
                    B[r2, o + i] = aa
                    B[r2, nx + o + i] = -2 * gee * c[j]
        S = np.linalg.solve(A, np.concatenate([B, b0[:, None]], 1))
        gp, gm = S[:nx], S[nx:]
        M[:nx] -= wt[j] * (gp[:, :N] + gm[:, :N])
        rhs[:nx] += wt[j] * (gp[:, N] + gm[:, N])
        M[nx:2 * nx] -= wt[j] * c[j] * (gp[:, :N] - gm[:, :N])
        rhs[nx:2 * nx] += wt[j] * c[j] * (gp[:, N] - gm[:, N])
        flux += wt[j] * c[j] * (gp[-1, :N] - gm[-1, :N])
        flux0 += wt[j] * c[j] * (gp[-1, N] - gm[-1, N])
    if right == "wave":
        M[N - 1, nx - 1] = 1
        M[N - 1, N - 1] = -np.exp(1j * q * (X - wave))
        rhs[N - 1] = np.exp(-1j * q * (X - wave))
    elif right == "metal":
        M[N - 1] = flux
        rhs[N - 1] = -flux0
    else:
        M[N - 1, N - 1] = 1
    u = np.linalg.solve(M, rhs)
    return x, u[:nx], u[nx:2 * nx], u[-1]


def region(L_nm, G, f, tau=TAU, tee=TEE, Gm=0.0):
    w = 2 * math.pi * f
    return dict(L=L_nm * 1e-9 * w / VF, G=G, tau=tau * w, tee=tee * w, Gm=Gm / w)


def t_nom(R, n=1.0):
    return 2 / (1 + R * math.sqrt(n) / 57.19)


CELL = ((136.056, G0), (85.290, GGAP), (136.056, G0))


def cell_kinetic(f, trans=1.0, right="mirror", F=1.0, Rscale=1.0):
    regs = [region(L, G * F, f) for L, G in CELL]
    x, m0, m1, v = solve(regs, "contact", right, tl=trans)
    return m0[-1] * (1 + CELL[2][1] * F), m1[0], v                       # density at the drain over the density the lead asks for


def contact_from_r(r, f, F=1.0, G=G0, n=1.0):
    w = 2 * math.pi * f
    q = mode(TAU * w, TEE * w, G * F)
    z = (1 + r) / (1 - r)
    return z, z * (1 + 1j / (TAU * w)) / q * UNIT / math.sqrt(n) / F


def fmt(v):
    return "%6.1f%+5.1fi" % (v.real, v.imag)


if __name__ == "__main__":
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        from p4_noise import Line
        from p1_table import model_Z, F_of
        from p1_kinetic import collocation
    f1 = 1.0e12
    print("TESTS")
    w = 2 * math.pi * f1
    r0, _ = collocation(TAU * w, TEE * w, G0)
    x, a, b, r = solve([region(900.0, G0, f1)], "contact", "wave", emf=0.0, wave=0.0)
    print("  one region, perfect contact: r = %.5f%+.5fi ; p1_kinetic.py gives %.5f%+.5fi" % (r.real, r.imag, r0.real, r0.imag))
    # hydrodynamic limit: with a very short collision time the kinetic line must become the fluid line
    from p1_kinetic import mode as mode_
    fluid = Line(1.0, uniform=True)
    tee_s = 0.004e-12
    regs = [region(357.402, G0, f1, tee=tee_s)]
    x, m0, m1, v = solve(regs, "contact", "mirror", grade=12)
    kinL = m0[-1] * (1 + G0)
    # fluid with the hydrodynamic speed, viscosity v^2 tee/4 and the Milne resistance with the static stiffness (1+G)
    sh2 = (1 + G0) / 2
    tw, tew = TAU * w, tee_s * w
    s2 = sh2 - 1j * tew / 4 / (1 - 1j * tew)
    q = np.sqrt((1 + 1j / tw) / s2)
    Lx = 357.402e-9 * w / VF
    # potential 2<c^2 g> = (1+G) M0 in this limit; current m1 ; dphi/dx = -2(-i + 1/tau) m1 ; -i M0 + dm1/dx = 0
    Zw = 2 * (1 / tw - 1j) / (1j * q) * -1
    Zw = 2 * (1 + 1j / tw) / q                                            # potential over current for a right-going wave
    R = 2 * 0.8183                                                        # contact: potential over current in the same units (m vF/(n e^2) = 2 units)
    T = Zw / (Zw * np.cos(q * Lx) - 1j * R * np.sin(q * Lx))
    print("  tee 0.004 ps (hydrodynamic limit), drain answer per asked density: kinetic %.4f%+.4fi, fluid with the Milne resistance %.4f%+.4fi" % (kinL.real, kinL.imag, T.real, T.imag))

    print("\nA  THE CELL-LONG LINE: density at the drain / density that the lead asks for, unshifted cell, no drift, zero temperature")
    print("   the fluid line has the model's speeds (1.401 and 1.530 v_F), its friction and viscosity, and the resistance R in series with the source end")
    fs = np.arange(0.40, 1.601, 0.02) * 1e12

    def peak(v):
        i = int(np.argmax(np.abs(v)))
        hw = np.where(np.abs(v) > np.abs(v[i]) / math.sqrt(2))[0]
        return fs[i] / 1e12, abs(v[i]), (fs[hw[-1]] - fs[hw[0]]) / 1e12, (hw[0] == 0 or hw[-1] == len(fs) - 1)

    line = Line(1.0)
    T0 = np.array([line.transfer(f, 0.0)[0] for f in fs])
    p0 = peak(T0)
    print("   fluid line without a contact: peak %.2f at %.2f THz, width %.2f THz" % (p0[1], p0[0], p0[2]))
    print("   contact (zero-frequency value)   | kinetic: peak at   answer   width | fluid line with R = that value | ratio of the answers at 1 THz: size, phase (degrees) | R of the fluid line that gives the kinetic size at the peak")
    for Rn in (57.19, 100.0, 150.0, 200.0):
        t = t_nom(Rn)
        kin = np.array([cell_kinetic(f, trans=t)[0] for f in fs])
        Rdc = {57.19: 59.6, 100.0: 103.1, 150.0: 153.5, 200.0: 203.8}[Rn]
        flu = np.array([line.transfer(f, Rdc * 1e-6)[0] for f in fs])
        pk, pf = peak(kin), peak(flu)
        Rt = np.linspace(20, 400, 1901)
        best = Rt[np.argmin([abs(np.abs([line.transfer(f, R * 1e-6)[0] for f in fs[10:51:4]]).max() - pk[1]) for R in Rt])]
        i1 = int(np.argmin(np.abs(fs - 1e12)))
        rat = kin[i1] / flu[i1]
        print("   %6.1f                           |        %.2f THz  %.3f   %.2f%s |        %.2f THz  %.3f   %.2f%s     |  %.3f, %+.1f      | %.0f ohm um" % (
            Rdc, pk[0], pk[1], pk[2], "+" if pk[3] else " ", pf[0], pf[1], pf[2], "+" if pf[3] else " ", abs(rat), math.degrees(np.angle(rat)), best), flush=True)

    print("\nB  353 K: measured contact resistance against the number for the plan's law (1 THz, 1e12 per cm^2)")
    FT = F_of(1.0, 353.0)
    print("   share t   R at 1 GHz   R at 1 THz (kinetic)    number for the law, form h    number / measured value")
    wl = 2 * math.pi * 1e9
    for Rn in (57.19, 70.0, 90.4, 135.0, 180.0):
        t = t_nom(Rn)
        rlo, qlo = collocation(TAU * wl, TEE * wl, G0 * FT, trans=t, X=0.0126, nel=16)
        Zlo = (1 + rlo) / (1 - rlo) * (1 + 1j / (TAU * wl)) / qlo * UNIT / FT
        rhi, qhi = collocation(TAU * w, TEE * w, G0 * FT, trans=t)
        z = (1 + rhi) / (1 - rhi)
        Zhi = z * (1 + 1j / (TAU * w)) / qhi * UNIT / FT
        a, b_, _ = model_Z(z, 1.0)
        print("   %.3f     %6.1f       %s          %s                 %.3f" % (t, Zlo.real, fmt(Zhi), fmt(a), a.real / Zlo.real), flush=True)

    print("\nC  a junction in front of a perfect metal contact (contact value in ohm um at 1 THz, zero temperature; without junction 60.0-1.2i)")
    kF = 1.7725e8

    def Tstep(c1, ratio):
        """sharp step from density 1 to density ratio (negative: other sign of carriers); share that passes, for an electron coming from side 1"""
        s1 = math.sqrt(1 - c1 * c1)
        s2_ = s1 / math.sqrt(abs(ratio)) * (1 if ratio > 0 else -1)
        if abs(s2_) >= 1:
            return 0.0
        c2 = math.sqrt(1 - s2_ * s2_)
        return 2 * c1 * c2 / (1 + c1 * c2 - s1 * s2_)
    for name, tf in (("sharp p-n junction, equal densities", lambda c: c * c),
                     ("sharp p-n junction, metal side 3 x denser", lambda c: Tstep(c, -3.0)),
                     ("smooth p-n junction, 5 nm", lambda c: math.exp(-math.pi * kF * 5e-9 * (1 - c * c))),
                     ("smooth p-n junction, 10 nm", lambda c: math.exp(-math.pi * kF * 10e-9 * (1 - c * c))),
                     ("sharp step to 3 x the density, same sign", lambda c: Tstep(c, 3.0)),
                     ("sharp step to 10 x the density, same sign", lambda c: Tstep(c, 10.0))):
        x, a, b, r = solve([region(900.0, G0, f1)], "contact", "wave", tl=tf, emf=0.0, wave=0.0)
        print("   %-45s %s" % (name, fmt(contact_from_r(r, f1)[1])), flush=True)

    print("\nD  an ungated access gap between the metal and the first gate edge (perfect contact; the wave is counted from the gate edge)")
    for Lg in (5.0, 10.0, 20.0, 30.0, 50.0):
        x, a, b, r = solve([region(Lg, 40.0, f1), region(900.0, G0, f1)], "contact", "wave", emf=0.0, wave=region(Lg, 40.0, f1)["L"])
        print("   gap %4.0f nm: contact + gap %s ohm um;  resistance and inductance of the gap by the sheet rule: %.1f%+.1fi" % (Lg, fmt(contact_from_r(r, f1)[1]), 85.7 * Lg * 1e-3, -457.5 * Lg * 1e-3), flush=True)

    print("\nE  a top contact that overlaps the sheet over the length Lc, seen from the edge of the metal (1 THz, zero temperature, same density under the metal)")
    print("   metal 0.33 nm above the sheet (vacuum gap): C_q/C = %.2f ; the far end of the covered sheet is a mirror" % (0.02745 / (8.854e-12 / 0.33e-9)))
    Gc = 0.02745 / (8.854e-12 / 0.33e-9)
    Cq = 0.02745
    print("   rho_c = contact resistivity (ohm um^2);  tau under the metal in ps;  zero-frequency value of the same contact by the transfer-length rule in the last column")
    for rho, tm in ((1e9, 0.85), (1e9, 0.10), (100.0, 0.10), (30.0, 0.10), (10.0, 0.10), (30.0, 0.03)):
        Gm = 1 / (Cq * rho * 1e-12)
        out = []
        for Lc in (50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 500.0, 1000.0):
            x, a, b, r = solve([region(Lc, Gc, f1, tau=tm * 1e-12, Gm=Gm), region(900.0, G0, f1)], "mirror", "wave", emf=0.0, wave=region(Lc, Gc, f1)["L"])
            out.append(fmt(contact_from_r(r, f1)[1]))
        rs = 85.7 * 0.85 / tm
        LT = math.sqrt(rho / rs)
        print("   rho_c %8.0f, tau %.2f ps:  Lc 50 %s | 100 %s | 150 %s | 200 %s | 250 %s | 300 %s | 500 %s | 1000 nm %s   (dc, long contact: %.0f ohm um, transfer length %.0f nm)" % ((rho, tm) + tuple(out) + (math.sqrt(rho * rs), LT * 1000)), flush=True)

    print("\nF  the drain end: a metal contact that carries no 1-THz current, against a mirror (the model's end); cell-long line, unshifted")
    for Rn, name in ((57.19, "source contact 57"), (100.0, "source contact 100"), (150.0, "source contact 150")):
        k1 = np.array([cell_kinetic(f, trans=t_nom(Rn), right="mirror")[0] for f in fs])
        k2 = np.array([cell_kinetic(f, trans=t_nom(Rn), right="metal")[0] for f in fs])
        p1, p2 = peak(k1), peak(k2)
        print("   %s: mirror peak %.3f at %.2f THz; floating metal %.3f at %.2f THz (ratio %.3f)" % (name, p1[1], p1[0], p2[1], p2[0], p2[1] / p1[1]), flush=True)
    # the floating metal alone, as an end of a long line
    x, a, b, r = solve([region(900.0, G0, f1)], "mirror", "mirror", emf=0.0)
