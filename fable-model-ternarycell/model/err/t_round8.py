# -*- coding: utf-8 -*-
"""t_round8.py: why the 64-bit numpy pass and the 32-bit engine differ (diagnostic for two failed tests of t_engine8.py).
usage: t_round8.py <network>      -> out\\t_round8_<network>.json
 (a) the engine against itself with the embedding moved by one part in 10^7 (about one unit of the last place of a 32-bit number)
 (b) the numpy pass of t_engine8 in 64 bits against the same pass in 32 bits
 (c) the numpy pass in 64 bits with the 8-bit values taken from the engine (same q, same d): what is left is arithmetic only
 (d) how many 8-bit values of the first matrix's input differ between the engine and the 64-bit pass"""
import os, sys, json, time
import numpy as np
import common8 as C, unitnet8 as U, pack8, data8
import torch

net = sys.argv[1]
eng = U.Engine(net); P = pack8.unpack(os.path.join(C.HERE, "net", net + ".npz"))
parts = data8.load(); pos = data8.windows(parts, 256, 1)[:4]
idx = torch.from_numpy(data8.fetch(parts, pos, 256))[:, :-1]
z = eng.forward(idx)
res = {}


def kl(a, b):
    c = U.compare(torch.as_tensor(a).reshape(-1, 256), torch.as_tensor(b).reshape(-1, 256))
    return dict(kl=float(c["kl"].mean()), same_top=float(c["same"].mean()), largest_logit_difference=float((torch.as_tensor(a) - torch.as_tensor(b)).abs().max()))


# (a)
e2 = U.Engine(net); g = torch.Generator(); g.manual_seed(3)
e2.emb = e2.emb * (1 + 1e-7 * torch.randn(e2.emb.shape, generator=g))
res["a: engine against itself, embedding moved by 1e-7 (relative)"] = kl(z, e2.forward(idx))


def np_forward(tok, dt, qsrc=None):
    c = P["cfg"]; T = len(tok); hd = c["D"] // c["H"]; k_ = [0]
    def norm(x, g): return x / np.sqrt((x ** 2).mean(-1, keepdims=True) + dt(1e-6)) * g.astype(dt)
    def mat(n, x):
        if qsrc is not None:
            q, d = qsrc[k_[0]]; k_[0] += 1
        else:
            xb = x.reshape(T, -1, 32); d = np.abs(xb).max(-1) / dt(255.0); d[d == 0] = 1.0
            q = np.clip(2 * np.rint((xb / d[..., None] + 255) / 2) - 255, -255, 255)
        t = P["t"][n].astype(dt); s = P["s"][n].astype(dt); M, N = t.shape
        Us = np.einsum("pbj,mbj->pmb", q.reshape(T, -1, 32).astype(dt), t.reshape(M, -1, 32))
        return (Us * d[:, None, :].astype(dt) * np.repeat(s, 4, 1)[None]).sum(-1)
    ang = (np.arange(T)[:, None] / 10000.0 ** (np.arange(0, hd, 2) / hd)[None]).astype(dt); co, si = np.cos(ang), np.sin(ang)
    def rope(x):
        u, v = x[..., :hd // 2], x[..., hd // 2:]
        return np.concatenate((u * co[:, None] - v * si[:, None], u * si[:, None] + v * co[:, None]), -1)
    x = P["emb"].astype(dt)[tok]
    for i in range(c["L"]):
        b = "b%d." % i; h = norm(x, P["g"][b + "n1"])
        q, k, v = [mat(b + n, h).reshape(T, c["H"], hd) for n in "qkv"]
        q, k = rope(q), rope(k)
        a = np.einsum("phc,ohc->hpo", q, k) / np.sqrt(dt(hd)); a = np.where(np.tril(np.ones((T, T), bool))[None], a, -np.inf)
        a = np.exp(a - a.max(-1, keepdims=True)); a /= a.sum(-1, keepdims=True)
        x = x + mat(b + "o", np.einsum("hpo,ohc->phc", a, v).reshape(T, -1))
        h = norm(x, P["g"][b + "n2"]); g, u = mat(b + "gate", h), mat(b + "up", h)
        x = x + mat(b + "down", g / (1 + np.exp(-g)) * u)
    return mat("head", norm(x, P["g"]["nf"]))


z64 = np.stack([np_forward(t.numpy(), np.float64) for t in idx[:2]])
z32 = np.stack([np_forward(t.numpy(), np.float32) for t in idx[:2]])
res["b: numpy pass, 64 bits against 32 bits"] = kl(z64, z32)
res["engine against the 64-bit pass (the failed test)"] = kl(z64, z[:2].numpy())


# (c) the engine's own 8-bit values, in the order in which the matrices take them (q, k, v share one input)
class Keep(U.Base):
    def __init__(s): super().__init__(0); s.got = {}
    def add(s, name, m, q, d, y):
        s.got[name] = (q.numpy().copy(), d.numpy().copy()); return y


kp = Keep(); eng.forward(idx[:2], kp)
order = []
for i in range(eng.L):
    order += ["b%d.%s" % (i, n) for n in ("q", "k", "v", "o", "gate", "up", "down")]
order += ["head"]
zc = []
for w in range(2):
    qs = [(kp.got[n][0].reshape(2, 256, -1)[w], kp.got[n][1].reshape(2, 256, -1)[w]) for n in order]
    zc.append(np_forward(idx[w].numpy(), np.float64, qs))
res["c: 64-bit pass with the engine's 8-bit values"] = kl(np.stack(zc), z[:2].numpy())
# (d)
xb = None
q64 = None
tok = idx[0].numpy(); x = P["emb"].astype(np.float64)[tok]; h = x / np.sqrt((x ** 2).mean(-1, keepdims=True) + 1e-6) * P["g"]["b0.n1"]
xb = h.reshape(256, -1, 32); d = np.abs(xb).max(-1) / 255.0; q64 = np.clip(2 * np.rint((xb / d[..., None] + 255) / 2) - 255, -255, 255).reshape(256, -1)
qe = kp.got["b0.q"][0].reshape(2, 256, -1)[0]
res["d: 8-bit values of the first input that differ between the engine and the 64-bit pass"] = dict(differ=int((q64 != qe).sum()), of=int(q64.size))
json.dump(dict(network=net, time=time.strftime("%Y-%m-%d %H:%M:%S"), results=res), open(os.path.join(C.HERE, "out", "t_round8_%s.json" % net), "w", encoding="utf-8"), indent=1)
for k, v in res.items():
    print(k, v)
