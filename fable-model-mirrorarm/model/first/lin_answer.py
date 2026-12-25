# -*- coding: utf-8 -*-
"""Linear answer of the quarter cell and of the mirrored arm to the clock, own program on a staggered grid (matrix of lin_noise.py), for test 3: is the distance between the two that the code finds the
effect of the 10-nm edge which the plan gives the cut of the top gate at x = 0?   Output: density at the wall less h_ref there, per unit clock, at the carrier, phase against sin(w0 t).
usage: lin_answer.py      writes lin_answer.json"""
import json
import math
import os

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu

import cellmodel as M
from cellmodel import F0, G, LU, NU0, TAU, TEE, WE, ZU
from lin_noise import profile


def answer(geo, lev, form="P", n=None, R=0.0, gc=0.0, lc=0.0, edge0=10.0, f=F0):
    """complex y per unit clock (phase of the answer to a clock sin(w0 t): y = Im(Z exp(i w0 t))); edge0: 10 to 90 % width of the cut at x = 0 in nm"""
    mir = geo.mirror; n = n or geo.N * 8; x0 = -geo.L if mir else 0.0; dx = (2 if mir else 1) * geo.L / n; s = 2j * math.pi * f
    xc, xf = x0 + (np.arange(n) + 0.5) * dx, x0 + np.arange(n + 1) * dx
    Kc, hc = profile(geo, xc * LU, lev); _, hf = profile(geo, xf * LU, lev); mc, mf = np.sqrt(hc), np.sqrt(hf); mK = mc * Kc
    ax = np.abs(xc * LU); gap = (ax >= geo.b0) & (ax < geo.b1)
    w = np.tanh(xc * LU / (edge0 / (2 * math.atanh(0.8)))) if mir else np.ones(n)
    if form == "V":
        w = w * np.where(gap, 4 / 3, 1.0) * M.MK1 / mK
    psi = mK * w                                                      # m K times the swing of h_ref
    Gc = gc * 0.5 * (np.tanh((xc * LU + lc / 2) / WE) - np.tanh((xc * LU - lc / 2) / WE)) / (lc / LU) if gc else np.zeros(n)
    # unknowns: h' (n), q on the faces with a current, P (n);   phi = m K h' - psi
    faces = np.arange(1, n) if mir else np.arange(0, n); nq = len(faces); iq = np.full(n + 1, -1); iq[faces] = n + np.arange(nq); ip = n + nq + np.arange(n); tot = 2 * n + nq; ih = np.arange(n)
    I, J, V = [], [], []; b = np.zeros(tot, complex)

    def put(i, j, v):
        i, j, v = np.broadcast_arrays(i, j, v); k = np.asarray(j) >= 0; I.append(i[k]); J.append(j[k]); V.append(v[k])
    put(ih, iq[1:], 1 / dx); put(ih, iq[:-1], -1 / dx); put(ih, ih, s + Gc * mK); b[ih] = Gc * psi
    g = faces[faces > 0]; a = hf[g] / mf[g] / dx
    put(iq[g], g, a * mK[g]); put(iq[g], g - 1, -a * mK[g - 1]); b[iq[g]] = a * (psi[g] - psi[g - 1]); put(iq[g], ip[g], -1 / dx); put(iq[g], ip[g - 1], 1 / dx)
    put(iq[faces], iq[faces], s + 1 / TAU)
    if not mir:                                                       # phi(0) = - Zs q0, stress zero there
        a0 = hf[0] / mf[0] / (dx / 2); put(iq[0], 0, a0 * mK[0]); b[iq[0]] = a0 * psi[0]; put(iq[0], ip[0], -2 / dx); put(iq[0], iq[0], a0 * R / ZU)
    put(ip, iq[1:], -NU0 * hc / hf[1:] / dx); put(ip, iq[:-1], NU0 * hc / hf[:-1] / dx); put(ip, ip, 1 + s * TEE)
    X = splu(sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(tot, tot))).solve(b)

    def wall(e):
        c = mc[e] / hc[e] * NU0 * s / (1 + s * TEE); v = mK[e] * X[e] - psi[e] - mc[e] / hc[e] * X[ip[e]]
        return (v - c * psi[e] / mK[e]) / (mK[e] + c)
    return (wall(n - 1) - wall(0)) / 2 if mir else wall(n - 1)


if __name__ == "__main__":
    q, m = M.Geo("quarter"), M.Geo("mirror"); out = []
    t3 = json.load(open(os.path.join(M.HERE, "t3_card.json")))["rows"]
    print("answer per unit clock at the carrier; distance = |mirror - quarter|/|quarter|")
    for form in "PV":
        for lv in (-0.20, 0.40, 0.0):
            zq = answer(q, (lv, 0), form); line = []; r = dict(form=form, level=lv, quarter=[zq.real, zq.imag], mirror={})
            for e in (10.0, 5.0, 2.0, 1.0, 0.5):
                zm = answer(m, (lv, 0), form, edge0=e, n=m.N * (8 if e >= 2 else 32)); r["mirror"]["%g" % e] = [zm.real, zm.imag]
                line.append("%g nm: %.4f, %.2f deg, %.4f" % (e, abs(zm) / abs(zq), np.degrees(np.angle(zm / zq)), abs(zm - zq) / abs(zq)))
            c = [x for x in t3 if x["form"] == form and x["level"] == lv and x["read_end"] == 42.864][0]; cq, cm = complex(*c["quarter"]), complex(*c["mirror"])
            r["code"] = dict(quarter=c["quarter"], mirror=c["mirror"]); out.append(r)
            print("form %s level %+.2f: quarter %.5f at %.3f deg (code %.5f at %.3f). Mirror over quarter (size, angle, distance) by the width of the cut: %s | code, 10 nm: %.4f, %.2f deg, %.4f" % (
                form, lv, abs(zq), np.degrees(np.angle(zq)), abs(cq), np.degrees(np.angle(cq)), "; ".join(line), abs(cm) / abs(cq), np.degrees(np.angle(cm / cq)), c["distance"]))
    json.dump(dict(rows=out), open(os.path.join(M.HERE, "lin_answer.json"), "w"), indent=1)
