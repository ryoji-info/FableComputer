# lane check, part (2f): a test that lane err did not make. Its REPORT says (first lines, and item 20): "the errors of the unit improve nothing that a plain
# temperature does not improve better", from: mean output over noisy passes 1.889 (10 dB) against 1.969 clean, and 1.778 for the clean output at its best T.
# The fair comparison gives the averaged noisy output a temperature of its own as well. T is fitted on one half of the windows and tested on the other.
# usage: c2_mean.py <dB> <draws> <windows>
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
dB, draws, nw = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
P = C.windows(); x, y, part = [], [], []
for i, f in enumerate(P["files"]):
    b = np.frombuffer(open(f["file"], "rb").read(), np.uint8); a = f["held_out_from"]
    while a + 257 <= len(b):
        x.append(b[a:a + 256]); y.append(b[a + 1:a + 257]); part.append(i); a += 128
X, Y = np.array(x, np.int64), np.array(y, np.int64)
pick = np.sort(np.random.default_rng(12).choice(len(X), nw, replace=False)); X, Y = X[pick], Y[pick]
S = slice(128, 256); T_ = Y[:, S]
net = C.Net("ternary"); INSIDE = set(net.names[:-1])      # all matrices but the output head, as lane err's D2 (b) (changed at 10:37, before the first run of this file, after reading its d2_seeds.py)
sig = 0.0018486451795726732 * 10 ** ((42.5 - dB) / 20)
clean = np.concatenate([C.logp(net.forward(X[a:a + 16], "odd")[:, S]) for a in range(0, nw, 16)])
t0 = time.time(); mean = np.zeros_like(clean)
curve = {}
def lt(lp, T):
    z = lp / T; z = z - z.max(-1, keepdims=True); z = z - np.log(np.exp(z).sum(-1, keepdims=True))
    return -np.take_along_axis(z, T_[..., None], -1)[..., 0].mean(1)               # loss of every window
grid = np.exp(np.linspace(math.log(0.6), math.log(2.4), 61))
def tuned(lp):
    """loss of every window at the T that is best on the windows of the other half"""
    L = np.array([lt(lp, T) for T in grid]); h = np.arange(nw) % 2; r = np.empty(nw); Ts = []
    for k in (0, 1):
        j = int(L[:, h != k].mean(1).argmin()); r[h == k] = L[j, h == k]; Ts.append(float(grid[j]))
    return r, Ts
def report(m, k):
    lm = np.log(m)
    a, Ta = tuned(clean); b, Tb = tuned(lm); a1, b1 = lt(clean, 1.0), lt(lm, 1.0)
    d = b - a
    r = dict(draws=k, windows=nw, scored_bytes=nw * 128, clean_T1=float(a1.mean()), mean_T1=float(b1.mean()), clean_best_T=float(a.mean()), mean_best_T=float(b.mean()), T_clean=Ta, T_mean=Tb,
             difference=float(d.mean()), standard_error=float(d.std(ddof=1) / math.sqrt(nw)), windows_better=int((d < 0).sum()))
    print(f"{dB} dB, {k} passes, {nw} windows: loss at T = 1: clean {r['clean_T1']:.4f}, mean of the passes {r['mean_T1']:.4f}; each at its best T (fitted on the other half): clean {r['clean_best_T']:.4f} (T {Ta}), mean {r['mean_best_T']:.4f} (T {Tb}); "
          f"difference {r['difference']:+.4f} +- {r['standard_error']:.4f}, better in {r['windows_better']} of {nw} windows  ({time.time()-t0:.0f} s)", flush=True)
    return r
rows = []
for k in range(draws):
    for a in range(0, nw, 16):
        lp = C.logp(net.forward(X[a:a + 16], "odd", C.Analogue(sig, 50_000 + 1000 * k + a, only=INSIDE))[:, S])
        mean[a:a + 16] += np.exp(lp)
    if k + 1 in (1, 4, 16, 32, 64):
        rows.append(report(mean / (k + 1), k + 1))
json.dump(dict(made_by="lane check, c2_mean.py", label="a small ternary network (a second program)", dB=dB, sigma_cell=sig, rows=rows), open(os.path.join(HERE, "out", f"c2_mean_{dB:g}dB.json"), "w", encoding="utf-8"), indent=1)
