# -*- coding: utf-8 -*-
"""The read of a row of cells (PLAN8, 1.3), written from the plan's text.  Needs numpy only; it knows nothing of the cell, the sets or the files.  Written 27 December 2026.
Arrays: y[cell][kind P, N][slot] (complex, one read end), trit t[cell][slot], value of the input q[cell][slot], clock factor g[cell][slot]; the cells of all groups stand one after the other, so that a run of K cells is a read for every K
(K = 1 ... 16: runs of a group; K = 32: groups 2m-1 and 2m; K = 64: groups 4m-3 to 4m).  Only the counted slots are given to this file."""
import numpy as np

STATES = ("PH", "PL", "NH", "NL")


def axis(a):
    """a: {PH, PL, NH, NL: mean of y/g of the noise-free tuning rows}.  theta (rad), step s, zeros o_H and o_L as (along, across) in steps"""
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2; th = float(np.angle(S)); s = float(abs(S)); e = np.exp(-1j * th) / s; oH, oL = (a["PH"] + a["NH"]) * e, (a["PL"] + a["NL"]) * e
    return dict(S=S, theta=th, step=s, zeros=dict(H=(float(oH.real), float(oH.imag)), L=(float(oL.real), float(oL.imag))))


def means(y, high, g):
    """y, high (is the arm at H), g: [cell][kind][slot]; the mean of y/g over the slots with |g| = 1 for the four arm states, and how many slots each has"""
    y, high, g = np.asarray(y), np.asarray(high, bool), np.asarray(g, float); full = np.abs(g) == 1; a, n = {}, {}
    for i, k in enumerate("PN"):
        for lv, m in (("H", high[:, i]), ("L", ~high[:, i])):
            pick = m & full[:, i]; n[k + lv] = int(pick.sum()); a[k + lv] = complex((y[:, i][pick] / g[:, i][pick]).mean()) if n[k + lv] else None
    return a, n


def runs(x, K):
    """sum over runs of K neighbouring cells: [cell][slot] -> [read of K cells][slot]"""
    x = np.asarray(x); n = len(x) // K
    return x[:n * K].reshape(n, K, -1).sum(1)


def steps(Z, ax):
    """v (along the axis) and w (across), in steps"""
    x = np.asarray(Z) * np.exp(-1j * ax["theta"]) / ax["step"]
    return x.real, x.imag


def plain(v):
    """the nearest integer, halves up"""
    return np.floor(np.asarray(v) + 0.5).astype(int)


def parity(v, n):
    """the integer of the parity of n nearest to v"""
    n = np.asarray(n)
    return (n - 2 * np.floor((n - np.asarray(v)) / 2 + 0.5)).astype(int)


def count(y, t, q, ax, K, scale=1.0, y0=None):
    """reads of K cells: wrong ones with both decodings, v - c, lowest right; scale: 3 for the two-bit sets (v and c in thirds of a step); y0: the same rows without noise (spread)"""
    z = np.asarray(y).sum(1); ok = np.isfinite(runs(z, K)); Z = np.where(ok, runs(z, K), 0); v, w = steps(Z, ax); v, w = v * scale, w * scale; c = runs(np.asarray(t) * np.asarray(q), K); n = runs((np.asarray(t) != 0).astype(int), K)
    d = v - c; bp, bq = (plain(v) != c) & ok, (parity(v, n) != c) & ok; lp, lq = np.where(ok & ~bp, 1 - 2 * np.abs(d), np.inf), np.where(ok & ~bq, 1 - np.abs(d), np.inf); f = lambda a: float(a) if np.isfinite(a) else None
    out = dict(K=K, reads=int(ok.sum()), lost_reads=int((~ok).sum()), wrong_plain=int(bp.sum()), wrong_parity=int(bq.sum()), mean=float(d[ok].mean()), rms=float(np.sqrt((d[ok] ** 2).mean())), largest=float(np.abs(d[ok]).max()), rms_across=float(np.sqrt((w[ok] ** 2).mean())), lowest_right_plain=f(lp.min()), lowest_right_parity=f(lq.min()), v=v, w=w, c=c, n=n, ok=ok, bad_plain=bp, bad_parity=bq)
    if y0 is not None:
        v0, w0 = steps(runs(np.asarray(y0).sum(1), K), ax); e, ew = (v - scale * v0)[ok], (w - scale * w0)[ok]; out.update(spread=float(np.sqrt((e ** 2).mean())), shift=float(e.mean()), spread_across=float(np.sqrt((ew ** 2).mean())))
    return out


if __name__ == "__main__":                                           # the reader on made-up outputs with a known answer
    rng = np.random.default_rng(1); G = 8; e = np.exp(0.7j); a = dict(PH=0.6 * e + 0.1, PL=0.02 * e + 0.1, NH=-0.6 * e - 0.1, NL=-0.02 * e - 0.1); t = np.repeat(rng.integers(-1, 2, (G * 16, 1)), 16, 1); b = rng.integers(0, 2, (G * 16, 16)); q = 2 * b - 1
    hi = np.zeros((G * 16, 2, 16), bool); zero = 0
    for j in range(G * 16):
        zero = 0 if j % 16 == 0 else zero
        if t[j, 0] == 0:
            hi[j] = zero % 2 == 0; zero += 1
        else:
            hi[j, 0], hi[j, 1] = t[j, 0] > 0, t[j, 0] < 0
    y = np.where(hi, np.array([a["PH"], a["NH"]])[None, :, None], np.array([a["PL"], a["NL"]])[None, :, None]) * q[:, None]; m, n = means(y, hi, np.repeat(q[:, None], 2, 1)); ax = axis(m)
    print("step %.6f (made 0.58), theta %.6f (made 0.7), zeros %s, slots %s" % (ax["step"], ax["theta"], ax["zeros"], n)); s = 0.0145
    noise = s * ax["step"] * (rng.standard_normal(y.shape) + 1j * rng.standard_normal(y.shape)) / 2 ** 0.5
    for K in (1, 2, 4, 8, 16, 32, 64):
        r = count(y + noise, t, q, ax, K, y0=y); print("K %2d: %4d reads, wrong plain %d, parity %d, spread %.4f (made %.4f), rms of v - c %.4f, lowest right %.3f and %.3f" % (K, r["reads"], r["wrong_plain"], r["wrong_parity"], r["spread"], s * K ** 0.5, r["rms"], r["lowest_right_plain"], r["lowest_right_parity"]))
    x = y + noise; x[17:19] += 2.0 * ax["step"] * e; r = count(x, t, q, ax, 16); print("cells 18 and 19 pushed up by 4 steps each (P and N): wrong reads of 16 cells, plain and parity:", r["wrong_plain"], r["wrong_parity"], "places", sorted(set(np.argwhere(r["bad_plain"])[:, 0].tolist())))
    x = y + noise; x[40, 0] += 1.2 * ax["step"] * e; r = count(x, t, q, ax, 16); print("arm P of cell 41 pushed up by 1.2 steps: wrong plain %d and parity %d of the 16 slots (parity: right up to 1, then wrong)" % (r["wrong_plain"], r["wrong_parity"]))
    print("halves go up:", plain([0.5, -0.5, 1.5, -1.5]).tolist(), "parity of n = 3 at v = -0.2, 0.2, 1.9, 2.1:", parity([-0.2, 0.2, 1.9, 2.1], 3).tolist(), "n = 4 at 0.9, 1.1:", parity([0.9, 1.1], 4).tolist())
