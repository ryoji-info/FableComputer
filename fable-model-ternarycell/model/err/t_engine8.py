# -*- coding: utf-8 -*-
"""t_engine8.py: tests of the engine (unitnet8.py) before it is used.  usage: t_engine8.py <network name>
Writes out\\t_engine8.json.
 1 packed network against the training form (same tokens): largest difference of the logits, KL
 2 packed network against a numpy-only forward pass written from the description in unitnet8.py
 3 the block sums of the engine against lane arch's bit-exact unit (arch\\unit8.py, imported read-only): D1, D16, A2 without noise
 4 the error of a rounded read does not depend on the count: distribution of block errors of my Reads class (noise -> pmf) against
   lane arch's full path (digits, counts, noise, decoding), for D16, D8, A2, D1 at a noise that gives many wrong reads
 5 rate errors: number and mean square against the closed form (arch: mean_square_in_d2)
 6 Analogue: standard deviation against lane arch's AN8 path
 7 Fixed: block errors with fixed offsets against lane arch's full path with the same offsets (exact without thermal noise)
 8 one token after another with the cache gives the logits of the whole sequence"""
import os, sys, json, time, importlib.util
import numpy as np
import unitnet8 as U
import data8, pack8
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("arch_unit8", os.path.join(HERE, "..", "arch", "unit8.py"))
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
name = sys.argv[1]
res = []


def say(n, ok, detail):
    res.append(dict(name=n, passed=bool(ok), detail=detail)); print("PASS" if ok else "FAIL", n, "|", detail, flush=True)


eng = U.Engine(name)
parts = data8.load()
pos = data8.windows(parts, 256, 1)[:4]
w = torch.from_numpy(data8.fetch(parts, pos, 256)); idx = w[:, :-1]
z = eng.forward(idx)

# 1 ------------------------------------------------------------------------------------------------ training form
ck = os.path.join(HERE, "ck", eng.cfg["tag"] + ".pt")
if os.path.exists(ck):
    import net8
    c = eng.cfg
    net = net8.Net(c["D"], c["L"], c["H"], c["FF"], c["ctx"], bool(c["ternary"])); net.load_state_dict(torch.load(ck, weights_only=False)["net"]); net.eval()
    with torch.no_grad():
        zt = net(idx)
    k = float(U.compare(zt.reshape(-1, 256), z.reshape(-1, 256))["kl"].mean())
    say("packed network against the training form (limit KL 1e-4: the packing rounds scales and embedding to 16 bits, and the packed network is the one that is tested)", k < 1e-4, "largest difference of a logit %.2e, mean KL %.1e" % (float((zt - z).abs().max()), k))

# 2 ------------------------------------------------------------------------------------------------ numpy only
P = pack8.unpack(os.path.join(HERE, "net", name + ".npz"))


def np_forward(tok):
    c = P["cfg"]; T = len(tok); hd = c["D"] // c["H"]
    def norm(x, g): return x / np.sqrt((x ** 2).mean(-1, keepdims=True) + 1e-6) * g
    def mat(n, x):
        xb = x.reshape(T, -1, 32); d = np.abs(xb).max(-1) / 255.0; d[d == 0] = 1.0
        q = np.clip(2 * np.rint((xb / d[..., None] + 255) / 2) - 255, -255, 255).astype(np.int64)
        t = P["t"][n].astype(np.int64); s = P["s"][n].astype(np.float64); M, N = t.shape
        Us = np.einsum("pbj,mbj->pmb", q, t.reshape(M, -1, 32))                                            # whole numbers
        return (Us * d[:, None, :] * np.repeat(s, 4, 1)[None]).sum(-1)
    ang = np.arange(T)[:, None] / 10000.0 ** (np.arange(0, hd, 2) / hd)[None]; co, si = np.cos(ang), np.sin(ang)
    def rope(x):
        u, v = x[..., :hd // 2], x[..., hd // 2:]
        return np.concatenate((u * co[:, None] - v * si[:, None], u * si[:, None] + v * co[:, None]), -1)
    x = P["emb"].astype(np.float64)[tok]
    for i in range(c["L"]):
        b = "b%d." % i; h = norm(x, P["g"][b + "n1"])
        q, k, v = [mat(b + n, h).reshape(T, c["H"], hd) for n in "qkv"]
        q, k = rope(q), rope(k)
        a = np.einsum("phc,ohc->hpo", q, k) / np.sqrt(hd); a = np.where(np.tril(np.ones((T, T), bool))[None], a, -np.inf)
        a = np.exp(a - a.max(-1, keepdims=True)); a /= a.sum(-1, keepdims=True)
        x = x + mat(b + "o", np.einsum("hpo,ohc->phc", a, v).reshape(T, -1))
        h = norm(x, P["g"][b + "n2"]); g, u = mat(b + "gate", h), mat(b + "up", h)
        x = x + mat(b + "down", g / (1 + np.exp(-g)) * u)
    return mat("head", norm(x, P["g"]["nf"]))


if eng.tern:
    zn = np.stack([np_forward(t.numpy()) for t in idx[:2]])
    k = float(U.compare(torch.from_numpy(zn).reshape(-1, 256), z[:2].reshape(-1, 256))["kl"].mean())
    same = float((torch.from_numpy(zn).argmax(-1) == z[:2].argmax(-1)).double().mean())
    say("numpy-only forward pass (whole numbers, 64 bits) against the engine (32 bits)", k < 1e-5, "512 positions: largest difference of a logit %.2e, mean KL %.1e, same top token %.4f" % (float(np.abs(zn - z[:2].numpy()).max()), k, same))

    # 3 to 7 --------------------------------------------------------------------------------------- against lane arch's unit
    rng = np.random.default_rng(5)
    tap = {}
    eng.forward(idx, U.Reads(U.rate_pmf(0.0), "D16", 0), tap=tap)
    x = eng.norm("b1.n1", tap["res"][0])[::7][:120]                                                         # real activations of the network
    m = eng.m["b1.q"]; tt = m.t.numpy().astype(np.int8)
    q, d = eng.quant(x); q80, d80 = eng.quant(x, "q80")
    ref = np.einsum("pbj,mbj->pmb", q.numpy().astype(np.int64).reshape(len(q), -1, 32), tt.astype(np.int64).reshape(m.M, -1, 32))
    ref80 = np.einsum("pbj,mbj->pmb", q80.numpy().astype(np.int64).reshape(len(q), -1, 32), tt.astype(np.int64).reshape(m.M, -1, 32))
    T_, Q_ = np.broadcast_to(tt[None], (len(q),) + tt.shape), np.broadcast_to(q.numpy().astype(np.int32)[:, None], (len(q),) + tt.shape)
    Q8 = np.broadcast_to(q80.numpy().astype(np.int32)[:, None], Q_.shape)
    ok, n = True, 0
    for code, K, R, Qx in (("SG1", 16, ref, Q_), ("SG2", 16, ref, Q_), ("OO1", 1, ref80, Q8), ("OO2", 4, ref80, Q8)):
        got, _ = A.unit_block_sums(T_, Qx, code, K); ok &= bool((got == R).all()); n += R.size
    y_ref = (ref * (d.numpy()[:, None, :].astype(np.float64) * np.repeat(m.s.numpy(), 4, 1)[None])).sum(-1)
    y_eng = eng.lins(["b1.q"], x, None)[0].numpy()
    say("block sums of real activations through lane arch's unit without noise", ok, "%d block sums (D16, A2, D1, A2-OO-K4) equal the whole-number result; engine's y against them: largest difference %.1e of rms %.2f" % (n, np.abs(y_ref - y_eng).max(), y_ref.std()))

    for ver, sr in (("D16", 0.55), ("D8", 0.7), ("A2", 0.22), ("D1", 0.30), ("D16-SG-plain", 0.3)):
        code, K, mode = U.VERSIONS[ver]; sc = sr / np.sqrt(K)
        R0, Qx = (ref, Q_) if A.CODES[code]["form"] == "odd" else (ref80, Q8)
        got, wr = A.unit_block_sums(T_, Qx, code, K, mode=mode, sigma_cell=sc, rng=rng)
        ea = (got - R0).reshape(-1)
        unit = U.CODES[code]["unit"]
        r = U.Reads(U.normal_pmf(sr / unit, 2.0 if mode == "parity" else 1.0), ver, 3)
        c_, v_ = r.tab if r.tab is not None else r.block_table()
        mine = v_[torch.searchsorted(c_, torch.rand(ea.size, generator=r.gen, dtype=torch.float64)).clamp_(max=len(v_) - 1)].numpy()
        va, vm = ea.var(), mine.var()
        qs = [0.5, 0.75, 0.9, 0.99, 0.999]
        say("block errors of %s with noise %.2f steps a read: lane arch's full path against my distribution" % (ver, sr), abs(va / vm - 1) < 0.03 and abs(wr / r.p - 1) < 0.02,
            "wrong reads %.5f (full path, %d reads) and %.5f; rms %.2f and %.2f; quantiles of |e| %s and %s" % (wr, ea.size * (32 // K) * len(U.CODES[code]["place"]), r.p, va ** .5, vm ** .5, np.quantile(np.abs(ea), qs), np.quantile(np.abs(mine), qs)))
    # 5
    for ver, p in (("D16", 1e-3), ("D1", 1e-4), ("A2", 1e-3)):
        code, K, mode = U.VERSIONS[ver]
        r = U.Reads(U.rate_pmf(p), ver, 11); one = U.Mat(np.ones((512, 128), dtype=np.int8), np.ones((512, 1), dtype=np.float32))
        dd = torch.ones(8000, 4); y0 = torch.zeros(8000, 512)
        y1 = r.add("x", one, None, dd, y0)
        want = 4 * r.rows * p * sum(x * x for x in r.place); got = float((y1.double() ** 2).mean())
        say("rate errors %s p %.0e" % (ver, p), abs(got / want - 1) < 0.03 and abs(r.wrong / (r.reads * p) - 1) < 0.02, "%d wrong of %d reads (expected %.0f); mean square of a sum of 4 blocks %.4g, closed form %.4g" % (r.wrong, r.reads, r.reads * p, got, want))
        r2 = U.Reads(U.rate_pmf(p), ver, 12); r2.tab = r2.block_table(); y2 = r2.add("x", one, None, dd, y0)
        say("rate errors %s p %.0e, dense way" % (ver, p), abs(float((y2.double() ** 2).mean()) / want - 1) < 0.03, "mean square %.4g" % float((y2.double() ** 2).mean()))
    # 6
    sc = 0.0208
    got, _ = A.unit_block_sums(T_, Q_, "AN8", 16, sigma_cell=sc, rng=rng)
    ya = ((got - ref) * (d.numpy()[:, None, :] * np.repeat(m.s.numpy(), 4, 1)[None])).sum(-1)
    an = U.Analogue(sc, 5); st = an.std(m, d).numpy()
    zz = ya / st
    y3 = an.add("b1.q", m, q, d, torch.zeros(len(q), m.M)).numpy() / st
    say("Analogue (A8) against lane arch's AN8 path", abs(zz.std() - 1) < 0.02 and abs(y3.std() - 1) < 0.02, "error over my standard deviation: rms %.4f (full path), %.4f (engine), %d outputs" % (zz.std(), y3.std(), zz.size))
    # 7
    off = U.draw_offsets(eng, dict(H=-0.0327, L=-0.0243), 3.0, 9)
    for ver in ("D16", "A2", "D1", "D16-SG-plain"):
        code, K, mode = U.VERSIONS[ver]; form = A.CODES[code]["form"]
        qq, dq, R0, Qx = (q, d, ref, Q_) if form == "odd" else (q80, d80, ref80, Q8)
        got, wr = A.unit_block_sums(T_, Qx, code, K, mode=mode, offsets=off["b1.q"].numpy().astype(np.float64)[None] * (3.0 if ver == "D1" else 1.0), rng=rng)
        ya = ((got - R0) * (dq.numpy()[:, None, :] * np.repeat(m.s.numpy(), 4, 1)[None])).sum(-1)
        fx = U.Fixed({"b1.q": off["b1.q"] * (3.0 if ver == "D1" else 1.0)}, ver, 0.0, 1)
        fx.sig = 1e-12
        y4 = fx.add("b1.q", m, qq, dq, torch.zeros(len(q), m.M)).numpy()
        n_diff = float(np.mean(np.abs(y4 - ya) > 1e-3 * ya.std() + 1e-9))
        say("Fixed errors of cells, %s, against lane arch's full path" % ver, n_diff < 1e-3 and abs(fx.wrong / max(fx.reads, 1) - wr) < 1e-5 + 1e-3 * wr, "wrong reads %.6f and %.6f; outputs that differ %.1e of %d (reads that lie on a threshold)" % (wr, fx.wrong / fx.reads, n_diff, ya.size))

# 8 ------------------------------------------------------------------------------------------------ the cache
keep = []
tok = eng.generate(idx[:, :40], 60, lambda z, t: idx[:, 40 + t], look=lambda z, n, t: keep.append(z.clone()))
zc = torch.stack(keep, 1); zs = z[:, 39:99]
kc = U.compare(zs.reshape(-1, 256), zc.reshape(-1, 256)); say("one token after another against the whole sequence (limit KL 1e-5: rounding differences of 32-bit numbers turn over single 8-bit values)", float(kc["kl"].mean()) < 1e-5, "60 steps of %d sequences: mean KL %.1e, same top token %.4f, largest difference of a logit %.1e" % (len(idx), float(kc["kl"].mean()), float(kc["same"].mean()), float((zc - zs).abs().max())))
json.dump(dict(network=name, time=time.strftime("%Y-%m-%d %H:%M:%S"), python=sys.version.split()[0], torch=torch.__version__, numpy=np.__version__, tests=res), open(os.path.join(HERE, "out", "t_engine8_%s.json" % name), "w", encoding="utf-8"), indent=1)
print("%d of %d passed" % (sum(r["passed"] for r in res), len(res)))
