# -*- coding: utf-8 -*-
"""Orchestrator's check, second part: (1) the control value 0.149313 belongs to tau_n = 3.4;
(2) how the S-gate control changes when the step condition carries graphene's mass (m* ~ sqrt(n))."""
import math
import sys

import tm_check as T


def maps(tag):
    Jth = T.threshold(lambda J: T.cell_g0(), True)
    Jw = 0.7 * Jth
    Href = T.response(T.W0, Jw, T.cell_g0(), True)
    print(f"\n==== {tag}: J_th={Jth:.6f}, J=0.7 J_th={Jw:.6f} ====")
    cases = [("both", s, s) for s in (-0.2, -0.1, -0.05, 0.05, 0.1, 0.2)] + \
            [("source", s, 0.0) for s in (-0.2, -0.1, 0.1, 0.2)] + [("drain", 0.0, s) for s in (-0.2, -0.1, 0.1, 0.2)]
    for nm, s1, s2 in cases:
        cell = T.cell_g0(s1, s2)
        H = T.response(T.W0, Jw, cell, True)
        gr = T.eigen(Jw, cell, True)
        print(f"  {nm:6s} s1={s1:+.2f} s2={s2:+.2f}: {T.db(H/Href):+7.3f} dB {T.deg(H/Href):+8.2f} deg | eigen f/f0={gr.real/T.W0:.4f} rate {gr.imag:+.5f}{'  ABOVE THRESHOLD' if gr.imag > 0 else ''}")
    sg = [round(-0.4 + 0.1 * i, 2) for i in range(9)]
    print("  gain map, dB (rows s1 source-side, columns s2 drain-side; * above threshold)")
    print("        " + "".join(f"{s:+8.2f}" for s in sg))
    ph = []
    for s1 in sg:
        txt, row = [], []
        for s2 in sg:
            cell = T.cell_g0(s1, s2)
            H = T.response(T.W0, Jw, cell, True)
            gr = T.eigen(Jw, cell, True).imag
            txt.append("       *" if gr > 0 else f"{T.db(H/Href):+8.2f}")
            row.append("       *" if gr > 0 else f"{T.deg(H/Href):+8.1f}")
        ph.append(row)
        print(f"  {s1:+.2f} " + "".join(txt))
    print("  phase map, degrees")
    print("        " + "".join(f"{s:+8.2f}" for s in sg))
    for s1, row in zip(sg, ph):
        print(f"  {s1:+.2f} " + "".join(row))


def main():
    # (1) the released control value
    for tau in (3.4359, 3.4):
        Jth = T.threshold(lambda J: T.cell_gi(), False, tau=tau)
        print(f"GI inviscid, tau={tau}: J_th = {Jth:.6f}   (closed form 1/(2 tau) = {1/(2*tau):.6f})")
    # (2) step condition
    T.MEXP = 0.0
    maps("model as written (K dh continuous at a step)")
    T.MEXP = 0.5
    maps("graphene mass at the step (sqrt(hs) K dh continuous)")


if __name__ == "__main__":
    main()
