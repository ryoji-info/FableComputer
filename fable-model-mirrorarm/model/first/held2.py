# -*- coding: utf-8 -*-
"""Stage 2 of the plan with the read of the added part A (second sitting).  Held states without noise: three slots with the same bit, third read.
usage (run: through with_gpu.py):  held2.py run        writes held2_first.json (layout: result_schema.md, part 1), held2_quarter_extra.json (quarter cell at the mirror's clocks) and held2_grids.json (twice and three times the cells)
                                   held2.py table      prints the tables from these files
Rows: as held_states.py of the first sitting.  Z and Z_ends are the read of part A; Z_part_VI and Z_ends_part_VI the read of Part VI (y = h - h_ref).  Second harmonic: size of the 2-THz part of the density over the carrier period that ends at 42.864."""
import json
import os
import sys
import time

import numpy as np

import cell2 as M2
import cellmodel as M
from held_states import B, CON, H, NS, SETS, common, mrow, pair, qrow, save, unequal


def run(geo, rows, k=1):
    import card2
    r = card2.run(M2.Job(geo, rows, nslots=NS, npp=400 * k, dec=2 * k), keep=True, chunk=800 * k)
    t, y = np.concatenate([a for a, _ in r["rec"]]), np.concatenate([b for _, b in r["rec"]])[:, :, 2:]                       # y right, y left, h at the centre: h_ref has no 2-THz part in these rows
    R = M.Reader([M.TSET + 2 * M.SLOT + M.TR5[1]], w=2 * M.W0, shape=y.shape[1:]); R.add(t, y); r["H2"] = np.abs(R.Z()[0]); r["rec"] = None
    return r


def waves(r, i, mirror):
    """the phasors of the third slot in the layout of the schema, with both reads"""
    e = lambda k: dict(left=pair(r[k + "l"][i, :, 2]), right=pair(r[k + "r"][i, :, 2])) if mirror else None
    return dict(Z=pair(r["Z"][i, :, 2]), Z_ends=e("Z"), Z_part_VI=pair(r["Y"][i, :, 2]), Z_ends_part_VI=e("Y"))


def make():
    t0 = time.time(); q, m = M.Geo("quarter"), M.Geo("mirror"); out = []; now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")
    key = [(c, f, clk, b) for c in H["contacts"] for f in H["forms"] for clk in H["clocks"] for b in (0, 1)]; r = run(m, [mrow(*k) for k in key])
    for i, (c, f, clk, b) in enumerate(key):
        out.append(dict(geometry="mirror", design="M0", contact=c, R_ohm_um=None, form=f, clock=clk, bit=b, cells=m.N, **waves(r, i, True), second_harmonic=dict(centre=float(r["H2"][i, 2]), left_end=float(r["H2"][i, 1]), right_end=float(r["H2"][i, 0])), **common(r, i)))
    key = [(s["R_ohm_um"], s["form"], s["clocks"][0], b) for s in SETS if s["geometry"] == "quarter" for b in (0, 1)]; r, p = (run(q, [qrow(*k, end=e) for k in key]) for e in ("density", "pressure"))
    for i, (R, f, clk, b) in enumerate(key):
        out.append(dict(geometry="quarter", design=None, contact=None, R_ohm_um=R, form=f, clock=clk, bit=b, cells=q.N, **waves(r, i, False), second_harmonic=dict(centre=float(r["H2"][i, 2]), left_end=None, right_end=float(r["H2"][i, 0])), **common(r, i),
                        source_end="density kept while fluid flows out (the contact test's form)", pressure_kept=dict(**waves(p, i, False), **common(p, i))))
    save("held2_first.json", dict(code="first", version="second version: read of the plan's added part A", made=now(), reads="third of three slots with the same bit; read ends " + str(M.TR5), rows=out))
    key = [(R, f, clk, b) for R in (0, 57.2, 150) for f in "PV" for clk in H["clocks"] + [0.12, 0.4] for b in (0, 1)]; ex = []
    for e in ("density", "pressure"):
        s = run(q, [qrow(*k, end=e) for k in key])
        ex += [dict(geometry="quarter", source_end=e, R_ohm_um=R, form=f, clock=clk, bit=b, cells=q.N, **waves(s, i, False), second_harmonic=dict(centre=float(s["H2"][i, 2]), right_end=float(s["H2"][i, 0])), **common(s, i)) for i, (R, f, clk, b) in enumerate(key)]
    save("held2_quarter_extra.json", dict(code="first", made=now(), what="quarter cell, held states at the clocks of the mirrored arm (and 0.120, 0.400), for the comparison; not in the plan's list", rows=ex))
    key = [(c, "V", clk, b) for c in H["contacts"] for clk in H["clocks"] for b in (0, 1)]; gr = []
    for k in (2, 3):
        g = M.Geo("mirror", N=198 * k); r = run(g, [mrow(*x) for x in key], k)
        gr += [dict(geometry="mirror", contact=c, form=f, clock=clk, bit=b, cells=g.N, **waves(r, i, True), second_harmonic=dict(centre=float(r["H2"][i, 2]), left_end=float(r["H2"][i, 1]), right_end=float(r["H2"][i, 0])), **common(r, i)) for i, (c, f, clk, b) in enumerate(key)]
    save("held2_grids.json", dict(code="first", made=now(), what="mirrored arm, form V, on 396 and 594 cells (time step 1/2 and 1/3)", rows=gr)); print("held states, second version: %.0f s on the card" % (time.time() - t0))


L = lambda n: json.load(open(os.path.join(M.HERE, n), encoding="utf-8"))["rows"]


def tables():
    a, q, g = L("held2_first.json"), L("held2_quarter_extra.json"), L("held2_grids.json"); j = 1; y6 = lambda rows: [dict(r, Z=r["Z_part_VI"]) for r in rows]
    line = lambda v, w: "%.4f | %.4f, %.4f | %.1f | %.4f | %.4f, %.4f | %.3f | %.4f | %s" % (v["unequal"], v["size0"], v["size1"], v["angle"], v["umax"], v["centre"], v["end"], v["low"], w["unequal"], "yes" if v["failed"] else "no")
    print("read end 42.864, third slot, read of part A.  Second harmonic: the larger of the two bits\n| contact | form | clock | wave for unequal bits | sizes bit 0, bit 1 | angle (degrees) | largest fluid speed | 2-THz part of the density at x = 0, at an end | lowest density | wave for unequal bits with Part VI's read | failed |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for c in H["contacts"]:
        for f in H["forms"]:
            for clk in H["clocks"]:
                k = dict(geometry="mirror", contact=c, form=f, clock=clk); print("| %s | %s | %.3f | %s |" % (c, f, clk, line(unequal(a, j, **k), unequal(y6(a), j, **k))))
    print("\nquarter cell, read of part A\n| source end | R | form | clock | wave for unequal bits | sizes bit 0, bit 1 | angle | largest fluid speed | 2-THz part at x = 0, at the drain end | lowest density | wave for unequal bits with Part VI's read | failed |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for e in ("density", "pressure"):
        for R in (0, 57.2, 150):
            for f in "PV":
                for clk in sorted(H["clocks"] + [0.12, 0.4]):
                    k = dict(source_end=e, R_ohm_um=R, form=f, clock=clk); print("| %s | %g | %s | %.3f | %s |" % (e, R, f, clk, line(unequal(q, j, **k), unequal(y6(q), j, **k))))
    print("\nwave for unequal bits (largest fluid speed), mirrored arm against the quarter cell, same clock and form; quarter cell with the density kept / the pressure kept\n| form | clock | mirror, no contact | c50 | c220 | quarter, ideal source end | quarter, 150 ohm um |\n|---|---|---|---|---|---|---|")
    s = lambda v: "%.4f (%.3f)%s" % (v["unequal"], v["umax"], " FAILED" if v["failed"] else "")
    for f in "PV":
        for clk in H["clocks"]:
            print("| %s | %.3f | %s | %s |" % (f, clk, " | ".join(s(unequal(a, j, geometry="mirror", contact=c, form=f, clock=clk)) for c in H["contacts"]), " | ".join(" / ".join(s(unequal(q, j, source_end=e, R_ohm_um=R, form=f, clock=clk)) for e in ("density", "pressure")) for R in (0, 150))))
    print("\ngrid: wave for unequal bits, mirrored arm, form V, read of part A\n| contact | clock | 198 cells | 396 | 594 | speed 198 / 396 / 594 |\n|---|---|---|---|---|---|")
    for c in H["contacts"]:
        for clk in H["clocks"]:
            v = [unequal(a, j, geometry="mirror", contact=c, form="V", clock=clk)] + [unequal(g, j, contact=c, form="V", clock=clk, cells=n) for n in (396, 594)]
            print("| %s | %.3f | %s | %s |" % (c, clk, " | ".join("%.4f" % x["unequal"] for x in v), " / ".join("%.4f" % x["umax"] for x in v)))
    ev = max(abs(complex(*r["Z_ends"]["left"][j]) + complex(*r["Z_ends"]["right"][j])) / 2 for r in a if r["geometry"] == "mirror" and not r["failed"])
    print("\nlargest even part of the 1-THz wave at the two ends of the mirrored arm: %.1e; largest change of the output from the second to the third slot: %.1e" % (ev, max(r["settled"] for r in a if not r["failed"])))
    # against the first version: Part VI's read must be the same numbers; the two reads differ by the clock's swing at the wall
    old = L("held_first.json" if not os.path.exists(os.path.join(M.HERE, "held_first_version1.json")) else "held_first_version1.json"); z = lambda r, k: np.array([complex(*v) for v in r[k]]); assert len(old) == len(a)
    print("Part VI's read of the second version against the first version's held states: largest distance %.1e, largest speed %.1e" % (max(np.abs(z(r, "Z_part_VI") - z(o, "Z")).max() for r, o in zip(a, old)), max(abs(r["umax"] - o["umax"]) for r, o in zip(a, old))))
    w = [(np.abs(z(r, "Z") - z(r, "Z_part_VI"))[:4].max() / r["clock"], r) for r in a if not r["failed"]]; print("read of part A less Part VI's read, over the clock (first four read ends): %.4f to %.4f" % (min(v for v, _ in w), max(v for v, _ in w)))
    un = [(unequal(a, i, **k)["unequal"] / unequal(y6(a), i, **k)["unequal"], unequal(a, i, **k)["unequal"] - unequal(y6(a), i, **k)["unequal"]) for i in range(5) for k in [dict(geometry="mirror", contact=c, form=f, clock=clk) for c in H["contacts"] for f in H["forms"] for clk in H["clocks"]]]
    print("wave for unequal bits, part A over Part VI's read, mirrored arm, all read ends: %.4f to %.4f (difference %.5f to %.5f)" % (min(x for x, _ in un), max(x for x, _ in un), min(x for _, x in un), max(x for _, x in un)))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        make()
    tables()
