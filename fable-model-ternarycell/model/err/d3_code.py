# -*- coding: utf-8 -*-
"""d3_code.py: D3 (a) and (b) of PLAN8.md, Section 7: what the parity of a count, repeated reads and a majority of three correct.
usage: d3_code.py closed            closed forms for one read, checked by drawing (no network)      -> out\\d3_code.json
       d3_code.py net <network>     the same ways of reading inside the small network, 20 draws     -> out\\d3_code_<network>.jsonl

A row of K cells with a burst in every slot (sign input): each of the n nonzero cells adds +1 or -1, so the count c has the parity
of n, which is known because the weights are held.  Valid counts lie two steps apart.  The read is v = c + x with x normal(0, sigma)
in steps.  Ways of reading (the error of the result does not depend on c, only on x):
  plain            nearest whole number                                                         wrong if |x| > 0.5
  parity           nearest whole number of the right parity                                     wrong if |x| > 1
  detect, repeat   nearest whole number; if its parity is wrong, read again until it is right   wrong if 1.5 < |x| < 2.5, ...
  mean of M        parity decoding of the mean of M reads                                        sigma / sqrt(M)
  majority         three parity decodings, the middle one (majority gates on a thermometer code)  two of three wrong on one side
  plain majority   three plain decodings, the middle one"""
import os, sys, json, math, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = 12


def phi_up(a):
    return 0.5 * math.erfc(a / math.sqrt(2))


def between(lo, hi, s):
    """P(lo < x < hi) for x normal(0, s), exact in the tails"""
    if lo < 0 < hi:
        return 1 - phi_up(hi / s) - phi_up(-lo / s)
    if hi <= 0:
        lo, hi = -hi, -lo
    return phi_up(lo / s) - phi_up(hi / s)


def pmf(way, s):
    """-> (array over e = -R ... R in steps of the count, reads per result); every way gives the error of the result in steps"""
    e = np.arange(-R, R + 1); p = np.zeros(len(e)); reads = 1.0
    if way == "plain":
        p = np.array([between(k - 0.5, k + 0.5, s) for k in e])
    elif way == "parity" or way.startswith("mean of"):
        M = 1 if way == "parity" else int(way.split()[2]); s = s / math.sqrt(M); reads = M
        p = np.array([between(k - 1, k + 1, s) if k % 2 == 0 else 0.0 for k in e])
    elif way == "plain mean of 3":
        s = s / math.sqrt(3); reads = 3; p = np.array([between(k - 0.5, k + 0.5, s) for k in e])
    elif way == "detect, repeat":
        p = np.array([between(k - 0.5, k + 0.5, s) if k % 2 == 0 else 0.0 for k in e]); reads = 1 / p.sum(); p = p / p.sum()
    elif way in ("majority of 3", "plain majority of 3"):
        q, _ = pmf("parity" if way == "majority of 3" else "plain", s); reads = 3
        up = np.concatenate((np.cumsum(q[::-1])[::-1], [0.0]))                                    # P(e >= k)
        med = lambda u: u * u * (3 - 2 * u)                                                         # P(middle of three >= k)
        g = med(up); p = np.maximum(g[:-1] - g[1:], 0)
        # negative side by symmetry (keeps the digits of small tails)
        p[:R] = p[R + 1:][::-1]; p[R] = 1 - 2 * p[R + 1:].sum()
    else:
        raise ValueError(way)
    return p, reads


WAYS = ["plain", "parity", "detect, repeat", "mean of 2", "mean of 3", "mean of 4", "majority of 3", "plain mean of 3", "plain majority of 3"]


def wrong(p):
    return float(p[:R].sum() + p[R + 1:].sum())


def draw(way, s, n, rng):
    """the same by drawing: n results -> share of wrong results, reads per result"""
    par = lambda x: 2 * np.rint(x / 2); pl = np.rint
    if way == "plain": return float(np.mean(pl(rng.normal(0, s, n)) != 0)), 1.0
    if way == "parity": return float(np.mean(par(rng.normal(0, s, n)) != 0)), 1.0
    if way.startswith("mean of"): M = int(way.split()[2]); return float(np.mean(par(rng.normal(0, s, (n, M)).mean(1)) != 0)), M
    if way == "plain mean of 3": return float(np.mean(pl(rng.normal(0, s, (n, 3)).mean(1)) != 0)), 3
    if way == "majority of 3": return float(np.mean(np.median(par(rng.normal(0, s, (n, 3))), 1) != 0)), 3
    if way == "plain majority of 3": return float(np.mean(np.median(pl(rng.normal(0, s, (n, 3))), 1) != 0)), 3
    out = np.zeros(n); todo = np.arange(n); reads = 0
    while len(todo):
        x = pl(rng.normal(0, s, len(todo))); reads += len(todo); ok = x % 2 == 0; out[todo[ok]] = x[ok]; todo = todo[~ok]
    return float(np.mean(out != 0)), reads / n


if __name__ == "__main__" and sys.argv[1] == "closed":
    rng = np.random.default_rng(8); rows = []
    for s in (0.0833, 0.125, 0.18, 0.25, 0.30, 0.35, 0.40, 0.46, 0.50, 0.60, 0.80, 0.90):
        for w in WAYS:
            p, r = pmf(w, s); pw = wrong(p); n = 2_000_000
            d, rd = draw(w, s, n, rng) if s >= 0.25 else (None, None)
            z = None if d is None or pw * n < 5 else (d - pw) / math.sqrt(pw * (1 - pw) / n)
            rows.append(dict(sigma_row_steps=s, way=w, wrong_results=pw, reads_per_result=r, mean_square_error_steps2=float((p * np.arange(-R, R + 1) ** 2).sum()), drawn=d, drawn_reads=rd, drawn_results=n if d is not None else None, deviation_in_standard_errors=z))
        print("sigma %.3f: " % s + "; ".join("%s %.1e (%.2f reads)" % (x["way"], x["wrong_results"], x["reads_per_result"]) for x in rows[-len(WAYS):]), flush=True)
    dev = [abs(x["deviation_in_standard_errors"]) for x in rows if x["deviation_in_standard_errors"] is not None]
    json.dump(dict(what=__doc__, label="arithmetic of one read, closed forms checked by drawing", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=rows, largest_deviation_in_standard_errors=max(dev), compared=len(dev)), open(os.path.join(HERE, "out", "d3_code.json"), "w", encoding="utf-8"), indent=1)
    print("closed forms against drawing: %d compared, largest deviation %.1f standard errors" % (len(dev), max(dev)))

if __name__ == "__main__" and sys.argv[1] == "net":
    import common8 as C, unitnet8 as U
    net = sys.argv[2]; eng = U.Engine(net); st = C.Store("d3_code_" + net); parts, pos, idx, tgt = C.held(); z0 = eng.forward(idx)
    for K in (16,):
        for s in (0.25, 0.35, 0.46, 0.60, 0.90):
            for w in WAYS:
                key = "K=%d sigma_row=%.2f %s" % (K, s, w)
                if os.environ.get("ERR_STOP_AT") and time.strftime("%H:%M") >= os.environ["ERR_STOP_AT"]:
                    print("stop time reached", flush=True); break
                if st.has(key):
                    continue
                p, reads = pmf(w, s)
                if wrong(p) > 0.05:
                    st.put(key, dict(K=K, sigma_row=s, way=w, wrong_results=wrong(p), reads_per_result=reads, note="more than 5e-2 wrong results: not run (placed on the sweep of d1_sweep.py by equal error power)")); continue
                if (K * 0 + wrong(p)) * 1.34e6 * 4096 * 20 < 1:
                    st.put(key, dict(K=K, sigma_row=s, way=w, wrong_results=wrong(p), reads_per_result=reads, note="fewer than one wrong result expected in the 20 draws; not run")); continue
                # errors in steps of the count: version "plain" has places 2^m in units of d' per count
                r = C.run_case(eng, idx, tgt, z0, lambda q: U.Reads(U.trim_pmf(p, 1e-18), ("SG1", K, "plain"), q), key, 20, dict(K=K, sigma_row=s, way=w, wrong_results=wrong(p), reads_per_result=reads))
                st.put(key, r); print(C.line(key, r), flush=True)
    print("done", time.strftime("%H:%M:%S"))
