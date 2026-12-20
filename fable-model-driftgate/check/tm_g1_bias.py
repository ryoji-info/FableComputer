# -*- coding: utf-8 -*-
"""Orchestrator's check, added after round 3: the small-signal response of the cell G1 against the bias,
at the working points of the final design (0.5 J_th) and of the alternative (0.6 J_th), and for the two
gate states of each.  Linear, viscous loss to first order (the same linear check as tm_g1.py).
The time-domain codes are the source for the paper; this is a cross-check of the size of the drift gain."""
import math

import tm_check as T
from tm_g1 import cell


def main():
    T.MEXP = 0.5
    c = cell()
    Jth = T.threshold(lambda J: cell(), True)
    H0 = T.response(T.W0, 0.0, c, True)
    print(f"G1 viscous, linear check: J_th = {Jth:.6f}; |H|(J = 0) = {abs(H0):.4f}")
    for f in (0.0, 0.3, 0.5, 0.6, 0.7, 0.8):
        H = T.response(T.W0, f * Jth, c, True)
        rate = T.eigen(f * Jth, c, True).imag
        print(f"  bias {f:.1f} J_th: |H| = {abs(H):7.4f}  regenerative gain {T.db(H / H0):+6.2f} dB  free decay rate {rate:+.5f} per unit"
              f"  (time constant {(-1.0 / rate) if rate < 0 else float('nan'):6.2f} units = {(-0.24735 / rate) if rate < 0 else float('nan'):5.2f} ps)"
              f"  slowest wave {(math.sqrt(c[0][1]) - f * Jth) / T.VF:.3f} v_F")
    for name, f, s0, s1 in (("final design", 0.5, -0.20, 0.40), ("alternative", 0.6, -0.05, 0.40)):
        J = f * Jth
        Hu = T.response(T.W0, J, cell(), True)
        Ha = T.response(T.W0, J, cell(s0, 0.0), True)
        Hb = T.response(T.W0, J, cell(s1, 0.0), True)
        print(f"{name}: bias {f} J_th, source-side levels {s0:+.2f} / {s1:+.2f}")
        for lab, H, s in (("bit 0", Ha, s0), ("bit 1", Hb, s1)):
            rate = T.eigen(J, cell(s, 0.0), True).imag
            print(f"  {lab}: |H| = {abs(H):.4f} ({T.db(H / Hu):+.2f} dB against the unshifted cell), phase {T.deg(H / Hu):+.2f} deg against the unshifted cell, free decay rate {rate:+.5f}")
        d = T.deg(Hb / Ha)
        print(f"  bit 1 against bit 0: {d:+.2f} deg; |H1 - H0| = {abs(Hb - Ha):.4f}; |H0| + |H1| = {abs(Ha) + abs(Hb):.4f}; ||H0| - |H1|| = {abs(abs(Ha) - abs(Hb)):.4f}")


if __name__ == "__main__":
    main()
