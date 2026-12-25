# -*- coding: utf-8 -*-
"""P5: a floating metal strip over the crest end of one cell that continues as the S gate under the next cell.
Two-dimensional electrostatics (x along the cell, z through the stack; every quantity per metre of width), finite differences, step 1 nm, hBN eps 3.32 everywhere, air above on request.
Cross-section A (cell 1):  sheet at z = 0 ; S gate and bottom gate below (5 and 10 nm) ; above it, 5 nm away (or d1), the strip over the last l1 nm, then a slit, then the clock gate.
Cross-section B (cell 2):  the strip lies 5 nm below sheet 2 over l2 nm between two neighbour S gates (slits) ; bottom gate 5 nm below it ; clock gate 5 nm above sheet 2.
The capacitances of A and B are put together with the strip floating (its lead between the cells adds C_lead).  The sheets are metals with a quantum capacitance in series (kinetic or
fluid pressure): the charge they show is found with it.  Result: swing of density asked for in cell 2 (by plates and by the field) per swing of density in the crest end of cell 1, and the load."""
import json
import math
import os
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

HERE = os.path.dirname(os.path.abspath(__file__))
EPS0, E = 8.8541878128e-12, 1.602176634e-19
EPS = 3.32
C0 = EPS * EPS0 / 5e-9                                                     # one 5-nm plate, F/m^2


def capacitance(conds, x0, x1, z0, z1, d=1.0, eps_air_above=None):
    """conds: list of (name, xa, xb, za, zb) in nm (a line if za == zb).  Walls: natural (no flux) left and right, top and bottom grounded far away.
    Returns names and the Maxwell matrix C (F per metre of width)."""
    nx, nz = int(round((x1 - x0) / d)) + 1, int(round((z1 - z0) / d)) + 1
    lab = -np.ones((nx, nz), int)
    for k, (nm, xa, xb, za, zb) in enumerate(conds):
        ia, ib = int(round((xa - x0) / d)), int(round((xb - x0) / d))
        ja, jb = int(round((za - z0) / d)), int(round((zb - z0) / d))
        lab[max(ia, 0):min(ib, nx - 1) + 1, max(ja, 0):min(jb, nz - 1) + 1] = k
    epsz = np.full(nz - 1, EPS)                                              # between nodes j, j+1
    epsn = np.full(nz, EPS)                                                  # for bonds along x at node height j (mean of the two halves)
    if eps_air_above is not None:
        ja = int(round((eps_air_above - z0) / d))
        epsz[ja:] = 1.0
        epsn[ja + 1:] = 1.0
        epsn[ja] = (EPS + 1) / 2
    idx = np.arange(nx * nz).reshape(nx, nz)
    I, J, V = [], [], []

    def bond(a, b, g):
        I.extend([a, a, b, b]); J.extend([a, b, b, a]); V.extend([g, -g, g, -g])
    I0, J0, V0 = [], [], []
    a, b = idx[:-1, :].ravel(), idx[1:, :].ravel()
    g = np.tile(epsn, nx - 1)
    I0 += [a, a, b, b]; J0 += [a, b, b, a]; V0 += [g, -g, g, -g]
    a, b = idx[:, :-1].ravel(), idx[:, 1:].ravel()
    g = np.tile(epsz, nx)
    I0 += [a, a, b, b]; J0 += [a, b, b, a]; V0 += [g, -g, g, -g]
    A = sp.csr_matrix((np.concatenate(V0), (np.concatenate(I0), np.concatenate(J0))), shape=(nx * nz,) * 2)
    fix = lab.ravel() >= 0
    gnd = np.zeros((nx, nz), bool)
    gnd[:, 0] = True
    gnd[:, -1] = True
    fix_all = fix | gnd.ravel()
    fr = np.where(~fix_all)[0]
    lu = sla.splu(A[fr][:, fr].tocsc())
    n = len(conds)
    C = np.zeros((n, n))
    for k in range(n):
        u = np.zeros(nx * nz)
        u[lab.ravel() == k] = 1
        u[fr] = lu.solve(-(A[fr] @ u))
        q = A @ u
        for m in range(n):
            C[m, k] = q[lab.ravel() == m].sum() * EPS0
    return [c[0] for c in conds], C


def cell_a(l1, d1=5, t=10, slit=10, over=300, air=None):
    """crest end of cell 1: sheet from -l_sheet to 0 (its closed end at x = 0); strip over the last l1 nm (reaching 5 nm past the end), clock gate beyond the slit.
    The sheet is cut in two electrodes: the part under the strip and slit (sheet1) and the rest (rest)."""
    L = l1 + slit + over
    conds = [("bottom", -L, 60, -10 - 5, -10), ("S", -L, 0, -5 - 1, -5),
             ("sheet1", -l1, 0, 0, 0), ("rest", -L, -l1 - 1, 0, 0),
             ("strip", -l1, 5, d1, d1 + t), ("clock", -L, -l1 - slit, 5, 5 + t)]
    return capacitance(conds, -L, 200, -60, 200, eps_air_above=air)


def cell_b(l2, slit=10, over=200, d=5):
    """gate stretch of cell 2: sheet 2 at z = 0 (part over the strip: sheet2; the rest: rest2), strip 1 nm thick at -5..-6 between neighbour S gates, bottom gate at -11 (5 nm under it),
    clock gate at +5"""
    h = l2 / 2 + slit + over
    conds = [("bottom", -h, h, -5 - 1 - 5 - 5, -5 - 1 - 5), ("strip", -l2 / 2, l2 / 2, -6, -5),
             ("Sl", -h, -l2 / 2 - slit, -6, -5), ("Sr", l2 / 2 + slit, h, -6, -5),
             ("sheet2", -l2 / 2, l2 / 2, 0, 0), ("rest2l", -h, -l2 / 2 - 1, 0, 0), ("rest2r", l2 / 2 + 1, h, 0, 0), ("clock", -h, h, 5, 10)]
    return capacitance(conds, -h, h, -60, 60)


# quantum capacitance per area at density 1e12: G_S = C_q/C(over an S stretch, two plates) = 2.336
CQ = 2.33562 * 2 * C0


def transfer(l1, l2, d1=5.0, Clead=0.0, slit=10, verbose=False, air=20.0):
    """lengths in nm.  Drive: the electrochemical swing g1 (one value) of the electrons under the strip in cell 1, all gates and the other electrons held, strip floating.
    Unknown potentials: strip Vs, phi1, phi2 (electric potential of the sheets).  Charges: sheet i: Q_i = C_q A_i (phi-type law) Q_i = -C_q A_i (phi_i - g_i), with g2 = 0."""
    na, A = cell_a(l1, d1=int(d1), slit=slit, air=air)
    nb, B = cell_b(l2, slit=slit)
    ia, ib = {n: i for i, n in enumerate(na)}, {n: i for i, n in enumerate(nb)}
    a, b = l1 * 1e-9, l2 * 1e-9
    Css1, C11, C1s = A[ia["strip"], ia["strip"]], A[ia["sheet1"], ia["sheet1"]], A[ia["sheet1"], ia["strip"]]
    Css2, C22, C2s = B[ib["strip"], ib["strip"]], B[ib["sheet2"], ib["sheet2"]], B[ib["sheet2"], ib["strip"]]
    # unknowns Vs, phi1, phi2
    M = np.array([[Css1 + Css2 + Clead, C1s, C2s],
                  [C1s, C11 + CQ * a, 0.0],
                  [C2s, 0.0, C22 + CQ * b]])
    Vs, p1, p2 = np.linalg.solve(M, [0.0, CQ * a, 0.0])
    q1 = C11 * p1 + C1s * Vs                                                 # charge swing of the sheet under the strip (per m of width)
    q2 = C22 * p2 + C2s * Vs
    n1, n2 = -q1 / a, -q2 / b                                                # as swings of (minus) density, in C/m^2
    asked = C0 * Vs                                                          # density asked for in cell 2 by plates (plan's meaning): C0 Vs
    # capacitance seen by sheet 1 under the strip, against the same end under a held clock gate
    ceff = q1 / p1 / a
    held = (C11) / a
    out = dict(l1=l1, l2=l2, d1=d1, Vs_over_phi1=Vs / p1, asked_per_n1=abs(asked / (q1 / a)), got_per_n1=abs(n2 / n1), Ceff=ceff / C0, Cheld=held / C0,
               strip_to_sheet1=-C1s / (C0 * a * 5.0 / d1), strip_other_A=(Css1 + C1s) / (C0 * a), strip_to_sheet2=-C2s / (C0 * b), strip_other_B=(Css2 + C2s) / (C0 * b),
               Cstrip_fF_per_um=(Css1 + Css2 + Clead) * 1e15 * 1e-6)
    return out


def plates(l1, l2, d1=5.0):
    """parallel plates only, sheets without quantum capacitance: Vs/phi1 = l1 k/(l1 k + 2 l2), k = 5/d1"""
    k = 5.0 / d1
    x = l1 * k / (l1 * k + 2 * l2)
    c1 = 1 + k * (1 - x)                                                     # sheet 1 to the S gate below and to the strip
    return x, x / c1


if __name__ == "__main__":
    t0 = time.time()
    # tests: plate capacitor
    nm, C = capacitance([("a", -200, 200, 0, 0), ("b", -200, 200, 5, 5)], -200, 200, -60, 60)
    print("test: plates 5 nm apart, no edges: C_ab/(C0 A) = %.6f ; C_aa + C_ab (to the far walls) %.4f of it (expected 5/60 = 0.0833)" % (-C[0, 1] / (C0 * 400e-9), (C[0, 0] + C[0, 1]) / (C0 * 400e-9)))
    out = []
    print("C0 = %.3f mF/m^2 = %.2f fF per um^2.  One plate at 5 nm.  Columns: potential of the strip per potential of sheet 1; density ASKED for in cell 2 by plates, per density swing under the strip; in dB; density really moved in cell 2 per density swing in cell 1; capacitance that sheet 1 feels there, over that with a held gate; [parallel plates: asked per swing]" % (C0 * 1e3, C0 * 1e3))
    for d1 in (5, 2):
        for l1, l2 in ((60, 60), (110, 110), (110, 60), (136, 136), (136, 60), (200, 110), (200, 60), (300, 110), (300, 60)):
            r = transfer(l1, l2, d1=d1)
            x, y = plates(l1, l2, d1)
            out.append(dict(r, plates=y))
            print("   d1 %d nm, strip %3d nm over cell 1, %3d nm under cell 2:  Vs/phi1 %.3f  asked %.3f (%.1f dB)  moved %.3f  C %.2f -> %.2f  [plates %.3f]  strip's whole capacitance %.2f fF per um of width" % (
                d1, l1, l2, r["Vs_over_phi1"], r["asked_per_n1"], 20 * math.log10(r["asked_per_n1"]), r["got_per_n1"], r["Cheld"], r["Ceff"], y, r["Cstrip_fF_per_um"]), flush=True)
    r = transfer(136, 60, d1=5)
    print("detail (136/60): strip to sheet 1 %.3f of plates, strip to other electrodes in A %.3f C0 l1, strip to sheet 2 %.3f of plates, strip to other electrodes in B %.3f C0 l2 (plates: 1)" % (r["strip_to_sheet1"], r["strip_other_A"], r["strip_to_sheet2"], r["strip_other_B"]))
    for Cl in (0.05, 0.1, 0.2, 0.5):
        r = transfer(200, 60, d1=5, Clead=Cl * 1e-15 / 1e-6)
        print("   with %.2f fF per um of width in the lead between the cells (200/60, 5 nm): asked %.3f (%.1f dB)" % (Cl, r["asked_per_n1"], 20 * math.log10(r["asked_per_n1"])))
    json.dump(out, open(os.path.join(HERE, "p5_strip.json"), "w"), indent=1)
    print("time %.0f s" % (time.time() - t0))
