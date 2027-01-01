# lane check, part (2i): more samples of lane err's numbers with the rebuilt network, and one kind of error that neither lane looked at.
#  single   one wrong read of D16 per window (REPORT item 11: mean total KL 8.8e-4 +- 4.7e-5, median 4e-8, 5.6 % change a later top byte)
#  layers   errors put into the first block only: error over signal of the residual stream after every block (item 10: 1.4e-3 falls to 3.2e-4)
#  greedy   loops and first differences of the stored runs by err's own rules; likelihood of the stored texts under my copy of the full-precision network
#  dead     a share of cells that are dead (weight reads 0) or stuck at a random trit, one pattern per draw (new)
# usage: c2_more.py single|layers|greedy|dead       out\c2_more_<part>.json
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ERR = os.path.join(HERE, "..", "err")
E = json.load(open(os.path.join(ERR, "result_err.json"), encoding="utf-8"))
z = np.load(os.path.join(HERE, "out", "c2_tokens.npz")); X, Y = z["x"], z["y"]; S = slice(128, 256)
NET = C.Net("ternary")
def save(name, d):
    d = dict(made_by="lane check, c2_more.py " + name, label="a small ternary network (a second program)", time=time.strftime("%Y-%m-%d %H:%M:%S"), **d)
    json.dump(d, open(os.path.join(HERE, "out", f"c2_more_{name}.json"), "w", encoding="utf-8"), indent=1)

class One:
    form = "odd"
    def __init__(self, seed):
        r = np.random.default_rng(seed); n = len(X)
        size = np.array([NET.t[k].size for k in NET.names], float)
        self.m = r.choice(len(NET.names), n, p=size / size.sum()); self.p = r.integers(0, 256, n); self.slot = r.integers(0, 8, n); self.sg = r.choice([-1, 1], n); self.u = r.random((n, 2))
    def __call__(self, net, n, q, d):
        y = np.zeros((len(X) * 256, net.W[n].shape[0])); k = net.names.index(n)
        for w in np.flatnonzero(self.m == k):
            M, N = net.t[n].shape; o, b = int(self.u[w, 0] * M), int(self.u[w, 1] * (N // 32)); i = w * 256 + self.p[w]
            y[i, o] += self.sg[w] * 2 * 2 ** self.slot[w] * d[i, b] * net.s[n][o, b // 4]
        return y

def single(passes=96):
    c = C.logp(NET.forward(X, "odd")); tot, ch = [], []; blk = []
    for k in range(passes):
        e = One(300_000 + k); lp = C.logp(NET.forward(X, "odd", e)); kk = C.kl(c, lp); aft = np.arange(256)[None] >= e.p[:, None]
        tot += list((kk * aft).sum(1)); ch += list(((lp.argmax(-1) != c.argmax(-1)) & aft).any(1)); blk += [NET.names[i] for i in e.m]
    tot, ch = np.array(tot), np.array(ch); first = np.array([b.startswith("b0") for b in blk]); a = E["D1"]["single_read"]["any_read"]
    r = dict(samples=len(tot), mean_total_kl=float(tot.mean()), standard_error=float(tot.std(ddof=1) / math.sqrt(len(tot))), median=float(np.median(tot)), quantile_99=float(np.quantile(tot, .99)), share_that_changes_a_later_top_byte=float(ch.mean()), mean_first_block=float(tot[first].mean()),
             err=dict(mean=a["mean_total_kl"], standard_error=a["standard_error"], median=a["median"], quantile_99=a["quantile_99"], share=a["share_that_changes_a_top_token"], first_block=E["D1"]["single_read"]["by_block"]["0"]["mean_total_kl"]))
    print(json.dumps(r, indent=1)); save("single", r)

def layers(draws=12):
    only = {n for n in NET.names if n.startswith("b0.")}; k0 = []; z0 = NET.forward(X, "odd", keep=k0); r = np.zeros(4); g = np.zeros((2, 4)); lg = 0
    for k in range(draws):
        k1 = []; z1 = NET.forward(X, "odd", C.Rate("D16", 1e-3, 400_000 + k, only=only), keep=k1)
        for i in range(4):
            e = float(((k1[i] - k0[i]).astype(float) ** 2).mean()); s = float((k0[i].astype(float) ** 2).mean()); g[0, i] += e / draws; g[1, i] = s
        lg += float(((z1 - z0).astype(float) ** 2).mean() / (z0.astype(float) ** 2).mean()) / draws
    rows = [x for x in E["D1"]["layers"]["rows"] if "D16" in x["errors"]]
    r = dict(draws=draws, error_over_signal_after_block=[float(a / b) for a, b in zip(g[0], g[1])], growth_of_the_error_from_block_0_to_3=float(g[0, 3] / g[0, 0]), growth_of_the_stream=float(g[1, 3] / g[1, 0]), logits=lg, err=rows[:3])
    # which block matters most: KL with the errors in one block only, wrong counts at 1e-3 and dense noise at 15 dB (lane arch's scale)
    c = C.logp(z0[:, S]); r["kl_by_block"] = {}
    for nm, mk in (("D16 p=1e-3", lambda k, o: C.Rate("D16", 1e-3, 420_000 + k, only=o)), ("analogue 15 dB", lambda k, o: C.Analogue(0.0018486451795726732 * 10 ** (27.5 / 20), 440_000 + k, only=o))):
        for b in range(4):
            o = {n for n in NET.names if n.startswith(f"b{b}.")}
            v = [C.score(NET.forward(X, "odd", mk(100 * b + k, o))[:, S], c, Y[:, S])["kl"] for k in range(draws)]
            r["kl_by_block"][f"{nm}, block {b}"] = [float(np.mean(v)), float(np.std(v, ddof=1) / math.sqrt(draws))]
    print(json.dumps(r["kl_by_block"], indent=1)); print(json.dumps(r, indent=1)[:2500]); save("layers", r)

def looped(g, tail=256, longest=128, share=0.95):
    e = g[-tail:]
    for p in range(1, min(longest, len(e) // 2) + 1):
        if (e[p:] == e[:-p]).mean() >= share: return p
    return 0

def greedy():
    rd = os.path.join(ERR, "out", "runs_ternary"); full = C.Net("full"); GB = np.load(os.path.join(rd, "clean_8x20.npz"))["g"]; pr = X[::2, :128]; out = {}
    f = {"clean greedy, 8 prompts, batch of 160": None, "greedy rate D16 p=1e-06": "greedy_rate_D16_p_1e_06", "greedy rate D16 p=1e-04": "greedy_rate_D16_p_1e_04", "greedy rate D16 p=1e-03": "greedy_rate_D16_p_1e_03", "greedy rate D16 p=1e-02": "greedy_rate_D16_p_1e_02",
         "greedy analogue 40.0 dB": "greedy_analogue_40_0_dB", "greedy analogue 30.0 dB": "greedy_analogue_30_0_dB", "greedy analogue 20.0 dB": "greedy_analogue_20_0_dB", "greedy analogue 10.0 dB": "greedy_analogue_10_0_dB", "sampler T=0.3": "sampler_T_0_3"}
    for key, fn in f.items():
        g = GB[:8] if fn is None else np.load(os.path.join(rd, fn + ".npz"))["g"]; e = next(x for x in E["D1"]["greedy"] if x["key"] == key)
        lp = np.array([looped(a) for a in g]); full_t = np.concatenate([np.tile(pr, (len(g) // 8, 1)), g.astype(np.int64)], 1); s = []
        use = np.arange(len(g)) if len(g) == 8 else np.arange(0, len(g), 2)[:80]              # every second run
        for a in range(0, 512, 128):
            w = full_t[use, a:a + 256]
            if w.shape[1] < 129: break
            for b in range(0, len(use), 16):
                l = C.logp(full.forward(w[b:b + 16, :-1], None)); s.append(np.take_along_axis(l, w[b:b + 16, 1:, None], -1)[:, 127:, 0])
        d = (g != GB[:len(g)]); fd = np.where(d.any(1), d.argmax(1), 512); ac = e.get("against_clean") or {}
        out[key] = dict(runs=len(g), in_a_loop=float((lp > 0).mean()), loops=int((lp > 0).sum()), judged_runs=len(use), log_probability_full_precision=float(np.concatenate([q.reshape(-1) for q in s]).mean()), left_within_512=float((fd < 512).mean()), median_first_difference=float(np.median(fd)),
                        err=dict(in_a_loop=e["text"]["share_in_a_loop"], log_probability_full_precision=e.get("log_probability_full_precision_reference"), left=ac.get("left_within_512"), median=ac.get("median_first_difference")))
        print(key, json.dumps(out[key]), flush=True)
    save("greedy", dict(rows=out, note="the 8 clean runs are the only different clean runs: 160 rows are 20 copies of them", identical_copies=int((GB == np.tile(GB[:8], (20, 1))).all(1).sum())))

def dead(draws=10):
    c = C.logp(NET.forward(X, "odd")[:, S]); W0 = {k: v.copy() for k, v in NET.W.items()}; rows = []
    for kind in ("dead (reads 0)", "stuck at a random trit"):
        for f in (1e-5, 1e-4, 1e-3, 1e-2):
            r = []; cells = 0
            for k in range(draws):
                rng = np.random.default_rng(500_000 + k + int(1e7 * f))
                for n in NET.names:
                    t = NET.t[n]; m = int(rng.binomial(t.size, f)); i = rng.integers(0, t.size, m); cells += m
                    new = np.zeros(m) if kind.startswith("dead") else rng.integers(-1, 2, m)
                    w = W0[n].copy(); a, b = i // t.shape[1], i % t.shape[1]; w[a, b] = new * NET.s[n][a, b // 128]; NET.W[n] = w
                r.append(C.score(NET.forward(X, "odd")[:, S], c, Y[:, S]))
            for n in NET.names: NET.W[n] = W0[n]
            rows.append(dict(kind=kind, share=f, cells_per_draw=cells / draws, kl=[float(np.mean([q["kl"] for q in r])), float(np.std([q["kl"] for q in r], ddof=1))], top_changed=float(1 - np.mean([q["same_top"] for q in r]))))
            print(rows[-1], flush=True); save("dead", dict(rows=rows, draws=draws, positions=2048))
if __name__ == "__main__":
    dict(single=single, layers=layers, greedy=greedy, dead=dead)[sys.argv[1]]()
