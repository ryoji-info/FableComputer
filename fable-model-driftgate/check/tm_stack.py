# -*- coding: utf-8 -*-
"""Orchestrator's check, third part: stacks.  Cells with the proportions of G0, lengths
rescaled so that the zero-drift one-way time is a quarter period; graphene mass at the step."""
import math

import tm_check as T

PROP = (109.967, 68.936, 109.967)


def cell_stack(stack, sig1=0.0, sig2=0.0):
    dt, ds, db = stack
    d_s, d_g = T.par(dt, ds), T.par(dt, ds + db)
    c_s, c_g = T.speed_eq1(d_s), T.speed_eq1(d_g)
    tot = sum(PROP)
    fr = [p / tot for p in PROP]
    # one-way time of a cell of unit total length
    t1 = fr[0] / c_s + fr[1] / c_g + fr[2] / c_s
    Ltot = (1.0 / (4 * T.F0)) / t1
    out = []
    for f, d, sg in ((fr[0], d_s, sig1), (fr[1], d_g, 0.0), (fr[2], d_s, sig2)):
        hs = 1.0 + sg
        out.append((f * Ltot, T.stiffness(d, hs), hs))
    return out


def main():
    T.MEXP = 0.5
    print("stack      L_nm   s_S/vF s_gap/vF  J_th    M_th   u0(0.7)/vF  slow/vF  regen_dB  |H|0.7   both-0.1 dB/deg   both+0.1 dB/deg   src-0.1    src+0.1    drn-0.1    drn+0.1   mV/0.1")
    for stack in ((2, 2, 2), (3, 3, 3), (5, 5, 5), (10, 2, 2), (10, 5, 5), (10, 10, 10), (5, 2, 2), (3, 2, 2)):
        base = lambda s1=0.0, s2=0.0, st=stack: cell_stack(st, s1, s2)
        cell = base()
        Jth = T.threshold(lambda J: base(), True)
        c_s = math.sqrt(cell[0][1])
        c_g = math.sqrt(cell[1][1])
        Jw = 0.7 * Jth
        H0 = T.response(T.W0, 0.0, cell, True)
        H7 = T.response(T.W0, Jw, cell, True)
        txt = []
        for s1, s2 in ((-0.1, -0.1), (0.1, 0.1), (-0.1, 0.0), (0.1, 0.0), (0.0, -0.1), (0.0, 0.1)):
            H = T.response(T.W0, Jw, base(s1, s2), True)
            txt.append(f"{T.db(H/H7):+6.2f}/{T.deg(H/H7):+6.1f}")
        mv = 0.1 * T.E * T.N0 / (T.EPS0 * T.EPSZ / (stack[1] * 1e-9)) * 1e3
        L_nm = sum(c[0] for c in cell) * T.LU_NM
        print(f"{stack[0]:>2}/{stack[1]}/{stack[2]:<3} {L_nm:7.1f}  {c_s/T.VF:6.3f} {c_g/T.VF:6.3f}  {Jth:.5f} {Jth/c_s:.4f}   {Jw/T.VF:6.4f}    {(c_s-Jw)/T.VF:6.4f}  {T.db(H7/H0):+6.2f}  {abs(H7):6.2f}   " + "  ".join(txt) + f"   {mv:5.1f}")


if __name__ == "__main__":
    main()
