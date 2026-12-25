# -*- coding: utf-8 -*-
"""Is the linear noise of own_model2.py right, and is the noise of the rows small enough for it?  The recount's own program forward in time, with random numbers (no adjoint).
Every random row runs twice with the same random numbers: at the plan's strength for a cell 0.686 um wide, and at a tenth of that strength (there the response is linear).
    own_direct.py <job of own_model2.py> [random rows per bit, default 128] [coarse, default 2]     -> own_direct_<job>.json"""
import json, math, os, sys, time
import numpy as np
import torch
import own_model2 as M
from second_reading import READ_ENDS, HERE

job = sys.argv[1]; R = int(sys.argv[2]) if len(sys.argv) > 2 else 128; coarse = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0; base = M.JOBS[job]; tic = time.time(); torch.set_grad_enabled(False); D = torch.float64
kind, lengths, law, two = M.rows_of(job, [base[3]]); c2 = M.Cell(kind, lengths, law, two, coarse, 15.0); X2 = c2.start(); print("%s: %d cells, %d steps per period, steady state found, %.0f s" % (job, c2.n, c2.steps, time.time() - tic), flush=True)
idx = [0] * (2 * R) + [1] * (2 * R) + [0, 1]; c = M.Cell(kind, lengths, law, [two[i] for i in idx], coarse, 15.0); X = tuple(x[idx].clone() for x in X2); amp = torch.tensor(([1.0] * R + [0.1] * R) * 2 + [0.0, 0.0], dtype=D)[:, None] / math.sqrt(0.686)
sm = c.smooth; c.smooth = lambda z: z; contact = float(c.G.abs().max()) > 0; gen = torch.Generator().manual_seed(20261224 + sum(map(ord, job))); z0 = torch.zeros(2, c.n + 1, dtype=D)


def field(k, on=True):
    if not on: return torch.zeros(1, 1, dtype=D)
    r = sm(torch.randn(2 * R, k, generator=gen, dtype=D)); return torch.cat([r[:R], r[:R], r[R:], r[R:], z0[:, :r.shape[1]]]) * amp


ends = [e for e in READ_ENDS if e <= base[4] + 1e-9]; end = ends[-1]; N = int(round(end / c.dt)); off = end - N * c.dt; ts = lambda i: off + i * c.dt; first = N - c.steps - int(round((end - ends[0]) / c.dt)); v = []
for i in range(N):
    if i >= first: v.append(c.volt(X, ts(i)))
    X = c.advance(ts(i), X, (field(c.lanes[0]), field(c.lanes[1]), field(c.lanes[1], contact)))
v = torch.stack(v).numpy(); out = dict(job=job, random_rows_per_bit=R, cells=c.n, steps_per_period=c.steps, reads=[])
for e in ends:
    i1 = N - int(round((end - e) / c.dt)); i0 = i1 - c.steps; t = np.array([ts(i) for i in range(i0, i1)]); W = 2j / c.steps * np.exp(-1j * M.W0 * t); Zv = np.tensordot(W, v[i0 - first:i1 - first], 1); a = (W @ np.array([M.envelope(x) * math.sin(M.W0 * x) for x in t])) * c.clock.numpy() * c.Aw
    r = c.mw / c.hw; den = c.mw * c.Kw + r * c.nus; y = (Zv - r * c.nus * a) / den; y = 0.5 * (y[:, 0] - y[:, 1]) if kind == "mirror" else y[:, 0]
    for b in (0, 1):
        f = y[4 * R + b]; p = 2 * R * b; one, small = y[p:p + R] - f, 10 * (y[p + R:p + 2 * R] - f); ok = np.isfinite(one) & np.isfinite(small); gone = int((~np.isfinite(one)).sum()), int((~np.isfinite(small)).sum()); one, small = one[ok], small[ok]; q = lambda z: math.sqrt((abs(z) ** 2).mean() / 2); cov = lambda z: (np.stack([z.real, z.imag]) @ np.stack([z.real, z.imag]).T / z.size).tolist(); w = lambda z: "%.5f, %.5f" % tuple(np.sqrt(np.linalg.eigvalsh(cov(z))))
        out["reads"].append(dict(read_end=e, bit=b, y_free=[f.real, f.imag], full=q(one), tenth=q(small), cov_full=cov(one), cov_tenth=cov(small), rows_lost_full=gone[0], rows_lost_tenth=gone[1], difference=q(one - small), mean_full=[one.real.mean(), one.imag.mean()])); print("  rows lost %d and %d of %d;" % (*gone, R) + " read end %.3f bit %d: |y| %.4f | per quadrature, 0.686 um: plan's strength %.5f (directions %s), a tenth of it, times ten %.5f (%s), chance error %.1f %%; the two differ row by row by %.5f; mean shift %.5f" % (e, b, abs(f), q(one), w(one), q(small), w(small), 50 / math.sqrt(R), q(one - small), abs(one.mean())), flush=True)
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "own_direct_%s%s.json" % (job, "" if coarse == 2 else "_coarse%g" % coarse)), "w", encoding="utf-8"), indent=1); print("%s  %.0f s" % (out["written"], time.time() - tic))
