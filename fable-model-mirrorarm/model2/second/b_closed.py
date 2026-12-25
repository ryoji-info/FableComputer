# -*- coding: utf-8 -*-
"""Stage B, part B3: the closed pumped mirrored cells (plan2_values.json, "pumped_cells"; gain\\cells_law_G.json): growth rate of a small odd 1-THz wave, and the answer of one slot.

Grid cells of 1.489 nm as in stage A (or twice as many), 10-nm edges of K, no contact, 0.85 ps, voltages in form V with their phases.

RATE   1  the pump comes on within 6 time units (raised cosine), 30 carrier periods from rest: the pumped state, even about x = 0; its even part S is kept.
       2  S plus a small odd wave D (one row begun as a density wave sin(pi x / 2L), one as a velocity wave); after every carrier period the odd part of the state is multiplied by the number f that
          brings its size (|phasor at 1 THz| of the odd part of the read y at the two ends over that period) back to 0.001.  40 periods.
       3  rate = ln|largest eigenvalue| of the real 2 x 2 matrix that takes (Re Z, Im Z) over one carrier period, fitted to both rows over the periods 21 to 40 (one period is 1 ps).  Beside it the
          slope of ln|Z_n| - sum of ln f before period n over the same periods.  Both are the same where the wave is in step with the pump; where it is not, its size swings and the slope is less exact.
SLOT   from rest, all voltages inside the plan's clock window; input a sin(w0 t + phase) on SoR and minus that on SoL, a = 0.01 (and 0.002), phases 0 and 90 degrees; output = odd part of the
       read y over the carrier period that ends at 38.864 (the other read ends are stored too).  Response matrix: columns (Re, Im) of the outputs for the two phases, divided by a; gains = its singular values.

usage (through with_gpu.py): b_closed.py run <cell>:<law>[:<times the cells>] ...      cells: run_B, cell_W, law_G_closed
without the card:            b_closed.py show <cell>:<law>[:n] ..."""
import json, math, os, sys, time

import numpy as np

from b_tools import C, G, HERE, Periods, RAWB, line, phasors, two_by_two

MODEL2 = os.path.dirname(HERE); PC = json.load(open(os.path.join(MODEL2, "common", "plan2_values.json"), encoding="utf-8"))["pumped_cells"]; FG = os.path.join(MODEL2, "gain", "cells_law_G.json"); A0, FIRST, WAVE, FROM = 1e-3, 30, 40, 20; INPUTS = (0.01, 0.002)


def cell(name):
    """(lengths, stack, levels, voltages at scale 1, rate scales, slot scales)"""
    if name in PC:
        c = PC[name]
    else:
        d = json.load(open(FG, encoding="utf-8")); assert str(d["status"]).upper().startswith("READY"); c = d["cells"][name] if "cells" in d else d[name]
    l = c["half_lengths_nm"]; v = c["voltages_at_scale_1"]; return tuple(float(l[k]) for k in ("Si", "gap", "So")), tuple(c["stack_nm"]), {k: float(x) for k, x in c["levels"].items()}, [(x["electrode"], int(x["THz"]), float(x["a"]), float(x["phase_deg"])) for x in v], [float(s) for s in c["rate_scales"]], [float(s) for s in c["slot_scales"]]


def flip(s, n):
    """the state seen in the mirror x -> -x"""
    r = np.zeros_like(s); r[:, 0, :n] = s[:, 0, :n][:, ::-1]; r[:, 1, :n] = -s[:, 1, :n][:, ::-1]; r[:, 2] = s[:, 2][:, ::-1]; return r


def job(tag):
    p = tag.split(":"); return p[0], p[1], int(p[2]) if len(p) > 2 else 1


def go(tag):
    name, law, fine = job(tag); st, stack, lev, volt, rs, ss = cell(name); tic = time.time(); g = C.mirror(C.cells_for(st) * fine, st, stack=stack); n = g.n; row = lambda s, env, extra=(): C.row({k: [v] for k, v in lev.items()}, [(e, k, s * a, ph) for e, k, a, ph in volt] + list(extra), "V", law=law, env=(env, env))
    m = C.BLK * int(math.ceil(max(1751, C.Tables(g, [row(rs[-1], "on")]).m_need) / C.BLK)); N = len(rs)
    k = Periods(g, [row(s, "steady") for s in rs], m); o = k.run(2 * FIRST); on = (o["umax"].max(0), o["low"].min(0)); lost = C.lost_at(o); parts = k.k.parts; X = k.get(); k.close(); odd = np.abs(X - flip(X, n))[:, 0].max(1) / 2; S = 0.5 * (X + flip(X, n)); bad = np.isfinite(lost) | ~np.isfinite(S).all((1, 2))
    S = np.where(bad[:, None, None], C.Tables(g, [row(0.0, "on")]).first()[0], S); L = -g.left / C.LU; D = np.zeros((N, 2, 3, n + 1)); D[:, 0, 0, :n] = A0 * np.sin(0.5 * math.pi * g.x / L); D[:, 1, 1, :n] = 0.6 * A0 * np.cos(0.5 * math.pi * g.x / L)
    k = Periods(g, [row(s, "on") for s in rs for _ in (0, 1)], m); put = lambda B, D: k.put((B[:, None] + D).reshape(2 * N, 3, n + 1)); put(S, D); Z, F, um, lo = np.zeros((WAVE, N, 2), complex), np.zeros((WAVE, N, 2)), np.zeros((WAVE, N)), np.zeros((WAVE, N)); rest = np.zeros(N)
    for i in range(WAVE):
        o = k.run(2); z = C.output(phasors(o, k.T, 1)[0], g).reshape(N, 2); Z[i] = z; F[i] = A0 / np.abs(z); F[i] = np.where(np.isfinite(F[i]), F[i], 1.0); X = k.get(); Y = flip(X, n); E, D = (0.5 * (X + Y)).reshape(N, 2, 3, n + 1), (0.5 * (X - Y)).reshape(N, 2, 3, n + 1); um[i], lo[i] = o["umax"].max(0).reshape(N, 2).max(1), o["low"].min(0).reshape(N, 2).min(1)
        rest = np.abs(E[:, 0] - S)[:, 0].max(1); put(E[:, 0], D * F[i][:, :, None, None])
    dt = k.k.dt; k.close(); C.log("%s: rate rows %d x 2 on %d cells (%d blocks per row), m %d, %.0f s" % (tag, N, n, parts, m, time.time() - tic))
    R = [(s, a, ph) for a in INPUTS for s in ss for ph in (0.0, 90.0)]; q = [row(s, "slot", [("SoR", 1, a, ph), ("SoL", 1, -a, ph)]) for s, a, ph in R] + [row(s, "slot") for s in ss]; k = G.Kernel3(g, q); o = k.run(C.SLOT); z = {r: C.output(v, g)[:, 0] for r, v in C.reads(o, k.T, 1).items()}; u2, l2 = C.extremes(o); t2 = C.lost_at(o); mm = k.T.m; k.close()
    f = os.path.join(RAWB, "b3_%s_%s%s.npz" % (name, law, "" if fine == 1 else "_x%d" % fine)); np.savez(f + ".tmp.npz", cell=name, law=law, cells=n, m=m, dt=dt, blocks=parts, rate_scales=rs, Z=Z, F=F, umax=um, low=lo, umax_on=on[0], low_on=on[1], lost=bad, odd_rest=odd, rest=rest, slot_scale=[r[0] for r in R], slot_input=[r[1] for r in R], slot_phase=[r[2] for r in R], slot_y=z["y"], slot_plan=z["plan"], slot_part6=z["part6"], slot_umax=u2, slot_low=l2, slot_lost=t2, slot_m=mm, finished=time.strftime("%Y-%m-%d %H:%M:%S"))
    os.replace(f + ".tmp.npz", f); C.log("%s: all done, %.0f s" % (tag, time.time() - tic))


def load(tag):
    name, law, fine = job(tag); d = dict(np.load(os.path.join(RAWB, "b3_%s_%s%s.npz" % (name, law, "" if fine == 1 else "_x%d" % fine)))); return {k: (v.item() if v.ndim == 0 else v) for k, v in d.items()}


def rates(d):
    Z, F = d["Z"], d["F"]; l = np.log(np.abs(Z)) - np.concatenate([np.zeros((1,) + Z.shape[1:]), np.cumsum(np.log(F), 0)[:-1]]); return [dict(scale=float(s), map=two_by_two(Z[:, i], F[:, i], A0, FROM), rate=line(l[FROM:, i, 0])[0], scatter=line(l[FROM:, i, 0])[1], rate2=line(l[FROM:, i, 1])[0], scatter2=line(l[FROM:, i, 1])[1], umax=float(d["umax"][FROM:, i].max()), umax_on=float(d["umax_on"][i]), density_min=float(d["low"][FROM:, i].min()), lost=bool(d["lost"][i]), ln=l[:, i]) for i, s in enumerate(d["rate_scales"])]


def slots(d, read="slot_y", end=0):
    """one entry per input size and scale: response matrix and gains"""
    out = []
    for i in range(0, len(d["slot_scale"]), 2):
        a = d["slot_input"][i]; z = d[read][i:i + 2, end] / a; A = np.stack([z.real, z.imag]); s = np.linalg.svd(A, compute_uv=False) if np.isfinite(A).all() else [np.nan, np.nan]; out.append(dict(scale=float(d["slot_scale"][i]), input=float(a), largest=float(s[0]), smallest=float(s[1]), umax=float(d["slot_umax"][i:i + 2].max()), density_min=float(d["slot_low"][i:i + 2].min()), response=[[float(x.real), float(x.imag)] for x in z], lost=bool(np.isfinite(d["slot_lost"][i:i + 2]).any())))
    return out


def show(tag):
    d = load(tag); print("\n### %s, law %s: %d cells in %d blocks, m %d (slot: %d); finished %s\n\n| scale | rate per ps (2 x 2 map), turn per period (deg) | slope of ln(size), begun as density wave (scatter) | begun as velocity wave (scatter) | largest speed of the pumped state; while it comes on | lowest density | lost |\n|---|---|---|---|---|---|---|" % (d["cell"], d["law"], d["cells"], d["blocks"], d["m"], d["slot_m"], d["finished"]))
    for x in rates(d):
        print("| %g | %+.4f, %.0f | %+.4f (%.3f) | %+.4f (%.3f) | %.4f; %.4f | %.4f | %s |" % (x["scale"], *x["map"][:2], x["rate"], x["scatter"], x["rate2"], x["scatter2"], x["umax"], x["umax_on"], x["density_min"], x["lost"]))
    print("\n| scale | input | gains: largest, smallest | same with Part VI's y | largest speed in the slot | lowest density |\n|---|---|---|---|---|---|")
    for x, y in zip(slots(d), slots(d, "slot_part6")):
        print("| %g | %g | %.4f, %.4f | %.4f, %.4f | %.4f | %.4f |" % (x["scale"], x["input"], x["largest"], x["smallest"], y["largest"], y["smallest"], x["umax"], x["density_min"]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    for t in a[1:]:
        dict(run=go, show=show)[a[0]](t)
