# lane check, part (2h): lane err's question D3 (d), "does training with the errors switched on win the loss back?", with a program of my own and more than
# one run per setting. Lane err made ONE run per setting (250 steps) and compared losses on 2,048 positions; the differences are about 0.01 nats per byte.
# Here: several seeds per setting, all 121,600 held-out bytes, on the graphics card (through common\with_gpu.py).
# Start: lane err's trained latent weights (err\ck\ternary.pt, read only). Network, 8-bit blocks and ternary rule as described in err\net\README.md and, for the
# latent weights, in err\net8.py (threshold half the mean size of a group of 128, scale = mean size of the weights that are kept); the code here is my own.
# usage (inside the lock): c4_train.py <steps> <seeds, comma separated> <settings, comma separated: none, hot, 10dB, 5dB>
import json, math, os, sys, time
import numpy as np
import torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); ERR = os.path.join(HERE, "..", "err")
dev = "cuda" if torch.cuda.is_available() else "cpu"
steps, seeds, settings = int(sys.argv[1]), [int(s) for s in sys.argv[2].split(",")], sys.argv[3].split(",")
SIG = {"none": 0.0, "hot": 0.5 / 24, "10dB": 0.0018486451795726732 * 10 ** (32.5 / 20), "5dB": 0.0018486451795726732 * 10 ** (37.5 / 20)}
D, L, H, FF, CT = 256, 4, 4, 512, 256
P = json.load(open(os.path.join(ERR, "net", "positions8.json"), encoding="utf-8"))
raw = [np.frombuffer(open(f["file"], "rb").read(), np.uint8).astype(np.int64) for f in P["files"]]
cut = [f["held_out_from"] for f in P["files"]]
train = [torch.from_numpy(r[:c].copy()) for r, c in zip(raw, cut)]
hw = [r[a:a + 257] for r, c in zip(raw, cut) for a in range(c, len(r) - 256, 128)]
hold = torch.from_numpy(np.stack(hw)).to(dev)

class Tern(torch.autograd.Function):
    @staticmethod
    def forward(ctx, w):
        g = w.view(w.shape[0], -1, 128); m = g.abs().mean(-1, keepdim=True)
        t = (g / (m + 1e-12)).round().clamp(-1, 1)
        s = (g * t).sum(-1, keepdim=True) / t.abs().sum(-1, keepdim=True).clamp(min=1)
        return (t * s).view_as(w)
    @staticmethod
    def backward(ctx, g): return g
class Eight(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        b = x.reshape(*x.shape[:-1], -1, 32); d = b.abs().amax(-1, keepdim=True) / 255; d = torch.where(d == 0, torch.ones_like(d), d)
        return (((b / d + 255) / 2).round().mul(2).sub(255).clamp(-255, 255) * d).reshape(x.shape)
    @staticmethod
    def backward(ctx, g): return g
tern, eight = Tern.apply, Eight.apply

class Net:
    def __init__(self, state):
        self.p = {k: v.to(dev).float().clone().requires_grad_(True) for k, v in state.items()}
        hd = D // H; a = torch.arange(CT, device=dev).float()[:, None] / 10000 ** (torch.arange(0, hd, 2, device=dev).float() / hd)
        self.cos, self.sin = a.cos(), a.sin(); self.sig = 0.0; self.gen = torch.Generator(device=dev)
    def lin(self, n, x):
        W = tern(self.p[n + ".w"]); y = x @ W.T
        if self.sig > 0:                                        # version A8: normal noise of every read, summed over the reads of an output
            with torch.no_grad():
                dd = (x.reshape(-1, x.shape[-1] // 32, 32).abs().amax(-1) / 255) ** 2
                s2 = W.view(W.shape[0], -1, 128).abs().amax(-1) ** 2
                v = 32 * (255 * self.sig) ** 2 * (dd.view(dd.shape[0], -1, 4).sum(-1) @ s2.T)
                e = v.sqrt() * torch.randn(v.shape, device=dev, generator=self.gen)
            y = y + e.view_as(y)
        return y
    def norm(self, n, x): return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * self.p[n + ".g"]
    def rot(self, x):
        u, v = x.chunk(2, -1); T = x.shape[-2]; c, s = self.cos[:T], self.sin[:T]
        return torch.cat((u * c - v * s, u * s + v * c), -1)
    def __call__(self, tok, drop=0.0):
        B, T = tok.shape; dr = (lambda a: F.dropout(a, drop, True)) if drop > 0 else (lambda a: a)
        x = dr(self.p["emb"][tok])
        for i in range(L):
            b = f"blocks.{i}."; h = eight(self.norm(b + "n1", x))
            q, k, v = (self.lin(b + m, h).view(B, T, H, D // H).transpose(1, 2) for m in "qkv")
            a = F.scaled_dot_product_attention(self.rot(q), self.rot(k), v, is_causal=True).transpose(1, 2).reshape(B, T, D)
            x = x + dr(self.lin(b + "o", eight(a)))
            h = eight(self.norm(b + "n2", x))
            x = x + dr(self.lin(b + "down", eight(F.silu(self.lin(b + "gate", h)) * self.lin(b + "up", h))))
        return self.lin("head", eight(self.norm("nf", x)))

@torch.no_grad()
def evaluate(net, sig, draws, seed):
    keep = net.sig; net.sig = sig; net.gen.manual_seed(seed); r = 0
    for _ in range(draws):
        o = []
        for a in range(0, len(hold), 95):
            w = hold[a:a + 95]; z = net(w[:, :-1])[:, 128:].float()
            o.append(F.cross_entropy(z.reshape(-1, 256), w[:, 129:].reshape(-1), reduction="none").view(len(w), 128).mean(1))
        r = r + torch.cat(o) / draws
    net.sig = keep
    return r.cpu().numpy().astype(np.float64)                   # loss of every window

ck = torch.load(os.path.join(ERR, "ck", "ternary.pt"), weights_only=False, map_location="cpu")["net"]
base = Net(ck)
# test: the latent weights give the packed trits
z = np.load(os.path.join(ERR, "net", "ternary.npz")); by = z["t:b0.gate"].astype(int); M_, N_ = z["shape:b0.gate"]
tr = np.stack([(by // 3 ** k) % 3 for k in range(5)], 1).reshape(-1)[:M_ * N_].reshape(M_, N_) - 1
print("trits of b0.gate from the latent weights equal to the packed ones:", bool((torch.sign(tern(base.p["blocks.0.gate.w"])).detach().cpu().numpy() == tr).all()), "| device", dev, torch.__version__)
b0 = evaluate(base, 0.0, 1, 1); b0n = evaluate(base, SIG["10dB"], 2, 2)
print("before any fine-tune: clean %.4f, under 10 dB %.4f (all held-out bytes)" % (b0.mean(), b0n.mean()), flush=True)
path = os.path.join(HERE, "out", "c4_train.jsonl")
lens = np.array([len(t) - 257 for t in train], float)
for seed in seeds:
    for st in settings:
        t0 = time.time(); net = Net(ck); net.sig = SIG[st]; net.gen.manual_seed(1000 + seed); torch.manual_seed(seed); rng = np.random.default_rng([4711, seed])
        W = [v for k, v in net.p.items() if k.endswith(".w")]; R = [v for k, v in net.p.items() if not k.endswith(".w")]
        opt = torch.optim.AdamW([dict(params=W, weight_decay=0.05), dict(params=R, weight_decay=0.0)], lr=1e-3, betas=(0.9, 0.95))
        tl = []
        for i in range(steps):
            f = (i + 1) / 20 if i < 20 else 0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * (i - 20) / max(1, steps - 20)))
            for g in opt.param_groups: g["lr"] = 1e-3 * f
            pk = rng.choice(len(train), 16, p=lens / lens.sum()); w = torch.stack([train[j][(s := int(rng.integers(0, len(train[j]) - 256))):s + 257] for j in pk]).to(dev)
            loss = F.cross_entropy(net(w[:, :-1], 0.1).reshape(-1, 256), w[:, 1:].reshape(-1)); loss.backward()
            torch.nn.utils.clip_grad_norm_(list(net.p.values()), 1.0); opt.step(); opt.zero_grad(set_to_none=True); tl.append(loss.detach())
        r = dict(seed=seed, setting=st, steps=steps, train_loss_last_50=float(torch.stack(tl[-50:]).mean()), loss={})
        for name, s, d in (("clean", 0.0, 1), ("hot", SIG["hot"], 2), ("10dB", SIG["10dB"], 2), ("5dB", SIG["5dB"], 2)):
            v = evaluate(net, s, d, 77); r["loss"][name] = float(v.mean())
        r["seconds"] = round(time.time() - t0, 1); r["device"] = torch.cuda.get_device_name(0) if dev == "cuda" else dev; r["at"] = time.strftime("%H:%M:%S")
        open(path, "a", encoding="utf-8").write(json.dumps(r) + "\n"); print(json.dumps(r), flush=True)
