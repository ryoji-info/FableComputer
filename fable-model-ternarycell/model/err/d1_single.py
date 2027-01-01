# -*- coding: utf-8 -*-
"""d1_single.py: what ONE wrong read does (D1 of PLAN8.md, Section 7).
usage: d1_single.py <network>     -> out\\d1_single_<network>.json
Every window gets exactly one wrong read of version D16 (off by one valid spacing, two counts), at a place drawn uniformly from
all reads of the pass (position 0 ... 255, matrix, output, row, slot).  Measured: KL(clean || with the error) added up over all
positions of the window from there on, and how many top tokens change.  For small rates p the mean KL per position must then be
p * (reads per token) * (mean total KL of one wrong read): compared with the sweep of d1_sweep.py."""
import sys, json, time, os
import numpy as np
import common8 as C
import unitnet8 as U
import torch

net = sys.argv[1]
eng = U.Engine(net); parts, pos, idx, tgt = C.held()
B, T = idx.shape
rep = 4; big = idx.repeat(rep, 1); z0 = eng.forward(idx); z0b = z0.repeat(rep, 1, 1)
names = eng.names; blocks = np.array([eng.m[n].M * eng.m[n].N // 32 for n in names], dtype=float)


class One(U.Base):
    """one wrong read per window"""
    def __init__(s, seed, slot=None, name=None):
        super().__init__(seed); n = B * rep
        s.mat = np.full(n, names.index(name)) if name else s.np.choice(len(names), n, p=blocks / blocks.sum()); s.tok = s.np.integers(0, T, n); s.slot = np.full(n, slot) if slot is not None else s.np.integers(0, 8, n)
        s.out = np.array([s.np.integers(0, eng.m[names[k]].M) for k in s.mat]); s.blk = np.array([s.np.integers(0, eng.m[names[k]].N // 32) for k in s.mat]); s.sg = s.np.choice([-1.0, 1.0], n)

    def add(s, name, m, q, d, y):
        k = names.index(name); r = np.nonzero(s.mat == k)[0]
        if len(r):
            y = y.clone(); i = torch.from_numpy(r * T + s.tok[r]); o = torch.from_numpy(s.out[r]); b = torch.from_numpy(s.blk[r])
            y[i, o] += torch.from_numpy((s.sg[r] * 2.0 ** (s.slot[r] + 1)).astype(np.float32)) * d[i, b] * m.s[o, b // 4]
        return y


def sample(passes, key, **kw):
    passes = int(os.environ.get("ERR_DRAWS", passes))                               # only for short tests of the program
    kl, ch, here, mats, slots, toks = [], [], [], [], [], []
    for r in range(passes):
        e = One(C.seed_of("single " + key, r), **kw); z = eng.forward(big, e)
        c = U.compare(z0b.reshape(-1, 256), z.reshape(-1, 256)); k = c["kl"].view(B * rep, T).numpy(); s = (1 - c["same"]).view(B * rep, T).numpy()
        after = np.arange(T)[None] >= e.tok[:, None]
        kl.append((k * after).sum(1)); ch.append((s * after).sum(1)); here.append(k[np.arange(B * rep), e.tok]); mats += [names[i] for i in e.mat]; slots.append(e.slot); toks.append(e.tok)
    return np.concatenate(kl), np.concatenate(ch), np.concatenate(here), np.array(mats), np.concatenate(slots), np.concatenate(toks)


def row(kl, ch, here):
    q = lambda a: float(np.quantile(kl, a))
    return dict(samples=len(kl), mean_total_kl=float(kl.mean()), standard_error=float(kl.std(ddof=1) / np.sqrt(len(kl))), median=q(0.5), quantile_90=q(0.9), quantile_99=q(0.99), largest=float(kl.max()), share_that_changes_a_top_token=float((ch > 0).mean()), changed_top_tokens_mean=float(ch.mean()), kl_at_the_position_itself=float(here.mean()))


t0 = time.time()
out = dict(what=__doc__, label="a small ternary network (one program)", network=net, time=time.strftime("%Y-%m-%d %H:%M:%S"), reads_per_token_D16=int(blocks.sum() * 16), reads_per_token_D1=int(blocks.sum() * 256))
out["by_slot"] = {}
for k in range(8):
    a = sample(8, "slot %d" % k, slot=k); out["by_slot"]["2^%d" % k] = row(*a[:3])
    print("place 2^%d:" % k, out["by_slot"]["2^%d" % k], flush=True)
a = sample(48, "any"); out["any_read"] = row(*a[:3]); print("any read", out["any_read"], flush=True)
out["by_matrix"] = {}
for kd in ("q", "k", "v", "o", "gate", "up", "down", "head"):
    m = np.array([n.split(".")[-1] == kd for n in a[3]]); out["by_matrix"][kd] = dict(row(a[0][m], a[1][m], a[2][m]), share_of_the_reads=float(sum(b for n, b in zip(names, blocks) if n.split(".")[-1] == kd) / blocks.sum()))
out["by_block"] = {}
for i in range(eng.L):
    m = np.array([n.startswith("b%d." % i) for n in a[3]]); out["by_block"][str(i)] = row(a[0][m], a[1][m], a[2][m])
mk = out["any_read"]["mean_total_kl"]
out["prediction"] = dict(rule="mean KL per position = p * reads per token * mean total KL of one wrong read (small p)", kl_per_position_over_p=mk * out["reads_per_token_D16"], standard_error=out["any_read"]["standard_error"] * out["reads_per_token_D16"])
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(os.path.join(C.HERE, "out", "d1_single_%s.json" % net), "w", encoding="utf-8"), indent=1)
print({k: v["mean_total_kl"] for k, v in out["by_matrix"].items()}, {k: v["mean_total_kl"] for k, v in out["by_block"].items()}); print(out["prediction"])
