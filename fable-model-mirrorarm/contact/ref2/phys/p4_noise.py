# -*- coding: utf-8 -*-
"""Is rule B of the plan right as physics?  A linear line with the lengths and wave speeds of the cell.  NOT one of the cell codes.

Frequency domain, small signal, no drift.  Three uniform stretches (136.056 / 85.290 / 136.056 nm), abrupt steps, the bit moves the
density of the first one (0.8 or 1.4).  Source end: noise voltage in series with a resistance R.  Drain end: no current.
Line per unit width:  series  l (1/tau - i w),  shunt  -i w / (l (s^2 + visc)),  l = m*/(n e^2) (inductance per square), visc = - i w nu/(1 - i w tee).
"""
import math
import numpy as np

e, kB, h = 1.602176634e-19, 1.380649e-23, 6.62607015e-34
vF, n0, m0 = 1.0e6, 1.0e16, 1.869179e-32
T0 = 353.0
f0 = 1.0e12
tau, tee = 0.85e-12, 0.083009e-12
nu0 = vF ** 2 * tee / 4
LEN = (136.056e-9, 85.290e-9, 136.056e-9)
gS, gG = 2.33562, 3.1146                                              # C_q/C over an S gate and over the gap (from the speeds 1.401 and 1.530)


def speed(g, n):
    g = g * math.sqrt(n)
    return vF * (1 + g) / math.sqrt(1 + 2 * g)


class Line:
    def __init__(self, n1=1.0, friction=True, viscosity=True, uniform=False, tau_=tau):
        self.n = (n1, 1.0, 1.0)
        g = (gS, gS if uniform else gG, gS)
        self.s = [speed(g[i], self.n[i]) for i in range(3)]
        self.l = [m0 * math.sqrt(n) / (n * n0 * e * e) for n in self.n]
        self.fr, self.vi, self.tau = friction, viscosity, tau_

    def zy(self, i, f):
        w = 2 * np.pi * f
        z = self.l[i] * ((1 / self.tau if self.fr else 0) - 1j * w)
        visc = -1j * w * nu0 / (1 - 1j * w * tee) if self.vi else 0
        y = -1j * w / (self.l[i] * (self.s[i] ** 2 + visc))
        return z, y

    def abcd(self, i, f, L):
        z, y = self.zy(i, f)
        g = np.sqrt(z * y)
        Zc = np.sqrt(z / y)
        return np.cosh(g * L), Zc * np.sinh(g * L), np.sinh(g * L) / Zc, np.cosh(g * L)

    def chain(self, f):
        A, B, C, D = 1, 0, 0, 1
        for i in range(3):
            a, b, c, d = self.abcd(i, f, LEN[i])
            A, B, C, D = A * a + B * c, A * b + B * d, C * a + D * c, C * b + D * d
        return A, B, C, D

    def transfer(self, f, R):
        """V_drain / V_source EMF, current at the source / EMF"""
        A, B, C, D = self.chain(f)
        return 1 / (A + R * C), C / (A + R * C)

    def Zdrain(self, f, R):
        A, B, C, D = self.chain(f)
        return (B + R * D) / (A + R * C)

    def Zin(self, f):
        A, B, C, D = self.chain(f)
        return A / C

    def mK(self, i):
        return self.l[i] * self.s[i] ** 2 * e * n0                      # volt per unit of h


def window(f):
    """weight of the mean square per quadrature of the phasor read over one carrier period"""
    x = (f - f0) / f0
    y = (f + f0) / f0
    return np.sinc(x) ** 2 + np.sinc(y) ** 2


def trap(y, f):
    return np.trapezoid(y, f)


Rs = np.array([0, 10, 20, 30, 45, 57.2, 65, 100, 150, 200]) * 1e-6      # ohm m
F = np.linspace(0.002e12, 6.0e12, 60001)
BAND = np.linspace(0.75e12, 1.25e12, 5001)
bits = (0.8, 1.4)

print("TESTS")
# 1. sum rule: a lossless uniform line; the mean of Re Z at the drain over 0 ... 2 f0 does not depend on R
u = Line(friction=False, viscosity=False, uniform=True)
fq = u.s[0] / (4 * sum(LEN))
ff = (np.arange(200000) + 0.5) / 200000 * 2 * fq
Z0 = u.l[0] * u.s[0]
for R in (5e-6, 57.2e-6, 102e-6, 200e-6):
    print("  sum rule, R %5.1f ohm um: mean of Re Z_drain over 0..2 f0 / wave impedance = %.6f" % (R * 1e6, np.mean(u.Zdrain(ff, R).real) / Z0))
# 2. fluctuation-dissipation: noise of every small piece of the sheet plus the contact, added up, against 4kT Re Z_drain
c = Line(0.8)
f = np.array([0.6e12, 1.0e12, 1.3e12])
R = 57.2e-6
N = 1500
tot = np.zeros(3)
# cut the line into N pieces, treat each as series impedance z dx and shunt y dx with thermal sources, propagate each source to the drain
x = (np.arange(N) + 0.5) / N * sum(LEN)
dx = sum(LEN) / N
idx = np.where(x < LEN[0], 0, np.where(x < LEN[0] + LEN[1], 1, 2))
for j, fj in enumerate(f):
    zy = [c.zy(i, fj) for i in range(3)]
    # impedance seen to the left at each piece, and transfer to the open drain
    Zl = np.zeros(N + 1, complex)
    Zl[0] = R
    for i in range(N):
        z, y = zy[idx[i]]
        Zl[i + 1] = 1 / (1 / (Zl[i] + z * dx) + y * dx)
    Yr = np.zeros(N + 1, complex)                                     # admittance to the right (open drain)
    Tr = np.zeros(N + 1, complex)                                     # V_drain / V at node i
    Tr[N] = 1
    for i in range(N - 1, -1, -1):
        z, y = zy[idx[i]]
        Yn = Yr[i + 1] + y * dx
        Yr[i] = 1 / (z * dx + 1 / Yn)
        Tr[i] = Tr[i + 1] / (1 + z * dx * Yn)
    s = 4 * kB * T0 * R * abs(Tr[0] / (1 + R * Yr[0])) ** 2             # the contact
    contact = s
    for i in range(N):
        z, y = zy[idx[i]]
        Yn = Yr[i + 1] + y * dx
        # series source in piece i: voltage at node i+1 = v / (Zl_i + z dx + 1/Yn) / Yn
        s += 4 * kB * T0 * z.real * dx * abs(1 / (Zl[i] + z * dx + 1 / Yn) / Yn * Tr[i + 1]) ** 2
        # shunt source at node i+1: current i into parallel of left and right
        s += 4 * kB * T0 * y.real * dx * abs(1 / (1 / (Zl[i] + z * dx) + Yn) * Tr[i + 1]) ** 2
    print("  f %.1f THz: all sources added / 4kT Re Z_drain = %.4f; share of the contact %.2f" % (fj / 1e12, s / (4 * kB * T0 * c.Zdrain(fj, R).real), contact / s))

print("\n0. TOTAL thermal noise of the density at the drain between 0 and 2 THz, relative to R = 0 (rms), bit 0 / bit 1, friction and viscosity included")
B20 = np.linspace(0.002e12, 2.0e12, 40001)
tot0 = [trap(Line(b).Zdrain(B20, 0.0).real, B20) for b in bits]
print("   " + "   ".join("R %.0f: %.3f/%.3f" % (R * 1e6, *(math.sqrt(trap(Line(b).Zdrain(B20, R).real, B20) / t0) for b, t0 in zip(bits, tot0))) for R in Rs))

print("\n1. THE READ.  Mean square of the drain phasor per quadrature, both bit states averaged; W = 1 um")
print("   R      sigma_T (1 um)  rel. to R=0   inside +-25 %   k(R)/k(0)   rule B   rule B0 (total noise fixed)  rule C (white, 4kT(R+Ri))  contact's share at f0  width of the resonance")
base = {}
W = 1e-6
for R in Rs:
    sT2 = sTb2 = k2 = 0.0
    Seq = []
    sh = []
    wid = []
    Ri = []
    for n1 in bits:
        c = Line(n1)
        S = 4 * kB * T0 * c.Zdrain(F, R).real / W / c.mK(2) ** 2         # density noise at the drain, 1/Hz
        sT2 += 0.5 * trap(S * window(F), F)
        Sb = 4 * kB * T0 * c.Zdrain(BAND, R).real / W / c.mK(2) ** 2
        sTb2 += 0.5 * trap(Sb * window(BAND), BAND)
        t, _ = c.transfer(BAND, R)
        Th = t * c.mK(0) / c.mK(2)
        k2 += 0.5 * trap(0.5 / (0.5 * f0) * abs(Th) ** 2 * window(BAND), BAND)   # per A^2
        seq = Sb / abs(Th) ** 2 * W * c.mK(0) ** 2 / (4 * kB * T0)          # equivalent resistance of the noise at the source end, ohm m
        Seq.append(np.mean(seq))
        sh.append(R / seq[2500])
        zd = c.Zdrain(F, R).real
        pk = np.argmax(zd[F < 1.8e12])
        half = np.where(zd[:20000] > zd[pk] / 2)[0]
        wid.append((F[half[-1]] - F[half[0]]) / F[pk])
    if R == 0:
        base = dict(sT=math.sqrt(sT2), k=math.sqrt(k2), Seq=np.mean(Seq), sTb=math.sqrt(sTb2))
    rB = math.sqrt(sT2) / base["sT"] * base["k"] / math.sqrt(k2)
    rB0 = base["k"] / math.sqrt(k2)
    rC = math.sqrt(np.mean(Seq) / base["Seq"])
    print("  %5.1f    %.5f         %.3f         %.3f         %.3f       %.2f       %.2f                         %.2f                        %.2f        %.2f" % (
        R * 1e6, math.sqrt(sT2), math.sqrt(sT2) / base["sT"], math.sqrt(sTb2 / sT2), math.sqrt(k2) / base["k"], rB, rB0, rC, np.mean(sh), np.mean(wid)))
print("   cell width at which Part VI's size 0.0038 is the thermal noise of the ideal cell: %.2f um" % (1e6 * W * (base["sT"] / (0.0038 * base["k"])) ** 2))
print("   equivalent resistance of the sheet's own noise at the source end, mean over +-25 %%: %.1f ohm um" % (base["Seq"] * 1e6))

print("\n2. IS THE EQUIVALENT NOISE AT THE SOURCE END WHITE?  R_eq(f) - R in ohm um (the sheet's own part), bit 0 / bit 1")
fs = np.array([0.1, 0.3, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]) * 1e12
print("   f (THz)  " + "  ".join("%11.2f" % (x / 1e12) for x in fs))
for R in (0.0, 57.2e-6, 150e-6):
    row = []
    for n1 in bits:
        c = Line(n1)
        t, _ = c.transfer(fs, R)
        row.append((c.Zdrain(fs, R).real / abs(t) ** 2 - R) * 1e6)
    print("   R %5.1f   " % (R * 1e6) + "  ".join("%5.1f/%5.1f" % (a, b) for a, b in zip(*row)))

print("\n3. RULE C WITH A WIDER BAND: white noise 4kT(R + 18 ohm um) in series with the contact, tones from 0.05 to 3 THz; read rms / true thermal rms, bit 0 / bit 1")
WB = np.linspace(0.05e12, 3.0e12, 30001)
WB2 = np.linspace(0.25e12, 1.75e12, 15001)
for R in Rs:
    out = []
    for n1 in bits:
        c = Line(n1)
        S = 4 * kB * T0 * c.Zdrain(F, R).real / W
        true = trap(S * window(F), F)
        for wb in (WB, WB2):
            t, _ = c.transfer(wb, R)
            out.append(math.sqrt(trap(4 * kB * T0 * (R + 18e-6) / W * abs(t) ** 2 * window(wb), wb) / true))
    print("   R %5.1f: 0.05-3 THz %.3f / %.3f     0.25-1.75 THz %.3f / %.3f" % (R * 1e6, out[0], out[2], out[1], out[3]))

print("\n4. RULE B STATE BY STATE: noise at the drain that rule B gives / true thermal noise of the read, bit 0 / bit 1")
for R in (0.0, 20e-6, 57.2e-6, 100e-6, 150e-6, 200e-6):
    sT, kk = [], []
    for n1 in bits:
        c = Line(n1)
        S = 4 * kB * T0 * c.Zdrain(F, R).real / W / c.mK(2) ** 2
        sT.append(trap(S * window(F), F))
        t, _ = c.transfer(BAND, R)
        kk.append(trap(1.0 / f0 * abs(t * c.mK(0) / c.mK(2)) ** 2 * window(BAND), BAND))
    A2 = sum(sT) / sum(kk)
    print("   R %5.1f: %.3f / %.3f     true noise of bit 1 / bit 0: %.3f" % (R * 1e6, math.sqrt(A2 * kk[0] / sT[0]), math.sqrt(A2 * kk[1] / sT[1]), math.sqrt(sT[1] / sT[0])))

print("\n5. SPEED OF THE FLUID AT THE SOURCE END from noise: stand-in of rule B / true thermal value inside 0-2 THz (rms of the current at x = 0, both bits)")
B2 = np.linspace(0.002e12, 2.0e12, 20001)
for R in (0.0, 57.2e-6, 100e-6, 150e-6):
    true = st = 0
    sT2 = k2 = 0
    for n1 in bits:
        c = Line(n1)
        S = 4 * kB * T0 * c.Zdrain(F, R).real / W / c.mK(2) ** 2
        sT2 += trap(S * window(F), F)
        t, _ = c.transfer(BAND, R)
        k2 += trap(1.0 / f0 * abs(t * c.mK(0) / c.mK(2)) ** 2 * window(BAND), BAND)
    A2 = sT2 / k2
    for n1 in bits:
        c = Line(n1)
        true += trap(4 * kB * T0 * (1 / (R + c.Zin(B2))).real / W, B2)           # A^2/m^2 x width factor
        _, y = c.transfer(BAND, R)
        st += trap(A2 * 1.0 / f0 * c.mK(0) ** 2 * abs(y) ** 2, BAND)
    print("   R %5.1f: %.2f" % (R * 1e6, math.sqrt(st / true)))

print("\n6. HEAT OF THE CLOCK (linear, no drift, clock amplitude in units of the rest density; the clock acts as a voltage in series with the contact)")
L0 = 2.44e-8
Ltot = sum(LEN)
ce = 2 * math.pi * kB ** 2 * T0 * math.sqrt(math.pi * n0) / (3 * (h / 2 / math.pi) * vF)      # electron heat capacity per area, low-temperature form
rsq = m0 / (n0 * e * e * tau)
kap = L0 * T0 / rsq
print("   electron heat capacity %.2e J/(m^2 K), heat conductance of the sheet %.2e W/K, sheet %.1f ohm per square" % (ce, kap, rsq))


def dT(Pcell, Pc, R, tcool):
    """steady electron temperature rise (mean over the cell): heat spread evenly in the cell, half of the contact's heat enters at x = 0, contact conducts by Wiedemann-Franz, hBN takes heat with time constant tcool"""
    lam = math.sqrt(kap * tcool / ce)
    G = L0 * T0 / R if R > 0 else 1e9
    p = Pcell / Ltot
    # T = p tcool/ce + a cosh((L - x)/lam); at x = 0: kap T'(0) = G T(0) - Pc/2
    base_ = p * tcool / ce
    ch, sh_ = math.cosh(Ltot / lam), math.sinh(Ltot / lam)
    a = (Pc / 2 - G * base_) / (G * ch + kap / lam * sh_)
    return base_ + a * lam / Ltot * sh_


print("   clock  R      current at x=0, bit 0/1 (units of n0 s)   heat in the cell (MW/m^2)   heat at the contact (W/m)   mean rise of T_e, bit 0/1 (cooling 2.5 ps)")
for ck, R in ((0.060, 0), (0.140, 0), (0.140, 57.2), (0.260, 57.2), (0.400, 57.2), (0.400, 100), (0.400, 150), (0.400, 200)):
    I, Pc, Pq, dt = [], [], [], []
    for n1 in bits:
        c = Line(n1)
        V0 = ck * c.mK(0)
        _, y = c.transfer(f0, R * 1e-6)
        i0 = V0 * y
        I.append(abs(i0) / (e * n0 * 1.401e6))
        Pcont = 0.5 * abs(i0) ** 2 * R * 1e-6
        Pcell = 0.5 * abs(i0) ** 2 * c.Zin(f0).real
        Pc.append(Pcont)
        Pq.append(Pcell / Ltot / 1e6)
        dt.append(dT(Pcell, Pcont, R * 1e-6, 2.5e-12))
    print("   %.3f  %5.1f     %.2f / %.2f                      %5.1f / %5.1f                 %5.1f / %5.1f                %4.0f / %4.0f" % (ck, R, I[0], I[1], Pq[0], Pq[1], Pc[0], Pc[1], dt[0], dt[1]))
c = Line(0.8)
i0 = abs(0.400 * c.mK(0) * c.transfer(f0, 57.2e-6)[1])
print("   the same for clock 0.400 and 57.2 ohm um, bit 0, with other cooling times: " + ", ".join("%.0f ps: %.0f K" % (t * 1e12, dT(0.5 * i0 ** 2 * c.Zin(f0).real, 0.5 * i0 ** 2 * 57.2e-6, 57.2e-6, t)) for t in (1e-12, 2.5e-12, 5e-12)))
print("   the bias current of design D alone (223 A/m, no clock), mean rise of T_e with the heat of the source contact (the drain contact makes the same heat again, left out): " + ", ".join(
    "R %.1f: %.0f K" % (R, dT(223.0 ** 2 * rsq * Ltot, 223.0 ** 2 * R * 1e-6, R * 1e-6, 2.5e-12)) for R in (0.0, 57.2, 100.0, 150.0)))
print("   density swing at x = 0 for clock 0.400, share of the density there, bit 0 / bit 1: " + ", ".join("R %.1f: %.1f / %.1f %%" % (
    (R,) + tuple(100 * 0.400 * abs(Line(b).Zin(f0) / (Line(b).Zin(f0) + R * 1e-6)) / b for b in bits)) for R in (57.2, 100.0, 150.0)))
print("   size of thermal noise at a raised electron temperature: +20 K %.2f, +90 K %.2f, +200 K %.2f times the size at 353 K" % tuple(math.sqrt((T0 + d) / T0) for d in (20, 90, 200)))
print("\n7. EXCESS NOISE OF THE CONTACT ITSELF when a voltage lies across it: power 4kT/R x [1 + F (x coth x - 1)], x = eV/2kT, F = 1 - t (same t for all angles)")


def exc(V, t, ac=False):
    ph = np.linspace(0, 2 * math.pi, 2000, endpoint=False)
    x = e * np.abs(V * (np.sin(ph) if ac else np.ones(1))) / (2 * kB * T0) + 1e-9
    return (1 - t) * float(np.mean(x / np.tanh(x) - 1))


for R in (57.2, 100.0, 150.0, 200.0):
    t = 2 / (1 + R / 57.19)
    i0 = abs(0.400 * Line(0.8).mK(0) * Line(0.8).transfer(f0, R * 1e-6)[1])
    print("   R %5.1f (t = %.2f): bias of design D, 223 A/m: %.1f mV, excess power %.1f %% (at most %.1f %% if F = 1);  clock 0.400: %.0f mV of amplitude, excess power %.1f %%" % (
        R, t, 223 * R * 1e-3, 100 * exc(223 * R * 1e-6, t), 100 * exc(223 * R * 1e-6, 0.0), i0 * R * 1e-3, 100 * exc(i0 * R * 1e-6, t, True)))
print("   quantum correction to 4kT at 1 THz and 353 K: factor %.4f" % (lambda y: y / math.tanh(y))(h * f0 / (2 * kB * T0)))
print("   noise voltage of a 50 ohm clock line against the contact's own, cell 0.65 um wide, 57.2 ohm um: %.2f" % math.sqrt(50 / (57.2 / 0.65)))
print("   input resistance of the cell at 1 THz, bit 0 / bit 1: %s ohm um" % " / ".join("%.1f%+.1fi" % ((Line(b).Zin(f0) * 1e6).real, (Line(b).Zin(f0) * 1e6).imag) for b in bits))
