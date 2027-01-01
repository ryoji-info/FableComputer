# -*- coding: utf-8 -*-
"""Linear answer and thermal noise of the quarter cell and of the mirrored arm, no drift, in the frequency domain (lane C, own program, 23 December 2026).

Time factor exp(s t), s = i w.  Half cell 0 <= x <= L.  h' = departure from the rest density h_s, m = sqrt(h_s), h_ref' = a w(x), eta = h' - a w, phi = m K eta, nu^ = nu0/(1 + s tau_ee):
    s h' + q' = - G phi                              G(x) = g_c p(x): the side contact of PLAN.md, section 3 (its p has the integral 1 over the whole mirrored arm)
    (s + 1/tau) q + m d(phi)/dx - F_visc = 0         F_visc = dP/dx (model) or (1/m) d(m P)/dx ('passive': a pure loss also where the density steps)
    P = nu^ h_s d(q/h_s)/dx
Two unknowns that are continuous everywhere, also where K jumps:  q  and  T = h_s K eta - P:
    q' = [ - T + nu^ q h_s'/h_s - h_s K s a w/(s + G m K) ] / [ h_s K/(s + G m K) + nu^ ]
    T' = - (s + 1/tau) q + phi m'  ( + P m'/m  in the passive form)
integrated from x = 0 to x = L with Runge-Kutta 4, the joints b0 and b1 being grid points.
Ends.  x = L: q(L) = - I (I = current pushed into the cell there).
       x = 0, mirrored arm, odd wave:  phi = 0 and P = 0, both follow from T(0) = 0;     even wave: q(0) = 0
       x = 0, quarter cell with a contact:  phi - share P/m = - Zs q      (share 1 'pres', 0 'dens', 1/2 'half'; as ref/lin_cell.py)
Noise: see sigma()."""
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *            # noqa

SH = dict(dens=0.0, half=0.5, pres=1.0)


class Half:
    def __init__(self, sig_i=0.0, sig_o=0.0, lengths=MAIN, gc=0.0, lc=0.0, clock=None, form="V", passive=False, dx=0.0008, half_top=True, tanh_centre=True):
        """clock: amplitudes on the right half of the cell of  T (top gate, odd: tanh(x/w) through x = 0 in the mirrored arm, 1 everywhere in the quarter cell), So, Si"""
        a, g, o = [v / LU for v in lengths]
        self.b0, self.b1, self.L = a, a + g, a + g + o
        self.sig_i, self.sig_o, self.gc, self.lc, self.passive = sig_i, sig_o, gc, lc, passive
        self.clock, self.form, self.half_top = clock or dict(T=1.0), form, half_top
        self.grid = []
        for lo, hi, gk in ((0, self.b0, G_S), (self.b0, self.b1, G_G), (self.b1, self.L, G_S)):
            n = max(8, int(math.ceil((hi - lo) / dx)))
            x = np.linspace(lo, hi, 2 * n + 1)                            # points and middles
            self.grid.append((self.coef(x, gk), (hi - lo) / n, n))

    def coef(self, x, gk):
        hs = 1 + self.sig_i * edge_i(x, self.b0) + self.sig_o * edge_o(x, self.b1)
        dhs = (-self.sig_i * 0.5 / np.cosh((x - self.b0) / WE) ** 2 + self.sig_o * 0.5 / np.cosh((x - self.b1) / WE) ** 2) / WE
        m = np.sqrt(hs)
        K = K_of(hs, gk)
        G = self.gc * contact_p(x, self.lc) if self.gc > 0 else np.zeros_like(x)
        w = np.zeros_like(x)
        for e, amp in self.clock.items():
            We = {"T": np.tanh(x / WE) if self.half_top else np.ones_like(x), "So": edge_o(x, self.b1), "Si": edge_i(x, self.b0)}[e]
            if self.form == "V":
                share = (4 / 3 if gk is G_G else 1.0) if e == "T" else 1.0
                w = w + amp * We * share * MK1 / (m * K)
            else:
                w = w + amp * We
        return dict(x=x, hs=hs, m=m, K=K, r=dhs / hs, dm=dhs / (2 * m), G=G, w=w)

    def alg(self, c, i, s, nuh, q, T, a):
        den = s + c["G"][i] * c["m"][i] * c["K"][i]
        hK = c["hs"][i] * c["K"][i]
        dq = (-T + nuh * q * c["r"][i] - hK * s * a * c["w"][i] / den) / (hK / den + nuh)
        phi = -c["m"][i] * c["K"][i] * (dq + s * a * c["w"][i]) / den
        return dq, phi, nuh * (dq - q * c["r"][i])

    def f(self, c, i, s, nuh, q, T, a):
        dq, phi, P = self.alg(c, i, s, nuh, q, T, a)
        dT = -(s + 1 / TAU) * q + phi * c["dm"][i]
        if self.passive:
            dT = dT + P * c["dm"][i] / c["m"][i]
        return dq, dT

    def shoot(self, s, q, T, a):
        """s: array of frequencies; q, T: arrays [columns, frequencies]; a: clock amplitude per column [columns, 1]"""
        nuh = NU0 / (1 + s * TEE)
        for c, d, n in self.grid:
            for k in range(n):
                i = 2 * k
                a1 = self.f(c, i, s, nuh, q, T, a)
                a2 = self.f(c, i + 1, s, nuh, q + 0.5 * d * a1[0], T + 0.5 * d * a1[1], a)
                a3 = self.f(c, i + 1, s, nuh, q + 0.5 * d * a2[0], T + 0.5 * d * a2[1], a)
                a4 = self.f(c, i + 2, s, nuh, q + d * a3[0], T + d * a3[1], a)
                q = q + d / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
                T = T + d / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
        c = self.grid[-1][0]
        _, phi, P = self.alg(c, -1, s, nuh, q, T, a)
        return q, T, phi, P

    def start(self, s, end, Zs=0.0, form="pres"):
        """columns: 0 = free wave, 1 = with the clock and amplitude 0 of the free wave"""
        n = len(s)
        z = np.zeros(n, complex)
        a = np.array([[0.0], [1.0]])
        c = self.grid[0][0]
        nuh = NU0 / (1 + s * TEE)
        if end == "odd":
            return np.array([z + 1, z]), np.array([z, z]), a
        if end == "even":
            return np.array([z, z]), np.array([z + 1, z]), a
        q = np.array([z + 1, z])
        m, K, hs, r, w = c["m"][0], c["K"][0], c["hs"][0], c["r"][0], c["w"][0]
        sh = SH[form]
        D = (Zs * q + sh * nuh * q * r / m - m * K * s * a * w / s) / (m * K / s + sh * nuh / m)
        eta = -(D + s * a * w) / s
        return q, hs * K * eta - nuh * (D - q * r), a

    def answer(self, s, end="odd", Zs=0.0, form="pres"):
        """y = h(L) - h_ref(L) per unit clock with a closed end x = L; Z_D = V/I for a current I pushed in at x = L; y_w = V/(m K + nu^ s/m) per unit I (density at the wall that belongs to the wave)"""
        s = np.atleast_1d(np.asarray(s, complex))
        q, T, a = self.start(s, end, Zs, form)
        q, T, phi, P = self.shoot(s, q, T, a)
        c = self.grid[-1][0]
        m, K = c["m"][-1], c["K"][-1]
        k = -q[1] / q[0]                                                   # closed end with the clock
        y = (phi[1] + k * phi[0]) / (m * K)
        V = (phi[0] - P[0] / m) * (-1 / q[0])                               # q(L) = -1
        nuh = NU0 / (1 + s * TEE)
        return dict(y=y, ZD=V, cf=1 / (m * K + nuh * s / m), swing_end=c["w"][-1])


def w_read(x):
    return np.sinc(x - 1) ** 2 + np.sinc(x + 1) ** 2


def fgrid(X):
    xs, ws = [], []
    for a, b, n in [(0, 0.1, 12), (0.1, 0.5, 16)] + [(0.5 + 0.25 * i, 0.75 + 0.25 * i, 12) for i in range(14)] + [(4 + 0.5 * i, 4.5 + 0.5 * i, 10) for i in range(int(2 * (X - 4)))]:
        x, w = np.polynomial.legendre.leggauss(n)
        xs.append(a + (b - a) * (x + 1) / 2)
        ws.append(w * (b - a) / 2)
    return np.concatenate(xs), np.concatenate(ws)


def sigma(geom="mirror", sig_i=0.0, sig_o=0.0, lengths=MAIN, gc=0.0, lc=0.0, R=0.0, X=40.0, dx=0.0008, passive=True, form="pres", detail=False):
    """rms per quadrature of the read phasor for a cell 1 um wide at 353 K.
    Fluctuation-dissipation theorem: a current I pushed into the end does the work V I with V = phi - P/m at the wall, so the open-circuit noise of V has the one-sided density 4 theta Re Z_D.
    Read: phasor over one carrier period, mean square per quadrature = integral of S(f) [sinc^2(f/f0 - 1) + sinc^2(f/f0 + 1)] df, of the density at the wall that belongs to the wave,
    V/(m K + nu^ s/m) (ref/noise_fdt.py).
    Mirrored arm: the output is y = [y(+L) - y(-L)]/2.  Its conjugate current is I/2 into the right end and -I/2 into the left: an odd wave; so Z = Z_D(half cell with an odd centre)/2."""
    c = Half(sig_i, sig_o, lengths, gc, lc, passive=passive, dx=dx)
    x, w = fgrid(X)
    s = 1j * W0 * x
    r = c.answer(s, "odd") if geom == "mirror" else c.answer(s, "contact", R / ZU, form)
    Z = r["ZD"].real * (0.5 if geom == "mirror" else 1.0)
    f = Z * np.abs(r["cf"]) ** 2
    tail = f[-1] / (math.pi ** 2 * X)
    I = float((w * f * w_read(x)).sum() + tail)
    out = math.sqrt(4 * THETA1 * F0 * I)
    return dict(sigma=out, tail=tail / I, smallest_ReZ=float(Z.min())) if detail else out


if __name__ == "__main__":
    t = time.time()
    ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "part7", "contact", "ref", "noise_fdt.json")))
    print("theta %.6e (reference %.6e)" % (THETA1, ref["theta_1um"]))
    con = ref["contacts_ohm_um"]
    for lev in (0.0, -0.2, 0.4):
        for R in (0.0, 57.2, 150.0):
            a = sigma("quarter", lev, R=R)
            b = ref["sigma"]["%+.2f" % lev]["pres"]["wave"][con.index(R)]
            print("quarter level %+.2f R %5.1f: %.6f  reference %.6f  ratio %.6f   %.0f s" % (lev, R, a, b, a / b, time.time() - t), flush=True)
