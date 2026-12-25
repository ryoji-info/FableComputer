# -*- coding: utf-8 -*-
"""Test c again: uniform channel with a drift between ideal ends (density kept and no stress of the entering fluid at x = 0, current kept at x = L), started from the exact linear mode of my own formula, so that no overtone disturbs the reading.
Both laws, with and without losses.  Rate from the signal at the drain end over 6 periods (two-term recursion).
usage: t1c_channel.py [p] [n1 n2 n3]"""
import sys

from tdg2 import *

p = int(sys.argv[1]) if len(sys.argv) > 1 else 5
ne = tuple(int(v) for v in sys.argv[2:5]) if len(sys.argv) > 4 else (3, 2, 2)


def mode(law, L, h, J, m, K, tau, nu0):
    """exact mode near the quarter wave: s, and functions dh(x), dv(x), dP(x)"""
    s = complex(*channel_exact(law, L, h, J, m, K, tau, nu0))
    u = J / h
    nh = nu0 / (1 + s * TEE)
    if law == "M":
        A0 = np.array([[s, 0, 0], [-u / tau, s + 1 / tau, 0], [0, 0, 1]], complex)
        A1 = np.array([[0, 1, 0], [K * h - u * u, 2 * u, -1], [nh * u, -nh, 0]], complex)
        pu, ph = 1.0, 0.0
    else:
        b2 = (u / VF_) ** 2
        G = (1 - b2) ** -0.25
        r = math.sqrt(h)
        Mb, E_ = G ** 5 * (1 - b2 / 2), m * K - VF_ ** 2 / (2 * m)
        Bu, Bh = 0.5 * r * u * G ** 5, VF_ ** 2 * G / (2 * r) + E_
        pu, ph = r * Mb / h, r * u * G / (2 * h) - r * Mb * u / h
        bu, bh = Bu / h, Bh - Bu * u / h
        fr = s + 1 / tau
        A0 = np.array([[s, 0, 0], [fr * ph, fr * pu, 0], [0, 0, 1]], complex)
        A1 = np.array([[0, 1, 0], [bh, bu, -m / h], [nh * u, -nh, 0]], complex)
    k, v = np.linalg.eig(-np.linalg.solve(A1, A0))
    M = np.array([v[0], v[2], v[1] * np.exp(k * L)])
    c = np.linalg.svd(M / np.abs(M).max(1, keepdims=True))[2][-1].conj()
    f = lambda i: (lambda x: sum(c[j] * v[i, j] * np.exp(k[j] * x) for j in range(3)))
    a = 1 / f(0)(L)
    return s, lambda x: a * f(0)(x), lambda x: a * (pu * f(1)(x) + ph * f(0)(x)), lambda x: a * f(2)(x)


L = 315.0
ln = (L * 0.4, L * 0.3, L * 0.3)
K5 = float(stiff(1.0, stack((5, 5, 5))[0]))
tic = time.time()
print(time.strftime("%Y-%m-%d %H:%M:%S"), "elements %s degree %d" % (ne, p))
for name, K, tau, nu0, h0 in (("P3's sheet (g of 5/5/5, plate capacitor), no friction, hardly any viscosity", VF_ ** 2 * (1 + g_of(2.5)) / 2, 1e9, 1e-4, 1.0), ("the plan's stiffness 5/5/5, 0.85 ps, viscosity", K5, TAU, NU0, 1.0),
                              ("the same at the density 1.5", K5, TAU, NU0, 1.5)):
    for law in ("G", "M"):
        b = (1e-6, 0.1, 0.2, 0.3)
        rows = [dict(geom="quarter", stack=(5, 5, 5), len=ln, lev={"T": h0 - 1}, Kflat=K, J=x * VF_ * h0, src="both", tau=tau, nu0=nu0, law=law, dr=[]) for x in b]
        d = DG(rows, ne=ne, p=p)
        hr = d.h.copy()
        a = 1e-6
        sx = []
        for j, x in enumerate(b):
            s, fh, fv, fP = mode(law, L / LU, h0, x * VF_ * h0, math.sqrt(h0), K, tau, nu0)
            sx.append(s)
            d.h[:, :, j] += a * fh(d.x[:, :, j]).real
            d.v[:, :, j] += a * fv(d.x[:, :, j]).real
            d.P[:, :, j] += a * fP(d.x[:, :, j]).real
        ts, ys = [], []
        for i in range(6 * d.npp):
            ts.append(d.t), ys.append((d.h[-1, -1] - hr[-1, -1]) / a)
            d.step1()
        ys = np.array(ys)
        m_ = d.npp // 16
        out = []
        for j in range(len(b)):
            y = ys[:, j][::m_]
            A = np.stack([y[1:-1], y[:-2]], 1)
            c = np.linalg.lstsq(A, y[2:], rcond=None)[0]
            z = np.roots([1, -c[0], -c[1]])
            s = np.log(z[np.argmax(z.imag)] + 0j) / (m_ * d.dt)
            out.append((s.real / F0, s.imag / W0, sx[j].real / F0, sx[j].imag / W0))
        print("%s, law %s:" % (name, law))
        print("   rate per ps (exact): " + ";  ".join("b %.1f %.4f (%.4f)" % (x, q[0], q[2]) for x, q in zip(b, out)) + "   frequency, THz: " + ", ".join("%.4f (%.4f)" % (q[1], q[3]) for q in out))
        print("   change by the drift: " + ", ".join("%+.4f (%+.4f)" % (q[0] - out[0][0], q[2] - out[0][2]) for q in out[1:]), "  %.0f s" % (time.time() - tic), flush=True)
