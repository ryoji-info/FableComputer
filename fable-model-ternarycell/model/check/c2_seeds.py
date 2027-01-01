# lane check, part (2c): lane err's seeds (D2) with the rebuilt network and integrals of my own.
# (a) distribution of the largest output when every output has normal noise, against softmax sampling at T:
#     P(i) = integral dt  phi((t - z_i)/s_i)/s_i * product over j != i of Phi((t - z_j)/s_j), worked out in logarithms on one grid of t for all outputs.
# (b) the mean output over noisy passes against one temperature.
# usage: c2_seeds.py last | inside
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
from scipy.special import log_ndtr
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "..", "err", "result_err.json"), encoding="utf-8"))
z = np.load(os.path.join(HERE, "out", "c2_tokens.npz")); X, Y = z["x"], z["y"]
S = slice(128, 256); T_ = Y[:, S].reshape(-1)
NET = C.Net("ternary", np.float32)
GX = np.linspace(-60, 12, 720001); GL = log_ndtr(GX)              # table of log Phi, step 1e-4
def lphi(x):
    return np.interp(x, GX, GL)
def lse(a, axis):
    m = a.max(axis=axis, keepdims=True)
    return (m + np.log(np.exp(a - m).sum(axis=axis, keepdims=True))).squeeze(axis)

def argmax_logp(Z, sd, keep=None, per=5.0, gmax=6000):
    """Z (P, V) outputs, sd (P, V) or number: noise; keep: mask of outputs that take part. log P(largest = i), (P, V)"""
    P, V = Z.shape
    sd = np.broadcast_to(np.asarray(sd, float), Z.shape)
    out = np.full(Z.shape, -np.inf)
    for p in range(P):
        k = np.arange(V) if keep is None else np.flatnonzero(keep[p])
        zz, s = Z[p, k], sd[p, k]
        if len(k) == 1:
            out[p, k] = 0.0; continue
        lo = min(zz.min(), (zz.min() + zz.max()) / 2 - 3 * s.max()); hi = zz.max() + 9 * s.max()
        G = int(min(gmax, max(400, (hi - lo) / s.min() * per)))
        t = np.linspace(lo, hi, G); dt = t[1] - t[0]
        u = (t[None, :] - zz[:, None]) / s[:, None]
        L = lphi(u); F = L.sum(0)
        a = -0.5 * u * u - 0.5 * math.log(2 * math.pi) - np.log(s)[:, None] + (F[None, :] - L)
        out[p, k] = lse(a, 1) + math.log(dt)
    return out

def filt(Z, T, topk=20, topp=0.95):
    lp = C.logp(Z / T); pr = np.exp(lp); o = np.argsort(-pr, axis=1)
    keep = np.zeros(Z.shape, bool)
    for p in range(len(Z)):
        q = pr[p, o[p, :topk]]; q = q / q.sum()
        n = int(np.searchsorted(np.cumsum(q), topp) + 1)
        keep[p, o[p, :min(n, topk)]] = True
    return keep

def reference(Z, T, keep=None):
    a = Z / T
    if keep is not None:
        a = np.where(keep, a, -np.inf)
    m = a.max(1, keepdims=True); e = np.exp(a - m)
    with np.errstate(divide="ignore"):
        return a - m - np.log(e.sum(1, keepdims=True))

def compare(lr, lg):
    r, g = np.exp(lr), np.exp(lg)
    with np.errstate(invalid="ignore"):
        k1 = np.where(r > 0, r * (lr - np.maximum(lg, -745)), 0).sum(1)
        k2 = np.where(g > 0, g * (np.maximum(lg, -745) - np.maximum(lr, -745)), 0).sum(1)
    return dict(kl_ref_to_got=float(k1.mean()), kl_got_to_ref=float(k2.mean()), tv=float(0.5 * np.abs(r - g).sum(1).mean()), sum_smallest=float(g.sum(1).min()), sum_largest=float(g.sum(1).max()))

def best(f, a, b, n=11):
    """golden section on a logarithmic scale"""
    g = (math.sqrt(5) - 1) / 2; a, b = math.log(a), math.log(b)
    c, d = b - g * (b - a), a + g * (b - a); fc, fd = f(math.exp(c)), f(math.exp(d))
    for _ in range(n):
        if fc < fd: b, d, fd = d, c, fc; c = b - g * (b - a); fc = f(math.exp(c))
        else: a, c, fc = c, d, fd; d = a + g * (b - a); fd = f(math.exp(d))
    return math.exp((a + b) / 2)

def head_noise():
    """standard deviation of every output of the head per step of sigma_cell (A8), and the clean outputs"""
    store = {}
    class R:
        form = "odd"
        def __call__(self, net, n, q, d):
            if n == "head": store["sd"] = np.sqrt(C.Analogue(1.0, 0).var(net, n, d))
            return np.zeros((d.shape[0], net.W[n].shape[0]))
    Z = NET.forward(X, "odd", R())
    return Z[:, S].reshape(-1, 256).astype(np.float64), store["sd"].reshape(16, 256, 256)[:, S].reshape(-1, 256)

def th(section, key):
    return next((e for e in E["D2"][section] if e["key"] == key), None)

def last():
    t0 = time.time()
    Z, U = head_noise()
    out = dict(made_by="lane check, c2_seeds.py last", label="a small ternary network (a second program), exact integrals")
    h = E["D2"]["unit_head_noise"]
    rel = (U.mean(0) / U.mean()).std()
    out["head_noise_per_step"] = dict(mean=float(U.mean()), spread_over_outputs=float(rel), err_mean=h["mean"], err_spread=h["spread_over_outputs_share"])
    print("noise of the head's outputs per step of sigma_cell: mean %.4f (err %.4f), spread over the outputs %.3f (err %.3f)" % (U.mean(), h["mean"], rel, h["spread_over_outputs_share"]))
    # test of the integral with drawing: 40 positions, 200,000 draws
    rng = np.random.default_rng(5); pick = rng.choice(len(Z), 40, replace=False); worst = 0
    lg = argmax_logp(Z[pick], 1.77)
    for a, p in enumerate(pick):
        c = np.zeros(256)
        for _ in range(4):
            c += np.bincount((Z[p] + 1.77 * rng.standard_normal((50000, 256))).argmax(1), minlength=256)
        worst = max(worst, float((np.abs(c / 2e5 - np.exp(lg[a])) / np.sqrt(np.maximum(np.exp(lg[a]), 1e-5) / 2e5)).max()))
    out["integral_against_drawing_largest_deviation_in_standard_errors"] = worst
    print("integral against 200,000 draws at 40 positions: largest deviation %.1f standard errors of 10,240 compared" % worst)
    sub = np.random.default_rng(6).choice(len(Z), 384, replace=False)
    rows = []
    for T, fl in ((1.0, False), (1.0, True), (0.5, False)):
        keep = filt(Z, T) if fl else None
        lr = reference(Z, T, keep); ks = None if keep is None else keep[sub]
        # equal noise
        f = lambda s: compare(lr[sub], argmax_logp(Z[sub], s, ks))["kl_ref_to_got"]
        s0 = best(f, 1.0 * T, 2.6 * T)
        r1 = compare(lr, argmax_logp(Z, s0, keep)); r1["size"] = s0
        g = lambda s: compare(lr[sub], argmax_logp(Z[sub], s * U[sub], ks))["kl_ref_to_got"]
        s1 = best(g, 0.12 * T, 1.0 * T)
        r2 = compare(lr, argmax_logp(Z, s1 * U, keep)); r2["sigma_cell"] = s1
        name = "last T=%.2f %s" % (T, "top-k 20, top-p 0.95" if fl else "no filter")
        e = th("last", name)
        rows.append(dict(key=name, equal=r1, unit=r2, kept=float(keep.sum(1).mean()) if fl else 256, err=dict(equal=e["equal_noise"], unit=e["unit_noise"], kept=e["kept_outputs"])))
        sh = lambda d: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in d.items() if k in ("sigma", "size", "sigma_cell", "kl_ref_to_got", "kl_got_to_ref", "tv")}
        print(name, "| equal noise:", sh(r1), "| err:", sh(e["equal_noise"]))
        print("     the unit's noise:", sh(r2), "| err:", sh(e["unit_noise"]), " (%.0f s)" % (time.time() - t0), flush=True)
        out["last"] = rows
        json.dump(out, open(os.path.join(HERE, "out", "c2_seeds_last.json"), "w", encoding="utf-8"), indent=1)
    # the unit as it is: which temperature its own noise stands for
    rows = []
    for name, s in (("0.85 ps, hot arms, reads averaged 1, clock size 1.00", 0.5 / 24), ("0.40 ps, hot arms, reads averaged 1, clock size 1.00", 0.5 / 16)):
        lg = argmax_logp(Z, s * U, per=4.0)
        f = lambda T: compare(reference(Z, T), lg)["kl_ref_to_got"]
        T = best(f, 0.01, 0.4, 14); c = compare(reference(Z, T), lg)
        kept = float(np.exp(lg)[np.arange(len(Z)), Z.argmax(1)].mean())
        e = th("unit_as_it_is", "unit as it is: " + name)
        rows.append(dict(key=name, best_T=T, clean_top_kept=kept, **c, err=dict(best_T=e["best_T"], argmax_kept=e["argmax_kept"], kl=e["kl_ref_to_got"])))
        print(name, "best T %.4f (err %.4f), clean top byte kept %.4f (err %.4f), KL %.2e (err %.2e)" % (T, e["best_T"], kept, e["argmax_kept"], c["kl_ref_to_got"], e["kl_ref_to_got"]), flush=True)
    out["unit_as_it_is"] = rows; out["seconds"] = time.time() - t0
    json.dump(out, open(os.path.join(HERE, "out", "c2_seeds_last.json"), "w", encoding="utf-8"), indent=1)

def inside():
    INSIDE = set(NET.names[:-1])     # all matrices but the output head, as lane err's D2 (b) (changed before the first run of this part, after reading its d2_seeds.py)
    out = dict(made_by="lane check, c2_seeds.py inside", label="a small ternary network (a second program)", rows=[])
    Z = NET.forward(X, "odd")[:, S].reshape(-1, 256).astype(np.float64); lc = C.logp(Z)
    for name, mk, draws in (("inside analogue 20 dB", lambda k: C.Analogue(0.0018486451795726732 * 10 ** (22.5 / 20), 700 + k, only=INSIDE), 64), ("inside rate D16 p=1e-03", lambda k: C.Rate("D16", 1e-3, 800 + k, only=INSIDE), 32)):
        m = np.zeros_like(Z); one = []; loss1 = []
        for k in range(draws):
            lp = C.logp(NET.forward(X, "odd", mk(k))[:, S].reshape(-1, 256)); m += np.exp(lp) / draws
            one.append(float(C.kl(lp, lc).mean())); loss1.append(float(-lp[np.arange(len(lp)), T_].mean()))
        lm = np.log(m)
        kT = lambda T: float(C.kl(lm, C.logp(Z / T)).mean())
        grid = np.linspace(0.9, 1.3, 201); v = [kT(t) for t in grid]; i = int(np.argmin(v))
        # a temperature of its own for every position
        gt = np.exp(np.linspace(math.log(0.3), math.log(4), 121)); per = np.min([C.kl(lm, C.logp(Z / t)) for t in gt], axis=0).mean()
        e = th("inside", name)["mean_distribution"]
        r = dict(key=name, draws=draws, best_T=float(grid[i]), kl_at_1=kT(1.0), kl_at_best=float(v[i]), removed=1 - v[i] / kT(1.0), own_temperature_leaves=float(per / kT(1.0)), one_pass_kl=float(np.mean(one)), loss_mean=float(-lm[np.arange(len(lm)), T_].mean()), err=e)
        out["rows"].append(r)
        print(name, {k: (round(x, 6) if isinstance(x, float) else x) for k, x in r.items() if k != "err"}, "\n     err:", {k: x for k, x in e.items() if not isinstance(x, (list, dict))}, flush=True)
        json.dump(out, open(os.path.join(HERE, "out", "c2_seeds_inside.json"), "w", encoding="utf-8"), indent=1)

if __name__ == "__main__":
    dict(last=last, inside=inside)[sys.argv[1]]()
