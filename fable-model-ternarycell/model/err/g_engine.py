# -*- coding: utf-8 -*-
"""g_engine.py: the tested forward pass of lane err's small networks on the graphics card, with errors put in at the reads.

Second sitting of lane err (27 December 2026).  A port of the first sitting's unitnet8.py (same pass, same error rules, same seeds
of the error draws), changed only in this: every tensor lives on the card (or on the processor if asked), the random numbers of the
errors come from a generator on the device (other numbers than the first sitting's processor draws, the same distributions), and the
fixed errors of unequal arms (class Fixed) are computed for all rows of a matrix at once instead of row after row.

Label: a small ternary network (one program).  Nothing here is the 27-billion-parameter model of the request.

FORWARD PASS (as unitnet8.py; float32 unless dtype says otherwise)
  x = emb[token]; for every block: h = n1(x); Q, K, V = q(h), k(h), v(h) (one 8-bit input); rotary positions on Q and K (pairs:
  first half, second half of a head); causal softmax attention; x = x + o(a); h = n2(x); x = x + down(silu(gate(h)) * up(h)).
  logits = head(nf(x)).  n(x) = x / sqrt(mean(x^2) + 1e-6) * gain.
  A ternary matrix: the input is cut into blocks of 32; form "odd": d' = max|x| / 255 (1 if zero), q' = 2 round((x/d' + 255)/2) - 255
  within +-255; form "q80": d = max|x| / 127, q = round(x/d) within +-127.  Block sum U = sum of t q; y = sum of s[group] d U.
"""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import math
import json
import numpy as np
import torch
import torch.nn.functional as F
import pack8

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
HERE = os.path.dirname(os.path.abspath(__file__))
BLK, GRP = 32, 128
DEV = "cuda" if torch.cuda.is_available() and os.environ.get("ERR_DEVICE", "cuda") == "cuda" else "cpu"

CODES = {"OO1": dict(form="q80", place=[1, 2, 4, 8, 16, 32, 64, -128], unit=1.0), "SG1": dict(form="odd", place=[1, 2, 4, 8, 16, 32, 64, 128], unit=1.0),
         "SG2": dict(form="odd", place=[1, 4, 16, 64], unit=1 / 3), "OO2": dict(form="q80", place=[1, 4, 16, 64], unit=1 / 3)}
VERSIONS = {"D1": ("OO1", 1, "plain"), "D1-SG": ("SG1", 1, "parity"), "D2": ("SG1", 2, "parity"), "D4": ("SG1", 4, "parity"), "D8": ("SG1", 8, "parity"), "D16": ("SG1", 16, "parity"), "D32": ("SG1", 32, "parity"),
            "D16-OO": ("OO1", 16, "plain"), "D16-SG-plain": ("SG1", 16, "plain"), "A2": ("SG2", 16, "parity"), "A2-K8": ("SG2", 8, "parity"), "A2-K4": ("SG2", 4, "parity"), "A2-OO-K4": ("OO2", 4, "plain")}


def net_path(name):
    """a network of the first sitting (net\\<name>.npz) or of this sitting (card\\net\\<name>.npz)"""
    for p in (os.path.join(HERE, "card", "net", name + ".npz"), os.path.join(HERE, "net", name + ".npz")):
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


class Mat:
    def __init__(self, t, s, dev, dt):
        self.M, self.N = t.shape
        self.t = torch.from_numpy(t.astype(np.float32)).to(dev, dt)
        self.s = torch.from_numpy(np.ascontiguousarray(s)).to(dev, dt)
        self.W = (self.t.view(self.M, -1, GRP) * self.s[..., None]).view(self.M, self.N)
        self.WT = self.W.T.contiguous()
        self.s2T = (self.s ** 2).T.contiguous()
        self.sB = self.s.repeat_interleave(GRP // BLK, 1).contiguous()          # [M, N/32]: the group scale of every block


class Engine:
    def __init__(self, name="ternary", form="odd", blocks8=True, device=None, dtype=torch.float32):
        self.dev = device or DEV; self.dt = dtype
        p = pack8.unpack(net_path(name))
        self.cfg = c = p["cfg"]
        self.name, self.form, self.blocks8 = name, form, blocks8
        self.D, self.L, self.H, self.FF, self.ctx = c["D"], c["L"], c["H"], c["FF"], c["ctx"]
        self.hd = self.D // self.H
        self.emb = torch.from_numpy(p["emb"].copy()).to(self.dev, dtype)
        self.g = {k: torch.from_numpy(v.copy()).to(self.dev, dtype) for k, v in p["g"].items()}
        self.tern = bool(c["ternary"])
        self.m = {k: Mat(p["t"][k], p["s"][k], self.dev, dtype) for k in p["t"]} if self.tern else {}
        self.WT = {k: m.WT for k, m in self.m.items()} if self.tern else {k: torch.from_numpy(w.copy()).to(self.dev, dtype).T.contiguous() for k, w in p["w"].items()}
        self.freq = (1.0 / (10000.0 ** (torch.arange(0, self.hd, 2).float() / self.hd))).to(self.dev, dtype)
        self.names = ["b%d.%s" % (i, n) for i in range(self.L) for n in ("q", "k", "v", "o", "gate", "up", "down")] + ["head"]
        self.parameters = int(p["emb"].size + sum(v.size for v in p["g"].values()) + (sum(v.size for v in p["t"].values()) if self.tern else sum(v.size for v in p["w"].values())))

    def quant(self, x, form=None):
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
        if self.tern and self.blocks8:
            q, d = self.quant(x)
            xq = (q.view(x.shape[0], -1, BLK) * d[..., None]).view(x.shape)
        else:
            q, d, xq = None, None, x
        out = []
        for n in names:
            y = xq @ self.WT[n]
            if tap is not None and tap.get("blocks_probe") and q is not None:
                ye = x @ self.WT[n]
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
        a = pos[..., None].to(self.dt) * self.freq
        c, s = torch.cos(a), torch.sin(a)
        if a.dim() == 3:
            c, s = c[:, None], s[:, None]
        h = self.hd // 2
        u, v = x[..., :h], x[..., h:]
        return torch.cat((u * c - v * s, u * s + v * c), -1)

    @torch.no_grad()
    def forward(self, idx, err=None, tap=None, keep=None, start=None):
        idx = idx.to(self.dev)
        B, T = idx.shape
        pos = torch.arange(T, device=self.dev)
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


# ==================================================================================================== errors
def normal_pmf(sigma, spacing, R=40):
    """error of a rounded read in valid spacings: e = round(noise / spacing), noise normal(0, sigma)"""
    e = np.arange(-R, R + 1)
    if sigma == 0:
        p = (e == 0).astype(float)
    else:
        up = np.array([0.5 * math.erfc((k - 0.5) * spacing / sigma / math.sqrt(2)) for k in range(1, R + 2)])
        q = up[:-1] - up[1:]
        p = np.concatenate((q[::-1], [1 - 2 * up[0]], q))
    return trim_pmf(p)


def rate_pmf(p):
    return np.array([p / 2, 1 - p, p / 2])


def trim_pmf(p, tiny=1e-300):
    while len(p) > 3 and p[0] <= tiny and p[-1] <= tiny:
        p = p[1:-1]
    return p


class Base:
    def __init__(self, seed, only=None, device=None):
        self.dev = device or DEV
        self.only = None if only is None else set(only)
        self.gen = torch.Generator(device=self.dev); self.gen.manual_seed(int(seed))
        self.np = np.random.default_rng(int(seed))
        self.wrong = 0; self.reads = 0

    def on(self, n):
        return self.only is None or n in self.only


def _conv(a, b):
    if min(len(a), len(b)) < 64:
        return np.convolve(a, b)
    n = len(a) + len(b) - 1
    f = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(a, f) * np.fft.rfft(b, f), f)[:n]


class Reads(Base):
    """errors of rounded reads from the distribution of one read's error (in valid spacings); as unitnet8.Reads"""

    def __init__(self, pmf, version, seed, only=None, device=None):
        super().__init__(seed, only, device)
        code, self.K, mode = VERSIONS[version] if isinstance(version, str) else version
        C = CODES[code]
        self.form = C["form"]; self.place = [abs(p) * (2 if mode == "parity" else 1) for p in C["place"]]
        self.placeT = torch.tensor(self.place, dtype=torch.float32, device=self.dev)
        self.pmf = np.asarray(pmf, dtype=np.float64); self.R = len(self.pmf) // 2
        self.p = float(self.pmf[:self.R].sum() + self.pmf[self.R + 1:].sum())
        self.rows = BLK // self.K; self.slots = len(self.place)
        self.lam = self.p * self.rows * self.slots
        self.tab = None
        if self.p > 0:
            w = self.pmf.copy(); w[self.R] = 0
            self.val = torch.from_numpy(np.arange(-self.R, self.R + 1)[w > 0].astype(np.float32)).to(self.dev)
            self.cum = torch.from_numpy(np.cumsum(w[w > 0] / w.sum())).to(self.dev)
        if self.lam >= 0.25:
            self.tab = self.block_table()

    def block_table(self):
        r = np.array([1.0])
        for P in self.place:
            one = np.zeros(2 * self.R * P + 1); one[::P] = self.pmf
            for _ in range(self.rows):
                r = _conv(r, one)
        r = np.maximum(r, 0); r /= r.sum()
        n = len(r) // 2
        keep = (r > 1e-18)
        v = np.arange(-n, n + 1)[keep]; c = np.cumsum(r[keep]); c /= c[-1]
        return torch.from_numpy(c.astype(np.float64)).to(self.dev), torch.from_numpy(v.astype(np.float32)).to(self.dev)

    def add(self, name, m, q, d, y):
        P, B = d.shape
        n_reads = P * m.M * B * self.rows * self.slots
        self.reads += n_reads
        if self.p == 0:
            return y
        if self.tab is not None:
            c, v = self.tab
            u = torch.rand((P, m.M, B), generator=self.gen, dtype=torch.float64, device=self.dev)
            e = v[torch.searchsorted(c, u).clamp_(max=len(v) - 1)]                    # [P, M, B]
            y = y + torch.einsum("pmb,pb,mb->pm", e.to(y.dtype), d, m.sB)
            self.wrong += int(round(self.p * n_reads))
            return y
        n = int(self.np.binomial(n_reads, self.p))
        self.wrong += n
        y = y.contiguous().clone()
        while n > 0:
            k = min(n, 4_000_000); n -= k
            i = torch.randint(0, P, (k,), generator=self.gen, device=self.dev); mm = torch.randint(0, m.M, (k,), generator=self.gen, device=self.dev)
            b = torch.randint(0, B, (k,), generator=self.gen, device=self.dev); sl = torch.randint(0, self.slots, (k,), generator=self.gen, device=self.dev)
            e = self.val[torch.searchsorted(self.cum, torch.rand(k, generator=self.gen, dtype=torch.float64, device=self.dev)).clamp_(max=len(self.val) - 1)]
            y.view(-1).index_add_(0, i * m.M + mm, (e * self.placeT[sl] * d[i, b] * m.s[mm, b // 4]).to(y.dtype))
        return y


class Analogue(Base):
    """A8: the read is not rounded; sigma_cell in steps; as unitnet8.Analogue"""

    def __init__(self, sigma_cell, seed, only=None, repeat=1, gain=1.0, offsets=None, device=None):
        super().__init__(seed, only, device)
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
            y = y + torch.randn(y.shape, generator=self.gen, device=self.dev, dtype=y.dtype) * self.std(m, d)
        return y


class Fixed(Base):
    """unequal arms: a fixed error of every cell in steps (offsets[name] [M, N]) times the digit of the clock, with thermal noise
    sigma_cell; rows of K cells, decoding plain or parity; as unitnet8.Fixed, but all rows of a matrix at once and the noise on every read"""

    def __init__(self, offsets, version, sigma_cell, seed, only=None, device=None, chunk=None):
        super().__init__(seed, only, device)
        self.code, self.K, mode = VERSIONS[version] if isinstance(version, str) else version
        self.C = CODES[self.code]; self.form = self.C["form"]; self.sp = 2.0 if mode == "parity" else 1.0
        self.o = offsets; self.sig = sigma_cell * math.sqrt(self.K) / self.C["unit"]
        self.pl = torch.tensor(self.C["place"], dtype=torch.float32, device=self.dev)
        self.chunk = chunk

    def digits(self, q):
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
        K = self.K; R = N // K; M = m.M; rb = BLK // K
        O = self.o[name].to(self.dev, torch.float32).view(M, R, K)
        dg = self.digits(q)                                                              # [S, P, N]
        S = dg.shape[0]
        ch = self.chunk or max(16, int(6e7 // (S * R * M)))
        y = y.clone()
        for p0 in range(0, P, ch):
            p1 = min(P, p0 + ch); c = p1 - p0
            x = torch.einsum("scrk,mrk->scrm", dg[:, p0:p1].reshape(S, c, R, K), O)      # [S, c, R, M], digit units
            x = x + self.sig * torch.randn(x.shape, generator=self.gen, device=self.dev)
            e = torch.round(x / self.sp) * self.sp
            self.reads += x.numel(); self.wrong += int((e != 0).sum())
            es = torch.einsum("scrm,s->crm", e, self.pl).reshape(c, N // BLK, rb, M).sum(2)  # [c, B, M]
            y[p0:p1] += torch.einsum("cbm,cb,mb->cm", es, d[p0:p1], m.sB).to(y.dtype)
        return y


def draw_offsets(eng, slope, eps_rms, seed):
    """as unitnet8.draw_offsets (drawn on the processor with the same generator and seed, then moved to the device)"""
    g = torch.Generator(); g.manual_seed(int(seed))
    out = {}
    for n, m in eng.m.items():
        t = m.t.cpu()
        zh = ((t == 0).cumsum(1) % 2 == 1)
        PH = (t == 1) | ((t == 0) & zh); NH = (t == -1) | ((t == 0) & zh)
        sH, sL = slope["H"], slope["L"]
        eP = torch.randn(t.shape, generator=g) * eps_rms; eN = torch.randn(t.shape, generator=g) * eps_rms
        out[n] = (torch.where(PH, sH, sL) * eP - torch.where(NH, sH, sL) * eN).to(eng.dev)
    return out


def from_table(eng, tab, seed):
    """cell errors of set U (as d1_cases.from_table; drawn on the processor, moved to the device)"""
    g = torch.Generator(); g.manual_seed(int(seed)); e = (-0.02, -0.01, 0.0, 0.01, 0.02); out = {}
    T = {t: torch.tensor([[tab["%s|%g|%g" % (t, a, b)] for b in e] for a in e], dtype=torch.float32) for t in ("+1", "-1", "0 zero-high", "0 zero-low")}
    pr = torch.tensor([1, 4, 6, 4, 1], dtype=torch.float32)
    for n, m in eng.m.items():
        t = m.t.cpu(); zh_ = (t == 0) & ((t == 0).cumsum(1) % 2 == 1)
        a = torch.multinomial(pr, t.numel(), True, generator=g).view(t.shape); b = torch.multinomial(pr, t.numel(), True, generator=g).view(t.shape)
        out[n] = torch.where(t == 1, T["+1"][a, b], torch.where(t == -1, T["-1"][a, b], torch.where(zh_, T["0 zero-high"][a, b], T["0 zero-low"][a, b]))).to(eng.dev)
    return out


def case_offsets(eng, c, seed):
    """as d1_cases.offsets"""
    if "table" in c:
        return from_table(eng, c["table"], seed)
    if "slopes" in c:
        return draw_offsets(eng, c["slopes"], c["eps_rms_percent"], seed)
    g = torch.Generator(); g.manual_seed(int(seed))
    return {n: (torch.randn(tuple(m.t.shape), generator=g) * c["cell_rms_steps"]).to(eng.dev) for n, m in eng.m.items()}


# ==================================================================================================== measures
def compare(z0, z1, target=None):
    """z0 clean, z1 with errors, [n, 256] -> per-position arrays (on the processor): KL(clean || with errors), same top token, losses"""
    a = torch.log_softmax(z0.double(), -1); b = torch.log_softmax(z1.double(), -1)
    r = dict(kl=(a.exp() * (a - b)).sum(-1), same=(z0.argmax(-1) == z1.argmax(-1)).double())
    if target is not None:
        target = target.to(z0.device)
        r["loss0"] = -a.gather(-1, target[:, None])[:, 0]; r["loss1"] = -b.gather(-1, target[:, None])[:, 0]
    return {k: v.cpu() for k, v in r.items()}


def device_note():
    if DEV == "cuda":
        return "card (%s), PY_VENV, torch %s, numpy %s" % (torch.cuda.get_device_name(0), torch.__version__, np.__version__)
    return "processor, torch %s, numpy %s" % (torch.__version__, np.__version__)
