# lane check, part (2g): fixed errors of unequal arms inside the rebuilt network (one pattern of arm lengths per draw), my own injection:
# every read of a row of 16 is worked out: offset of the row from its 16 cells + thermal noise of hot arms, then decoding by parity.
# usage: c2_fixed.py       out\c2_fixed.jsonl (one line per case)
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "..", "err", "result_err.json"), encoding="utf-8"))
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
SL = A["numbers_taken_from_lane_design"]["slope"]
z = np.load(os.path.join(HERE, "out", "c2_tokens.npz")); X, Y = z["x"], z["y"]; S = slice(128, 256)
NET = C.Net("ternary")
def pattern(f, eps, rng):
    """fixed error of every cell of the network in steps at full burst; eps = rms length error in per cent (normal); zero cells of a row alternate high, low"""
    H, L = SL[f]["H"], SL[f]["L"]; o = {}
    for n, t in NET.t.items():
        t = t.astype(int); M, N = t.shape
        eP, eN = rng.normal(0, eps, t.shape), rng.normal(0, eps, t.shape)
        k = np.cumsum((t == 0).reshape(M, N // 16, 16), -1).reshape(M, N)
        Ph = np.where(t == 1, True, np.where(t == -1, False, k % 2 == 1)); Nh = np.where(t == 1, False, np.where(t == -1, True, k % 2 == 1))
        o[n] = (np.where(Ph, H, L) * eP - np.where(Nh, H, L) * eN).astype(np.float32)
    return o
cases = [("D16", "0.85", 2.0, 10, "D16 0.85 ps arms 2.0 % unequal, no trim"), ("D16", "0.40", 2.0, 6, "D16 0.40 ps arms 2.0 % unequal, no trim"),
         ("A8", "0.85", 2.0, 20, "A8 0.85 ps arms 2.0 % unequal, no trim"), ("A8", "0.40", 1.0, 20, "A8 0.40 ps arms 1.0 % unequal, no trim"), ("D16", "0.85", 1.0, 6, None)]
hot = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}
path = os.path.join(HERE, "out", "c2_fixed.jsonl")
done = {json.loads(l)["case"] for l in open(path, encoding="utf-8")} if os.path.exists(path) else set()
lpc = C.logp(NET.forward(X, "odd")[:, S])
# lane err scored 4 windows (512 positions) in D16 and 8 windows (1,024) in A8; here all 16 windows, and the first window of every Part beside them
half = np.arange(0, 16, 2)
for ci, (v, f, eps, draws, key) in enumerate(cases):
    name = key or f"{v} {f} ps arms {eps} % unequal, no trim"
    if name in done: continue
    t0 = time.time(); r, rh, w, n = [], [], 0, 0
    for k in range(draws):
        rng = np.random.default_rng(6_600_000 + 100 * ci + k)
        e = C.Fixed(v, pattern(f, eps, rng), hot[f], 6_700_000 + 100 * ci + k)
        zz = NET.forward(X, "odd", e)[:, S]
        r.append(C.score(zz, lpc, Y[:, S])); rh.append(C.score(zz[half], lpc[half], Y[half][:, S])); w += e.wrong; n += e.reads
        print(name, k, {a: round(b, 6) for a, b in r[-1].items()}, "wrong share", w / n if n else None, f"{time.time()-t0:.0f} s", flush=True)
    g = lambda rr, a: [float(np.mean([q[a] for q in rr])), float(np.std([q[a] for q in rr], ddof=1))]
    th = next((c for c in E["D1"]["cases"] if c["key"] == key and c.get("kl")), None)
    line = dict(case=name, version=v, friction_ps=f, eps_rms_percent=eps, draws=draws, positions=2048, kl=g(r, "kl"), same_top=g(r, "same_top"), kl_first_window_of_every_part=g(rh, "kl"), same_top_first_windows=g(rh, "same_top"),
                wrong=w, reads=n, share=w / n if n else None, err=None if th is None else dict(kl=th["kl"], same_top=th["same_top"], wrong=th["wrong_reads"], reads=th["reads"], positions=th["positions"], draws=th["draws"]))
    open(path, "a", encoding="utf-8").write(json.dumps(line) + "\n")
    print("==", name, "KL %.3e +- %.1e" % tuple(line["kl"]), "(first windows %.3e)" % line["kl_first_window_of_every_part"][0], "top changed %.2f %%" % (100 * (1 - line["same_top"][0])), "wrong share", line["share"],
          "| err:", None if th is None else (th["kl"]["mean"], round(100 * (1 - th["same_top"]["mean"]), 2), th["wrong_reads"] / th["reads"], th["positions"]), flush=True)
