# How many conditions may the model set at its source end?  (Paper, Section 6.11 and Appendix A.1.)
# With h the density, q the flow, P the viscous stress, u = q/h, c^2 = K h and k = nu0/tau_ee, and away from the edges of the gates,
# the three equations read  d(h, q, P)/dt + M d(h, q, P)/dx = (friction, relaxation)  with
#     M = [[0, 1, 0], [c^2 - u^2, 2u, -1], [k u, -k, 0]],
# and the speeds l of their three waves solve  l^3 - 2 u l^2 - (c^2 + k - u^2) l + k u = 0.  At x = 0 a wave with l > 0 enters the cell
# and needs a condition; a wave with l < 0 leaves and must have none.  This script checks, over the range of K, h and u of the runs:
#   the cubic against the eigenvalues of M;  two waves enter for u > 0 and one for u <= 0;  the middle speed has the sign of u;
#   for u > 0 density and stress together fix both entering waves;  for u < 0 the density alone fixes the one entering wave, and so
#   does the pressure less the stress (K h^2/2 - P).
# numpy only, under a second.   Orchestrating session, 20 December 2026.   usage: python source_waves.py
import numpy as np

k = 0.01544 / 0.3356; res = 0.0; least = dict(two=9.0, density=9.0, pressure=9.0); n = 0


def M(K, h, u):
    return np.array([[0, 1, 0], [K * h - u * u, 2 * u, -1], [k * u, -k, 0]], float)


for K in np.linspace(0.25, 1.0, 16):
    for h in np.linspace(0.4, 2.0, 17):
        for u in np.linspace(-0.429, 0.429, 33):
            l = np.linalg.eigvals(M(K, h, u)); assert abs(l.imag).max() < 1e-9
            if K * h <= u * u:                                  # the fluid faster than the gate wave itself: does not occur in the runs
                continue
            l = np.sort(l.real); n += 1; res = max(res, abs(l ** 3 - 2 * u * l ** 2 - (K * h + k - u * u) * l + k * u).max())
            assert (l > 1e-12).sum() == (2 if u > 1e-12 else 1) and (abs(l[1]) < 1e-12 if abs(u) < 1e-12 else np.sign(l[1]) == np.sign(u))
            stress = lambda s: -k * (1 - u / s)                 # the stress that a unit of density carries in a wave of speed s
            if u > 1e-12:
                least["two"] = min(least["two"], abs(stress(l[1]) - stress(l[2])))
            else:
                least["density"] = min(least["density"], 1.0); least["pressure"] = min(least["pressure"], K * h - stress(l[2]))
print("%d states; largest residual of the cubic %.1e; two waves enter for u > 0, one for u <= 0, in every state" % (n, res))
print("determinant of the two conditions for u > 0: at least %.3f; of one condition for u <= 0: density 1, pressure less stress at least %.3f" % (least["two"], least["pressure"]))
for u in (-0.36, -0.30, 0.0, 0.20):
    print("K 0.424, h 0.69, u %+.2f: speeds of the three waves %+.3f, %+.3f, %+.3f" % ((u,) + tuple(np.sort(np.linalg.eigvals(M(0.424, 0.69, u)).real))))
