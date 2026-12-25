# -*- coding: utf-8 -*-
"""Stage B, part B3: the cell "law_G_loaded" of gain\\cells_law_G.json: a closed mirrored cell with a wire at both ends of the sheet; each wire carries one capacitor X (the next cell's S gate) behind a series resistance R.
Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_B3_law_G_loaded.json, b_load_test.json

Equations at each end (the file's own words, in this code's variables): I = flow of the carriers out of the sheet into the wire;  X dU/dt = I;  phi0 - U = Z I, Z = R / 169.75 ohm um;  phi0 = potential of the sheet at the end
for fluid at rest: law G  v_F^2 (sqrt h - m) + E_s (h - h_s) - V(t),  law M  m K (h - h_s) - V(t)  (zero at rest, so the wire starts at U = 0);  no viscous stress at the end.
In the program: the end node is treated as the source end with both conditions at all times (closeend, form 2).  U is stepped with the trapezoid rule, which turns the wire into a series resistance Z + dt/(2 X) and a known
potential U* = U - dt/(2 X) I_old.  The right end is the mirror image of the left end.  The small term of phi0 that is not linear in h is taken in by three repetitions.  U is kept in the place of the stress of the two end
nodes (which is zero).  Records 2 and 3 (y right, y left) hold U right and U left, so that Y of the readers is the phasor of the odd part of U.

  b_load.py test     closed limit (X = 1e-6) against the closed cell; charge of sheet and wires; twice the cells
  b_load.py rates    growth rates with the right basis (open ends) -> b_load_rates.json; charge of the pumped states of the closed cells -> b_charge.json
  b_load.py run      gains at the scales 0, 0.9, 1.0, 1.05 with the load, laws G and M, inputs 0.002 and 0.01"""
import json
import os
import sys
import time

import numpy as np

import b_card as C
import b_closed as Q
import b_pump as B
import card3
import cell3 as M
from cell3 import HERE

S = card3.SRC
for a, b in (
    ("#ifndef WID_", "#ifndef LOAD\n#define LOAD 0\n#define XW_ 1.0\n#endif\n#ifndef WID_"),
    ("const int wall = (j == NN - 1) || (MIR && j == 0), src = (!MIR && j == 0), last = (j == NN - 1);", "const int wall = !LOAD && ((j == NN - 1) || (MIR && j == 0)), src = LOAD ? (j == 0 || j == NN - 1) : (!MIR && j == 0), last = (j == NN - 1);\n  const int nb = j == 0 ? 1 : NN - 2; const double sn = j == 0 ? 1.0 : -1.0, rX = LOAD ? 0.5 * DT_ / XW_ : 0.0, Zt = Zs + rX; double Uw = 0, Us = 0;"),
    ("double h = st[0], w = st[NN], P = st[2 * NN];", "double h = st[0], w = st[NN], P = st[2 * NN]; if (LOAD && src) { Uw = P; P = 0; }"),
    ("if (last) { y[0] = e - im * P; y[2] = e / mK; } if (j == 0) { y[1] = e - im * P; y[3] = e / mK; }", "if (last) { y[0] = e - im * P; y[2] = LOAD ? Uw : e / mK; } if (j == 0) { y[1] = e - im * P; y[3] = LOAD ? Uw : e / mK; }"),
    ("const double e = aq[1] - q, f = aA[1] - A, g = aC[1] - C, l = au[1] - u;", "const double e = sn * (aq[nb] - q), f = sn * (aA[nb] - A), g = sn * (aC[nb] - C), l = sn * (au[nb] - u);"),
    ("const double H0 = src ? hs + (V + vn) / mK : 0.0;", "if (LOAD && src) Us = Uw - rX * sn * q;\n    const double H0 = src ? hs + (V + vn + Us) / mK : 0.0;"),
    ("closeend(hp, qp, Pp, H0, K, m, Es, Zs, J, press, &hst, &qn, &Pst);", "if (LOAD) { double Hn = H0; for (int k = 0; k < 4; k++) { closeend(hp, sn * qp, Pp, Hn, K, m, Es, Zt, 0.0, 2, &hst, &qn, &Pst); Hn = H0 - (LAWG ? VF2_ * (sqrt(hst) - m) - 0.5 * VF2_ * im * (hst - hs) : 0.0) / mK; } qn *= sn; } else closeend(hp, qp, Pp, H0, K, m, Es, Zs, J, press, &hst, &qn, &Pst);"),
    ("const double e = bq[1] - qs, f = bA[1] - As, d = bC[1] - Cs, l = bu[1] - us;", "const double e = sn * (bq[nb] - qs), f = sn * (bA[nb] - As), d = sn * (bC[nb] - Cs), l = sn * (bu[nb] - us);"),
    ("closeend(hp, qp, Pp, H0, K, m, Es, Zs, J, press, &hn, &qn, &Pn);", "if (LOAD) { double Hn = H0; for (int k = 0; k < 4; k++) { closeend(hp, sn * qp, Pp, Hn, K, m, Es, Zt, 0.0, 2, &hn, &qn, &Pn); Hn = H0 - (LAWG ? VF2_ * (sqrt(hn) - m) - 0.5 * VF2_ * im * (hn - hs) : 0.0) / mK; } Uw = Us - rX * qn; qn *= sn; } else closeend(hp, qp, Pp, H0, K, m, Es, Zs, J, press, &hn, &qn, &Pn);"),
    ("st[0] = h; st[NN] = w; st[2 * NN] = P;", "st[0] = h; st[NN] = w; st[2 * NN] = (LOAD && src) ? Uw : P;"),
):
    S = C._swap(S, a, b)
card3.SRC = S
_defines = card3.defines


def defines(job, nrec):
    d = _defines(job, nrec); X = getattr(job, "X", None)
    if X is not None:
        d.update(LOAD=1, XW_=repr(float(X)))
    return d


card3.defines = defines
BLOCK = Q.block("law_G_loaded"); X0 = float(BLOCK["load"]["capacitance_in_model_units_X"]); R0 = float(BLOCK["load"]["series_resistance_ohm_um"])


def load(job, X=X0, R=R0):
    """gives the job of a mirrored cell the wires: capacitor X, series resistance R (ohm um)"""
    job.X = float(X); job.R = np.full(job.B, float(R)); return job


_basis = C.basis


def basis_open(cell, parity=None):
    """b_card.basis with the flow at the two ends (they are open to the wires).  The first run of this file (06:11 to 06:14, log b_checks2.log) used the closed cell's basis, which leaves that flow out: its Newton steps stopped at a
    residual of 1e-2 and it broke off at law M, scale 1.0; its matrix rates are not used"""
    NN, E = cell.NN, []; c = (NN - 1) // 2; sg = -1.0 if parity == "odd" else 1.0
    for k, s in ((0, sg), (1, -sg), (2, sg)):
        for i in range(0, c + (1 if s > 0 else 0)):
            v = np.zeros((3, NN)); v[k, i] = 1.0; v[k, NN - 1 - i] = s if i != c else 1.0; E.append(v)
    return np.array(E)


def charge(job, S, X):
    """charge of the sheet and of the two wires above that of the rest state, over the charge of the sheet at rest"""
    c = job.cell; w = np.full(c.NN, c.dx); w[0] = w[-1] = c.dx / 2; h0 = job.start(0)[:, 0]; return ((S[:, 0] - h0) @ w + (X or 0) * (S[:, 2, 0] + S[:, 2, -1])) / (h0 @ w)


def pumped_open(job, X, mean_steps=80, newton=8):
    """C.pumped for a cell with wires at its ends: the Newton steps keep the charge of sheet and wires together at that of the rest state (without this they went, under law M, to a state with 70 to 80 % more charge: run of 06:20 to 06:23)"""
    npp = job.npp; n0 = 2 * npp * int(np.ceil(job.ramp / M.TC)); eng = C.Engine(job, None, 0.0, records=False); s = eng.go(job.start(0), 0, n0)["state"].cpu().numpy(); half = lambda s: eng.go(s.copy(), n0, npp)["state"].cpu().numpy(); hist = []
    c = job.cell; w = np.full(c.NN, c.dx); w[0] = w[-1] = c.dx / 2; E = basis_open(c, "even"); F = E.reshape(len(E), -1); lsq = np.linalg.pinv(F.T); q = E[:, 0] @ w + X * (E[:, 2, 0] + E[:, 2, -1]); h0 = job.start(0)[:, 0] @ w; old, C.basis = C.basis, basis_open
    try:
        with np.errstate(all="ignore"):
            for i in range(mean_steps):
                s = 0.5 * (s + half(s))
            first = charge(job, s, X)
            for i in range(newton + 1):
                r = half(s) - s; res = np.abs(r).reshape(len(s), -1).max(1); hist.append(res); ok = np.nonzero(np.isfinite(res))[0]
                if i == newton or not len(ok):
                    break
                A, _ = C.matrix_of(job, s, ok, n0, 0.0, "even")
                for k, a in zip(ok, A):
                    if np.isfinite(a).all():
                        more = charge(job, s, X)[k] * h0[k]; B1 = np.vstack([np.eye(len(a)) - a, 10 * q[None]]); y = np.append(lsq @ r[k].reshape(-1), -10 * more); s[k] = s[k] + (np.linalg.lstsq(B1, y, rcond=1e-12)[0] @ F).reshape(s[k].shape)
            u = eng.go(s.copy(), n0, 2 * npp)
    finally:
        C.basis = old
    return dict(S=s, n0=n0, residual=res, umax=u["umax"], hmin=u["hmin"], lost=~np.isfinite(res) | (u["dead"] > 0), residuals=np.array(hist), charge_before_the_newton_steps=first)


def rates2(scales=(0, 0.9, 1.0, 1.05), periods=60):
    """the growth rates of the loaded cell with the right basis; and the charge of the pumped states of all closed cells"""
    c, row, d, npp = Q.build("law_G_loaded"); res = []
    for law in "GM":
        C.basis = basis_open; job = load(C.steady(c, [row(s) for s in scales], law, npp)); P = pumped_open(job, X0); A, E = C.matrix(job, P["S"], P["n0"], 0.0, "odd"); Z, _ = C.follow(job, P["S"], P["n0"], periods, odd=True); ch = charge(job, P["S"], X0)
        for s, x, z, u, h, r, q in zip(scales, A, Z, P["umax"], P["hmin"], P["residual"], ch):
            if not np.isfinite(x).all() or not np.isfinite(z).all():
                res.append(dict(law=law, scale=s, rate_per_ps=None, frequency_THz=None, umax=B.num(u), density_min=B.num(h), residual=B.num(r), lost=True)); print("law %s, with the load, scale %.2f: no pumped state found (lost)" % (law, s), flush=True); continue
            w = C.rates(x, 8); v = C.wave_rate(w); res.append(dict(law=law, scale=s, rate_per_ps=v[0], frequency_THz=v[1], rates=w, umax=float(u), density_min=float(h), residual=float(r), charge_change=float(q), charge_change_before_the_newton_steps=float(P["charge_before_the_newton_steps"][scales.index(s)]), Z_sine_start=B.cx(z), slope_periods_20_to_39=C.slope(z, 20, 40), slope_periods_40_to_59=C.slope(z, 40, 60)))
            print("law %s, with the load, scale %.2f: least damped odd wave %+.4f per ps at %.3f THz; all: %s; phasors, periods 20 to 39 %+.4f, 40 to 59 %+.4f; speed %.4f, density %.3f, residual %.0e, charge %+.1e" % (law, s, v[0], v[1], " ".join("%.3f(%.3f)" % y for y in w[:5]), res[-1]["slope_periods_20_to_39"], res[-1]["slope_periods_40_to_59"], u, h, r, q), flush=True)
        C.basis = _basis
    json.dump(dict(cell="law_G_loaded", cells=c.N, npp=npp, X=X0, R_ohm_um=R0, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=res), open(os.path.join(HERE, "b_load_rates.json"), "w", encoding="utf-8"), allow_nan=False)
    out = []
    for name in ("run_B", "cell_W", "law_G_closed"):
        c, row, d, npp = Q.build(name)
        for law in "MG":
            sc = [s for s in d["rate_scales"] if s]; job = C.steady(c, [row(s) for s in sc], law, npp); P = C.pumped(job, 0.0, "odd"); eng = C.Engine(job, None, 0.0, records=False); long = eng.go(job.start(0), 0, 160 * npp)["state"].cpu().numpy(); half = eng.go(long.copy(), 160 * npp, npp)["state"].cpu().numpy(); e = dict(cell=name, law=law, scales=sc, charge_of_the_pumped_state=charge(job, P["S"], 0).tolist(), residual=P["residual"].tolist(), charge_after_a_run_from_rest_of_80_periods=charge(job, long, 0).tolist(), umax=P["umax"].tolist(), distance_of_the_two_states=np.abs(long - P["S"]).reshape(len(sc), -1).max(1).tolist(), change_of_the_run_in_half_a_period=np.abs(half - long).reshape(len(sc), -1).max(1).tolist()); out.append(e)
            print("%s law %s: " % (name, law) + "; ".join("scale %.2f charge of the pumped state %+.1e, of a run of 80 periods %+.1e, largest difference of the two states %.1e, run's own change %.1e, residual %.0e" % v for v in zip(sc, e["charge_of_the_pumped_state"], e["charge_after_a_run_from_rest_of_80_periods"], e["distance_of_the_two_states"], e["change_of_the_run_in_half_a_period"], e["residual"])), flush=True)
    json.dump(out, open(os.path.join(HERE, "b_charge.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)


def factor(c):
    """(1 - t_S)/K_S(1): turns a potential into the shift that this voltage gives on an S gate"""
    return (1 - c.tS) / c.KS1


def slots(c, row, scales, law, npp, a, X=X0, R=R0, both=None):
    rows = []; f = npp // 400
    for s in scales:
        for ph in (None, 0.0, 90.0):
            r = row(s); rows.append(dict(r, fast=list(r["fast"]) + ([] if ph is None else [dict(electrode="SoR", THz=1, a=a, phase_deg=ph), dict(electrode="SoL", THz=1, a=-a, phase_deg=ph)])))
    reads = M.TSET + Q.READ + (np.arange(14) - Q.KREAD) * M.TC; job = M.Job(c, rows, law, nslots=1, npp=npp, dec=2 * f, env="slots", reads=reads, tend=M.TSET + 58.0); job = load(job, X, R) if X is not None else job; q = card3.run(job, chunk=2 * npp); out = []; g = factor(c) if X is not None else 1.0
    if both is not None:
        s = q["state"]; w = np.full(c.NN, c.dx); w[0] = w[-1] = c.dx / 2; h0 = job.start(0)[:, 0]; both.append(dict(charge_of_the_sheet=((s[:, 0] - h0) @ w).tolist(), charge_of_the_wires=((s[:, 2, 0] + s[:, 2, -1]) * (X or 0)).tolist(), charge_moved=(np.abs(s[:, 0] - h0) @ w).tolist()))
    for i, s in enumerate(scales):
        k = slice(3 * i, 3 * i + 3); Y = q["Y"][k] * g; d = (Y[1:, Q.KREAD] - Y[0, Q.KREAD]) / a; ok = bool(np.isfinite(d).all()); sv = np.linalg.svd(np.array([[d[0].real, d[1].real], [d[0].imag, d[1].imag]]), compute_uv=False) if ok else (None, None)
        out.append(dict(scale=float(s), input_a=a, rows=["no input", "phase 0", "phase 90"], read_ends_after_the_start_of_the_slot=(reads - M.TSET).tolist(), read_index=Q.KREAD, Y=[B.cx(y) for y in Y], response=[[float(x.real), float(x.imag)] for x in d] if ok else None, gain_largest=B.num(sv[0]), gain_smallest=B.num(sv[1]), umax=float(q["umax"][k].max()), density_min=float(q["hmin"][k].min()), lost=bool(q["dead"][k].any())))
    return out


def show(lab, L):
    for s in L:
        print("%-46s scale %.2f input %.3f: gain %s, %s; speed %.4f, density %.3f%s" % (lab, s["scale"], s["input_a"], "-" if s["gain_largest"] is None else "%.3f" % s["gain_largest"], "-" if s["gain_smallest"] is None else "%.3f" % s["gain_smallest"], s["umax"], s["density_min"], " LOST" if s["lost"] else ""), flush=True)


def test():
    c, row, d, npp = Q.build("law_G_loaded"); out = dict(cells=c.N, npp=npp, factor=factor(c)); print("cell law_G_loaded: %d cells, %d steps; (1 - t_S)/K_S(1) = %.4f (file: 1.1979)" % (c.N, npp, factor(c)))
    a = Q.slots(c, row, (0, 1.0), "G", npp, 0.002); show("closed ends, output y", a); out["closed"] = [[x["gain_largest"], x["gain_smallest"], x["umax"]] for x in a]
    # closed limit: a wire with nearly no capacity takes the potential of the wall; phi0 = mK y + small term, so gain on U / factor / mK = gain on y
    e = slots(c, row, (0, 1.0), "G", npp, 0.002, X=1e-6, R=0.0); mK = float(c.KS1 / c.KS1 * np.sqrt(1.0) * 1.0); hs = 1.0 + float(sum(c.W[k][-1] * v for k, v in d["levels"].items())); mKw = float(np.sqrt(hs) * c.K(np.full(c.NN, hs))[-1])
    for x in e:
        x["gain_largest"], x["gain_smallest"] = x["gain_largest"] / factor(c) / mKw, x["gain_smallest"] / factor(c) / mKw
    show("X = 1e-6, U over m K of the wall", e); out["closed_limit"] = [[x["gain_largest"], x["gain_smallest"], x["umax"]] for x in e]
    both = []; x = slots(c, row, (0, 1.0), "G", npp, 0.01, both=both); show("with the load", x); out["charge"] = both[0]; print("charge of the sheet, of the wires, moved:", [["%.2e" % v for v in both[0][k]] for k in both[0]])
    c2, row2, _, npp2 = Q.build("law_G_loaded", 2); y = slots(c2, row2, (0, 1.0), "G", npp2, 0.002); show("with the load, twice the cells", y); out["twice"] = [[v["gain_largest"], v["gain_smallest"], v["umax"]] for v in y]; json.dump(out, open(os.path.join(HERE, "b_load_test.json"), "w"), indent=1)


def run():
    c, row, d, npp = Q.build("law_G_loaded"); print("expected (lane D):", json.dumps(d["law_G"])[:700]); res = []
    for law in "GM":
        L = slots(c, row, d["slot_scales"], law, npp, 0.002); show("law %s, with the load" % law, L); L2 = slots(c, row, d["slot_scales"], law, npp, 0.01); show("law %s, with the load" % law, L2); N = Q.slots(c, row, (0, 1.0), law, npp, 0.002); show("law %s, closed ends (y)" % law, N)
        res.append(dict(law=law, one_slot_with_load=L, one_slot_with_load_input_0_01=L2, one_slot_closed_ends=N))
    json.dump(dict(cell="law_G_loaded", cells=c.N, npp=npp, k_edge_nm=10, factor=factor(c), X=X0, R_ohm_um=R0, plan={k: v for k, v in d.items() if k != "law_G"}, expected=d["law_G"], time=time.strftime("%Y-%m-%d %H:%M:%S"), laws_with_load=res), open(os.path.join(HERE, "b_B3_law_G_loaded_with_load.json"), "w", encoding="utf-8"), allow_nan=False)


if __name__ == "__main__":
    t = time.time(); dict(test=test, run=run, rates=rates2)[sys.argv[1]](); print("%.0f s" % (time.time() - t))
