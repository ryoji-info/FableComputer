# -*- coding: utf-8 -*-
"""Stage B, part B1, rows without noise beside the four sets:
  step17   17-slot pairs under law M with the contact test's exact settings (K as a step, its drift), against the stored rows of contact\\second2 (Part VI's y): the ideal end, and the
           series contact with and without a drift
  held     both designs held at each bit for three slots, laws M and G, 0 / 20 / 57.2 / 150 ohm um in the path of the wave, 10-nm edges of K, the plan's drift; third slot
usage (through with_gpu.py): b_held.py run;   (no card): b_held.py read       -> b_held.json"""
import json, os, sys, time

import numpy as np

from b_tools import C, G, HERE, RAWB

OLDROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "second2", "rows"); BIT = (-0.20, 0.40); RR = (0.0, 20.0, 57.2, 150.0)
A_BITS = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]; B_BITS = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
SAME = (("N_0", 0.12), ("N_0", 0.14), ("D_0", 0.06), ("N_57.2", 0.14), ("N_150", 0.14), ("N_150", 0.2), ("D_57.2", 0.06), ("D_150", 0.1))
HELD = (("N", 0.0, 0.120), ("D", 0.05975, 0.060), ("N at the clock of D", 0.0, 0.060), ("N", 0.0, 0.140))


def old():
    """the stored noise-free rows of the contact test {(set, clock, arm): row}"""
    o = {}
    for f in ("tune_01.json", "tune_02.json"):
        for r in json.load(open(os.path.join(OLDROWS, f)))["rows"]:
            if r["scale"] == 0 and (r["set"], r["clock"]) in SAME:
                o[r["set"], r["clock"], r["arm"]] = r
    return o


def step_rows(o):
    K = [(s, c, a) for s, c in SAME for a in "AB"]
    return K, [C.row(dict(Ss=[BIT[b] for b in (A_BITS if k[2] == "A" else B_BITS)]), [("T", 1, k[1])], "P", law="M", J=o[k]["J"], R=o[k]["R"]) for k in K]


def held_rows(law):
    K = [(R, i, b) for R in RR for i in range(len(HELD)) for b in (0, 1)]
    return K, [C.row(dict(Ss=[BIT[b]] * 3), [("T", 1, HELD[i][2])], "P", law=law, J=HELD[i][1], R=R) for R, i, b in K]


def run():
    o = old(); K, R = step_rows(o); J = [("step17", C.quarter(240, k_edge=0), R, 17, range(17))] + [("held_" + law, C.quarter(240), held_rows(law)[1], 3, (2,)) for law in "MG"]
    for name, g, R, ns, sl in J:
        k = G.Kernel3(g, R); r = k.run(ns * C.SLOT + (1.0 if ns == 17 else 0.0), C.log); z = C.reads(r, k.T, ns, slots=sl); um, lo = C.extremes(r); tl = C.lost_at(r)
        np.savez(os.path.join(RAWB, "b1_%s.npz" % name), umax=um, low=lo, lost=tl, m=k.T.m, need=k.T.m_need, x0speed=r["x0speed"], finished=time.strftime("%Y-%m-%d %H:%M:%S"), **{q: C.output(z[q], g) for q in z}); C.log("%s: %d rows, m %d (needed %d), %d steps, %.0f s, lost %d" % (name, len(R), k.T.m, k.T.m_need, r["nsteps"], r["seconds"], np.isfinite(tl).sum())); k.close()


def two(a, b):
    return dict(size0=float(abs(a)), size1=float(abs(b)), angle_deg=float(np.degrees(np.angle(b / a))), wave_unequal=float(abs(b - a)))


def read():
    P = print; o = old(); d = np.load(os.path.join(RAWB, "b1_step17.npz")); K, _ = step_rows(o); out = dict(step17=[], held=[])
    P("### Rows with the contact test's settings (law M, K as a step, 17 slots, no noise) against its stored rows\n\n| set, clock | drift | R (ohm um) | largest difference of a phasor (Part VI's y, 17 slots, five read ends, both arms) | largest speed, stored and now | lowest density, stored and now | sizes bit 0, bit 1, angle, wave for unequal bits (arm B, slots 1 to 16, read end 42.864), stored and now |\n|---|---|---|---|---|---|---|")
    b = np.array(B_BITS)
    for i in range(0, len(K), 2):
        s, c, _ = K[i]; r = [o[k] for k in K[i:i + 2]]; z = [np.array(x["Z"], float) for x in r]; z = [x[..., 0] + 1j * x[..., 1] for x in z]; w = max(float(np.abs(d["part6"][i + j] - z[j]).max()) for j in (0, 1)); f = lambda y: two(y[1:][b[1:] == 0].mean(), y[1:][b[1:] == 1].mean()); u, v = f(z[1][:, 1]), f(d["part6"][i + 1][:, 1])
        out["step17"].append(dict(set=s, clock=c, J=r[0]["J"], R=r[0]["R"], difference=w, speed=[max(x["umax"] for x in r), float(d["umax"][i:i + 2].max())], density=[min(x["density_min"] for x in r), float(d["low"][i:i + 2].min())], stored=u, now=v)); t = out["step17"][-1]
        P("| %s, %.3f | %.6f | %g | %.1e | %.6f, %.6f | %.6f, %.6f | %.5f, %.5f, %.3f, %.5f; %.5f, %.5f, %.3f, %.5f |" % (s, c, t["J"], t["R"], w, *t["speed"], *t["density"], *u.values(), *v.values()))
    ok = max(t["difference"] for t in out["step17"]) < 1e-4; out["step17_passed"] = ok; P("\nlimit 1e-4: " + ("PASSED" if ok else "FAILED"))
    P("\n### Both designs held at each bit (three slots, no noise, 10-nm edges of K); third slot, read of 1.5, read end 42.864\n\n| law | design | drift, clock | R (ohm um) | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits; with Part VI's y | largest speed bit 0, bit 1; at x = 0 | lowest density |\n|---|---|---|---|---|---|---|---|---|")
    for law in "MG":
        d = np.load(os.path.join(RAWB, "b1_held_%s.npz" % law)); K, _ = held_rows(law)
        for j in sorted(range(0, len(K), 2), key=lambda j: (K[j][1], K[j][0])):
            R, i, _ = K[j]; n, J, c = HELD[i]; y = [two(d["y"][j, 2, e], d["y"][j + 1, 2, e]) for e in range(5)]; y6 = two(d["part6"][j, 2, 1], d["part6"][j + 1, 2, 1]); t = dict(law=law, design=n, J=J, clock=c, R_ohm_um=R, **y[1], wave_unequal_part6=y6["wave_unequal"], speeds=[float(x) for x in d["umax"][j:j + 2]], speeds_at_x0=[float(x) for x in d["x0speed"][j:j + 2]], density_min=float(d["low"][j:j + 2].min()), every_read_end=y, Z=[[[float(x.real), float(x.imag)] for x in d["y"][j + q, 2]] for q in (0, 1)]); out["held"].append(t)
            P("| %s | %s | %.5f, %.3f | %g | %.4f, %.4f | %.2f | %.5f; %.5f | %.4f, %.4f; %.4f, %.4f | %.4f |" % (law, n, J, c, R, t["size0"], t["size1"], t["angle_deg"], t["wave_unequal"], t["wave_unequal_part6"], *t["speeds"], *t["speeds_at_x0"], t["density_min"]))
    out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); C.save(os.path.join(HERE, "b_held.json"), out)


if __name__ == "__main__":
    dict(run=run, read=read)[sys.argv[1]]()
