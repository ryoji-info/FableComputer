# -*- coding: utf-8 -*-
"""Stage 2 of the plan: held states without noise with Part VI's first code.  Three slots with the same bit, third read.
usage (through with_gpu.py):  held_states.py run        writes held_first.json (result_schema.md, part 1), held_quarter_extra.json (quarter cell at the mirror's clocks) and held_grids.json (finer grids)
       held_states.py table      prints the tables from these files (no graphics processor)

Mirrored arm, design M0: clock on TL (-) and TR (+), bit on Si, outer S gates at 0; contacts none, c50, c220; forms P and V; five clocks; both bits: 60 rows.
Quarter cell: the three bridge sets, both bits: 6 rows.  The main numbers are those of the contact test's source end ("density" kept while fluid flows out); the "pressure" form is in extra keys."""
import json
import os
import sys
import time

import numpy as np

import cellmodel as M

V = json.load(open(os.path.join(M.HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
B = (V["bit_levels"]["bit0"], V["bit_levels"]["bit1"])
CON = {k: (v["g_c"], float(v["l_c_nm"])) for k, v in V["contact_mirror"]["variants"].items()}
H = V["held_states"]["mirror_M0"]
SETS = V["sets_with_noise"]
NS = 3


def mrow(contact, form, clk, bit):
    return dict(form=form, fast={"TL": -clk, "TR": clk}, lv0={"Si": B[bit]}, lv1={"Si": B[bit]}, gc=CON[contact][0], lc=CON[contact][1])


def qrow(R, form, clk, bit, end="density"):
    return dict(form=form, fast={"T": clk}, lv0={"S1": B[bit]}, lv1={"S1": B[bit]}, R=float(R), end=end)


def run(geo, rows, k=1):
    """card run with all records; adds the 2-THz part of the density over the carrier period that ends at 42.864 of the third slot"""
    import card
    r = card.run(M.Job(geo, rows, nslots=NS, npp=400 * k, dec=2 * k), keep=True, chunk=800 * k)
    t, y = np.concatenate([a for a, _ in r["rec"]]), np.concatenate([b for _, b in r["rec"]])
    R = M.Reader([M.TSET + 2 * M.SLOT + M.TR5[1]], w=2 * M.W0, shape=y.shape[1:]); R.add(t, y); r["H2"] = np.abs(R.Z()[0])                       # (row, [right end, left end or source end, centre])
    r["rec"] = None
    return r


pair = lambda z: [[float(v.real), float(v.imag)] for v in z]


def common(r, i):
    """extra numbers of a row"""
    return dict(umax=float(r["umax"][i]), failed=bool(r["dead"][i]), speed_mean_32_steps=float(r["umean"][i]), lowest_density=float(r["hmin"][i]), settled=float(np.abs(r["Z"][i, 1, 2] - r["Z"][i, 1, 1])))


def make():
    t0 = time.time(); q, m = M.Geo("quarter"), M.Geo("mirror"); out = []
    key = [(c, f, clk, b) for c in H["contacts"] for f in H["forms"] for clk in H["clocks"] for b in (0, 1)]
    r = run(m, [mrow(*k) for k in key])
    for i, (c, f, clk, b) in enumerate(key):
        out.append(dict(geometry="mirror", design="M0", contact=c, R_ohm_um=None, form=f, clock=clk, bit=b, cells=m.N, Z=pair(r["Z"][i, :, 2]), Z_ends=dict(left=pair(r["Zl"][i, :, 2]), right=pair(r["Zr"][i, :, 2])),
                        second_harmonic=dict(centre=float(r["H2"][i, 2]), left_end=float(r["H2"][i, 1]), right_end=float(r["H2"][i, 0])), **common(r, i)))
    key = [(s["R_ohm_um"], s["form"], s["clocks"][0], b) for s in SETS if s["geometry"] == "quarter" for b in (0, 1)]
    r, p = (run(q, [qrow(*k, end=e) for k in key]) for e in ("density", "pressure"))
    for i, (R, f, clk, b) in enumerate(key):
        out.append(dict(geometry="quarter", design=None, contact=None, R_ohm_um=R, form=f, clock=clk, bit=b, cells=q.N, Z=pair(r["Z"][i, :, 2]), Z_ends=None,
                        second_harmonic=dict(centre=float(r["H2"][i, 2]), left_end=None, right_end=float(r["H2"][i, 0])), **common(r, i),
                        source_end="density kept while fluid flows out (the contact test's form)", pressure_kept=dict(Z=pair(p["Z"][i, :, 2]), **common(p, i))))
    save("held_first.json", dict(code="first", made=time.strftime("%Y-%m-%d %H:%M:%S"), reads="third of three slots with the same bit; read ends " + str(M.TR5), rows=out))
    # quarter cell at the clocks of the mirrored arm
    key = [(R, f, clk, b) for R in (0, 57.2, 150) for f in "PV" for clk in H["clocks"] + [0.4] for b in (0, 1)]; ex = []
    r, p = (run(q, [qrow(*k, end=e) for k in key]) for e in ("density", "pressure"))
    for e, s in (("density", r), ("pressure", p)):
        for i, (R, f, clk, b) in enumerate(key):
            ex.append(dict(geometry="quarter", source_end=e, R_ohm_um=R, form=f, clock=clk, bit=b, cells=q.N, Z=pair(s["Z"][i, :, 2]), second_harmonic=dict(centre=float(s["H2"][i, 2]), right_end=float(s["H2"][i, 0])), **common(s, i)))
    save("held_quarter_extra.json", dict(code="first", made=time.strftime("%Y-%m-%d %H:%M:%S"), what="quarter cell, held states at the clocks of the mirrored arm (and 0.400), for the comparison; not in the plan's list", rows=ex))
    # finer grids
    key = [(c, f, clk, b) for c in H["contacts"] for f in "V" for clk in H["clocks"] for b in (0, 1)]; gr = []
    for k in (2, 3):
        g = M.Geo("mirror", N=198 * k); r = run(g, [mrow(*x) for x in key], k)
        gr += [dict(geometry="mirror", contact=c, form=f, clock=clk, bit=b, cells=g.N, Z=pair(r["Z"][i, :, 2]), second_harmonic=dict(centre=float(r["H2"][i, 2]), left_end=float(r["H2"][i, 1]), right_end=float(r["H2"][i, 0])), **common(r, i)) for i, (c, f, clk, b) in enumerate(key)]
    save("held_grids.json", dict(code="first", made=time.strftime("%Y-%m-%d %H:%M:%S"), what="mirrored arm, form V, on 396 and 594 cells (time step 1/2 and 1/3)", rows=gr))
    print("held states: %.0f s on the card" % (time.time() - t0))


def save(name, d):
    json.dump(d, open(os.path.join(M.HERE, name), "w", encoding="utf-8"), indent=1, allow_nan=False)


def unequal(rows, j=1, **want):
    """the two states of a cell -> sizes, angle, wave for unequal bits, speeds, second harmonic, at read end j"""
    x = {r["bit"]: r for r in rows if all(r.get(k) == v for k, v in want.items())}
    if len(x) != 2:
        return None
    a, b = (complex(*x[i]["Z"][j]) for i in (0, 1)); h = [x[i].get("second_harmonic") or {} for i in (0, 1)]
    return dict(size0=abs(a), size1=abs(b), angle=float(np.degrees(np.angle(b / a))), unequal=abs(b - a), umax=max(x[i]["umax"] for i in (0, 1)), mean=max(x[i]["speed_mean_32_steps"] for i in (0, 1)), low=min(x[i]["lowest_density"] for i in (0, 1)),
                centre=max(v.get("centre") or 0 for v in h), end=max(v.get("right_end") or 0 for v in h), failed=any(x[i]["failed"] for i in (0, 1)), settled=max(x[i]["settled"] for i in (0, 1)))


def tables():
    L = lambda n: json.load(open(os.path.join(M.HERE, n), encoding="utf-8"))["rows"]
    a, q, g = L("held_first.json"), L("held_quarter_extra.json"), L("held_grids.json"); j = 1
    line = lambda v: "%.4f | %.4f, %.4f | %.1f | %.4f | %.4f, %.4f | %.3f | %s" % (v["unequal"], v["size0"], v["size1"], v["angle"], v["umax"], v["centre"], v["end"], v["low"], "yes" if v["failed"] else "no")
    print("read end 42.864, third slot.  Second harmonic: the larger of the two bits\n| contact | form | clock | wave for unequal bits | sizes bit 0, bit 1 | angle (degrees) | largest fluid speed | 2-THz part of the density at x = 0, at an end | lowest density | failed |\n|---|---|---|---|---|---|---|---|---|---|")
    for c in H["contacts"]:
        for f in H["forms"]:
            for clk in H["clocks"]:
                print("| %s | %s | %.3f | %s |" % (c, f, clk, line(unequal(a, j, geometry="mirror", contact=c, form=f, clock=clk))))
    print("\nquarter cell\n| source end | R | form | clock | wave for unequal bits | sizes bit 0, bit 1 | angle | largest fluid speed | 2-THz part at x = 0, at the drain end | lowest density | failed |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for e in ("density", "pressure"):
        for R in (0, 57.2, 150):
            for f in "PV":
                for clk in H["clocks"] + [0.4]:
                    print("| %s | %g | %s | %.3f | %s |" % (e, R, f, clk, line(unequal(q, j, source_end=e, R_ohm_um=R, form=f, clock=clk))))
    print("\nwave for unequal bits (largest fluid speed), mirrored arm against the quarter cell, same clock and form; quarter cell with the density kept / the pressure kept\n| form | clock | mirror, no contact | c50 | c220 | quarter, ideal source end | quarter, 150 ohm um |\n|---|---|---|---|---|---|---|")
    s = lambda v: "%.4f (%.3f)%s" % (v["unequal"], v["umax"], " FAILED" if v["failed"] else "")
    for f in "PV":
        for clk in H["clocks"]:
            print("| %s | %.3f | %s | %s |" % (f, clk, " | ".join(s(unequal(a, j, geometry="mirror", contact=c, form=f, clock=clk)) for c in H["contacts"]), " | ".join(" / ".join(s(unequal(q, j, source_end=e, R_ohm_um=R, form=f, clock=clk)) for e in ("density", "pressure")) for R in (0, 150))))
    print("\ngrid: wave for unequal bits, mirrored arm, form V\n| contact | clock | 198 cells | 396 | 594 | speed 198 / 396 / 594 |\n|---|---|---|---|---|---|")
    for c in H["contacts"]:
        for clk in H["clocks"]:
            v = [unequal(a, j, geometry="mirror", contact=c, form="V", clock=clk)] + [unequal(g, j, contact=c, form="V", clock=clk, cells=n) for n in (396, 594)]
            print("| %s | %.3f | %s | %s |" % (c, clk, " | ".join("%.4f" % x["unequal"] for x in v), " / ".join("%.4f" % x["umax"] for x in v)))
    ev = max(abs(complex(*r["Z_ends"]["left"][j]) + complex(*r["Z_ends"]["right"][j])) / 2 for r in a if r["geometry"] == "mirror" and not r["failed"])
    print("\nlargest even part of the 1-THz wave at the two ends of the mirrored arm: %.1e; largest change of the output from the second to the third slot: %.1e" % (ev, max(r["settled"] for r in a if not r["failed"])))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        make()
    tables()
