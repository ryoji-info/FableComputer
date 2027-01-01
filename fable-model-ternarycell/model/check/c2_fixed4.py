# lane check: fixed errors of 2 % unequal arms (D16) on exactly the four windows that lane err scored (its d1_cases.py takes every fourth of the 16 windows),
# because the KL differs a lot from window to window. Same injection as c2_fixed.py (the function is repeated here: importing that file would start its runs).
# usage: c2_fixed4.py <draws>      out\c2_fixed4.json
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); draws = int(sys.argv[1])
E = json.load(open(os.path.join(HERE, "..", "err", "result_err.json"), encoding="utf-8"))
SL = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))["numbers_taken_from_lane_design"]["slope"]
z = np.load(os.path.join(HERE, "out", "c2_tokens.npz")); X, Y = z["x"][::4], z["y"][::4]; S = slice(128, 256)
NET = C.Net("ternary"); lpc = C.logp(NET.forward(X, "odd")[:, S]); hot = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}
def pattern(f, eps, rng):
    H, L = SL[f]["H"], SL[f]["L"]; o = {}
    for n, t in NET.t.items():
        t = t.astype(int); M, N = t.shape; eP, eN = rng.normal(0, eps, t.shape), rng.normal(0, eps, t.shape)
        k = np.cumsum((t == 0).reshape(M, N // 16, 16), -1).reshape(M, N)
        Ph = np.where(t == 1, True, np.where(t == -1, False, k % 2 == 1)); Nh = np.where(t == 1, False, np.where(t == -1, True, k % 2 == 1))
        o[n] = (np.where(Ph, H, L) * eP - np.where(Nh, H, L) * eN).astype(np.float32)
    return o
out = []
for ci, f in enumerate(("0.85", "0.40")):
    r, w, n = [], 0, 0; t0 = time.time()
    for k in range(draws):
        e = C.Fixed("D16", pattern(f, 2.0, np.random.default_rng(6_800_000 + 100 * ci + k)), hot[f], 6_900_000 + 100 * ci + k)
        r.append(C.score(NET.forward(X, "odd", e)[:, S], lpc, Y[:, S])); w += e.wrong; n += e.reads
    th = next(c for c in E["D1"]["cases"] if c["key"] == f"D16 {f} ps arms 2.0 % unequal, no trim")
    g = lambda a: [float(np.mean([q[a] for q in r])), float(np.std([q[a] for q in r], ddof=1))]
    m = dict(friction_ps=f, draws=draws, positions=512, kl=g("kl"), same_top=g("same_top"), share=w / n, err=dict(kl=th["kl"], same_top=th["same_top"], share=th["wrong_reads"] / th["reads"], draws=th["draws"]))
    m["difference_in_standard_errors"] = (m["kl"][0] - th["kl"]["mean"]) / float(np.hypot(m["kl"][1] / draws ** .5, th["kl"]["sd"] / th["draws"] ** .5)); out.append(m)
    print(f"{f} ps, 2 % unequal arms, D16, err's four windows: KL {m['kl'][0]:.3e} +- {m['kl'][1]:.1e} (err {th['kl']['mean']:.3e}), {m['difference_in_standard_errors']:+.1f} s.e.; top changed {100*(1-m['same_top'][0]):.2f} % (err {100*(1-th['same_top']['mean']):.2f}); wrong {m['share']:.3e} (err {m['err']['share']:.3e}); {time.time()-t0:.0f} s", flush=True)
    json.dump(dict(made_by="lane check, c2_fixed4.py", label="a small ternary network (a second program)", rows=out), open(os.path.join(HERE, "out", "c2_fixed4.json"), "w", encoding="utf-8"), indent=1)
