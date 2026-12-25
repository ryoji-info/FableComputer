# -*- coding: utf-8 -*-
"""P5, second part: two arms joined by a floating metal strip, solved together (linear, 1 THz).
Cell 1 is driven by its clock (top gate).  The strip lies 5 nm over the crest end of cell 1 (it replaces the clock gate there) and continues as a stretch of S gate 5 nm under cell 2.
Cell 2 has its clock gate held (no clock), so that its wave comes from the strip only.
One-dimensional line as in p1_2d.py: friction GAMMA = 2/(1.18 ps) (the damping of the plan's odd wave), sheet between two plates, quantum capacitance in, all other gates held.
Lengths are x 0.88 of M0 so that this line rings at 1 THz.
Energies in units of E_F/2 = 58.31 meV; plates: potential energy of the sheet Phi = -(weights of the two gates) + G M0, G = C_q/C.
Results: size of the wave at the closed end of cell 2 per size at that of cell 1 (with strip), size in cell 1 with and without the strip, share of the clock's power that leaves through the strip."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka

GAM = 2 / 1.18
W0 = 2 * math.pi
U0 = 58.31e-3                                                              # V
F1 = ka.F_of(1.0, 353.0)
CQ = 2.33562 * 2.0                                                         # C_q per area at density 1, T = 0, in units of C0 (one 5-nm plate)
C0 = 3.32 * 8.8541878128e-12 / 5e-9


def cell(L, n_of, up_of, down_of, d=2.0, left="odd"):
    """returns the grid and the operators.  up_of/down_of(x): (capacitance over C0, name of the gate) of the plate above and below"""
    m = int(round(L / d))
    dx = L / m
    x = (np.arange(m) + 0.5) * dx
    k = np.array([math.sqrt(n_of(v)) * ka.F_of(n_of(v), 353.0) for v in x])
    up = [up_of(v) for v in x]
    dn = [down_of(v) for v in x]
    return dict(x=x, dx=dx, k=k, up=up, dn=dn, left=left)


def chain(f=1.0, l1=120.0, l2=60.0, where="end", s=0.88, strip=True, stray=0.1, lv1=(0.4, 0.0), lv2=(0.4, 0.0), s1=None, s2=None):
    """stray: other capacitance of the strip per width in units of C0 l (relative to the whole strip length).  where: the strip lies under the 'end' or at the 'node' of cell 2"""
    w = W0 * f
    Dw = ka.VF ** 2 / 2 / (GAM - 1j * w)
    a, g, o = 136.056 * s, 85.290 * s, 136.056 * s
    L = a + g + o

    def mk(lv, strip_up=None, strip_down=None, sc=1.0):
        a, g, o = 136.056 * s * sc, 85.290 * s * sc, 136.056 * s * sc
        L = a + g + o
        n = lambda v: 1 + (lv[0] if v < a else 0.0 if v < a + g else lv[1])
        up = lambda v: (1.0, "strip") if strip_up and strip_up[0] <= v <= strip_up[1] else (1.0, "clock")
        dn = lambda v: (1.0, "strip") if strip_down and strip_down[0] <= v <= strip_down[1] else (1.0, "held") if (v < a or v > a + g) else (0.5, "held")
        return cell(L, n, up, dn)
    s1, s2 = s1 or 1.0, s2 or 1.0
    c1 = mk(lv1, (L * s1 - l1, L * s1 + 1) if strip else None, sc=s1)
    c2 = mk(lv2, None, ((L * s2 - l2, L * s2 + 1) if where == "end" else (0, l2)) if strip else None, sc=s2)
    N1, N2 = len(c1["x"]), len(c2["x"])
    N = N1 + N2 + 1                                                         # last unknown: potential energy of an electron on the strip, Es = -e V_strip
    M = np.zeros((N, N), complex)
    b = np.zeros(N, complex)
    st = N - 1
    clock1 = 1.0                                                            # potential energy of an electron on the clock gate of cell 1 (arbitrary unit), cell 2: 0
    Cs = 0.0
    for c, o0, clk in ((c1, 0, clock1), (c2, N1, 0.0)):
        m = len(c["x"])
        for i in range(m):
            q = o0 + i
            k = c["k"][i]
            ct = c["up"][i][0] + c["dn"][i][0]
            # sheet: Phi = (Cu Eu + Cd Ed)/ct + (CQ/ct) k M0 ;  g = M0 + Phi ;  density h = k M0 = k (g - Phi_ext)/(1 + CQ k/ct)
            fac = k / (1 + CQ * k / ct)
            c0 = -1j * w * fac * c["dx"]
            M[q, q] += c0
            for cc, nm in (c["up"][i], c["dn"][i]):
                if nm == "clock":
                    b[q] += c0 * cc / ct * clk
                elif nm == "strip":
                    M[q, st] -= c0 * cc / ct
                    # charge of the strip (in units C0 * E per nm of length): sum cc (Phi - Es) dx + stray = 0 ;  Phi = ext + CQ/ct h
                    # Phi_i = (sum of plates)/ct + CQ/ct * fac (g - ext)
                    for cc2, nm2 in (c["up"][i], c["dn"][i]):
                        share = cc2 / ct * (1 - CQ / ct * fac)
                        if nm2 == "strip":
                            M[st, st] += cc * c["dx"] * share
                        elif nm2 == "clock":
                            b[st] -= cc * c["dx"] * share * clk
                    M[st, q] += cc * c["dx"] * CQ / ct * fac
                    M[st, st] -= cc * c["dx"]
                    Cs += cc * c["dx"]
            if i + 1 < m:
                t = Dw / (c["dx"] / 2 / c["k"][i] + c["dx"] / 2 / c["k"][i + 1])
                M[q, q] += t; M[q, q + 1] -= t; M[q + 1, q + 1] += t; M[q + 1, q] -= t
            if i == 0:
                M[q, q] += Dw * c["k"][0] / (c["dx"] / 2)
    if strip:
        # under cell 2 the strip has the bottom gate 5 nm below it (one plate over l2), and the stray part
        M[st, st] -= l2 * 1.0 + stray * (l1 + l2)
    else:
        M[st, st] = 1.0
    u = np.linalg.solve(M, b)
    out = {}
    es = u[st]
    res = []
    for c, o0, clk in ((c1, 0, clock1), (c2, N1, 0.0)):
        g = u[o0:o0 + len(c["x"])]
        ext = np.array([sum(cc * (clk if nm == "clock" else es if nm == "strip" else 0.0) for cc, nm in (c["up"][i], c["dn"][i])) / (c["up"][i][0] + c["dn"][i][0]) for i in range(len(g))])
        ct = np.array([c["up"][i][0] + c["dn"][i][0] for i in range(len(g))])
        h = c["k"] / (1 + CQ * c["k"] / ct) * (g - ext)
        # power lost by friction: (1/2) Re(1/mobility) |current|^2 ; current J = - Dw k dg/dx (density units x nm/ps)
        J = -Dw * (c["k"][1:] + c["k"][:-1]) / 2 * np.diff(g) / c["dx"]
        J0 = -Dw * c["k"][0] * g[0] / (c["dx"] / 2)
        kk = (c["k"][1:] + c["k"][:-1]) / 2
        loss = 0.5 * (np.sum(abs(J) ** 2 / kk) * c["dx"] + abs(J0) ** 2 / c["k"][0] * c["dx"] / 2) * GAM / (ka.VF ** 2 / 2)
        res.append((h, loss, g, ext))
    return dict(y1=res[0][0][-1], y2=res[1][0][-1], loss1=res[0][1], loss2=res[1][1], es=es, h1=res[0][0], h2=res[1][0])


if __name__ == "__main__":
    ref = chain(strip=False)
    print("line without a strip, clock gate over the whole arm: size at the closed end of cell 1 %.4f (per unit of the clock's potential energy, E_F/2), loss %.4g" % (abs(ref["y1"]), ref["loss1"]))
    fs = np.linspace(0.8, 1.25, 46)
    ys = [abs(chain(f, strip=False)["y1"]) for f in fs]
    print("   it peaks at %.2f THz" % fs[int(np.argmax(ys))])
    out = []
    for where in ("end", "node"):
        for l1, l2 in ((60, 60), (120, 60), (120, 120), (200, 60), (200, 120), (300, 60), (300, 120)):
            r = chain(l1=l1, l2=l2, where=where)
            # lengthen/shorten cell 1?  report as it is and at the frequency where cell 2 answers best
            a21 = abs(r["y2"] / r["y1"])
            out.append(dict(where=where, l1=l1, l2=l2, y1=abs(r["y1"]), y1_free=abs(ref["y1"]), ratio=a21, share=r["loss2"] / (r["loss1"] + r["loss2"])))
            print("   strip %3d nm over the end of cell 1, %3d nm under the %s of cell 2: wave in cell 1 %.3f of the free one; wave in cell 2 per wave in cell 1 %.3f (%.1f dB); share of the power lost in cell 2 %.3f; so extra damping of cell 1 %.1f %%" % (
                l1, l2, where, abs(r["y1"] / ref["y1"]), a21, 20 * math.log10(a21), r["loss2"] / (r["loss1"] + r["loss2"]), 100 * r["loss2"] / r["loss1"]))
    # check of the energy balance: power given by the clock gate to cell 1 = both losses
    for l1, l2 in ((120, 60), (300, 60)):
        for st in (0.0, 0.1, 0.3, 0.6):
            r = chain(l1=l1, l2=l2, stray=st)
            print("   stray %.1f of the strip's plate capacitance, %d/%d nm, end: wave ratio %.3f (%.1f dB), cell 1 keeps %.3f" % (st, l1, l2, abs(r["y2"] / r["y1"]), 20 * math.log10(abs(r["y2"] / r["y1"])), abs(r["y1"] / ref["y1"])))
    print("with both cells tuned again by one factor each for their lengths (cell 1 for its largest wave, then cell 2 for the largest wave ratio):")
    sg = np.arange(0.9, 1.5001, 0.02)
    y0 = max(abs(chain(strip=False, s1=float(q))["y1"]) for q in np.arange(0.9, 1.2, 0.01))
    for l1, l2 in ((40, 40), (60, 60), (90, 60), (120, 60), (120, 120), (200, 60)):
        b1 = max(sg, key=lambda q: abs(chain(l1=l1, l2=l2, s1=float(q))["y1"]))
        b2 = max(sg, key=lambda q: abs(chain(l1=l1, l2=l2, s1=float(b1), s2=float(q))["y2"] / chain(l1=l1, l2=l2, s1=float(b1), s2=float(q))["y1"]))
        r = chain(l1=l1, l2=l2, s1=float(b1), s2=float(b2))
        out.append(dict(tuned=True, l1=l1, l2=l2, s1=float(b1), s2=float(b2), y1=abs(r["y1"]), y1_free=y0, ratio=abs(r["y2"] / r["y1"]), share=r["loss2"] / (r["loss1"] + r["loss2"])))
        print("   strip %3d/%3d nm: cell 1 x %.2f, cell 2 x %.2f: wave in cell 1 %.3f of the free one (same clock voltage), wave ratio %.3f (%.1f dB), share of the power in cell 2 %.3f" % (
            l1, l2, b1, b2, abs(r["y1"]) / y0, abs(r["y2"] / r["y1"]), 20 * math.log10(abs(r["y2"] / r["y1"])), r["loss2"] / (r["loss1"] + r["loss2"])))
    json.dump(out, open(os.path.join(HERE, "p5_chain.json"), "w"), indent=1)
