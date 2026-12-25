# -*- coding: utf-8 -*-
"""Test of the grid of the field calculation (physics check of round 3, second subagent): the cross-section of p2_field.py for the strip of 46 nm on grids of 1, 0.5 and 0.25 nm.  usage: python t_field_grid.py"""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p5_strip as p5
E, W = 1.602176634e-19, 0.686e-6
out = []
for d in (1.0, 0.5, 0.25):
    t0 = time.time()
    l1, slit, over, t = 46, 8, 120, 10
    L = l1 + slit + over
    conds = [("bottom", -L, 60, -15, -10), ("S", -L, 0, -6, -5), ("sheet1", -l1, 0, 0, 0), ("rest", -L, -l1 - 1, 0, 0), ("strip", -l1, 5, 5, 5 + t), ("clock", -L, -l1 - slit, 5, 5 + t)]
    na, A = p5.capacitance(conds, -L, 120, -40, 80, d=d, eps_air_above=20.0)
    i = {n: k for k, n in enumerate(na)}
    s, h, c = i["strip"], i["sheet1"], i["clock"]
    beta = A[s, h] / A[h, h]
    Cs = W * (A[s, s] - A[s, h] ** 2 / A[h, h])
    q = E * 1e16 * l1 * 1e-9
    v = [abs(W * beta * q / (Cs + CL * 1e-15)) * 1e3 for CL in (0.0, 0.2, 0.5, 1.0)]
    kc = -W * (A[s, c] - A[s, h] * A[h, c] / A[h, h]) / Cs
    out.append(dict(grid_nm=d, mV_per_unit=v, source_fF=Cs * 1e15, clock_share=kc, share_of_the_charge=abs(beta)))
    print("grid %.1f nm: %.2f / %.2f / %.2f / %.2f mV per unit of density with 0 / 0.2 / 0.5 / 1 fF ; source %.4f fF ; clock %.4f ; share of the sheet's charge on the held strip %.4f ; %.0f s" % (d, *v, Cs * 1e15, kc, abs(beta), time.time() - t0), flush=True)
for k in (1, 2):
    print("%.2f nm over 1 nm: " % out[k]["grid_nm"] + " / ".join("%.3f" % (b / a) for a, b in zip(out[0]["mV_per_unit"], out[k]["mV_per_unit"])) + " ; held current %.3f ; clock %.3f" % (out[k]["share_of_the_charge"] / out[0]["share_of_the_charge"], out[k]["clock_share"] / out[0]["clock_share"]))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "t_field_grid.json"), "w"), indent=1)