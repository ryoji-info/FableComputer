# -*- coding: utf-8 -*-
"""E0: (a) a small wave on a sheet at rest is the same under law M and law G, in both programs;  (b) the uniform channel with a drift against the exact formula of law G (own writing of it; t3_dlaw.py of round 1 shows which).

(b) uniform channel: length of Part VI's cell 357.402 nm, stiffness of a 5-nm S stretch, density held at x = 0, current held at x = L, no viscosity.  Waves exp(st + ikx) of law G on the drift u:
    h_t + (h u)_x = 0,   p_t + B_x = -(p - p_s)/tau ,  p = sqrt(h) u G(u/v),  B = v^2 sqrt(h) G - v^2 + E_s (h - 1)      (m_s = h_s = 1)
    s h + ik (h_s u' + u h') = 0,   (s + 1/tau)(p_h h' + p_u u') + ik (B_h h' + B_u u') = 0 ;  ends h' = 0 and q' = h_s u' + u h' = 0."""
import cmath
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gcell as G
import ghalf as N

V, L0 = G.VF_, (2 * G.MAIN[0] + G.MAIN[1]) / G.LU
gS = G.stack_g((5, 5, 0))[0]
K0 = float(G.K_of(1.0, gS))


def exact(u, tau, law="G"):
    """growth and frequency s of the lowest wave"""
    if law == "G":
        b = u / V
        g = (1 - b * b) ** -0.25
        gu = 0.5 * b / (1 - b * b) * g / V                                             # dG/du
        ph, pu, bh, bu = 0.5 * u * g, g + u * gu, 0.5 * V * V * g + K0 - V * V / 2, V * V * gu
    else:
        ph, pu, bh, bu = 0.0, 1.0, K0, u                                              # law M in the velocity form: u_t + (u^2/2 + K h)_x = -(u - u_s)/tau  (friction on q/h: J/h_s stays)
    r = 1 / tau

    def modes(s):
        # h' = 1, u' = -(s + iku)/(ik):   (s + r)(ph ik - pu (s + iku)) + ik (bh ik - bu (s + iku)) = 0
        # powers of k:  k^2: -bh + bu u ;  k: i[(s + r)(ph - pu u) - bu s] ;  1: -(s + r) pu s
        k = np.roots([-bh + bu * u, 1j * ((s + r) * (ph - pu * u) - bu * s), -(s + r) * pu * s])
        return k

    def f(s):
        k1, k2 = modes(s)
        # h' = exp(ik1 x) - exp(ik2 x);  q' = h' i s/k ... from s h + ik q = 0: q = i s h/k
        return cmath.exp(1j * k1 * L0) / k1 - cmath.exp(1j * k2 * L0) / k2
    # start: without friction the two waves run with c+ > 0 > c-
    A, B_, C = pu, ph - pu * u - bu, -(bh - bu * u)
    rt = math.sqrt(B_ * B_ - 4 * A * C)
    cp, cm = (-B_ + rt) / (2 * A), (-B_ - rt) / (2 * A)
    w = math.pi / (L0 * (1 / cp - 1 / cm))
    a = complex(math.log(-cp / cm) * w / math.pi - 0.5 * r, w)
    b_ = a * (1 + 1e-4)
    fa, fb = f(a), f(b_)
    for _ in range(60):
        if fb == fa:
            break
        c = b_ - fb * (b_ - a) / (fb - fa)
        a, fa, b_ = b_, fb, c
        fb = f(b_)
        if abs(b_ - a) < 1e-14:
            break
    return b_, (math.log(-cp / cm) * w / math.pi, w, cp, cm)


def modes_half(row, m, law, kw=None):
    """free odd waves of ghalf.py around the even state at rest (or the drift), from the program's own linearised rates"""
    r = {k: v for k, v in row.items() if k != "dr"}
    c0 = N.Half([r], m, law=law, kw=kw)
    n = c0.n
    M = 3 * n                                                                          # h1 (n), q1 on faces 0..n-1, P1 (n)
    c = N.Half([r] * M, m, law=law, kw=kw)
    y = [v.copy() for v in c.y]
    for k in (3, 4, 5):
        y[k][:] = 0.0
    I = np.eye(n)
    y[3][:, :n], y[4][:n, n:2 * n], y[5][:, 2 * n:] = I, I, I
    d = c.f(y, 0.0)
    A = np.concatenate([d[3], d[4][:n], d[5]])
    s = np.linalg.eigvals(A)
    s = s[(s.imag > 0.05) & (s.real > -1.0)]
    return s[np.argsort(s.imag)]


out = dict(small_wave=[], uniform=[])
print("(a) the lowest waves at rest: s = growth + i frequency (1/time unit), law M and law G, 10-nm edge")
rows = {
    "M220 lengths 5/5/5, no contact": dict(stack=(5, 5, 5), len=G.MAIN, form="V", lev={"Si": 0.4}),
    "M220 with its contact (law G adds the exchange)": dict(stack=(5, 5, 5), len=G.MAIN, form="V", lev={"Si": 0.4}, gc=0.7258, lc=220.0, kappa=0.45),
    "run B": dict(stack=(28.0, 6.0, 50.0), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V"),
}
for name, row in rows.items():
    r = {}
    for law in "MG":
        w = [x["s"] for x in G.free_waves("mirror", row, 3, law=law) if x["parity"] == "-"][:2]
        ww = modes_half(row, 3, law)[:2]
        r[law] = [w, list(ww)]
    d1 = max(abs(a - b) for a, b in zip(r["M"][0], r["G"][0]))
    d2 = max(abs(a - b) for a, b in zip(r["M"][1], r["G"][1]))
    d3 = max(abs(a - b) for a, b in zip(r["G"][0], r["G"][1]))
    out["small_wave"].append(dict(cell=name, first_program_M=[[z.real, z.imag] for z in r["M"][0]], first_program_G=[[z.real, z.imag] for z in r["G"][0]], second_program_M=[[z.real, z.imag] for z in r["M"][1]], second_program_G=[[z.real, z.imag] for z in r["G"][1]],
                                  M_against_G_first=d1, M_against_G_second=d2, first_against_second=d3))
    print("%-50s lowest odd wave M %+.6f %+.6fi;  M against G: first %.1e, second %.1e;  first against second program %.1e" % (name, r["M"][0][0].real, r["M"][0][0].imag, d1, d2, d3), flush=True)

print("(b) uniform channel with a drift, law G, no viscosity")
for J in (0.05975, 0.12, 0.18):
    for tau in (1e9, G.TAU):
        ref, free = exact(J, tau)
        r = dict(J=J, tau=tau, formula=[ref.real, ref.imag], without_friction_growth_and_frequency=[free[0], free[1]], wave_speeds=[free[2], free[3]])
        line = "J %.5f %-11s formula %+.6f %+.6fi" % (J, "no friction" if tau > 1e8 else "tau 3.4359", ref.real, ref.imag)
        for prog in ("first", "second"):
            v = []
            for m in (3, 6):
                row = dict(stack=(5, 5, 0), len=G.MAIN, form="V", J=J, tau=tau, nu0=0.0)
                if prog == "first":
                    M, g, _ = G.rate_matrix("quarter", dict(row, src="density"), m, law="G")
                    s = np.linalg.eigvals(M)
                else:
                    s = modes_half(dict(row, hold=0.0), m, "G")
                s = s[abs(s - ref).argmin()]
                v.append(complex(s))
            ext = (4 * v[1] - v[0]) / 3
            r[prog] = dict(m3=[v[0].real, v[0].imag], m6=[v[1].real, v[1].imag], extrapolated=[ext.real, ext.imag], difference_m6=abs(v[1] - ref), difference_extrapolated=abs(ext - ref))
            line += "; %s: m3 %.1e, m6 %.1e, to zero grid %.1e" % (prog, abs(v[0] - ref), abs(v[1] - ref), abs(ext - ref))
        out["uniform"].append(r)
        print(line, flush=True)
json.dump(out, open(os.path.join(HERE, "t2_linear.json"), "w"), indent=1)
