# -*- coding: utf-8 -*-
"""Step 1 of PLAN.md with the first code: held bit states without noise, as control/source_closure.py holds them (three slots, the third one read).
Both designs, all nine contacts, all held clocks, both bit levels on 99 grid cells; on 199 (and, for the published clocks, 399) at 0 and 57.2 ohm um.
Variants at 57.2: a contact whose resistance follows the density under it, R (1 + sigma)^-1/2; the pressure form, at 0 and 57.2 (published clocks).
usage: step1_held.py run     (graphics processor, writes held_first.json)        step1_held.py read      (tables, numpy only)"""
import cmath, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "held_first.json")
V = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
RS, LEV, DES = V["contact_ohm_um"], [V["levels"]["bit0"], V["levels"]["bit1"]], V["designs"]
JD = dict(N=0.0, D=DES["D"]["J_first"]); PUB = dict(N=0.140, D=0.060); TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]


def rows_of(cells):
    out = []
    for d in "ND":
        for A in DES[d]["held_clocks"] if cells < 399 else [PUB[d]]:
            for R in RS if cells == 99 else [0, 57.2]:
                out += [dict(design=d, contact=R, clock=A, level=s, cells=cells, variant="density", R=float(R)) for s in LEV]
        if cells in (99, 199):
            for s in LEV:
                out.append(dict(design=d, contact=57.2, clock=PUB[d], level=s, cells=cells, variant="contact follows the density", R=57.2 / math.sqrt(1 + s)))
                out += [dict(design=d, contact=R, clock=PUB[d], level=s, cells=cells, variant="pressure", R=float(R)) for R in (0, 57.2)]
    return out


def run():
    os.environ.setdefault("HA_DEVICE", "cuda")
    import numpy as np
    import held as H
    H.C.torch.set_num_threads(2)
    res, dev = [], str(H.C.G.DEV)
    for cells in (99, 199, 399):
        rows = rows_of(cells)
        r = H.run_held([dict(J=JD[x["design"]], A=x["clock"], s=x["level"], R=x["R"], form="pressure" if x["variant"] == "pressure" else "density") for x in rows], N=cells, graph=True)
        for i, x in enumerate(rows):
            z = r["Z"][i, :, 2]; p = r["Z"][i, :, 1]
            res.append(dict(design=x["design"], contact=x["contact"], clock=x["clock"], level=x["level"], bit=LEV.index(x["level"]), cells=cells, variant=x["variant"], R_used=x["R"], J=JD[x["design"]],
                            read_ends=TR5, Z=[[v.real, v.imag] for v in z], Z_slot_before=[[v.real, v.imag] for v in p], umax=float(r["umax"][i]), dead=bool(r["dead"][i]), device=dev))
        print("%s  %d grid cells: %d rows, %s, %.0f s, dead %d" % (time.strftime("%H:%M:%S"), cells, len(rows), dev, r["seconds"], int(r["dead"].sum())), flush=True)
        json.dump(dict(what="held bit states, first code with a contact, third of three slots", complete=cells == 399, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=res), open(OUT, "w"), indent=0)


def read():
    D = json.load(open(OUT, encoding="utf-8"))["rows"]
    g = {(r["design"], r["contact"], r["clock"], r["bit"], r["cells"], r["variant"]): r for r in D}
    nan = float("nan")                                                       # a row that failed (drain end runs dry, t7_failures.py) has no phasor
    Z = lambda k, e: complex(nan, nan) if g[k]["dead"] else complex(*g[k]["Z"][e])
    um = lambda k: "fails" if g[k]["dead"] else "%.3f" % g[k]["umax"]; sh = lambda t: "fails" if "nan" in t else t
    for d in "ND":
        for what, f in (("wave for unequal bits |Z(bit 1) - Z(bit 0)|", lambda a, b: "%.4f" % abs(b - a)), ("sizes of bit 0, bit 1", lambda a, b: "%.4f, %.4f" % (abs(a), abs(b))), ("angle of bit 1 against bit 0 (degrees)", lambda a, b: "%.1f" % math.degrees(cmath.phase(b / a)))):
            for e in (1, 0):
                print("\nDesign %s, %s, read end %.3f, 99 grid cells\n| clock | %s |\n|%s" % (d, what, TR5[e], " | ".join("%g" % R for R in RS), "---|" * (len(RS) + 1)))
                for A in DES[d]["held_clocks"]:
                    print("| %.3f | %s |" % (A, " | ".join(sh(f(Z((d, R, A, 0, 99, "density"), e), Z((d, R, A, 1, 99, "density"), e))) for R in RS)))
        print("\nDesign %s, largest fluid speed of bit 0, bit 1 (ceiling 0.429)\n| clock | %s |\n|%s" % (d, " | ".join("%g" % R for R in RS), "---|" * (len(RS) + 1)))
        for A in DES[d]["held_clocks"]:
            print("| %.3f | %s |" % (A, " | ".join("%s, %s" % tuple(um((d, R, A, b, 99, "density")) for b in (0, 1)) for R in RS)))
        A = PUB[d]; w0 = abs(Z((d, 0, A, 1, 99, "density"), 1) - Z((d, 0, A, 0, 99, "density"), 1))
        print("\nDesign %s, wave for unequal bits at the clocks as a share of the one without a contact at the published clock %.3f (%.4f), read end 42.864\n| clock | %s |\n|%s" % (d, A, w0, " | ".join("%g" % R for R in RS), "---|" * (len(RS) + 1)))
        for B in DES[d]["held_clocks"]:
            print("| %.3f | %s |" % (B, " | ".join(sh("%.1f %%" % (100 * abs(Z((d, R, B, 1, 99, "density"), 1) - Z((d, R, B, 0, 99, "density"), 1)) / w0)) for R in RS)))
    print("\nGrid (T5): held states on 99, 199 and 399 grid cells, read end 42.864\n| design, clock, contact | cells | sizes bit 0, bit 1 | angle | wave for unequal bits | against 99 cells | fluid speed bit 0, bit 1 |\n|---|---|---|---|---|---|---|")
    for d in "ND":
        for R in (0, 57.2):
            for n in (99, 199, 399):
                a, b = (Z((d, R, PUB[d], q, n, "density"), 1) for q in (0, 1)); w = abs(b - a); r = w if n == 99 else r
                print("| %s, %.3f, %g | %d | %.4f, %.4f | %.2f | %.4f | %+.2f %% | %.4f, %.4f |" % (d, PUB[d], R, n, abs(a), abs(b), math.degrees(cmath.phase(b / a)), w, 100 * (w / r - 1), *[g[d, R, PUB[d], q, n, "density"]["umax"] for q in (0, 1)]))
    m = {}
    for d in "ND":
        for A in DES[d]["held_clocks"]:
            for R in (0, 57.2):
                a, b = (abs(Z((d, R, A, 1, n, "density"), 1) - Z((d, R, A, 0, n, "density"), 1)) for n in (99, 199)); m[d, A, R] = 100 * (b / a - 1)
    m = {k: v for k, v in m.items() if v == v}; k = max(m, key=lambda x: abs(m[x])); print("largest change of the wave for unequal bits from 99 to 199 cells over all clocks: %+.2f %% (design %s, clock %.3f, contact %g)" % (m[k], *k))
    print("\nVariants at the published clocks, read end 42.864\n| design | cells | variant | contact | sizes bit 0, bit 1 | angle | wave for unequal bits | against the same contact, density form | fluid speed bit 0, bit 1 |\n|---|---|---|---|---|---|---|---|---|")
    for d in "ND":
        for n in (99, 199):
            for var, R in (("density", 0), ("pressure", 0), ("density", 57.2), ("contact follows the density", 57.2), ("pressure", 57.2)):
                a, b = (Z((d, R, PUB[d], q, n, var), 1) for q in (0, 1)); w = abs(b - a); r = w if var == "density" else r
                print("| %s | %d | %s | %g | %.4f, %.4f | %.2f | %.4f | %+.2f %% | %.4f, %.4f |" % (d, n, var, R, abs(a), abs(b), math.degrees(cmath.phase(b / a)), w, 100 * (w / r - 1), *[g[d, R, PUB[d], q, n, var]["umax"] for q in (0, 1)]))
    two = lambda r, n: max(abs(complex(*a) - complex(*b)) for a, b in list(zip(r["Z"], r["Z_slot_before"]))[:n])
    ok = [r for r in D if not r["dead"]]; q = max(ok, key=lambda r: two(r, 2)); name = lambda q: "design %s, contact %g, clock %.3f, bit %d, %d cells, %s, speed %.3f" % (*[q[k] for k in ("design", "contact", "clock", "bit", "cells", "variant", "umax")],)
    print("\nsteady? largest difference of a phasor between the second and the third slot at the read ends 38.864 and 42.864 (clock fully on): %.1e (%s)" % (two(q, 2), name(q)))
    q = max([r for r in ok if r["umax"] < 0.429], key=lambda r: two(r, 2)); print("  the same among the rows below the velocity ceiling 0.429: %.1e (%s)" % (two(q, 2), name(q)))
    print("  (the read ends 46.864 and later lie in the falling edge of the clock; there the phasor depends on the phase of the carrier in the slot)")
    print("rows that failed: %d of %d: %s" % (sum(r["dead"] for r in D), len(D), "; ".join("%s, contact %g, clock %.3f, bit %d, %d cells" % (r["design"], r["contact"], r["clock"], r["bit"], r["cells"]) for r in D if r["dead"])))

if __name__ == "__main__":
    dict(run=run, read=read)[sys.argv[1]]()
