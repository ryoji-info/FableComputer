# -*- coding: utf-8 -*-
"""Were the two forward samples of P6N-G, bit 0 (own_direct.py: 128 rows, 0.00751; own_direct_switch.py: 256 rows, 0.00788), low by chance?  The backward calculation (first half of own_row_by_row.py,
unchanged) gives the effect of every single random number; here it is multiplied with the very random numbers of those two samples (same seeds, same order of drawing).  No forward run.
    own_replay.py <job> <bit>     -> own_replay_<job>_bit<b>.json"""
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
q = lambda z: math.sqrt((abs(z) ** 2).mean() / 2); G = [torch.as_tensor(g[j]) for j in (0, 1)]; out = dict(job=job, bit=bit, backward=dict(hard=back[0], smooth=back[1]), samples=[]); s = sum(map(ord, job)); ev = {}
for m, a in (("hard", 0), ("smooth", 1)):
    C = np.array([[sum(float((x[:, i] * x[:, j]).sum()) for x in g) for j in (a, a + 2)] for i in (a, a + 2)]) / 0.686; e = np.linalg.eigvalsh(C); ev[m] = math.sqrt(2 * (e ** 2).sum()) / e.sum() / 2; print("%s: directions %.5f, %.5f; chance error of the size from R rows: %.3f / sqrt(R)" % (m, *np.sqrt(e), ev[m]))
for name, seed, rows, pick in (("own_direct.py", 20261224 + s, 256, slice(0, 128) if bit == 0 else slice(128, 256)), ("own_direct_switch.py", 1224001 + s + bit, 256, slice(0, 256)), ("a third one, 1024 rows", 5550001, 1024, slice(0, 1024))):
    gen = torch.Generator().manual_seed(seed); pred = torch.zeros(4, rows, dtype=D)
    for i in range(N):
        z = [torch.randn(rows, k, generator=gen, dtype=D) for k in c.lanes]
        if i >= first: pred += sum(G[j][i - first] @ z[j].T for j in (0, 1))
    p = pred[:, pick].numpy() / math.sqrt(0.686); R_ = p.shape[1]; h, w = q(p[0] + 1j * p[2]), q(p[1] + 1j * p[3]); out["samples"].append(dict(sample=name, rows=R_, hard=h, smooth=w)); print("random numbers of %s, %d rows: hard %.5f (%+.1f chance errors from the backward value), smooth %.5f (%+.1f); %.0f s" % (name, R_, h, (h / back[0] - 1) / (ev["hard"] / math.sqrt(R_)), w, (w / back[1] - 1) / (ev["smooth"] / math.sqrt(R_)), time.time() - tic), flush=True)
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(M.HERE, "own_replay_%s_bit%d.json" % (job, bit)), "w", encoding="utf-8"), indent=1); print("%s  %.0f s" % (out["written"], time.time() - tic))