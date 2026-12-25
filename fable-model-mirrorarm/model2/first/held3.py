# -*- coding: utf-8 -*-
"""Held states and noise-free pairs for held_first.json (result_schema2.md, part 1), and test T8.  Written 24 December 2026.  Only through with_gpu.py.
A held state: the bit does not change, three slots, third slot read at the five read ends (settling: 150 units and two slots).
usage: held3.py [set ...]   default: every set whose arm and clocks are known.  Each call writes the file anew from all states.

T8: the read of the plan's 1.5 against Part VI's y (density at the wall less h_ref), largest difference of the output over all read ends and counted slots, on every noise-free pair of 17 slots in rows\\ and on the held states."""
import json
import os
import sys
import time

import numpy as np

import card3
import cell3 as M
import rows3 as R
from arms3 import ARMS

HERE = M.HERE
cx = lambda a: [[float(x.real), float(x.imag)] for x in a]


def states(cell, rows, law, **kw):
    r = card3.run(M.Job(cell, [dict(x, bits=[0] * 3) for x in rows], law, nslots=3, **kw)); out = []
    for k in range(len(rows)):
        ok = np.isfinite(r["Z"][k, :, 2]).all() and not r["dead"][k]
        out.append(dict(Z=cx(r["Z"][k, :, 2]) if ok else None, second_harmonic_even_at_the_ends=float(abs(r["two"]["E"][k, 1, 2])) if ok else None, umax=float(r["umax"][k]), density_min=float(r["hmin"][k]), lost=bool(r["dead"][k]), Z_part_VI_read=cx(r["Y"][k, :, 2]) if ok else None))
    return out


def held(arm, clk, law, tau, kappa=0.45, edge=10.0, **kw):
    """the two held bit states of an arm at one clock"""
    c = arm.cell(edge=edge); rows = [dict(arm.row(clk, None, kappa=kappa, tau=tau), lv0=arm.lv[b], lv1={}) for b in (0, 1)]
    return c.N, states(c, rows, law, **kw)


def main(names):
    out = []; ps = {v: k for k, v in ((0.85, M.TAU["85"]), (0.40, M.TAU["40"]))}; free = dict(gc=0.0, lc=0.0, kappa=0.0, lv0={}, lv1={}); a = ARMS["M220"]
    for law in "MG":                                                  # T4: M220's lengths, no contact, levels 0
        for clk in (0.02, 0.06):
            c = a.cell(); s = states(c, [dict(a.row(clk, None), **free)], law)[0]
            out.append(dict(what="T4", arm="M220's lengths, no contact, levels 0", law=law, friction_ps=0.85, kappa=0.0, k_edge_nm=10, clock=clk, bit=None, cells=c.N, **s))
    for name in names:
        s = R.BY[name]
        for clk in s.clocks:
            n, st = held(s.arm, clk, s.law, s.tau)
            out += [dict(what="set " + name, arm=s.arm_name, law=s.law, friction_ps=s.ps, kappa=0.45, k_edge_nm=10, clock=clk, bit=b, cells=n, **x) for b, x in enumerate(st)]
        if s.bridge:
            for lab, edge, carry, kap in (("round 1", 0.0, False, 0.0), ("+ 10-nm edge of K", 10.0, False, 0.0), ("+ carried velocity", 10.0, True, 0.0), ("kappa 1", 10.0, True, 1.0)):
                n, st = held(s.arm, s.nominal, "M", s.tau, kap, edge, carry=carry)
                out += [dict(what="bridge", variant=lab, arm=s.arm_name, law="M", friction_ps=s.ps, kappa=kap, k_edge_nm=edge, entering_fluid_at_rest=carry, clock=s.nominal, bit=b, cells=n, **x) for b, x in enumerate(st)]
    json.dump(dict(code="first", what="held states: the bit held, third slot, Z at the five read ends 38.864 ... 54.864 (read of PLAN2, 1.5)", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "held_first.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
    print("held_first.json: %d states" % len(out))
    # wave of the two held states and T8
    print("\n| set | clock | sizes, bit 0 and 1, at 42.864 | angle | wave (held) | second harmonic, bit 0 and 1 | largest speed | lowest density |\n|---|---|---|---|---|---|---|---|")
    for x, y in zip(out, out[1:]):
        if x["bit"] == 0 and x["Z"] and y["Z"]:
            p, q = complex(*x["Z"][1]), complex(*y["Z"][1]); print("| %s%s | %.3f | %.4f, %.4f | %.1f | %.4f | %.4f, %.4f | %.4f | %.4f |" % (x["what"], " " + x["arm"] + " " + x["variant"] if x["what"] == "bridge" else "", x["clock"], abs(p), abs(q), np.degrees(np.angle(q / p)), abs(q - p), x["second_harmonic_even_at_the_ends"], y["second_harmonic_even_at_the_ends"], max(x["umax"], y["umax"]), min(x["density_min"], y["density_min"])))


def t8(names):
    out = []; print("\nT8 | set | clock | largest difference, read of 1.5 less Part VI's y | over the largest phasor | wave for unequal bits, read of 1.5 / Part VI's y |\n|---|---|---|---|---|")
    for name in names:
        D = R.results("tune_%s.json" % name); s = R.BY[name]
        for clk in s.clocks:
            g = "%s_c%.3f" % (name, clk); A, B = D[g + "_A_nf"], D[g + "_B_nf"]; Z, Y = np.stack([A["Z"], B["Z"]]), np.stack([A["Y"], B["Y"]]); d = np.abs(Z - Y)[:, :, 1:]
            w = lambda v: abs(v[1, 1, 1:][R.RC.b == 1].mean() - v[1, 1, 1:][R.RC.b == 0].mean()); e = dict(set=name, clock=clk, largest=float(d.max()), at_42_864=float(d[:, 1].max()), of_largest_phasor=float(d.max() / np.abs(Z).max()), wave=[float(w(Z)), float(w(Y))]); out.append(e)
            print("| %s | %.3f | %.5f (%.5f at 42.864) | %.4f | %.4f / %.4f |" % (name, clk, e["largest"], e["at_42_864"], e["of_largest_phasor"], *e["wave"]))
    json.dump(out, open(os.path.join(HERE, "t8.json"), "w"), indent=1)


if __name__ == "__main__":
    names = sys.argv[1:] or [s.name for s in R.SETS if s.arm is not None and s.clocks]; main(names); t8([n for n in names if os.path.exists(os.path.join(R.ROWS, "tune_%s.json" % n))])
