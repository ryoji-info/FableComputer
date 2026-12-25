# -*- coding: utf-8 -*-
"""Test 0: my own algebra of law G, by numbers (no time stepping).
(a) h u and B are the two derivatives of one energy  H(h, p) = integral (so that the ideal law keeps the energy): d(h u)/dh = dB/dp;  (b) wave speeds from finite differences of the fluxes against my closed form;
(c) small wave: c^2 = K h_s under both laws;  (d) P3 of round 1's physics report: +0.159, +0.323, +0.493 per ps at drifts 0.1, 0.2, 0.3 v_F (graphene's fluid) and +0.316, +0.625, +0.918 (constant mass), sheet of 315 nm, g of 5/5/5;
(e) closed form of b(X) against the definition X = b G(b)."""
from model2 import *

rng = np.random.default_rng(1)
h, b = rng.uniform(0.3, 2.5, 2000), rng.uniform(-0.95, 0.95, 2000)
u = VF_ * b
p = p_of(h, u)
u2, Bk, G, r = lawG(h, p)
print("(e) u from p against u: largest difference %.1e;  G against (1-b^2)^(-1/4): %.1e" % (np.abs(u2 - u).max(), np.abs(G - (1 - b * b) ** -0.25).max()))
hs = rng.uniform(0.6, 2.0, 2000)
m = np.sqrt(hs)
K = rng.uniform(0.25, 0.6, 2000)
E_ = m * K - VF_ ** 2 / (2 * m)
hu = lambda h, p: h * lawG(h, p)[0]
B = lambda h, p: lawG(h, p)[1] - m * VF_ ** 2 + E_ * (h - hs)
d = 1e-5
dq_dh, dq_dp = (hu(h + d, p) - hu(h - d, p)) / (2 * d), (hu(h, p + d) - hu(h, p - d)) / (2 * d)
dB_dh, dB_dp = (B(h + d, p) - B(h - d, p)) / (2 * d), (B(h, p + d) - B(h, p - d)) / (2 * d)
print("(a) d(hu)/dh - dB/dp: largest %.1e" % np.abs(dq_dh - dB_dp).max())
nup = NU0 / TEE
a, c2, n = wave_numbers("G", h, u, m, K, nup)
print("(b) a: %.1e;  c2: %.1e" % (np.abs(a - dq_dh).max(), np.abs(c2 - dq_dp * dB_dh).max()))
# the full 3 x 3 matrix with the stress, eigenvalues against the cubic
bad = 0.0
for i in range(300):
    uh = (lawG(h[i] + d, p[i])[0] - lawG(h[i] - d, p[i])[0]) / (2 * d)
    up = (lawG(h[i], p[i] + d)[0] - lawG(h[i], p[i] - d)[0]) / (2 * d)
    A = np.array([[dq_dh[i], dq_dp[i], 0], [dB_dh[i], dB_dp[i], -m[i] / h[i]], [-nup * h[i] * uh, -nup * h[i] * up, 0]])
    l = np.linalg.eigvals(A)
    f = l * ((l - a[i]) ** 2 - c2[i] - n[i]) + n[i] * u[i]
    bad = max(bad, np.abs(f).max())
print("    cubic at the eigenvalues of the 3 x 3 matrix: largest %.1e" % bad)
a0, c20, n0 = wave_numbers("G", hs, 0.0 * hs, m, K, nup)
print("(c) c2 at rest against K h_s: %.1e;  n against nu0/tau_ee: %.1e" % (np.abs(c20 - K * hs).max(), np.abs(n0 - nup).max()))
g = g_of(2.5)
print("(d) g of 5/5/5: %.4f.  Fluid with pressure and plate capacitor: c^2 = v^2 (1 + g)/2" % g)
Kf = VF_ ** 2 * (1 + g) / 2
for law, ref in (("G", (0.159, 0.323, 0.493)), ("M", (0.316, 0.625, 0.918))):
    print("    law %s: " % law + ", ".join("%.4f (report %.3f)" % (channel_rate(law, 315.0 / LU, 1.0, x * VF_, 1.0, Kf)[0] / F0, y) for x, y in zip((0.1, 0.2, 0.3), ref)), "per ps;  frequency at rest %.4f THz" % (channel_rate(law, 315.0 / LU, 1.0, 1e-9, 1.0, Kf)[1] / W0))
    print("       the same from the determinant (no friction, no viscosity): " + ", ".join("%.4f" % (channel_exact(law, 315.0 / LU, 1.0, x * VF_, 1.0, Kf)[0] / F0) for x in (0.1, 0.2, 0.3)))
print("stiffness of 5/5/5 over S, gap: %.6f %.6f (plan 0.361032, 0.430922);  V0 = %.4f V" % (stiff(1.0, stack((5, 5, 5))[0]), stiff(1.0, stack((5, 5, 5))[1]), V0))
