# -*- coding: utf-8 -*-
"""Orchestrator's check, fourth part: the cell G1 (stack 5/5/5) with graphene's mass at the step.
Thresholds, response, the S-gate maps on a 0.05 grid, and pairs of settings for a half adder
by phase (equal gain, different phase).  Linear, viscous loss to first order."""
import json
import math
import sys

import tm_check as T

G1_NM = (136.056, 85.290, 136.056)


def cell(sig1=0.0, sig2=0.0, stack=(5.0, 5.0, 5.0), lens=G1_NM):
    return T.cell_g0(sig1, sig2, stack=stack, lens_nm=lens)


def main():
    T.MEXP = 0.5
    out = {}
    for name, mk in (("G0", lambda a=0.0, b=0.0: T.cell_g0(a, b)), ("G1", cell)):
        c = mk()
        print(f"\n===== {name}: {[(round(L*T.LU_NM,3), round(K,6)) for L,K,_ in c]} =====")
        rec = {}
        for visc in (False, True):
            Jth = T.threshold(lambda J: mk(), visc)
            cs = math.sqrt(c[0][1])
            H0 = T.response(T.W0, 0.0, c, visc)
            H7 = T.response(T.W0, 0.7 * Jth, c, visc)
            rates = [T.eigen(f * Jth, c, visc).imag for f in (0.0, 0.5, 0.7, 0.9)]
            print(f"  {'viscous' if visc else 'inviscid'}: J_th={Jth:.6f} M_th={Jth/cs:.5f} | rates(0,.5,.7,.9)={['%+.5f' % r for r in rates]} | |H|(J=0)={abs(H0):.4f} |H|(0.7)={abs(H7):.4f} regen {T.db(H7/H0):+.3f} dB | drift {0.7*Jth/T.VF:.4f} vF slow {(cs-0.7*Jth)/T.VF:.4f} vF")
            rec["visc" if visc else "inv"] = {"J_th": Jth, "M_th": Jth / cs, "rates": rates, "H0": abs(H0), "H7": abs(H7), "regen_dB": T.db(H7 / H0), "ph0": T.deg(H0), "ph7": T.deg(H7), "drift_vF": 0.7 * Jth / T.VF, "slow_vF": (cs - 0.7 * Jth) / T.VF}
            line = []
            for fr in (0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10):
                H = T.response(fr * T.W0, 0.7 * Jth, c, visc)
                line.append(f"{fr:.2f}:{abs(H):.3f}/{T.deg(H):+.1f}")
            print("     resonance at 0.7 J_th: " + "  ".join(line))
        Jth = rec["visc"]["J_th"]
        Jw = 0.7 * Jth
        Href = T.response(T.W0, Jw, mk(), True)
        print("  Q6 (viscous):")
        q6 = {}
        cases = [("both", s, s) for s in (-0.2, -0.1, -0.05, 0.05, 0.1, 0.2)] + \
                [("source", s, 0.0) for s in (-0.1, 0.1)] + [("drain", 0.0, s) for s in (-0.1, 0.1)]
        for nm, s1, s2 in cases:
            cc = mk(s1, s2)
            H = T.response(T.W0, Jw, cc, True)
            gr = T.eigen(Jw, cc, True).imag
            q6[f"{nm}{s1:+.2f}{s2:+.2f}"] = {"dB": T.db(H / Href), "deg": T.deg(H / Href), "rate": gr}
            print(f"    {nm:6s} s1={s1:+.2f} s2={s2:+.2f}: {T.db(H/Href):+7.3f} dB {T.deg(H/Href):+8.2f} deg  rate {gr:+.5f}{'  ABOVE THRESHOLD' if gr > 0 else ''}")
        rec["Q6"] = q6
        # map on the 0.05 grid
        sg = [round(-0.4 + 0.05 * i, 2) for i in range(17)]
        gmap, pmap, rmap = [], [], []
        for s1 in sg:
            rg, rp, rr = [], [], []
            for s2 in sg:
                cc = mk(s1, s2)
                H = T.response(T.W0, Jw, cc, True)
                gr = T.eigen(Jw, cc, True).imag
                rg.append(T.db(H / Href))
                rp.append(T.deg(H / Href))
                rr.append(gr)
            gmap.append(rg)
            pmap.append(rp)
            rmap.append(rr)
        rec["map"] = {"sigma": sg, "dB": gmap, "deg": pmap, "rate": rmap, "J": Jw}
        print("  gain map dB (rows s1 source-side, cols s2 drain-side, step 0.1 shown; * above threshold)")
        idx = list(range(0, 17, 2))
        print("         " + "".join(f"{sg[j]:+7.2f}" for j in idx))
        for i in idx:
            print(f"   {sg[i]:+.2f} " + "".join("      *" if rmap[i][j] > 0 else f"{gmap[i][j]:+7.2f}" for j in idx))
        print("  phase map deg")
        print("         " + "".join(f"{sg[j]:+7.2f}" for j in idx))
        for i in idx:
            print(f"   {sg[i]:+.2f} " + "".join("      *" if rmap[i][j] > 0 else f"{pmap[i][j]:+7.1f}" for j in idx))
        # pairs of settings with equal gain (within 0.25 dB), stable with a margin (rate < 0.5 of the unshifted rate), largest phase difference
        r0 = T.eigen(Jw, mk(), True).imag
        pts = [(sg[i], sg[j], gmap[i][j], pmap[i][j], rmap[i][j]) for i in range(17) for j in range(17) if rmap[i][j] < 0.5 * r0]
        best = {}
        for floor in (-3.0, -6.0):
            bp = None
            for a in pts:
                if a[2] < floor:
                    continue
                for b in pts:
                    if b[2] < floor or abs(a[2] - b[2]) > 0.25:
                        continue
                    d = abs(a[3] - b[3])
                    if bp is None or d > bp[0]:
                        bp = (d, a, b)
            best[str(floor)] = bp
            if bp:
                d, a, b = bp
                print(f"  equal-gain pair, gain >= {floor} dB: phase difference {d:.1f} deg: (s1,s2)=({a[0]:+.2f},{a[1]:+.2f}) {a[2]:+.2f} dB {a[3]:+.1f} deg  and  ({b[0]:+.2f},{b[1]:+.2f}) {b[2]:+.2f} dB {b[3]:+.1f} deg")
        rec["pairs"] = best
        # source-side gate alone: phase and gain against the shift
        print("  source-side S gate alone (s2 = 0):  " + "  ".join(f"{s:+.2f}:{T.db(T.response(T.W0, Jw, mk(s, 0.0), True)/Href):+.2f}dB/{T.deg(T.response(T.W0, Jw, mk(s, 0.0), True)/Href):+.1f}" for s in (-0.2, -0.15, -0.1, -0.05, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4)))
        print("  drain-side S gate alone (s1 = 0):   " + "  ".join(f"{s:+.2f}:{T.db(T.response(T.W0, Jw, mk(0.0, s), True)/Href):+.2f}dB/{T.deg(T.response(T.W0, Jw, mk(0.0, s), True)/Href):+.1f}" for s in (-0.4, -0.3, -0.2, -0.1, 0.1, 0.2, 0.3, 0.4)))
        out[name] = rec
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
