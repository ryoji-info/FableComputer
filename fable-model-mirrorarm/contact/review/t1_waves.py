# -*- coding: utf-8 -*-
"""Review, test 1: the waves at the source end and the state at x = 0 in both codes, for the same random states.
Compares (a) speeds and stress per unit of density of the fast and of the slow wave, with numpy.roots as the third opinion;
(b) the whole state (h, q, P) at x = 0 that both codes build from the same inside state, the same contact, the same H0, J, m, K;
(c) whether the state meets the contact law and P = 0 while fluid flows in.
Processor only.  Reads first\\contact_first.py and second\\contact_second.py, changes nothing."""
import os, sys
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import torch
torch.set_num_threads(2)
import contact_first as F
import contact_second as S

rng = np.random.default_rng(20261223)
n = 20000
T = lambda a: torch.tensor(np.asarray(a, float), dtype=torch.float64)
k = S.NU0_353 / S.TEE_353


class Fake:                                  # only what CSim.waves and CSim.close use
    pass


def first(h, q, P, K, m, H0, J, R):
    o = Fake(); B = len(h)
    o.r_k = T(np.full((B, 1), k)); o.Zs = T(R / F.ZU)[:, None]; o.Jr = T(J)[:, None]; o.has_p = False
    o.waves = lambda a, b, c: F.CSim.waves(o, a, b, c)
    a = [T(x)[:, None] for x in (h, q, P, H0, K, m)]
    w = F.CSim.waves(o, a[0], a[1], a[4])
    out = F.CSim.close(o, a[0], a[1], a[2], a[3], a[4], a[5])
    return [x[:, 0].numpy() for x in w], [x[:, 0].numpy() for x in out]


def second(h, q, P, K, m, H0, J, R):
    e = S.Ends(len(h), R=list(R))
    out = e.solve(T(h), T(q), T(P), T(K), T(m * K), e.Z, T(H0), T(J), k)
    u, l, lg = e.waves
    s = -k / lg
    return [x.numpy() for x in (u, l, s * u, k * (u / l - 1.0), -k - lg)], [x.numpy() for x in out]


def table(name, umin, umax):
    hs = rng.choice([0.80, 1.40], n)
    h = hs * rng.uniform(0.35, 1.6, n); u = rng.uniform(umin, umax, n); q = u * h
    K = np.where(hs < 1, 0.361032 * 1.11, 0.361032 * 0.86); m = np.sqrt(hs)       # about the stiffness of the two levels; the test does not need the exact value
    P = rng.uniform(-0.03, 0.03, n); R = rng.choice([0, 20, 57.2, 100, 150, 200], n).astype(float); J = rng.choice([0.0, 0.05975], n)
    # H0 near the inside state (the correction in a run is small) and also far away
    H0 = h + R / F.ZU / (m * K) * (q - J) + rng.normal(0, 0.02, n)
    (u1, c2, l1, s1, Pl1, Ps1), o1 = first(h, q, P, K, m, H0, J, R)
    (u2, l2, s2, Pl2, Ps2), o2 = second(h, q, P, K, m, H0, J, R)
    # numpy.roots for 2000 states
    er = np.zeros((4, 2000)); er2 = np.zeros((4, 2000))
    for i in range(2000):
        D = K[i] * h[i] + k - u[i] ** 2
        r = np.sort(np.roots([1, -2 * u[i], -D, k * u[i]]).real)
        slow = -k * u[i] / (r[0] * r[2]); fast = r[2]
        ex = (fast, slow, K[i] * h[i] - (fast - u[i]) ** 2, K[i] * h[i] - (slow - u[i]) ** 2)
        er[:, i] = np.abs(np.array((l1[i], s1[i], Pl1[i], Ps1[i])) - ex); er2[:, i] = np.abs(np.array((l2[i], s2[i], Pl2[i], Ps2[i])) - ex)
    sub = np.abs(u) < 0.95 * np.sqrt(K * h)
    print("\n%s: u from %.2f to %.2f" % (name, umin, umax))
    print("  against numpy.roots, largest error of (fast speed, slow speed, stress fast, stress slow): first %s | second %s" % (" ".join("%.1e" % x for x in er.max(1)), " ".join("%.1e" % x for x in er2.max(1))))
    d = [np.abs(a - b) for a, b in ((l1, l2), (s1, s2), (Pl1, Pl2), (Ps1, Ps2))]
    print("  first against second, largest (median) difference, flow slower than the wave: " + ", ".join("%s %.1e (%.1e)" % (t, x[sub].max(), np.median(x[sub])) for t, x in zip(("fast speed", "slow speed", "stress fast", "stress slow"), d)))
    print("  typical sizes: fast speed %.3f, slow speed %.4f, stress fast %.4f, stress slow %.4f" % tuple(np.median(np.abs(x[sub])) for x in (l2, s2, Pl2, Ps2)))
    dd = [np.abs(a - b) for a, b in zip(o1, o2)]
    z = R / F.ZU / (m * K)
    for t, sel in (("fluid flows in", (u > 0) & sub), ("fluid flows out", (u <= 0) & sub)):
        if not sel.any():
            continue
        print("  state at x = 0, %s: largest difference between the codes h %.1e, q %.1e, P %.1e; contact law missed by first %.1e, second %.1e; |P| first %.1e, second %.1e; size of the correction h %.3f, q %.3f" % (
            t, *(x[sel].max() for x in dd), np.abs(o1[0] + z * (o1[1] - J) - H0)[sel].max(), np.abs(o2[0] + z * (o2[1] - J) - H0)[sel].max(), np.abs(o1[2][sel]).max(), np.abs(o2[2][sel]).max(), np.abs(o2[0] - h)[sel].max(), np.abs(o2[1] - q)[sel].max()))


print("k = nu0/tau_ee = %.6f" % k)
table("speeds of admissible rows", -0.386, 0.386)
table("small speeds, where noise turns the flow", -0.02, 0.02)
table("fast rows", -0.60, 0.60)
