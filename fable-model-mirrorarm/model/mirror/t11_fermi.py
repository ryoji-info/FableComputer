# -*- coding: utf-8 -*-
"""C4, second sitting: the closed forms of the drifting gas of massless carriers at zero temperature against direct integrals over the filled region of momentum space (lane C).
Filled region: v|p| - u px < mu.  Units v = 1, density n = (g/(2 pi)^2) x area with g = 4, hbar = 1; mass m(n) = p_F/v = sqrt(pi n)."""
import json, math, os
import numpy as np

phi = (np.arange(4000) + 0.5) * 2 * math.pi / 4000          # even points: spectral accuracy for smooth periodic functions
g = 4 / (2 * math.pi) ** 2


def integrals(mu, b):
    pF = mu / (1 - b * np.cos(phi))
    w = 2 * math.pi / len(phi)
    n = g * (pF ** 2 / 2).sum() * w
    M = g * (pF ** 3 / 3 * np.cos(phi)).sum() * w           # momentum per area
    W = g * (pF ** 3 / 3).sum() * w                         # energy per area
    Pi = g * (pF ** 3 / 3 * np.cos(phi) ** 2).sum() * w     # flux of x momentum along x
    j = g * (pF ** 2 / 2 * np.cos(phi)).sum() * w           # current
    return n, M, W, Pi, j


G = lambda b: (1 - b * b) ** -0.25
m = lambda n: math.sqrt(math.pi * n)
out = []
for b in (0.05, 0.14, 0.279, 0.5, 0.8):
    n, M, W, Pi, j = integrals(1.0, b)
    e = dict(b=b, current=j / (n * b) - 1, momentum=M / n / (m(n) * b * G(b)) - 1, energy=W / (n * m(n) * (2 + b * b) * G(b) / 3) - 1, flux=Pi / (n * m(n) * (1 + 2 * b * b) * G(b) / 3) - 1, H=1.0 / (1 - b * b) / (m(n) * G(b)) - 1)
    # dPi = n dH + p d(n u) in two directions of (mu, b), central differences on the integrals themselves
    d = 1e-4
    r = []
    for dm, db in ((1, 0), (0, 1), (1, -0.7)):
        A, B = integrals(1 + d * dm, b + d * db), integrals(1 - d * dm, b - d * db)
        H = lambda s: (1 + s * d * dm) / (1 - (b + s * d * db) ** 2)
        lhs = A[3] - B[3]
        rhs = n * (H(1) - H(-1)) + M / n * (A[4] - B[4])
        r.append(lhs / rhs - 1)
    # dW = u dM + (H - ... ) dn: at fixed momentum per carrier the energy changes by H per carrier
    A, B = integrals(1 + d, b), integrals(1 - d, b)
    dW, dn, dM = A[2] - B[2], A[0] - B[0], A[1] - B[1]
    e["energy theorem dW = mu dn + u dM"] = dW / (1.0 * dn + b * dM) - 1
    e["dPi against n dH + p d(nu), three directions"] = r
    out.append(e)
    print("b %.3f: closed form over integral minus 1:  current %.1e momentum %.1e energy %.1e flux %.1e H %.1e | dW = mu dn + u dM: %.1e | dPi = n dH + p d(nu): %s" % (b, e["current"], e["momentum"], e["energy"], e["flux"], e["H"], e["energy theorem dW = mu dn + u dM"], " ".join("%.1e" % v for v in r)))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t11_fermi.json"), "w"), indent=1)
