# -*- coding: utf-8 -*-
"""Decides whether the backward calculation of own_model2.py is right for one state (made for P6N-G, bit 0, where it lies 8 % above the forward runs): the effect of every single random number on the read
(backward, kept step by step) times the random numbers themselves must give the deviation of every single row that runs forward with these numbers.  No statistics are needed for that.
Two forms of the switch at the source end: hard (the forward partner is the row whose switch follows the flow without noise, 'frozen') and smooth, width 0.01.
    own_row_by_row.py <job> <bit> [random rows, default 64]     -> own_row_by_row_<job>_bit<b>.json"""
import json, math, os, sys, time
import numpy as np
import torch
import own_model2 as M

job, bit = sys.argv[1], int(sys.argv[2]); R = int(sys.argv[3]) if len(sys.argv) > 3 else 64; base = M.JOBS[job]; tic = time.time(); D = torch.float64; STR = 0.1; MEM = 5; T = M.T
kind, lengths, law, two = M.rows_of(job, [base[3]]); one = [two[bit]]; end = base[4]


class Switch:
    """in the place of own_model2's number `soft`; smooth: the rows switched within 0.01; frozen: rows that take the flow of row `lead`"""
    def __init__(self, smooth, frozen=None, lead=0): self.s, self.f, self.lead = smooth, frozen, lead

    def __bool__(self): return True

    def __rtruediv__(self, x):
        y = torch.where(self.s, x / 0.01, x * 1e12); return y if self.f is None else torch.where(self.f, (x[self.lead] * 1e12).expand_as(x), y)


# ---- backward, rows 0 (hard) and 1 (smooth), each twice: for the real and for the imaginary part of the read
c = M.Cell(kind, lengths, law, one * 2, 2.0, 15.0); N = int(round(end / c.dt)); off = end - N * c.dt; ts = lambda i: off + i * c.dt; N1 = N - c.steps; first = N - MEM * c.steps; t = np.array([ts(i) for i in range(N1, N)]); W = 2j / c.steps * np.exp(-1j * M.W0 * t); den = c.mw * c.Kw + c.mw / c.hw * c.nus; keep = {}
c.soft = Switch(torch.tensor([False, True]))
with torch.no_grad():
    X = c.start()
    for i in range(N):
        if i >= first: keep[i] = X
        X = c.advance(ts(i), X)
print("noise-free run, %.0f s" % (time.time() - tic), flush=True); d2 = lambda x: torch.cat([x, x])
for k, x in list(vars(c).items()):
    if isinstance(x, torch.Tensor) and x.dim() == 2 and x.shape[0] == 2: setattr(c, k, d2(x))
c.Kw = np.concatenate([c.Kw, c.Kw]); c.soft = Switch(torch.tensor([False, True, False, True])); lam = tuple(torch.zeros(4, x.shape[1], dtype=D) for x in X); g = [np.zeros((N - first, 4, c.lanes[j]), np.float64) for j in (0, 1)]; cw = 1 / den[:, 0]
for i in range(N - 1, first - 1, -1):
    Xi = tuple(d2(x).requires_grad_(True) for x in keep.pop(i)); z = tuple(torch.zeros(4, k, dtype=D, requires_grad=True) for k in (c.lanes[0], c.lanes[1], c.lanes[1])); Y = c.advance(ts(i), Xi, z); f = sum((l * y).sum() for l, y in zip(lam, Y))
    if i >= N1:
        q = np.stack([W[i - N1] * cw, 0 * cw], 1); f = f + (T(np.concatenate([q.real, q.imag])) * c.volt(Xi, ts(i))).sum()
    r = torch.autograd.grad(f, Xi + z[:2], allow_unused=True); lam = tuple(x if x is not None else torch.zeros_like(k) for x, k in zip(r[:3], Xi)); g[0][i - first] = r[3].numpy(); g[1][i - first] = r[4].numpy()
torch.set_grad_enabled(False); var = sum((x * x).sum((0, 2)) for x in g); back = [math.sqrt(0.5 * (var[j] + var[j + 2]) / 0.686) for j in (0, 1)]; print("backward, per quadrature, 0.686 um: hard %.5f, smooth %.5f; %.0f s" % (*back, time.time() - tic), flush=True)
# ---- forward: rows 0..R-1 frozen, R..2R-1 smooth, 2R..3R-1 hard, then two rows without noise (hard, smooth)
n = 3 * R + 2; k = torch.arange(n); c = M.Cell(kind, lengths, law, one * n, 2.0, 15.0); sm = c.smooth; c.smooth = lambda z: z; c.soft = Switch(((k >= R) & (k < 2 * R)) | (k == n - 1), k < R, n - 2); X = c.start(); amp = torch.full((n, 1), STR / math.sqrt(0.686), dtype=D); amp[n - 2:] = 0; gen = torch.Generator().manual_seed(77001 + bit); none = torch.zeros(1, 1, dtype=D); v = []; pred = np.zeros((4, R))
for i in range(N):
    if i >= N1: v.append(c.volt(X, ts(i)))
    z = [torch.randn(R, k, generator=gen, dtype=D) for k in c.lanes]
    if i >= first: pred += sum(g[j][i - first] @ z[j].numpy().T for j in (0, 1))
    s = [sm(x) for x in z]; X = c.advance(ts(i), X, tuple(torch.cat([x, x, x, 0 * x[:2]]) * amp for x in s) + (none,))
Zv = np.tensordot(W, torch.stack(v).numpy(), 1); a = (W @ np.array([M.envelope(x) * math.sin(M.W0 * x) for x in t])) * c.clock.numpy() * c.Aw; r = c.mw / c.hw; y = ((Zv - r * c.nus * a) / (c.mw * c.Kw + r * c.nus))[:, 0]; dev = {"frozen": (y[:R] - y[n - 2]) / STR, "smooth": (y[R:2 * R] - y[n - 1]) / STR, "hard": (y[2 * R:3 * R] - y[n - 2]) / STR}; P = {"frozen": (pred[0] + 1j * pred[2]) / math.sqrt(0.686), "smooth": (pred[1] + 1j * pred[3]) / math.sqrt(0.686)}; q = lambda z: math.sqrt((abs(z) ** 2).mean() / 2); out = dict(job=job, bit=bit, random_rows=R, backward=dict(hard=back[0], smooth=back[1]), rows={})
for m in ("frozen", "smooth", "hard"):
    p = P["smooth" if m == "smooth" else "frozen"]; f = dev[m]; e = dict(forward=q(f), backward_with_these_numbers=q(p), difference=q(f - p), slope=float((f * p.conj()).sum().real / (abs(p) ** 2).sum())); out["rows"][m] = e; print("%-6s: %d rows forward %.5f; backward with the same random numbers %.5f; row by row they differ by %.5f; slope forward over backward %.4f" % (m, R, e["forward"], e["backward_with_these_numbers"], e["difference"], e["slope"]), flush=True)
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(M.HERE, "own_row_by_row_%s_bit%d.json" % (job, bit)), "w", encoding="utf-8"), indent=1); print("%s  %.0f s" % (out["written"], time.time() - tic))