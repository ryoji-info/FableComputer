# lane check, part (2): the small ternary network of lane err rebuilt from its stored weights and from net\README.md (a description, no code),
# in numpy. No program of lane err was opened before this file was written.
# Errors of the reads are put in at the level of the outputs of a matrix, from single wrong reads (events), so the way is another one than block sums:
#   rate:     the number of wrong reads of a matrix is drawn (binomial), then the place of each one (position, output, block, slot); it moves the output
#             by sign * spacing * place * d[block] * scale[output, group];
#   analogue: every read has normal noise; the sum over the reads of an output is normal with the variance worked out from d and the scales;
#   fixed:    a fixed error of every cell in steps, every read worked out (offset of the row + noise, then decoding).
import os
_t = os.environ.get("CHECK_THREADS", "2")
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = _t
import json, math, hashlib
import numpy as np
from scipy.special import ndtr

NET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "err", "net")

class Net:
    def __init__(self, name="ternary", dtype=np.float32):
        z = np.load(os.path.join(NET, name + ".npz"), allow_pickle=False)
        self.dtype = dtype
        c = z["cfg"]
        self.cfg = json.loads(c.item() if c.shape == () else str(c))
        self.D, self.L, self.H, self.FF = (self.cfg[k] for k in ("D", "L", "H", "FF"))
        self.emb = z["emb"].astype(dtype)
        self.g = {k[2:]: z[k].astype(dtype) for k in z.files if k.startswith("g:")}
        self.names = [f"b{i}.{m}" for i in range(self.L) for m in ("q", "k", "v", "o", "gate", "up", "down")] + ["head"]
        self.ternary = any(k.startswith("t:") for k in z.files)
        self.W, self.t, self.s = {}, {}, {}
        for n in self.names:
            if self.ternary:
                M, N = map(int, z["shape:" + n])
                by = z["t:" + n].astype(np.int64)
                tr = np.empty((len(by), 5), np.int8)
                for k in range(5):
                    tr[:, k] = by % 3; by //= 3
                tr = tr.reshape(-1)[:M * N].reshape(M, N) - 1
                s = z["s:" + n].astype(dtype)
                assert s.shape == (M, N // 128)
                self.t[n], self.s[n] = tr, s
                self.W[n] = (tr * np.repeat(s, 128, axis=1)).astype(dtype)
            else:
                self.W[n] = z["w:" + n].astype(dtype)
        self.file = os.path.join(NET, name + ".npz")

    # 8-bit blocks of 32 values with one scale
    def blocks(self, x, form):
        P, N = x.shape
        b = x.reshape(P, N // 32, 32)
        if form == "odd":
            d = np.abs(b).max(-1) / self.dtype(255)
            d = np.where(d == 0, self.dtype(1), d)
            q = 2 * np.rint((b / d[..., None] + 255) / 2) - 255
            q = np.clip(q, -255, 255)
        else:                                   # Q8_0 form
            d = np.abs(b).max(-1) / self.dtype(127)
            d = np.where(d == 0, self.dtype(1), d)
            q = np.clip(np.rint(b / d[..., None]), -127, 127)
        return q.astype(self.dtype), d.astype(self.dtype)

    def mat(self, n, x, form, err):
        """x (P, N) -> (P, M)"""
        if not self.ternary or form is None:
            return x @ self.W[n].T
        q, d = self.blocks(x, form)
        y = (q * d[..., None]).reshape(x.shape) @ self.W[n].T
        if err is not None:
            y = y + err(self, n, q, d).astype(self.dtype)
        return y

    def norm(self, n, x):
        return x / np.sqrt((x * x).mean(-1, keepdims=True) + self.dtype(1e-6)) * self.g[n]

    def rotary(self, T):
        hd = self.D // self.H
        ang = np.arange(T)[:, None] / 10000.0 ** (2 * np.arange(hd // 2) / hd)
        return np.cos(ang).astype(self.dtype), np.sin(ang).astype(self.dtype)

    def forward(self, tok, form="odd", err=None, head_err=True, keep=None):
        """tok (B, T) bytes -> logits (B, T, 256)"""
        B, T = tok.shape; D, H = self.D, self.H; hd = D // H
        x = self.emb[tok].reshape(B * T, D)
        cos, sin = self.rotary(T)
        mask = np.triu(np.ones((T, T), bool), 1)
        def split(a):
            return a.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        def rot(a):
            u, v = a[..., :hd // 2], a[..., hd // 2:]
            return np.concatenate([u * cos - v * sin, u * sin + v * cos], -1)
        for i in range(self.L):
            h = self.norm(f"b{i}.n1", x)
            Q, K, V = (split(self.mat(f"b{i}.{m}", h, form, err)) for m in ("q", "k", "v"))
            Q, K = rot(Q), rot(K)
            a = Q @ K.transpose(0, 1, 3, 2) / self.dtype(math.sqrt(hd))
            a[:, :, mask] = -np.inf
            a -= a.max(-1, keepdims=True)
            a = np.exp(a); a /= a.sum(-1, keepdims=True)
            o = (a @ V).transpose(0, 2, 1, 3).reshape(B * T, D)
            x = x + self.mat(f"b{i}.o", o, form, err)
            h = self.norm(f"b{i}.n2", x)
            g = self.mat(f"b{i}.gate", h, form, err)
            u = self.mat(f"b{i}.up", h, form, err)
            x = x + self.mat(f"b{i}.down", g / (1 + np.exp(-g)) * u, form, err)
            if keep is not None:
                keep.append(x.copy())
        return self.mat("head", self.norm("nf", x), form, err if head_err else None).reshape(B, T, 256)

# ------------------------------------------------------------------ data
def windows():
    p = json.load(open(os.path.join(NET, "positions8.json"), encoding="utf-8"))
    return p

def logp(z):
    z = z.astype(np.float64); z = z - z.max(-1, keepdims=True)
    return z - np.log(np.exp(z).sum(-1, keepdims=True))

def kl(lp, lq):
    """KL(P || Q) per position, natural logs"""
    return (np.exp(lp) * (lp - lq)).sum(-1)

# ------------------------------------------------------------------ errors of the reads
PLACES = {"onoff": [1, 2, 4, 8, 16, 32, 64, 128], "sign": [1, 2, 4, 8, 16, 32, 64, 128], "sizes4": [1, 4, 16, 64]}
VERS = {"D1": ("onoff", 1, 1), "D2": ("sign", 2, 2), "D4": ("sign", 4, 2), "D8": ("sign", 8, 2), "D16": ("sign", 16, 2), "D32": ("sign", 32, 2), "D16 plain": ("sign", 16, 1), "D16 on/off": ("onoff", 16, 1), "A2": ("sizes4", 16, 2)}

class Rate:
    """wrong reads at a rate; levels: list of (size of the error in valid spacings, probability for both signs together)"""
    def __init__(self, version, p, seed, only=None):
        self.code, self.K, self.sp = VERS[version]
        self.levels = [(1, p)] if np.isscalar(p) else p
        self.rng = np.random.default_rng(seed); self.only = only
        self.wrong = 0; self.reads = 0
        self.form = "q80" if self.code == "onoff" else "odd"
    def __call__(self, net, n, q, d):
        P, nb = d.shape; M = net.W[n].shape[0]
        if self.only is not None and n not in self.only:
            return np.zeros((P, M))
        pl = np.array(PLACES[self.code], float); S = len(pl); rows = 32 // self.K
        R = P * M * nb * rows * S
        self.reads += R
        y = np.zeros(P * M)
        for size, p in self.levels:
            k = int(self.rng.binomial(R, p)); self.wrong += k
            while k > 0:
                m = min(k, 20_000_000); k -= m
                idx = self.rng.integers(0, P * M * nb * S, m)            # which of the rows of a block is wrong does not matter for the sum
                slot = idx % S; idx //= S
                b = idx % nb; idx //= nb                                  # idx = position * M + output
                sg = self.rng.integers(0, 2, m) * 2 - 1
                w = sg * (size * self.sp) * pl[slot] * net.s[n][idx % M, b // 4] * d[idx // M, b]
                y += np.bincount(idx, weights=w, minlength=P * M)
        return y.reshape(P, M)

class Analogue:
    """one slot per activation, not rounded: normal noise of sigma_cell steps per cell and read (full scale 255 units of d)"""
    form = "odd"
    def __init__(self, sigma_cell, seed, only=None):
        self.sig = sigma_cell; self.rng = np.random.default_rng(seed); self.only = only; self.wrong = 0; self.reads = 0
    def var(self, net, n, d):
        P, nb = d.shape
        g = (d.astype(np.float64) ** 2).reshape(P, nb // 4, 4).sum(-1)     # sum of d^2 over the 4 blocks of a weight group
        return 32 * (255 * self.sig) ** 2 * (g @ (net.s[n].astype(np.float64) ** 2).T)
    def __call__(self, net, n, q, d):
        P, nb = d.shape; M = net.W[n].shape[0]
        if self.only is not None and n not in self.only:
            return np.zeros((P, M))
        return np.sqrt(self.var(net, n, d)) * self.rng.standard_normal((P, M))

class Fixed:
    """fixed errors of cells in steps (one pattern per network), with thermal noise; version D16 (sign input, parity) or A8"""
    def __init__(self, version, offs, sigma_cell, seed):
        self.v = version; self.o = offs; self.sig = sigma_cell; self.rng = np.random.default_rng(seed); self.wrong = 0; self.reads = 0
        self.form = "odd"
    def __call__(self, net, n, q, d):
        P, nb = d.shape; M = net.W[n].shape[0]; N = nb * 32
        o = self.o[n]
        if self.v == "A8":
            wrongW = (o * np.repeat(net.s[n], 128, axis=1)).astype(net.dtype)
            y = (q * d[..., None]).reshape(P, N) @ wrongW.T
            if self.sig > 0:
                y = y + np.sqrt(Analogue(self.sig, 0).var(net, n, d)) * self.rng.standard_normal((P, M))
            return y
        a = ((q.reshape(P, N) + 255) / 2).astype(np.int64)
        y = np.zeros((P, M)); sr = self.sig * 4                              # noise of a row of 16
        for m in range(8):
            g = (2 * ((a >> m) & 1) - 1).astype(np.float32)
            for r in range(N // 16):
                off = g[:, 16 * r:16 * r + 16] @ o[:, 16 * r:16 * r + 16].T.astype(np.float32)   # (P, M) steps
                self.reads += off.size
                near = np.flatnonzero(np.abs(off).reshape(-1) > 1 - 7 * sr)
                if len(near) == 0:
                    continue
                v = off.reshape(-1)[near] + sr * self.rng.standard_normal(len(near))
                e = 2 * np.floor(v / 2 + 0.5)                                 # distance of the decoded count from the right one
                bad = e != 0
                if bad.any():
                    i = near[bad]; self.wrong += len(i)
                    pi, mi = i // M, i % M
                    np.add.at(y, (pi, mi), e[bad] * (1 << m) * net.s[n][mi, r // 8] * d[pi, r // 2])
        return y

def F2p(F):
    return 2 * ndtr(-F)

def score(z, lpc, tgt):
    lp = logp(z)
    k = kl(lpc, lp)
    return dict(kl=float(k.mean()), kl_rev=float(kl(lp, lpc).mean()), same_top=float((lp.argmax(-1) == lpc.argmax(-1)).mean()),
                loss=float(-np.take_along_axis(lp, tgt[..., None], -1).mean()))
