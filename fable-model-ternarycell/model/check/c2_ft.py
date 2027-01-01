# lane check, part (2e): how sure are the differences of about 0.01 nats per byte that lane err's D3 (d) rests on ("training with the errors on did not
# win the loss back") and its comparison of the ternary with the full-precision network?
# Every held-out byte is scored once: windows of 257 bytes that start every 128 bytes in the last tenth of each Part, positions 128 to 255 scored
# (err scored 2,048 of them: 16 windows). Paired differences between two networks, chance error from the scatter of the windows.
# usage: c2_ft.py     out\c2_ft.json (kept current after every pass)
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
P = C.windows(); path = os.path.join(HERE, "out", "c2_ft.json"); store = os.path.join(HERE, "out", "c2_ft_losses.npz")
x, y, part = [], [], []
for i, f in enumerate(P["files"]):
    b = np.frombuffer(open(f["file"], "rb").read(), np.uint8); a = f["held_out_from"]
    while a + 257 <= len(b):
        x.append(b[a:a + 256]); y.append(b[a + 1:a + 257]); part.append(i); a += 128
X, Y, part = np.array(x, np.int64), np.array(y, np.int64), np.array(part)
S = slice(128, 256)
print(len(X), "windows,", len(X) * 128, "scored bytes")
L = dict(np.load(store)) if os.path.exists(store) else {}
def losses(key, net, form, mk):
    if key in L:
        return L[key]
    t = time.time(); r = []
    for a in range(0, len(X), 16):
        e = None if mk is None else mk(a)
        lp = C.logp(net.forward(X[a:a + 16], form, e)[:, S])
        r.append(-np.take_along_axis(lp, Y[a:a + 16, S][..., None], -1)[..., 0].mean(1))
    L[key] = np.concatenate(r); np.savez(store, **L)
    print(f"{key}: loss {L[key].mean():.4f} +- {L[key].std(ddof=1)/np.sqrt(len(L[key])):.4f}  ({time.time()-t:.0f} s)", flush=True)
    return L[key]
hot = 0.5 / 24; ten = 0.0018486451795726732 * 10 ** (32.5 / 20)
seq = []
for n in ("full", "ternary", "ft_none", "ft_a8_hot", "ft_a8_10dB", "ft_counts", "ft_chip"):
    net = C.Net(n); form = "odd" if n != "full" else None
    losses(n + " | clean", net, form, None)
for n, errs in (("ft_none", ("hot", "10dB", "counts")), ("ft_a8_hot", ("hot",)), ("ft_a8_10dB", ("10dB",)), ("ft_counts", ("counts",))):
    net = C.Net(n)
    for e in errs:
        mk = dict(hot=lambda a: C.Analogue(hot, 31000 + a), counts=lambda a: C.Rate("D16", 1e-3, 33000 + a))
        mk["10dB"] = lambda a: C.Analogue(ten, 32000 + a)
        losses(f"{n} | {e}", net, "odd", mk[e])
def diff(a, b, sel=None):
    d = L[a] - L[b]
    if sel is not None: d = d[sel]
    return dict(a=a, b=b, difference=float(d.mean()), standard_error=float(d.std(ddof=1) / np.sqrt(len(d))), windows=len(d))
# the 16 windows of err are other cuts of the same text; what 16 windows can say: scatter of the mean difference over random sets of 16 windows, two per Part
rng = np.random.default_rng(3)
def scatter16(a, b, n=4000):
    d = L[a] - L[b]; r = []
    for _ in range(n):
        pick = np.concatenate([rng.choice(np.flatnonzero(part == p), 2, replace=False) for p in range(8)])
        r.append(d[pick].mean())
    return float(np.std(r))
pairs = [("ternary | clean", "full | clean"), ("ft_none | clean", "ternary | clean"), ("ft_a8_hot | clean", "ft_none | clean"), ("ft_a8_10dB | clean", "ft_none | clean"), ("ft_counts | clean", "ft_none | clean"), ("ft_chip | clean", "ft_none | clean"),
         ("ft_a8_hot | hot", "ft_none | hot"), ("ft_a8_10dB | 10dB", "ft_none | 10dB"), ("ft_counts | counts", "ft_none | counts")]
out = dict(made_by="lane check, c2_ft.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="a small ternary network (a second program)", windows=len(X), scored_bytes=len(X) * 128,
           loss={k: [float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))] for k, v in L.items()}, differences=[], per_part={})
for a, b in pairs:
    r = diff(a, b); r["scatter_of_16_windows"] = scatter16(a, b)
    out["differences"].append(r)
    print(f"{a} minus {b}: {r['difference']:+.4f} +- {r['standard_error']:.4f} nats per byte on {r['windows']} windows; 16 windows would scatter by {r['scatter_of_16_windows']:.4f}")
for i, f in enumerate(P["files"]):
    out["per_part"][f["part"]] = {k: float(v[part == i].mean()) for k, v in L.items() if "clean" in k}
print(json.dumps(out["per_part"], indent=1))
json.dump(out, open(path, "w", encoding="utf-8"), indent=1)
