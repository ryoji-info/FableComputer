# -*- coding: utf-8 -*-
"""Stage B, parts B2 (Part V's pumped cell) and B3 (the closed pumped cells).  Written 24 December 2026.  Uses b_card.py.  Only through common\\with_gpu.py, except "table".

  b_pump.py known           the known case: law M, R = 0, sharp edge of K, measured as Part V measured it (pump at full depth from t = 0, start wave 0.002 sin(pi x / 2 L) on the density, 79 carrier periods, rate = slope of
                            ln|Z| for the periods whose middle lies between 200 and 315 time units), for the three forms of the source end, on 80, 99 and 159 cells        b_known.json
  b_pump.py b2              the table of B2 for both laws, all R, both forms of the source end, 0.85 ps; R = 0 at 0.40 ps                                                    b_B2.json
  b_pump.py onset           the onsets, refined                                                                                                                             b_onset.json
  b_pump.py b3 [cell ...]   run_B, cell_W, law_G_closed                                                                                                                     b_B3_<cell>.json
Rates per ps of the size of the wave.  Three ways: matrix (b_card.matrix), phasors of a small wave followed period by period (b_card.follow), phasors of a run from rest with a start wave of 0.002."""
import json
import math
import os
import sys
import time

import numpy as np

import b_card as C
import card3
import cell3 as M
import pump3
from arms3 import V
from cell3 import HERE, PS, TC

B2 = V["stage_B"]["B2_part_V"]; LEN5, STACK5 = (109.967, 68.936, 109.967), (2.0, 2.0, 2.0); WIDTH = 0.01; CEIL = 0.429
cx = lambda z: [[None if not np.isfinite(x) else float(x) for x in np.asarray(f(z)).ravel()] for f in (np.real, np.imag)]
num = lambda x: float(x) if x is not None and np.isfinite(x) else None


def part5(N=None, edge=10.0):
    return M.Cell("quarter", LEN5, STACK5, N=N, edge=edge or 1e-4)


def row5(p, R=0.0, end="density", tau="85"):
    return dict(form="P", fast=[dict(electrode="S1", THz=2, a=p), dict(electrode="S2", THz=2, a=-p)] if p else [], tau=M.TAU[tau], R=float(R), end=end)


def from_rest(job, wave=0.002, periods=79, width=0.0, odd=False):
    """run from rest with the start wave: phasor per carrier period (rows, periods), largest speed and lowest density per carrier period, step of a loss"""
    c = job.cell; s = job.start(0); s[:, 0] += wave * np.sin(math.pi / 2 * c.x / c.L); eng = C.Engine(job, None, width); st = eng.dev(s); Z, U, H = [], [], []; dead = np.zeros(job.B)
    with np.errstate(all="ignore"):
        for k in range(periods):
            r = eng.go(st, 2 * job.npp * k, 2 * job.npp); y = 0.5 * (r["y"][..., 0] - r["y"][..., 1]) if odd else r["y"][..., 0]; Z.append(C.phasor(r["t"], y)); U.append(r["umax"]); H.append(r["hmin"]); dead = np.where((dead == 0) & (r["dead"] > 0), r["dead"], dead)
    return np.array(Z).T, np.array(U).T, np.array(H).T, dead


def known():
    out = []; ps = np.round(np.arange(0.138, 0.1501, 0.001), 4); mid = (np.arange(79) + 0.5) * TC; use = np.nonzero((mid > 200) & (mid < 315))[0]; a, b = use[0], use[-1] + 1
    want = {("both", 99): 0.1458, ("both", 159): 0.1463, ("pressure", 99): 0.1457, ("pressure", 159): 0.1463, ("density", 99): 0.1416, ("density", 159): 0.1425}
    for N, npp in ((80, 400), (99, 750), (159, 1200)):
        c = part5(N, 0.0); rows = [row5(p, 0, e) for e in ("both", "pressure", "density") for p in ps]; t = time.time(); job = C.steady(c, rows, "M", npp, ramp=1e-9); Z, U, H, dead = from_rest(job); sl = [C.slope(z, a, b) for z in Z]
        for i, e in enumerate(("both", "pressure", "density")):
            g = np.array(sl[i * len(ps):(i + 1) * len(ps)]); u = U[i * len(ps):(i + 1) * len(ps)].max(1); k = [j for j in range(len(ps) - 1) if g[j] < 0 <= g[j + 1]]; on = [float(ps[j] - g[j] * (ps[j + 1] - ps[j]) / (g[j + 1] - g[j])) for j in k]; uo = [float(np.interp(o, ps, u)) for o in on]
            out.append(dict(form=e, cells=N, npp=npp, p=ps.tolist(), rate_per_ps=g.tolist(), umax=u.tolist(), onset=on, umax_at_onset=uo, part_V_package=want.get((e, N)), periods=[int(a), int(b - 1)], Z=[cx(z) for z in Z[i * len(ps):(i + 1) * len(ps)]]))
            print("known | %-8s | %3d cells, %4d steps | onset %s | speed there %s | Part V's package %s | %.0f s" % (e, N, npp, " ".join("%.4f" % o for o in on), " ".join("%.4f" % x for x in uo), want.get((e, N)), time.time() - t), flush=True)
    json.dump(dict(what="known onset, Part V's protocol, law M, R = 0, sharp edge of K", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_known.json"), "w", encoding="utf-8"), indent=None, allow_nan=False)


def analyse(job, width, odd=False, periods=40, wave=0.002, runs=79):
    """everything about the rows of a job with a steady pump: the pumped state without a 1-THz wave, the matrix and its rates, the small wave followed period by period (sine start; start from the matrix's wave), a run from rest"""
    P = C.pumped(job, width, "odd" if odd else None); ok = np.nonzero(~P["lost"] & (P["residual"] < 1e-6))[0]; out = [dict(lost_state=bool(P["lost"][i]), residual=num(P["residual"][i]), umax=num(P["umax"][i]), density_min=num(P["hmin"][i]), umax_first_ten_periods=num(P["umax_start"][i]), lost_from_rest=bool(P["lost_from_rest"][i])) for i in range(job.B)]
    if len(ok):
        sub = C.pick(job, ok); S = P["S"][ok]; A, E = C.matrix(sub, S, P["n0"], width, "odd" if odd else None); F = E.reshape(len(E), -1); d0 = np.zeros_like(S)
        for k, (i, a) in enumerate(zip(ok, A)):
            z, v = np.linalg.eig(a); o = np.argsort(-np.abs(z)); z, v = z[o], v[:, o]; fr = np.abs(np.angle(z)) / math.pi; rt = np.log(np.maximum(np.abs(z), 1e-300)) / M.TP / PS; w = np.nonzero(fr > 0.5)[0][0]
            out[i].update(rate_matrix=float(rt[w]), frequency_THz=float(fr[w]), in_step_with_the_pump=bool(abs(z[w].imag) < 1e-9), rates=[[float(x), float(y)] for x, y in zip(rt[:8], fr[:8])], place_of_the_wave=int(w)); x = (np.real(v[:, w] / v[np.argmax(np.abs(v[:, w])), w]) @ F).reshape(S[k].shape); d0[k] = x / np.sqrt((x ** 2).mean())
        Z1, L1 = C.follow(sub, S, P["n0"], periods, width, odd=odd); Z2, L2 = follow_from(sub, S, d0, P["n0"], periods, width, odd)
        for k, i in enumerate(ok):
            out[i].update(Z_sine_start=cx(Z1[k]), Z_wave_start=cx(Z2[k]), size_sine_start=L1[k].tolist(), size_wave_start=L2[k].tolist())
    if runs:
        Z, U, H, dead = from_rest(job, wave, runs, 0.0, odd)
        for i in range(job.B):
            out[i].update(run_from_rest=dict(start_wave=wave, periods=runs, Z=cx(Z[i]), umax_per_period=[num(x) for x in U[i]], umax=num(np.nanmax(U[i])), density_min=num(np.nanmin(H[i])), lost=bool(dead[i] > 0), lost_at=num((dead[i] - 1) * job.dt) if dead[i] else None))
    return out


def follow_from(job, S, d, n0, periods, width, odd):
    """b_card.follow with a start of all three numbers per node: d (rows, 3, NN)"""
    c = job.cell; B = len(S); eng = C.Engine(job, np.repeat(np.arange(B), 2), width); eps = 1e-6; d = d.copy(); lf = np.zeros(B); Z, L = [], []
    with np.errstate(all="ignore"):
        for k in range(periods):
            f = np.sqrt((d ** 2).reshape(B, -1).mean(1)); lf = lf + np.log(f); d = d / f[:, None, None]; L.append(lf.copy()); r = eng.go(np.stack([S + eps * d, S - eps * d], 1).reshape(2 * B, 3, c.NN), n0, 2 * job.npp); st = r["state"].cpu().numpy().reshape(B, 2, 3, c.NN)
            d = (st[:, 0] - st[:, 1]) / (2 * eps); y = r["y"].reshape(len(r["t"]), B, 2, 3); y = (y[:, :, 0] - y[:, :, 1]) / (2 * eps); y = 0.5 * (y[..., 0] - y[..., 1]) if odd else y[..., 0]; Z.append(C.phasor(r["t"], y) * np.exp(lf))
    return np.array(Z).T, np.array(L).T


def slope_of(Zpair, a, b):
    """rate per ps from stored phasors [re, im] of the periods a ... b - 1; None if a phasor is missing or zero"""
    z = np.array([np.nan if x is None else x for x in Zpair[0]], float) + 1j * np.array([np.nan if x is None else x for x in Zpair[1]], float)
    return C.slope(z, a, b) if np.isfinite(z[a:b]).all() and (np.abs(z[a:b]) > 0).all() else None


def b2():
    out = []; P = [0.0] + [float(x) for x in B2["p"]]; c = part5(None); npp = pump3.steps_for(c); print("Part V's cell: %d cells, %d steps per half period, largest / smallest K at rest %.3f / %.3f" % (c.N, npp, c.K(np.ones(c.NN)).max(), c.K(np.ones(c.NN)).min()), flush=True)
    for law in "MG":
        rows = [dict(tau="85", R=float(R), end=e, p=p) for e in ("density", "both") for R in B2["R_ohm_um"] for p in P] + [dict(tau="40", R=0.0, end=e, p=p) for e in ("density", "both") for p in P]; t = time.time()
        job = C.steady(c, [row5(**r) for r in rows], law, npp); a = analyse(job, WIDTH)
        for r, x in zip(rows, a):
            e = dict(law=law, friction_ps=0.85 if r["tau"] == "85" else 0.40, R_ohm_um=r["R"], source_end=r["end"], p=r["p"], cells=c.N, npp=npp, k_edge_nm=10, width_of_the_change_at_the_source=WIDTH, **x); out.append(e)
            f = lambda v: "   -   " if v is None else "%+.4f" % v
            print("%s %.2f R %5.1f %-7s p %.2f | %s | matrix %s at %s THz | phasors: sine %s, wave %s | speed %s density %s | from rest: speed %s%s" % (law, e["friction_ps"], r["R"], r["end"], r["p"], "LOST" if x["lost_state"] else "res %.0e" % x["residual"], f(x.get("rate_matrix")), "%.3f" % x["frequency_THz"] if "frequency_THz" in x else "-", f(slope_of(x["Z_sine_start"], 20, 40) if "Z_sine_start" in x else None), f(slope_of(x["Z_wave_start"], 0, 6) if "Z_wave_start" in x else None),
                  "%.4f" % x["umax"] if x["umax"] is not None else "-", "%.3f" % x["density_min"] if x["density_min"] is not None else "-", "%.4f" % x["run_from_rest"]["umax"] if x["run_from_rest"]["umax"] is not None else "-", ", LOST at %.1f" % x["run_from_rest"]["lost_at"] if x["run_from_rest"]["lost"] else ""), flush=True)
        print("law %s: %d rows, %.0f s" % (law, len(rows), time.time() - t), flush=True)
        json.dump(dict(what="B2, Part V's pumped cell", cell=dict(lengths_nm=LEN5, stack_nm=STACK5, cells=c.N, npp=npp, k_edge_nm=10), carrier_period_ps=TC * PS, first_step_of_the_followed_waves="a multiple of the carrier period", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_B2.json"), "w", encoding="utf-8"), allow_nan=False)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what in ("known", "b2"):
        dict(known=known, b2=b2)[what]()
    else:
        sys.exit(__doc__)
