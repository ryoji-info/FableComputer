# -*- coding: utf-8 -*-
"""unitnet8.py: the tested forward pass of the small network, with errors put in at the reads of the ternary unit.

Label: a small ternary network (one program).  It is not the 27-billion-parameter model of the request.

FORWARD PASS (what a checker has to rebuild).  All real numbers are float32.
  x = emb[token]
  for every block i:
      h = n1(x)                                      n(x) = x / sqrt(mean(x^2) + 1e-6) * gain
      Q, K, V = q(h), k(h), v(h)                     three ternary matrices on one 8-bit input
      split into H heads of D/H; Q and K are turned by the rotary positions (below)
      a = causal softmax attention, scale 1/sqrt(D/H)
      x = x + o(a)
      h = n2(x);  x = x + down( silu(gate(h)) * up(h) )
  logits = head(nf(x))
  A ternary matrix y = M(x): x is cut into blocks of 32 values.  Form "odd": d' = max|x| / 255 of the block (1 if the block is
  zero), q' = 2 round((x/d' + 255)/2) - 255, kept within +-255.  Form "q80": d = max|x| / 127, q = round(x/d) within +-127.
  Block sum U = sum over the 32 inputs of t q.   y = sum over blocks of s[group of 128] * d * U.
  Rotary positions: pairs are (first half, second half) of a head: with angle p / 10000^(2j/hd) for position p and j = 0 ... hd/2-1:
      a' = a cos - b sin,  b' = a sin + b cos.

ERRORS (arch\\error_model.json, how_to_inject).  They are added to the block sums:
  Reads(pmf, K, code)   every read of K cells is off by e valid spacings with probability pmf[e], independent of everything
                        else (thermal or reader noise that is rounded: the error does not depend on the count itself)
  Analogue(sigma_cell)  the read is not rounded (A8): normal noise of 255 sigma_cell sqrt(32) in units of d' on every block sum
  Fixed(...)            unequal arms: a fixed error of every cell in steps, with thermal noise, through digits and decoding
"""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import math
import numpy as np
import torch
import torch.nn.functional as F
import pack8

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "3")))
HERE = os.path.dirname(os.path.abspath(__file__))
BLK, GRP = 32, 128

# code -> activation form, places of the slots in units of the form's own step per unit of count, is the parity known, digit unit in steps
CODES = {"OO1": dict(form="q80", place=[1, 2, 4, 8, 16, 32, 64, -128], unit=1.0), "SG1": dict(form="odd", place=[1, 2, 4, 8, 16, 32, 64, 128], unit=1.0),
         "SG2": dict(form="odd", place=[1, 4, 16, 64], unit=1 / 3), "OO2": dict(form="q80", place=[1, 4, 16, 64], unit=1 / 3)}
VERSIONS = {"D1": ("OO1", 1, "plain"), "D1-SG": ("SG1", 1, "parity"), "D2": ("SG1", 2, "parity"), "D4": ("SG1", 4, "parity"), "D8": ("SG1", 8, "parity"), "D16": ("SG1", 16, "parity"), "D32": ("SG1", 32, "parity"),
            "D16-OO": ("OO1", 16, "plain"), "D16-SG-plain": ("SG1", 16, "plain"), "A2": ("SG2", 16, "parity"), "A2-K8": ("SG2", 8, "parity"), "A2-K4": ("SG2", 4, "parity"), "A2-OO-K4": ("OO2", 4, "plain")}


class Mat:
    def __init__(self, t, s):
        self.M, self.N = t.shape
        self.t = torch.from_numpy(t.astype(np.float32)); self.s = torch.from_numpy(s.copy())
        self.W = (self.t.view(self.M, -1, GRP) * self.s[..., None]).view(self.M, self.N)
        self.WT = self.W.T.contiguous(); self.s2T = (self.s ** 2).T.contiguous()


class Engine:
    def __init__(self, name="ternary", form="odd", blocks8=True, W=None):
        p = pack8.unpack(os.path.join(HERE, "net", name + ".npz"))
        self.cfg = c = p["cfg"]
        self.name, self.form, self.blocks8 = name, form, blocks8
        self.D, self.L, self.H, self.FF, self.ctx = c["D"], c["L"], c["H"], c["FF"], c["ctx"]
        self.hd = self.D // self.H
        self.emb = torch.from_numpy(p["emb"].copy()); self.g = {k: torch.from_numpy(v.copy()) for k, v in p["g"].items()}
        self.tern = bool(c["ternary"])
        self.m = {k: Mat(p["t"][k], p["s"][k]) for k in p["t"]} if self.tern else {}
        self.WT = {k: m.WT for k, m in self.m.items()} if self.tern else {k: torch.from_numpy(w.copy()).T.contiguous() for k, w in p["w"].items()}
        self.freq = 1.0 / (10000.0 ** (torch.arange(0, self.hd, 2).float() / self.hd))
        self.names = ["b%d.%s" % (i, n) for i in range(self.L) for n in ("q", "k", "v", "o", "gate", "up", "down")] + ["head"]

    # ---------------------------------------------------------------- pieces
    def quant(self, x, form=None):
        """x [P, N] -> q [P, N] (whole numbers as float32), d [P, N/32]"""
        form = form or self.form
        xb = x.view(x.shape[0], -1, BLK)
        top = 255.0 if form == "odd" else 127.0
        d = xb.abs().amax(-1) / top
        d = torch.where(d == 0, torch.ones_like(d), d)
        q = xb / d[..., None]
        if form == "odd":
            q = q.add_(255).mul_(0.5).round_().mul_(2).sub_(255).clamp_(-255, 255)
        else:
            q = q.round_().clamp_(-127, 127)
        return q.view(x.shape), d

    def lins(self, names, x, err, tap=None):
        """the matrices names (one input) on x [P, N]"""
        if self.tern and self.blocks8:
            q, d = self.quant(x)
            xq = (q.view(x.shape[0], -1, BLK) * d[..., None]).view(x.shape)
        else:
            q, d, xq = None, None, x
        out = []
        for n in names:
            y = xq @ self.WT[n]
            if tap is not None and tap.get("blocks_probe") and q is not None:
                ye = x @ self.WT[n]                                         # the same matrix on the input without 8-bit blocks
                a = tap.setdefault("blocks", {}).setdefault(n, [0.0, 0.0]); a[0] += float((ye ** 2).mean()); a[1] += float(((y - ye) ** 2).mean())
            if err is not None and err.on(n):
                c = y if tap is None else y.clone()
                y = err.add(n, self.m[n], q, d, y)
                if tap is not None:
                    tap.setdefault("mat", {})[n] = (float((c ** 2).mean()), float(((y - c) ** 2).mean()))
            out.append(y)
        return out

    def norm(self, k, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * self.g[k]

    def rope(self, x, pos):
        """x [B, H, T, hd], pos [T] or [B, T]"""
        a = pos[..., None].float() * self.freq
        c, s = torch.cos(a), torch.sin(a)
        if a.dim() == 3:
            c, s = c[:, None], s[:, None]
        h = self.hd // 2
        u, v = x[..., :h], x[..., h:]
        return torch.cat((u * c - v * s, u * s + v * c), -1)

    # ---------------------------------------------------------------- whole sequences
    @torch.no_grad()
    def forward(self, idx, err=None, tap=None, keep=None, start=None):
        """idx [B, T] -> logits [B, T, 256].  tap: dict that receives the residual stream after every block ("res") and the
        powers of signal and error of every matrix; keep: list that receives (K, V) of every block; start: residual stream to
        start from (dict block, x) instead of the embedding"""
        B, T = idx.shape
        pos = torch.arange(T)
        x = self.emb[idx.reshape(-1)]
        first = 0
        if start is not None:
            first, x = start
        if tap is not None:
            tap["res"] = []
        for i in range(first, self.L):
            b = "b%d." % i
            q, k, v = self.lins([b + "q", b + "k", b + "v"], self.norm(b + "n1", x), err, tap)
            q, k, v = [y.view(B, T, self.H, self.hd).transpose(1, 2) for y in (q, k, v)]
            q, k = self.rope(q, pos), self.rope(k, pos)
            if keep is not None:
                keep.append((k, v))
            a = F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(B * T, self.D)
            x = x + self.lins([b + "o"], a, err, tap)[0]
            g, u = self.lins([b + "gate", b + "up"], self.norm(b + "n2", x), err, tap)
            x = x + self.lins([b + "down"], F.silu(g) * u, err, tap)[0]
            if tap is not None:
                tap["res"].append(x)
        h = self.norm("nf", x)
        if tap is not None:
            tap["final"] = h
        return self.lins(["head"], h, err, tap)[0].view(B, T, 256)

    # ---------------------------------------------------------------- one token after another, with a cache of ctx places
    @torch.no_grad()
    def generate(self, prompt, steps, pick, err=None, look=None):
        """prompt [B, T0]; pick(logits [B, 256], step) -> next tokens [B]; the cache holds the last ctx tokens (a ring).
        Errors act on the prompt as well (every value is computed once and kept, as in a real cache).  -> tokens [B, steps]"""
        B, T0 = prompt.shape
        W = self.ctx
        assert T0 <= W
        kv = []
        z = self.forward(prompt, err, keep=kv)[:, -1]
        Ks, Vs = [], []
        for k, v in kv:
            K = torch.zeros(B, self.H, W, self.hd); V = torch.zeros(B, self.H, W, self.hd)
            K[:, :, :T0] = k; V[:, :, :T0] = v
            Ks.append(K); Vs.append(V)
        out = torch.zeros(B, steps, dtype=torch.long)
        for t in range(steps):
            nx = pick(z, t)
            if look is not None:
                look(z, nx, t)
            out[:, t] = nx
            if t == steps - 1:
                break
            p = T0 + t
            pos = torch.tensor([p])
            x = self.emb[nx]
            n = min(p + 1, W)
            for i in range(self.L):
                b = "b%d." % i
                q, k, v = self.lins([b + "q", b + "k", b + "v"], self.norm(b + "n1", x), err)
                q, k, v = [y.view(B, 1, self.H, self.hd).transpose(1, 2) for y in (q, k, v)]
                q, k = self.rope(q, pos), self.rope(k, pos)
                Ks[i][:, :, p % W] = k[:, :, 0]; Vs[i][:, :, p % W] = v[:, :, 0]
                a = F.scaled_dot_product_attention(q, Ks[i][:, :, :n], Vs[i][:, :, :n]).transpose(1, 2).reshape(B, self.D)
                x = x + self.lins([b + "o"], a, err)[0]
                g, u = self.lins([b + "gate", b + "up"], self.norm(b + "n2", x), err)
                x = x + self.lins([b + "down"], F.silu(g) * u, err)[0]
            z = self.lins(["head"], self.norm("nf", x), err)[0]
        return out


# ==================================================================================================== errors
def normal_pmf(sigma, spacing, R=40):
    """error of a rounded read in valid spacings: e = round(noise / spacing), noise normal(0, sigma) (same unit as spacing)"""
    e = np.arange(-R, R + 1)
    c = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    if sigma == 0:
        p = (e == 0).astype(float)
    else:
        # tails by erfc so that small rates keep their digits
        up = np.array([0.5 * math.erfc((k - 0.5) * spacing / sigma / math.sqrt(2)) for k in range(1, R + 2)])     # P(e >= k)
        q = up[:-1] - up[1:]
        p = np.concatenate((q[::-1], [1 - 2 * up[0]], q))
    return trim_pmf(p)


def rate_pmf(p):
    """wrong by one valid spacing up or down, together with probability p"""
    return np.array([p / 2, 1 - p, p / 2])


def trim_pmf(p, tiny=1e-300):
    """cut entries that are zero off both ends (at least -1, 0, +1 stay)"""
    while len(p) > 3 and p[0] <= tiny and p[-1] <= tiny:
        p = p[1:-1]
    return p


class Base:
    """which matrices get errors: names (a set) or None for all"""

    def __init__(self, seed, only=None):
        self.only = None if only is None else set(only)
        self.gen = torch.Generator(); self.gen.manual_seed(int(seed))
        self.np = np.random.default_rng(int(seed))
        self.wrong = 0; self.reads = 0

    def on(self, n):
        return self.only is None or n in self.only


class Reads(Base):
    """errors of rounded reads from the distribution of one read's error (in valid spacings)"""

    def __init__(self, pmf, version, seed, only=None):
        super().__init__(seed, only)
        code, self.K, mode = VERSIONS[version] if isinstance(version, str) else version
        C = CODES[code]
        self.form = C["form"]; self.place = [abs(p) * (2 if mode == "parity" else 1) for p in C["place"]]    # in the form's own step
        self.pmf = np.asarray(pmf, dtype=np.float64); self.R = len(self.pmf) // 2
        self.p = float(self.pmf[:self.R].sum() + self.pmf[self.R + 1:].sum())
        self.rows = BLK // self.K; self.slots = len(self.place)
        self.lam = self.p * self.rows * self.slots
        self.tab = None
        if self.p > 0:
            w = self.pmf.copy(); w[self.R] = 0
            self.val = torch.from_numpy(np.arange(-self.R, self.R + 1)[w > 0].astype(np.float32)); self.cum = torch.from_numpy(np.cumsum(w[w > 0] / w.sum()))
        if self.lam >= 0.25:
            self.tab = self.block_table()

    def block_table(self):
        """distribution of the error of one block sum (in the form's step), by convolution over the slots and rows"""
        r = np.array([1.0])
        for P in self.place:
            one = np.zeros(2 * self.R * P + 1); one[::P] = self.pmf
            for _ in range(self.rows):
                r = _conv(r, one)
        r = np.maximum(r, 0); r /= r.sum()
        c = np.cumsum(r); n = len(r) // 2
        keep = (r > 1e-18)
        v = np.arange(-n, n + 1)[keep]; c = np.cumsum(r[keep]); c /= c[-1]
        return torch.from_numpy(c.astype(np.float64)), torch.from_numpy(v.astype(np.float32))

    def add(self, name, m, q, d, y):
        P, B = d.shape
        n_reads = P * m.M * B * self.rows * self.slots
        self.reads += n_reads
        if self.p == 0:
            return y
        if self.tab is not None:
            c, v = self.tab
            for b in range(B):
                u = torch.rand((P, m.M), generator=self.gen, dtype=torch.float64)
                e = v[torch.searchsorted(c, u).clamp_(max=len(v) - 1)]
                y = y + e * d[:, b:b + 1] * m.s[:, b // 4][None, :]
            self.wrong += int(round(self.p * n_reads))
            return y
        n = int(self.np.binomial(n_reads, self.p))
        self.wrong += n
        y = y.contiguous().clone()
        while n > 0:
            k = min(n, 4_000_000); n -= k
            i = torch.randint(0, P, (k,), generator=self.gen); mm = torch.randint(0, m.M, (k,), generator=self.gen); b = torch.randint(0, B, (k,), generator=self.gen)
            sl = torch.randint(0, self.slots, (k,), generator=self.gen)
            e = self.val[torch.searchsorted(self.cum, torch.rand(k, generator=self.gen, dtype=torch.float64)).clamp_(max=len(self.val) - 1)]
            y.view(-1).index_add_(0, i * m.M + mm, e * torch.tensor(self.place, dtype=torch.float32)[sl] * d[i, b] * m.s[mm, b // 4])
        return y


def _conv(a, b):
    if min(len(a), len(b)) < 64:
        return np.convolve(a, b)
    n = len(a) + len(b) - 1
    f = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(a, f) * np.fft.rfft(b, f), f)[:n]


class Analogue(Base):
    """A8: one slot per activation, the read is not rounded; sigma_cell in steps.  repeat: mean of so many reads.
    gain: size of the clock against its nominal size (the noise stays)."""

    def __init__(self, sigma_cell, seed, only=None, repeat=1, gain=1.0, offsets=None):
        super().__init__(seed, only)
        self.sigma = sigma_cell / math.sqrt(repeat) / gain
        self.offsets = offsets

    def std(self, m, d):
        G = d.shape[1] // 4
        return 255.0 * self.sigma * math.sqrt(BLK) * torch.sqrt((d ** 2).view(d.shape[0], G, 4).sum(-1) @ m.s2T)

    def add(self, name, m, q, d, y):
        self.reads += d.shape[0] * m.M * d.shape[1]
        if self.offsets is not None:
            xq = (q.view(q.shape[0], -1, BLK) * d[..., None]).view(q.shape)
            y = y + xq @ (self.offsets[name].view(m.M, -1, GRP) * m.s[..., None]).view(m.M, m.N).T
        if self.sigma:
            y = y + torch.randn(y.shape, generator=self.gen) * self.std(m, d)
        return y


class Fixed(Base):
    """unequal arms: a fixed error of every cell in steps (offsets[name] [M, N]) that multiplies the digit of the clock, with
    thermal noise sigma_cell; rows of K cells, decoding plain or parity.  The error of a decoded read is
    spacing * round((offset part + noise) / spacing) and does not depend on the count."""

    def __init__(self, offsets, version, sigma_cell, seed, only=None):
        super().__init__(seed, only)
        self.code, self.K, mode = VERSIONS[version] if isinstance(version, str) else version
        self.C = CODES[self.code]; self.form = self.C["form"]; self.sp = 2.0 if mode == "parity" else 1.0
        self.o = offsets; self.sig = sigma_cell * math.sqrt(self.K) / self.C["unit"]          # in units of the digit

    def digits(self, q):
        """q [P, N] -> [S, P, N]"""
        if self.code == "SG1":
            a = ((q + 255) / 2).to(torch.int32)
            return torch.stack([(2 * ((a >> k) & 1) - 1).float() for k in range(8)])
        if self.code == "SG2":
            a = ((q + 255) / 2).to(torch.int32)
            return torch.stack([(2 * ((a >> (2 * k)) & 3) - 3).float() for k in range(4)])
        if self.code == "OO1":
            a = q.to(torch.int32) & 0xFF
            return torch.stack([((a >> k) & 1).float() for k in range(8)])
        if self.code == "OO2":
            a = q.to(torch.int32) + 128
            return torch.stack([((a >> (2 * k)) & 3).float() for k in range(4)])
        raise ValueError(self.code)

    def add(self, name, m, q, d, y):
        P, N = q.shape
        dg = self.digits(q); S = dg.shape[0]
        O = self.o[name]
        pl = torch.tensor(self.C["place"], dtype=torch.float32)[:, None, None]
        K = self.K
        near = self.sp / 2 - 6.5 * self.sig
        y = y.clone()
        for r in range(N // K):
            x = torch.matmul(dg[:, :, r * K:(r + 1) * K], O[:, r * K:(r + 1) * K].T)                       # [S, P, M] in digit units
            self.reads += x.numel()
            if near <= 0:
                x = x + self.sig * torch.randn(x.shape, generator=self.gen)
                e = (x / self.sp).round() * self.sp
            else:
                hit = (x.abs() > near).nonzero(as_tuple=True)
                if hit[0].numel() == 0:
                    continue
                v = x[hit]
                v = ((v + self.sig * torch.randn(v.shape, generator=self.gen)) / self.sp).round() * self.sp
                e = torch.zeros_like(x); e[hit] = v
            self.wrong += int((e != 0).sum())
            b = r * K // BLK
            y += (e * pl).sum(0) * d[:, b:b + 1] * m.s[:, b // 4][None, :]
        return y


def draw_offsets(eng, slope, eps_rms, seed):
    """fixed errors of all cells in steps for arms with length errors of eps_rms per cent (arch\\error_model.json, unequal_arms):
    +1: P at H, N at L; -1: P at L, N at H; 0: both H or both L, by turns along the row of inputs"""
    g = torch.Generator(); g.manual_seed(int(seed))
    out = {}
    for n, m in eng.m.items():
        t = m.t
        zh = ((t == 0).cumsum(1) % 2 == 1)                                  # first zero cell of a row of inputs is zero-high, next zero-low
        PH = (t == 1) | ((t == 0) & zh); NH = (t == -1) | ((t == 0) & zh)
        sH, sL = slope["H"], slope["L"]
        eP = torch.randn(t.shape, generator=g) * eps_rms; eN = torch.randn(t.shape, generator=g) * eps_rms
        out[n] = torch.where(PH, sH, sL) * eP - torch.where(NH, sH, sL) * eN
    return out


# ==================================================================================================== measures
def compare(z0, z1, target=None):
    """z0 clean, z1 with errors, [n, 256] -> dict of per-position arrays: KL(clean || with errors), same top token, losses"""
    a = torch.log_softmax(z0.double(), -1); b = torch.log_softmax(z1.double(), -1)
    r = dict(kl=(a.exp() * (a - b)).sum(-1), same=(z0.argmax(-1) == z1.argmax(-1)).double())
    if target is not None:
        r["loss0"] = -a.gather(-1, target[:, None])[:, 0]; r["loss1"] = -b.gather(-1, target[:, None])[:, 0]
    return r
