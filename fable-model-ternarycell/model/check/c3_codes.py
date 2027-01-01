# lane check, part (2d): the codes of one read (D3 a, b) by closed forms of my own and by drawing, and a recount of the stored greedy runs (D1, D3 e).
import os
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "1"
import json, math, time, glob
import numpy as np
from scipy.special import ndtr
HERE = os.path.dirname(os.path.abspath(__file__))
ERR = os.path.join(HERE, "..", "err")
E = json.load(open(os.path.join(ERR, "result_err.json"), encoding="utf-8"))
out = dict(made_by="lane check, c3_codes.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="arithmetic of one read (a second program); recount of stored runs")
Q = lambda x: ndtr(-x)
def pj(j, s, half=0.5):          # plain rounding lands j counts off (one side)
    return Q((2 * j - 1) * half / s) - Q((2 * j + 1) * half / s)
def forms(s):
    plain = 2 * Q(0.5 / s); par = 2 * Q(1 / s)
    odd = 2 * sum(pj(j, s) for j in (1, 3, 5, 7)); even = 2 * sum(pj(j, s) for j in (2, 4, 6))
    det = even / (1 - odd); reads = 1 / (1 - odd)
    m = {n: 2 * Q(math.sqrt(n) / s) for n in (2, 3, 4)}
    p1 = Q(1 / s) - Q(3 / s); p2 = Q(3 / s)                      # parity decoding off by one, by two or more valid counts, one side
    ok = 1 - 2 * (p1 + p2)
    maj2 = 1 - (ok ** 3 + 3 * ok ** 2 * (1 - ok))                 # fewer than two of three right
    return dict(plain=plain, parity=par, detect_repeat=det, reads=reads, mean2=m[2], mean3=m[3], mean4=m[4], majority3=maj2)
names = {"plain": "plain", "parity": "parity", "detect_repeat": "detect, repeat", "mean2": "mean of 2", "mean3": "mean of 3", "mean4": "mean of 4", "majority3": "majority of 3"}
rows = E["D3"]["code_closed_forms"]["rows"]
cmp_ = []
for s in (0.25, 0.35, 0.46, 0.6):
    f = forms(s)
    for k, n in names.items():
        t = [r for r in rows if abs(r["sigma_row_steps"] - s) < 1e-9 and r["way"] == n]
        if t:
            cmp_.append(dict(sigma=s, way=n, mine=f[k], err=t[0]["wrong_results"], ratio=f[k] / t[0]["wrong_results"], reads_mine=f["reads"] if k == "detect_repeat" else None, reads_err=t[0]["reads_per_result"]))
worst = max(cmp_, key=lambda r: abs(math.log(r["ratio"])))
print(len(cmp_), "closed forms compared; largest ratio", worst)
for r in cmp_:
    if r["way"] in ("detect, repeat", "majority of 3"):
        print("   ", r)
out["closed_forms"] = cmp_
# drawing, with real counts of a row of 16 and the plan's decoding rules
rng = np.random.default_rng(4242); R = 4_000_000; dr = []
for s in (0.35, 0.46):
    t = rng.integers(-1, 2, (R, 16)).astype(np.int8); b = (2 * rng.integers(0, 2, (R, 16)) - 1).astype(np.int8)
    c = (t * b).sum(1).astype(float); n = (t != 0).sum(1)
    noise = lambda: s * rng.standard_normal(R)
    v = c + noise(); p = np.floor(v + 0.5); par = n - 2 * np.floor((n - v) / 2 + 0.5)
    res = np.empty(R); todo = np.ones(R, bool); reads = 0
    while todo.any():
        i = np.flatnonzero(todo); w = np.floor(c[i] + s * rng.standard_normal(len(i)) + 0.5); reads += len(i)
        good = ((w - n[i]) % 2) == 0; res[i[good]] = w[good]; todo[i[good]] = False
    f = forms(s)
    for k, wrong in (("plain", (p != c).sum()), ("parity", (par != c).sum()), ("detect_repeat", (res != c).sum())):
        e = f[k] * R; dr.append(dict(sigma=s, way=k, counted=int(wrong), expected=e, deviations=float((wrong - e) / math.sqrt(e))))
    dr.append(dict(sigma=s, way="reads per result", counted=reads / R, expected=f["reads"]))
out["drawn"] = dr
print("drawn against closed forms:", [(r["sigma"], r["way"], r["counted"], round(r["expected"], 4), round(r.get("deviations", 0), 1)) for r in dr])
# what a reader could do at the same number of reads as detect-and-repeat: a second read is averaged with the first one, not put in its place
s = 0.46; r2 = []
for s in (0.25, 0.35, 0.46):
    N = 40_000_000; w1 = tot = 0
    for part in range(10):
        e1 = s * rng.standard_normal(N // 10); rep = (np.floor(e1 + 0.5) % 2) != 0
        e2 = np.where(rep, (e1 + s * rng.standard_normal(N // 10)) / 2, e1)
        w1 += int((np.abs(e2) > 1).sum()); tot += N // 10 + int(rep.sum())
    f = forms(s); r2.append(dict(sigma=s, detect_repeat=f["detect_repeat"], reads=f["reads"], repeat_once_average_then_parity=w1 / N, reads_then=tot / N))
print("repeat once, average, decode by parity:", r2); out["repeat_and_average"] = r2
# ---------------------------------------------------------------- recount of the stored greedy runs
rd = os.path.join(ERR, "out", "runs_ternary")
z = {os.path.basename(f)[:-4]: np.load(f) for f in glob.glob(os.path.join(rd, "*.npz"))}
for k, v in z.items():
    print(k, {a: v[a].shape for a in v.files})
def first_diff(a, b):
    d = a != b
    return np.where(d.any(1), d.argmax(1), a.shape[1])
def loop(b, tail=128):
    """the last `tail` bytes repeat with some period p <= tail / 2"""
    t = b[-tail:]
    for p in range(1, tail // 2 + 1):
        if np.array_equal(t[p:], t[:-p]): return p
    return 0
cl = z["clean_8x20"]; key = cl.files[0]
clean = cl[key]
rec = {}
for k, v in z.items():
    a = v[v.files[0]]
    if a.ndim == 2 and a.shape == clean.shape:
        g = a[:, -512:]; c0 = clean[:, -512:]
        fd = first_diff(g, c0); lp = np.array([loop(x) for x in g])
        rec[k] = dict(runs=len(a), left=float((fd < 512).mean()), median_first_difference=float(np.median(fd[fd < 512])) if (fd < 512).any() else None, in_a_loop=float((lp > 0).mean()), median_period=float(np.median(lp[lp > 0])) if (lp > 0).any() else None)
        print("recount", k, rec[k])
out["recount_of_greedy_runs"] = rec
G = {e["key"]: {k: e.get(k) for k in ("share_left_within_512", "median_first_difference", "text")} for e in E["D1"]["greedy"]}
for k, v in G.items():
    print("err:", k, json.dumps(v)[:260])
json.dump(out, open(os.path.join(HERE, "out", "c3_codes.json"), "w", encoding="utf-8"), indent=1)
