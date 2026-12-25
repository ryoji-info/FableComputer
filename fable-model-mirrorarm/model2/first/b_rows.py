# -*- coding: utf-8 -*-
"""Stage B, part B1: Part VI's published cell (quarter cell, 5/5/5, main lengths, ideal source end with the density kept, form P, 0.85 ps) under the laws M and G.  Written 24 December 2026.
Designs of the plan: N (no drift, clock 0.120) and D (drift 0.05975, clock 0.060); bit levels -0.20 / +0.40 on the source-side S gate (S1).  Noise of the plan's 1.4, read of 1.5, rules of 1.6.

usage   (run, held, bridge only through common\\with_gpu.py)
  b_rows.py run [set ...]      per set one noise-free pair, 8 tuning pairs, 64 test pairs at noise scale 1            b_rows\\tune_<set>.json, b_rows\\test_<set>_c<clock>.json
  b_rows.py bridge             noise-free pairs in the contact test's model (sharp edge of K), with the 10-nm edge, on twice the cells, and under law G          b_rows\\bridge_B1.json
  b_rows.py held               held states of both designs with 0 and 150 ohm um in the path of the wave, both laws, 99 and 198 cells                             b_held.json
  b_rows.py fine [set ...]     the whole procedure on twice the cells (as test T9)                                                                                b_rows\\fine_<set>.json
  b_rows.py half [set ...]     the rows of the set (same seeds, same noise) with half the time step on the same 99 cells                                       b_rows\\half_<set>.json
  b_rows.py result             reads all rows again: b_B1.json and the tables

Seeds: 3,200,000,000 + 10,000,000 set + 1,000,000 kind + 500 arm + pair;  set P6N-M 0, P6N-G 1, P6D-M 2, P6D-G 3;  kind: tuning 0, test 1, twice the cells 2 (tuning pairs) and 3 (64 pairs);  arm A 0, B 1."""
import json
import os
import sys
import time

import numpy as np

import cell3 as M
import rows3 as R
from arms3 import BITS, RC, V

HERE = M.HERE; ROWS = os.path.join(HERE, "b_rows"); NT, NTEST, NS = 8, 64, 17
B1 = V["stage_B"]["B1_part_VI"]; LV = B1["bit_levels_on_the_source_side_S_gate"]; KIND = dict(tune=0, test=1, finet=2, fine=3); MARK = dict(tune="t", test="n", finet="ft", fine="fn"); OUT3 = R.OUT3
# the contact test's rows of this code, every end put right, density kept (contact\first2\REPORT.md, tuning tables): sizes, angle, wave, margin, largest speed without noise, read end
KNOWN = {"N": dict(sizes=[0.4705, 0.5014], angle=33.2, wave=0.2794, margin=0.1397, speed=0.3460, read_end=38.864), "D": dict(sizes=[0.4278, 0.3570], angle=60.2, wave=0.3981, margin=0.1989, speed=0.3609, read_end=42.864)}


class Quarter:
    """one set of B1"""
    def __init__(self, i, name, design, law):
        d = B1["designs"][design]; self.i, self.name, self.design, self.law = i, name, design, law; self.clock, self.J = float(d["clock"]), float(d["drift_J"])
        self.clocks = self.listed = [self.clock]; self.nominal = self.clock; self.arm_name = "quarter"; self.ps = 0.85

    def cell(self, k=1, edge=10.0):
        return M.Cell("quarter", N=99 * k, edge=edge)

    def plain(self, bits, **kw):
        return dict(dict(form="P", fast={"T": self.clock}, lv0={"S1": float(LV["bit0"])}, lv1={"S1": float(LV["bit1"])}, bits=bits, tau=M.TAU["85"], J=self.J, R=0.0, end="density", W=R.W1), **kw)

    def row(self, kind, a, scale, k, **kw):
        seed = 0 if scale == 0 else 3200000000 + 10000000 * self.i + 1000000 * KIND[kind] + 500 * "AB".index(a) + k
        r = self.plain(BITS[a], noise=scale, seed=seed, **kw)
        return dict(r, tag="%s_c%.3f_%s_%s" % (self.name, self.clock, a, "nf" if scale == 0 else "%s%g_%d" % (MARK[kind], scale, k)), set=self.name, kind=kind, clock=self.clock, arm=a, pair=k, noise_scale=scale, W_um_equivalent=R.W1 / scale ** 2 if scale else None)

    def pairs(self, kind, scale, n):
        return [self.row(kind, a, scale, k) for a in "AB" for k in range(n)]


SETS = [Quarter(0, "P6N-M", "N", "M"), Quarter(1, "P6N-G", "N", "G"), Quarter(2, "P6D-M", "D", "M"), Quarter(3, "P6D-G", "D", "G")]; BY = {s.name: s for s in SETS}


def store(f, s, job, r):
    """row file in stage A's layout (rows3.store); a quarter cell has one read end (the drain, x = L): Z = Zright there; Zleft (the source end) is not an output; 2 THz: size of the 2-THz part of y at the drain"""
    r = dict(r, two=dict(r["two"], E=r["two"]["Z"])); R.ROWS, old = ROWS, R.ROWS
    try:
        R.store(f, s.name, job, r, dict(geometry="quarter", design=s.design, drift_J=s.J, drift_note="0 <= x <= L, source end at x = 0, output at x = L; second_harmonic_even_at_42_864 holds the 2-THz part of y at the drain", stage="B1"))
    finally:
        R.ROWS = old


def run(names, fine=False, half=False):
    import card3
    for n in names or [s.name for s in SETS]:
        s = BY[n]; nf = [s.row("tune", a, 0.0, 0) for a in "AB"]
        todo = [("fine_%s.json" % n, nf + s.pairs("finet", 1.0, NT) + s.pairs("fine", 1.0, NTEST), 2)] if fine else [("tune_%s.json" % n, nf + s.pairs("tune", 1.0, NT), 1), ("test_%s_c%.3f.json" % (n, s.clock), s.pairs("test", 1.0, NTEST), 1)]
        if half:
            todo = [("half_%s.json" % n, nf + s.pairs("tune", 1.0, NT) + s.pairs("test", 1.0, NTEST), 1)]
        for f, rows, k in todo:
            f = os.path.join(ROWS, f)
            if os.path.exists(f):
                print(os.path.basename(f), "is there already"); continue
            sd = [r["seed"] for r in rows if r["noise_scale"] > 0]; assert len(set(sd)) == len(sd) and all(3200000000 <= x < 3240000000 for x in sd)
            q = 2 if half else k; job = M.Job(s.cell(k), rows, s.law, nslots=NS, npp=400 * q, dec=2 * q); store(f, s, job, card3.run(job))


def results(name):
    f = os.path.join(ROWS, name); D = {}
    if os.path.exists(f):
        d = R.load(f); nan = lambda a: np.array(a, float); Z, Y = nan(d["Z_re"]) + 1j * nan(d["Z_im"]), nan(d["Y_re"]) + 1j * nan(d["Y_im"])
        for k, r in enumerate(d["job"]["rows"]):
            D[r["tag"]] = dict(Z=Z[k], Y=Y[k], ok=np.isfinite(Z[k]), u=d["umax"][k], h=d["hmin"][k], lost=d["lost"][k], at=d["lost_at"][k], row=r)
    return D


def tests(s, D, b, mark, variant=""):
    g = "%s_c%.3f" % (s.name, s.clock); pairs = [(D["%s_A_%s_%d" % (g, mark, k)], D["%s_B_%s_%d" % (g, mark, k)]) for k in range(NTEST)]; rows = [x for p in pairs for x in p]; T = D if variant else results("tune_%s.json" % s.name); nf = [T["%s_%s_nf" % (g, a)] for a in "AB"]
    c = R.count(b["axes"], nf, pairs, b["read_index"]); mx = R.mx
    return dict(clock=s.clock, why="published clock", noise_scale=1, W_um=R.W1, pairs=NTEST, slots_planned=16 * NTEST, slots_read=c["n"], rows_lost=sum(x["lost"] for x in rows), slots_lost=c["lost"], wrong=R.three(c["wrong"], int), lowest_right=R.three(c["lowest"]), F=R.three(c["F"]), speed_with_noise=mx(rows, "u", max), density_min_with_noise=mx(rows, "h", min),
                variant=variant, read_end=RC.TR[b["read_index"]], spread=R.three(c["spread"]), wrong_slots=c["where"], lost_rows=[[x["row"]["tag"], x["at"]] for x in rows if x["lost"]])


def result():
    out = []
    for s in SETS:
        D = results("tune_%s.json" % s.name)
        if not D:
            continue
        b = R.one_clock(s, s.clock, D); T = results("test_%s_c%.3f.json" % (s.name, s.clock)); t = [tests(s, T, b, "n1")] if T else []; F = results("fine_%s.json" % s.name)
        if F:
            bf = R.one_clock(s, s.clock, F, ("nf", "ft1")); t.append(dict(tests(s, F, bf, "fn1", "twice the cells"), tuning=bf))
        H = results("half_%s.json" % s.name)
        if H:
            bh = R.one_clock(s, s.clock, H, ("nf", "t1")); t.append(dict(tests(s, H, bh, "n1", "half the time step"), tuning=bh))
        main = t[0] if t else None; works = None if main is None else bool(not sum(b["wrong_noise_free"].values()) and min(b["margin"].values()) > 0 and not main["rows_lost"] and not sum(main["wrong"].values()))
        out.append(dict(name=s.name, arm="quarter", design=s.design, drift_J=s.J, law=s.law, friction_ps=0.85, kappa=None, noise_sigma_nm=15, W_um=R.W1, source_end="ideal (R = 0): density kept at all times, stress zero while fluid flows in", clock_form="P", clocks=[b], chosen_clock=s.clock, nominal_clock=s.clock, tests=t, works=works))
    json.dump(dict(code="first", made_by="driver of stage B", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=out), open(os.path.join(HERE, "b_B1.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
    t3 = R.t3
    print("| set | clock, read end | sizes, bit 0 and 1 | angle | wave for unequal bits | margin SUM / CARRY / OR | F, 8 tuning pairs | F, 64 test pairs | wrong of 1,024 | rows lost | lowest right | largest speed; lowest density, no noise | with noise (test) | admissible (1.6) | works |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in out:
        b = c["clocks"][0]
        for t in c["tests"]:
            x = t.get("tuning", b)
            print("| %s%s | %.3f, %.3f | %.4f, %.4f | %.1f | %.4f | %s | %s | %s | %s | %d | %s | %.4f; %.4f | %.4f; %.4f | %s | %s |" % (c["name"], " (%s)" % t["variant"] if t["variant"] else "", x["clock"], x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"], t3(x["margin"], "%.4f"), t3(x["F"]), t3(t["F"]), t3(t["wrong"], "%d"), t["rows_lost"], t3(t["lowest_right"], "%.3f"),
                  x["speed_noise_free"], x["density_min_noise_free"], t["speed_with_noise"], t["density_min_with_noise"], "yes" if x["admissible"] else "no: " + x["why_not"], {True: "yes", False: "no", None: "-"}[c["works"]]))
    return out


def pair_numbers(Z, Y, um, hm, j):
    """numbers of a noise-free pair at one read end, for one read (Z or Y): sizes, angle, wave, margins"""
    out = {}
    for k, A in (("read_1.5", Z), ("part_VI_y", Y)):
        ax = RC.axes(*RC.ports(A[0], A[1], j)); z = A[1][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean()
        out[k] = dict(sizes=[float(abs(b0)), float(abs(b1))], angle_deg=float(np.degrees(np.angle(b1 / b0))), wave_unequal=float(abs(b1 - b0)), margin=[float(ax[m]) for m in ("m_S", "m_C", "m_O")])
    return dict(out, speed=float(max(um)), density_min=float(min(hm)), read_end=RC.TR[j], largest_difference_of_the_two_reads=float(np.abs(Z - Y)[:, :, 1:].max()), the_same_at_this_read_end=float(np.abs(Z - Y)[:, j, 1:].max()))


def bridge():
    import card3
    out = []
    for des in "ND":
        s = [x for x in SETS if x.design == des][0]; j = RC.TR.index(KNOWN[des]["read_end"]) if isinstance(RC.TR, list) else list(RC.TR).index(KNOWN[des]["read_end"])
        for lab, law, edge, k in (("contact test's model: law M, sharp edge of K", "M", 0.0, 1), ("law M, 10-nm edge", "M", 10.0, 1), ("law M, 10-nm edge, 198 cells", "M", 10.0, 2), ("law G, 10-nm edge", "G", 10.0, 1), ("law G, 10-nm edge, 198 cells", "G", 10.0, 2)):
            c = s.cell(k, edge); job = M.Job(c, [s.plain(BITS[a]) for a in "AB"], law, nslots=NS, npp=400 * k, dec=2 * k); r = card3.run(job); e = pair_numbers(r["Z"], r["Y"], r["umax"], r["hmin"], j); out.append(dict(design=des, variant=lab, law=law, k_edge_nm=edge, cells=c.N, clock=s.clock, drift_J=s.J, lost=bool(r["dead"].any()), **e))
            for q in ("read_1.5", "part_VI_y"):
                x = e[q]; print("%s | %-45s | %-9s | %.4f, %.4f | %.1f | %.4f | %.4f %.4f %.4f | %.4f %.4f | reads differ by %.5f (%.5f at this read end)" % (des, lab, q, *x["sizes"], x["angle_deg"], x["wave_unequal"], *x["margin"], e["speed"], e["density_min"], e["largest_difference_of_the_two_reads"], e["the_same_at_this_read_end"]), flush=True)
    os.makedirs(ROWS, exist_ok=True); json.dump(dict(what="noise-free pairs of 17 slots, one change of the model at a time", known_contact_test=KNOWN, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(ROWS, "bridge_B1.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)


def held():
    import held3
    out = []
    for des in "ND":
        s = [x for x in SETS if x.design == des][0]
        for law in "MG":
            for k in (1, 2):
                for edge in ((10.0, 0.0) if law == "M" and k == 1 else (10.0,)):
                    c = s.cell(k, edge); rows = [dict(s.plain(None, R=res), lv0={"S1": float(LV["bit%d" % b])}, lv1={}) for res in (0.0, 150.0) for b in (0, 1)]; st = held3.states(c, rows, law, npp=400 * k, dec=2 * k); i = 0
                    for res in (0.0, 150.0):
                        for b in (0, 1):
                            out.append(dict(what="B1", arm="quarter", design=des, drift_J=s.J, law=law, friction_ps=0.85, R_ohm_um=res, k_edge_nm=edge, clock=s.clock, bit=b, cells=c.N, **st[i])); i += 1
    for x in out:
        x.pop("second_harmonic_even_at_the_ends", None)
    json.dump(dict(code="first", what="held states of B1: the bit held, third slot, Z at the five read ends (read of PLAN2, 1.5), quarter cell, form P", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_held.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
    held_table(out)


def held_table(out, j=1):
    print("| design | clock | law | contact (ohm um) | cells | edge of K | sizes, bit 0 and 1 | angle | wave for unequal bits | largest speed, bit 0 and 1 | lowest density |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for x, y in zip(out, out[1:]):
        if x["bit"] == 0:
            p, q = complex(*x["Z"][j]), complex(*y["Z"][j]); print("| %s | %.3f | %s | %g | %d | %s | %.4f, %.4f | %.1f | %.4f | %.4f, %.4f | %.4f |" % (x["design"], x["clock"], x["law"], x["R_ohm_um"], x["cells"], "10 nm" if x["k_edge_nm"] else "sharp", abs(p), abs(q), np.degrees(np.angle(q / p)), abs(q - p), x["umax"], y["umax"], min(x["density_min"], y["density_min"])))


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if what in ("run", "fine", "half"):
        run(rest, what == "fine", what == "half")
    elif what in ("bridge", "held", "result"):
        dict(bridge=bridge, held=held, result=result)[what]()
    else:
        sys.exit(__doc__)
