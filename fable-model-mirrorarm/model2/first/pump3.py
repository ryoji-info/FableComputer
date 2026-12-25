# -*- coding: utf-8 -*-
"""Tools for stage B: time step for a stack, growth rate of small waves in a pumped cell (two ways), gain of one slot.  Written 24 December 2026 (stage A) on card3.py; only through common\\with_gpu.py.

steps_for(cell, hmax, umax)      steps per half carrier period (a multiple of 400) so that (wave speed + flow) dt/dx stays below 0.8 at the density hmax and the flow umax
floquet(cell, row, law, ...)     THE EXACT WAY.  The cell runs under its steady pump until it repeats itself; then every number of its state is changed by + and - eps and all these copies run one carrier period.  The
                                 differences are the matrix that takes a small wave through one period; its eigenvalues z give the rates ln|z|/T_c of all small waves.  No fit.
growth(cell, rows, law, ...)     A SECOND WAY, for a check: every row is run twice from rest, with a small disturbance + and -; half the difference obeys the linear equations about the pumped state.  Its phasors over
                                 successive carrier periods are fitted by a sum of powers (matrix pencil); the largest one that is present gives the rate.
one_slot(cell, rows, law, ...)   answer of one slot from rest to a weak odd input of phase 0 and 90 degrees: 2 x 2 response, singular values

test:  pump3.py       run B's cell on the stack 28/6/50 at the scales 0, 0.9 and 1.0 of its pump under both laws, against the numbers expected for law M in plan2_values.json; and the arm M0 with c220 against the
                      linear program (test T6); writes pump3_test.json"""
import json
import math
import os
import time

import numpy as np

import card3
import cell3 as M
from arms3 import V

HERE = M.HERE


def steps_for(cell, hmax=1.5, umax=0.4, limit=0.8):
    K = max(float((cell.K(np.full(cell.NN, h)) * h).max()) for h in (1.0, hmax)); need = (math.sqrt(K + M.NU0 / M.TEE) + umax) * M.TP / cell.dx / limit
    return 400 * max(1, math.ceil(need / 400 - 1e-9))


def floquet(cell, row, law="M", npp=None, settle=100.0, eps=1e-6, ramp=6.0, parity="odd", top=4):
    """row as for cell3.Job (steady voltages; bits None).  settle: time units before the matrix is taken (rounded to whole carrier periods).  parity (mirrored cell): "odd" (h odd, w even, P odd: the wave that is read),
    "even" or "all"; a quarter cell: always all.  Returns the largest `top` rates per ps, each with the frequency (folded: known up to whole multiples of 1 THz and up to its sign), and how well the state repeats itself."""
    npp = npp or steps_for(cell); f = npp // 400; T = 2 * npp; n0 = T * int(round(settle / M.TC)); r1 = dict(row, bits=None); NN = cell.NN
    J = lambda rows: M.Job(cell, rows, law, nslots=1, npp=npp, dec=2 * f, env="steady", ramp=ramp, reads=[1e9], tend=2.0)
    a = card3.run(J([r1]), nsteps=n0, two=False); b = card3.run(J([r1]), nsteps=T, state=a["state"], n0=n0, two=False); s0 = a["state"][0]; rep = float(np.abs(b["state"][0] - s0).max()); base = dict(npp=npp, repeats_to=rep, umax=float(max(a["umax"][0], b["umax"][0])), umax_settled=float(b["umax"][0]), hmin=float(min(a["hmin"][0], b["hmin"][0])), lost=bool(a["dead"][0] or b["dead"][0]))
    if base["lost"]:
        return base
    E = []
    if cell.mirror and parity != "all":
        c = (NN - 1) // 2; sg = -1.0 if parity == "odd" else 1.0
        for k, s in ((0, sg), (1, -sg), (2, sg)):                          # h and P of one parity, w of the other
            for i in range(0, c + (1 if s > 0 else 0)):
                v = np.zeros((3, NN)); v[k, i] = 1.0; v[k, NN - 1 - i] = s if i != c else 1.0; E.append(v)
    else:
        for k in range(3):
            for i in range(NN):
                v = np.zeros((3, NN)); v[k, i] = 1.0; E.append(v)
    E = np.array([v for v in E if not (cell.mirror and v[1, 0])]); n = len(E); r = card3.run(J([r1] * (2 * n)), nsteps=T, state=np.concatenate([s0 + eps * E, s0 - eps * E]), n0=n0, two=False)
    D = ((r["state"][:n] - r["state"][n:]) / (2 * eps)).reshape(n, -1); A = np.linalg.lstsq(E.reshape(n, -1).T, D.T, rcond=None)[0]; z = np.linalg.eigvals(A); z = z[np.argsort(-np.abs(z))][:top]
    return dict(base, rates_per_ps=[float(math.log(abs(x)) / M.TC / M.PS) for x in z], folded_THz=[float(abs(np.angle(x)) / (2 * math.pi)) for x in z], rate_per_ps=float(math.log(abs(z[0])) / M.TC / M.PS), numbers=n)


def powers(z, keep=6):
    """z (n,) complex: list of (power per step, size at the start), largest power first, of the sum of powers that fits the series"""
    z = np.asarray(z, complex); n = len(z); L = n // 2; H = np.lib.stride_tricks.sliding_window_view(z, L + 1); s = np.linalg.svd(H, full_matrices=False); k = min(keep, int((s[1] > 1e-6 * s[1][0]).sum())); Vh = s[2][:k]
    p = np.linalg.eigvals(np.linalg.pinv(Vh[:, :-1].T) @ Vh[:, 1:].T); a = np.linalg.lstsq(p[None] ** np.arange(n)[:, None], z, rcond=None)[0]
    return sorted(((complex(x), float(abs(y))) for x, y in zip(p, a)), key=lambda v: -abs(v[0]))


def growth(cell, rows, law="M", npp=None, settle=40.0, tend=160.0, eps=1e-5, odd=None, ramp=6.0):
    """rows as for cell3.Job (steady voltages from t = 0 with a raised cosine of `ramp` units; bits None).  odd: read (right - left)/2 of a mirrored cell (default), else the right end.
    Returns one dict per row: rate_per_ps, folded_THz (known up to its sign), umax, hmin (largest of the two runs), lost, late growth from the size of the last phasors"""
    npp = npp or steps_for(cell); odd = cell.mirror if odd is None else odd; reads = np.arange(settle, tend, M.TC); B = len(rows); f = npp // 400
    job = M.Job(cell, [dict(r, bits=None) for r in rows] * 2, law, nslots=1, npp=npp, dec=2 * f, env="steady", ramp=ramp, reads=reads, tend=tend); s = job.start(); shape = np.sin(math.pi / 2 * cell.x / cell.L)
    s[:B, 0] += eps * shape * s[:B, 0]; s[B:, 0] -= eps * shape * s[B:, 0]; r = card3.run(job, state=s); out = []
    y = r["Y"] if odd else r["Yr"]
    for b in range(B):
        lost = bool(r["dead"][b] or r["dead"][b + B]); z = (y[b] - y[b + B]) / 2 / eps; e = dict(umax=float(max(r["umax"][b], r["umax"][b + B])), hmin=float(min(r["hmin"][b], r["hmin"][b + B])), lost=lost, npp=npp)
        if not lost and np.isfinite(z).all():
            two = powers(z); size = lambda x: x[1] * abs(x[0]) ** (len(z) / 2); big = max(size(x) for x in two); p = [x for x in two if size(x) > 1e-2 * big][0][0]; h = len(z) // 2
            e.update(rate_per_ps=math.log(abs(p)) / M.TC / M.PS, folded_THz=float(abs(np.angle(p))) / (2 * math.pi), late_rate_per_ps=float(np.polyfit(reads[h:], np.log(np.abs(z[h:])), 1)[0]) / M.PS, size=[float(abs(z[0])), float(abs(z[-1]))])
        out.append(e)
    return out


def one_slot(cell, rows, law="M", npp=None, a=0.01, read=38.864, electrodes=("SoR", "SoL")):
    """rows: pumped cells (voltages in the window of one slot).  Input: + a on the first electrode, - a on the second, 1 THz, form V, phase 0 and 90 degrees.  Output: odd part of y over the period that ends at `read`.
    The response is taken from the difference to the run without an input."""
    npp = npp or steps_for(cell); f = npp // 400; all_ = []
    for r in rows:
        assert not isinstance(r["fast"], dict)
        for ph in (None, 0.0, 90.0):
            all_.append(dict(r, bits=None, fast=list(r["fast"]) + ([] if ph is None else [dict(electrode=electrodes[0], THz=1, a=a, phase_deg=ph), dict(electrode=electrodes[1], THz=1, a=-a, phase_deg=ph)])))
    q = card3.run(M.Job(cell, all_, law, nslots=1, npp=npp, dec=2 * f)); j = M.TR5.index(read); out = []
    for k in range(len(rows)):
        z = q["Y"][3 * k:3 * k + 3, j, 0]; d = (z[1:] - z[0]) / a; e = dict(umax=float(q["umax"][3 * k:3 * k + 3].max()), hmin=float(q["hmin"][3 * k:3 * k + 3].min()), lost=bool(q["dead"][3 * k:3 * k + 3].any()), npp=npp)
        if not e["lost"]:
            A = np.array([[d[0].real, d[1].real], [d[0].imag, d[1].imag]]); s = np.linalg.svd(A, compute_uv=False); e.update(response=[[float(x.real), float(x.imag)] for x in d], gain_largest=float(s[0]), gain_smallest=float(s[1]))
        out.append(e)
    return out


def pumped(name):
    """cell and row maker of a pumped cell of the plan (plan2_values.json, "pumped_cells"): (Cell, f(scale) -> row, the plan's block)"""
    d = V["pumped_cells"][name]; ln = d["half_lengths_nm"]; c = M.Cell("mirror", (ln["Si"], ln["gap"], ln["So"]), d["stack_nm"])
    return c, lambda s: dict(form="V", lv0=dict(d["levels"]), fast=[dict(v, a=v["a"] * s) for v in d["voltages_at_scale_1"]]), d


if __name__ == "__main__":
    t = time.time(); out = dict(rows=[])
    m = M.Cell("mirror")                                                  # the free odd wave of the arm M0 with c220, kappa 0.45: linear program -0.9177 per ps at 1.0073 THz
    for law in "MG":
        r = dict(cell="M0 with c220, kappa 0.45, no voltage", law=law, floquet=floquet(m, dict(gc=0.7258, lc=220.0, kappa=0.45), law, settle=8.0), linear_program=-0.9177); out["rows"].append(r); print(json.dumps(r), flush=True)
    c, row, d = pumped("run_B"); e = d["expected_law_M"]; sc = d["rate_scales"]; out.update(cells=c.N, npp=steps_for(c)); print("run B's cell: %d cells, %d steps per half period" % (c.N, steps_for(c)))
    for law in "MG":
        g, o = growth(c, [row(s) for s in sc], law), one_slot(c, [row(s) for s in sc], law)
        for s, x, y in zip(sc, g, o):
            k = "%g" % s if s != 1 else "1.0"; r = dict(cell="run_B", law=law, scale=s, floquet=floquet(c, row(s), law), growth=x, one_slot=y, expected_law_M=dict(rate_per_ps=e["rate_per_ps"].get(k), one_slot=e["one_slot_gain_largest"].get(k), speed=e["speed"].get(k))); out["rows"].append(r); print(json.dumps(r), flush=True)
    print("%.0f s" % (time.time() - t)); json.dump(out, open(os.path.join(HERE, "pump3_test.json"), "w"), indent=1)
