"""Review, test 12: how many waves enter the cell at x = 0?  Roots of l^3 - 2 u l^2 - (c2 + k - u^2) l + k u = 0 with l > 0, for flows up to 2.5 times the wave speed.
Also: the wave speed that the short formulas of the first code take when fluid flows out faster than the waves."""
import numpy as np
k = 0.046007; rng = np.random.default_rng(3); n = 200000
u, c2 = rng.uniform(-1.5, 1.5, n), rng.uniform(0.03, 0.7, n)
cnt = np.zeros(n, int); im = 0.0
for i in range(n):
    r = np.roots([1, -2 * u[i], -(c2[i] + k - u[i] ** 2), k * u[i]]); im = max(im, abs(r.imag).max()); cnt[i] = (r.real > 0).sum()
fast = np.abs(u) > np.sqrt(c2 + k)
for nm, m in (("out, slower than the fast wave", (u < 0) & ~fast), ("out, faster than the fast wave", (u < 0) & fast), ("in, slower", (u > 0) & ~fast), ("in, faster", (u > 0) & fast)):
    print("fluid flows %-32s %6d states, waves that enter: %s" % (nm, m.sum(), dict(zip(*np.unique(cnt[m], return_counts=True)))))
print("largest imaginary part of a root %.1e" % im)
for uu, h in ((-0.688, 0.478), (-0.5, 0.6), (-0.4, 0.65)):
    c = 0.4125 * h; ex = max(np.roots([1, -2 * uu, -(c + k - uu ** 2), k * uu]).real); v0 = np.sqrt(c + k); sh = uu + v0 - uu * k / (2 * v0 * max(v0 + uu, 0.05))
    print("u %.3f, density %.3f (K about 0.41): wave speed sqrt(K h + k) %.3f; entering wave exact %.4f, short formula %.4f" % (uu, h, v0, ex, sh))