# COPY of part8/cloud/part8-cloud-model/model/k2_row.py (the author's cloud task of 26 December 2026; SHA-256 of the original 7d56c2c13cc1b368). Changed: module name
# -*- coding: utf-8 -*-
"""k2_row.py (ternary unit, 26 December 2026): a row of 16 cells (32 arms) under ONE pair of strips that is not held, in the package's kinetic program with the electrons' own heat (kin_gate.ArmG on kin3.Arm3).
The strips' voltage follows the mean of all 32 arms and acts back on every arm (the package's floating strip, p2_float.py); the reader is a capacitance C_load on the strip.
  mV per unit of the mean = g0 n C_src / (n C_src + C_load), clock share likewise (p2_field.json, strip 46 nm, no space between arms: g0 123.52 mV, C_src 0.1864 fF per arm, share 0.2056)
A cell is an arm P and an arm N with exchanged clock halves (gate -1).  Weight +1: P at bit-1 levels (H), N at bit-0 levels (L); -1: exchanged; 0: both H or both L (half of the zero cells each).
Arms of one kind in a row are equal, so a row is at most 6 kinds of arm with their shares: H or L, clock +, - or none.
Compositions (one slot, read end 10.60 ps):
  A c : c cells of weight +1 with their burst on, the other 16 - c cells of weight 0 with their burst on           (count c, every burst on)
  B c : c cells of weight +1 with their burst on, the other 16 - c cells of weight 0 without burst                  (count c, the other bursts off)
  D   : 10 cells +1 and 6 cells -1, every burst on (the same arms as 16 cells +1 with 10 bursts plus, 6 minus)       (count 4)
Printed: the row's read in steps of the held cell (ideal: the count), along the axis and across; the strip's voltage per count.
usage: python k2_row.py <path to model3/physics> <friction ps> <out.json> [threads] [loads fF, comma]"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl_kin_gate as kg

K = 16


def comps():
    out = {}

    def zero(m):
        hh = (m + 1) // 2
        return hh, m - hh

    for c in (1, 4, 16):
        hh, ll = zero(K - c)
        out["A %d" % c] = (c, {("H", 1): c + hh, ("H", -1): hh, ("L", 1): ll, ("L", -1): c + ll})
    for c in (4,):
        hh, ll = zero(K - c)
        out["B %d" % c] = (c, {("H", 1): c, ("L", -1): c, ("H", 0): 2 * hh, ("L", 0): 2 * ll})
    out["D"] = (4, {("H", 1): 10, ("L", -1): 10, ("L", 1): 6, ("H", -1): 6})
    return out


if __name__ == "__main__":
    phys, tau, outp = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    torch, kin3 = kg.load(phys)
    torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 2)
    loads = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else [0.0, 6.0, 30.0]
    fj = os.path.join(phys, "p2_field.json")
    FJ = json.load(open(fj)) if os.path.exists(fj) else json.load(__import__("gzip").open(fj + ".gz"))
    F = [r for r in FJ if r["strip_nm"] == 46 and r["n"] == 1 and r["gap_nm"] == 0.0 and r["load_fF"] == 0.0][0]
    g0, cs, k0 = F["mV_per_unit_of_the_mean"], F["source_fF"], F["clock_share"]
    n = 2 * K
    A = kin3.NOMS[tau]
    rows, gate, meta = [dict(lam=0.0, A=A), dict(lam=1.0, A=A)], [(1,), (1,)], [dict(comp="held", kind="L+"), dict(comp="held", kind="H+")]
    C = comps()
    for load in loads:
        sh = n * cs / (n * cs + load)
        for name, (count, arms) in C.items():
            assert sum(arms.values()) == n
            for (lv, g), m in arms.items():
                if m:
                    rows.append(dict(lam=1.0 if lv == "H" else 0.0, A=A, group="%s|%g" % (name, load), weight=m / n, gam=g0 * sh, kc=k0 * sh))
                    gate.append((g,))
                    meta.append(dict(comp=name, load=load, count=count, kind=lv + "+-0"[{1: 0, -1: 1, 0: 2}[g]], arms=m))
    ArmG = kg.make(kin3)
    # rows without a group: Arm3 wants every row in a group when any row is; give the two held rows groups of their own with no coupling
    rows[0].update(group="held L", weight=1.0, gam=0.0, kc=0.0)
    rows[1].update(group="held H", weight=1.0, gam=0.0, kc=0.0)
    a = ArmG(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, tc=2.5)
    say = lambda s: (print(s), sys.stdout.flush())
    say("friction %.2f ps, clock %.3f, %d rows, loads %s fF; own capacitance of the 32 arms %.2f fF; SciPy %s" % (tau, A, len(rows), loads, n * cs, "replaced by quad_standin.py" if kg.STANDIN else "present"))
    o = a.runs(gate, log=say)
    S, Vs = o["S"][:, 0, 0], o["Vs"][:, 0, 0]
    step = S[1] - S[0]
    say("done: %d steps, %.0f s ; speed up to %.3f, density %.3f to %.3f ; held step %.4f at %.1f deg" % (o["steps"], o["seconds"], o["u"].max(), o["nmin"].min(), o["nmax"].max(), abs(step), kin3.deg(step)))
    res = []
    for load in loads:
        sh = n * cs / (n * cs + load)
        say("load %g fF (strip follows %.0f %% of its free voltage)" % (load, 100 * sh))
        for name, (count, arms) in C.items():
            ix = [i for i, m in enumerate(meta) if m["comp"] == name and m.get("load") == load]
            tot = sum(meta[i]["arms"] * S[i] for i in ix) / step
            v = Vs[ix[0]] * 1e3
            say("  %-5s count %2d: read %+.4f along the axis, %+.4f across ; off the count by %+.4f (%.2f %% of the count) ; strip %.3f mV peak, %.4f mV per count ; T %s K" % (
                name, count, tot.real, tot.imag, tot.real - count, 100 * (tot.real - count) / count, abs(v), abs(v) / count, " ".join("%.0f" % o["T"][i, 0, 0] for i in ix)))
            res.append(dict(comp=name, load=load, count=count, read=[tot.real, tot.imag], strip_mV=abs(v), kinds={meta[i]["kind"]: [meta[i]["arms"], S[i].real, S[i].imag] for i in ix}))
    json.dump(dict(tau=tau, clock=A, loads=loads, step=[step.real, step.imag], n_arms=n, C_src_fF=cs, g0_mV=g0, clock_share=k0, rows=res, seconds=o["seconds"], scipy_standin=kg.STANDIN), open(outp, "w"), indent=1)
    say("written " + outp)
