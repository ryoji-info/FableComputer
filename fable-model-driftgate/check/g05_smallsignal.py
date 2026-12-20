# -*- coding: utf-8 -*-
"""Orchestrator's check, added after round 3: the small-signal gain of the main cell at the bias of the final design
(0.5 of the threshold), read from the FIRST code's stored round-1 files, and how far the final design's clock drives
the cell into compression.  It reads stored files only; it runs no model.

Sources (first code, round 1 and round 3):
  gain/runs/q3/G1.json       continuous wave, A = 0.002, rows with J = 0 and J = 0.7 J_th, frequency ratio fr = 1.0
  gain/runs/c3d/G1_0.5.json  continuous wave, A = 0.002, bias 0.5 J_th, map of the two S-gate levels
  gain/r3/post_r6.json       burst with the clock 0.060 through the top gate at 0.5 J_th (R6, R7)
"""
import json
import math
import os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load(*p):
    return json.load(open(os.path.join(BASE, *p), encoding="utf-8"))


def db(x):
    return 20.0 * math.log10(x)


def main():
    q3 = load("gain", "runs", "q3", "G1.json")
    g = {}
    for r, z in zip(q3["job"]["rows"], q3["Z"]):
        if r.get("q") == "Q3" and abs(r.get("fr", 1.0) - 1.0) < 1e-12 and r.get("visc", True) and "sig" not in r:
            g[round(r.get("jf", 0.0), 3)] = abs(complex(z[0], z[1])) / r["A"]
    print("first code, Q3 (continuous wave, A = 0.002, carrier frequency), |Z|/A by bias (J/J_th):")
    for k in sorted(g):
        print("  %.2f: %.4f%s" % (k, g[k], "" if k == 0 else "  (%+.2f dB against no drift)" % db(g[k] / g[0.0])))
    c = load("gain", "runs", "c3d", "G1_0.5.json")
    G = {}
    for r, z in zip(c["job"]["rows"], c["Z"]):
        G[tuple(r["sig"])] = complex(z[0], z[1]) / r["A"]
    g05 = G[(0.0, 0.0)]
    print("first code, map at 0.5 J_th (J = %.7f), A = 0.002:" % c["job"]["rows"][0]["J"])
    print("  unshifted cell: |Z|/A = %.4f  (%+.2f dB against no drift)" % (abs(g05), db(abs(g05) / g[0.0])))
    for s in ((-0.2, 0.0), (0.4, 0.0)):
        z = G[s]
        rel = z / g05
        print("  source-side level %+.2f: |Z|/A = %.4f (%+.2f dB against the unshifted cell), phase %+.2f deg" % (s[0], abs(z), db(abs(rel)), math.degrees(math.atan2(rel.imag, rel.real))))
    d = G[(0.4, 0.0)] / G[(-0.2, 0.0)]
    print("  bit 1 against bit 0, small signal: %+.2f deg, size ratio %.3f" % (math.degrees(math.atan2(d.imag, d.real)), abs(d)))
    r6 = load("gain", "r3", "post_r6.json")["R7"]
    A = 0.060
    print("first code, R6/R7: burst with the clock %.3f through the top gate at 0.5 J_th, read end %.3f:" % (A, r6["pair"]["t_r"]))
    for key, lab, s in (("R6s+0.00", "unshifted", (0.0, 0.0)), ("R6s-0.20", "bit 0 (-0.20)", (-0.2, 0.0)), ("R6s+0.40", "bit 1 (+0.40)", (0.4, 0.0))):
        z = r6[key]["absZ"]
        print("  %-14s |Z| = %.4f, |Z|/clock = %.3f; small-signal |Z|/A = %.3f; ratio %.3f = %+.2f dB" % (lab, z, z / A, abs(G[s]), z / A / abs(G[s]), db(z / A / abs(G[s]))))
    print("  (the small-signal values are continuous waves at the source clamp; round 1 found a clock through the top gate")
    print("   to act as 1.05 times the same clock at the clamp; the burst is read about four decay times after it starts)")


if __name__ == "__main__":
    main()
