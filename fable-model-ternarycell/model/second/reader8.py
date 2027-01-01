# -*- coding: utf-8 -*-
"""The read of PLAN8.md, 1.3, second code: step and axis from the noise-free tuning rows, reads of K cells, plain and parity decoding, spread, F, wrong reads, lowest right.

    D = Set([row file, ...])         arm rows of one set and part, sorted into groups: Y[group][cell][P, N][slot][read end], trit, q, g ... [group][cell][slot]
    c = choice(D_free)               a_X, S, theta, step, zeros; frozen before a test row is read
    v, w = turn(Z, c)                in steps
    R = D.reads(K, c)                v, w, count, n [read][slot] (counted slots 1 to 16 only), nothing used twice

reader8.py by_hand <row file> <choice file>      test (iv) of 2.7
Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json
import math
import sys

import numpy as np

import arms8 as A

KS = (1, 2, 4, 8, 16, 32, 64); STATES = ("PH", "PL", "NH", "NL")


class Set:
    def __init__(self, files):
        rows = [r for f in files for r in A.load(f)["rows"]]; self.groups = sorted({r["group"] for r in rows}); at = {g: i for i, g in enumerate(self.groups)}; nc = 16; ns = len(rows[0]["g"]); G = len(self.groups); assert len(rows) == 32 * G
        self.Y = np.full((G, nc, 2, ns, len(A.ENDS)), np.nan, complex); self.trit, self.g, self.q = (np.zeros((G, nc, ns)) for _ in range(3)); self.state = np.full((G, nc, 2, ns), "", dtype="U1"); self.umax, self.low, self.lost = np.zeros((G, nc, 2)), np.zeros((G, nc, 2)), np.zeros((G, nc, 2), bool); seen = set(); self.rows = {}; self.device = np.full((G, nc, 2), "", dtype="U16")
        for r in rows:
            i = (at[r["group"]], r["cell"] - 1, "PN".index(r["kind"])); assert i not in seen; seen.add(i); self.rows[i] = r; self.Y[i] = r["y"]; self.state[i] = list(r["states"]); self.umax[i], self.low[i], self.lost[i] = r["umax"], r["density_min"], r["lost"]; self.device[i] = r["made_by"]                            # "processor", "card, double", "card, single"
            if r["kind"] == "P":
                self.trit[i[:2]], self.g[i[:2]], self.q[i[:2]] = r["trit"], r["g"], r["q"]
            else:
                assert np.array_equal(r["trit"], self.trit[i[:2]]) if (i[0], i[1], 0) in seen else True
        self.z = self.Y.sum(2)                                                  # the cell's output, [group][cell][slot][read end]
        self.scale = {r["noise_scale"] for r in rows}

    def reads(self, K, c=None, end=A.MAIN, free=None):
        """dict of arrays [read][slot], slots 1 to 16"""
        G, nc, ns = self.trit.shape; X = [self.z[..., end], self.trit * self.q, (self.trit != 0).astype(float)]; out = []
        for x in X:
            if K <= nc:
                x = x.reshape(G, nc // K, K, ns).sum(2).reshape(-1, ns)
            else:
                m = K // nc; x = x[:G // m * m].sum(1).reshape(G // m, m, ns).sum(1)
            out.append(x[:, 1:])
        Z, count, n = out; d = dict(Z=Z, c=count, n=n)
        if c is not None:
            d["v"], d["w"] = turn(Z, c)
        return d

    def where(self, K, i, s):
        """(groups, first cell) of read i"""
        return ([self.groups[i // (16 // K)]], K * (i % (16 // K)) + 1) if K <= 16 else (self.groups[i * (K // 16):(i + 1) * (K // 16)], 1)


def engines(D, K):
    """{engine: which reads of K cells are made of its arm rows alone} (amendment A1, item 5); "both": reads joined from groups of both engines (K = 32, 64)"""
    g = np.array([d[0, 0] if (d == d[0, 0]).all() else "both" for d in D.device]); m = max(1, K // 16); b = np.array([x[0] if (x == x[0]).all() else "both" for x in (g[i:i + m] for i in range(0, len(g) // m * m, m))]); b = np.repeat(b, max(1, 16 // K)); return {str(k): b == k for k in dict.fromkeys(b)}


def turn(Z, c):
    x = Z * np.exp(-1j * c["theta"]) / c["step"]; return x.real, x.imag


def choice(D, end=A.MAIN):
    """step and axis from noise-free rows"""
    assert D.scale == {0} and not D.lost.any(); y, g, st = D.Y[..., end], np.repeat(D.g[:, :, None], 2, 2), D.state; ok = np.abs(g) == 1.0; ok[..., 0] = False; a, n, sd = {}, {}, {}
    for X in STATES:
        m = ok & (st == X[1]); m[:, :, 1 - "PN".index(X[0])] = False; r = y[m] / g[m]; a[X], n[X], sd[X] = r.mean(), int(m.sum()), float(np.sqrt((np.abs(r - r.mean()) ** 2).mean()))
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2; th = float(np.angle(S)); s = float(abs(S)); f = lambda z: complex(z * np.exp(-1j * th) / s); oh, ol = f(a["PH"] + a["NH"]), f(a["PL"] + a["NL"]); z0 = np.abs(y[(g == 0) & (np.arange(g.shape[-1]) > 0)])
    return dict(theta=th, theta_deg=math.degrees(th), step=s, a={k: [v.real, v.imag] for k, v in a.items()}, slots_used=n, rms_scatter_of_a_state=sd, zeros=dict(H=[oh.real, oh.imag], L=[ol.real, ol.imag]), largest_y_at_g_0=float(z0.max()) if z0.size else None, speed_noise_free=float(D.umax.max()), density_min_noise_free=float(D.low.min()))


half_up = lambda x: np.floor(x + 0.5)
plain = lambda v: half_up(v)
parity = lambda v, n: n - 2 * half_up((n - v) / 2)


def spread(D1, D0, c, K, end=A.MAIN):
    """root mean square of v with noise less v of the same read without noise; number of reads"""
    assert np.array_equal(D1.trit, D0.trit) and np.array_equal(D1.g, D0.g) and D1.groups == D0.groups; a, b = D1.reads(K, c, end), D0.reads(K, c, end); d = (a["v"] - b["v"])[np.isfinite(a["v"])]; e = (a["w"] - b["w"])[np.isfinite(a["v"])]; return float(np.sqrt((d ** 2).mean())), float(np.sqrt((e ** 2).mean())), int(d.size)


def count(D, K, c, end=A.MAIN, only=None):
    """wrong reads and statistics of v - c over the counted reads of D (only: [read] true or false, a part of them)"""
    r = D.reads(K, c, end); r = r if only is None else {k: x[only] for k, x in r.items()}; ok = np.isfinite(r["v"]); v, w, cc, n = (r[k][ok] for k in ("v", "w", "c", "n")); p, q = plain(v), parity(v, n); bp, bq = p != cc, q != cc; e = v - cc; at = np.argwhere(ok); wrong = []
    for i in np.nonzero(bp | bq)[0][:400]:
        g, cell = D.where(K, at[i][0] if only is None else np.nonzero(only)[0][at[i][0]], at[i][1]); wrong.append(dict(groups=[int(x) for x in g], first_cell=int(cell), slot=int(at[i][1] + 1), count=int(cc[i]), nonzero=int(n[i]), v=float(v[i]), plain=int(p[i]), parity=int(q[i])))
    m = lambda b, h: None if b.all() else float((1 - np.abs(e[~b]) / h).min())
    return dict(reads=int(v.size), reads_lost=int((~ok).sum()), wrong_plain=int(bp.sum()), wrong_parity=int(bq.sum()), mean_v_minus_c=float(e.mean()), rms_v_minus_c=float(np.sqrt((e ** 2).mean())), largest_abs_v_minus_c=float(np.abs(e).max()), rms_across=float(np.sqrt((w ** 2).mean())), lowest_right_plain=m(bp, 0.5), lowest_right_parity=m(bq, 1.0)), wrong


def about_model(D, c, K, end=A.MAIN, only=None):
    """an addition to the plan: root mean square of v less the v that the four mean outputs a_X (from the noise-free tuning rows) times g give for the same read.  In test rows it is their spread, with the small
    differences from slot to slot and of the history in it; in noise-free rows it is these differences alone"""
    a = {k: complex(*v) for k, v in c["a"].items()}; y = np.zeros(D.state.shape, complex)
    for i, k in enumerate("PN"):
        for s in "HL":
            y[:, :, i][D.state[:, :, i] == s] = a[k + s]
    F = Set.__new__(Set); F.__dict__.update(D.__dict__); F.z = np.repeat((y.sum(2) * D.g)[..., None], len(A.ENDS), -1); d = D.reads(K, c, end)["v"] - F.reads(K, c, end)["v"]; d = d if only is None else d[only]; d = d[np.isfinite(d)]; return float(np.sqrt((d ** 2).mean())), int(d.size), float(d.mean())


def by_hand(rowfile, choicefile):
    """one read of one cell from its two stored arm rows with plain Python numbers, beside the reader's"""
    d = json.load(open(rowfile, encoding="utf-8")); c = json.load(open(choicefile, encoding="utf-8")); D = Set([rowfile]); R = D.reads(1, c); out = []
    for cell, k in ((1, 1), (6, 9), (16, 16)):
        p, n = ([r for r in d["rows"] if r["cell"] == cell and r["kind"] == x][0] for x in "PN"); zr = p["y"][k][1][0] + n["y"][k][1][0]; zi = p["y"][k][1][1] + n["y"][k][1][1]; t = c["theta_deg"] * math.pi / 180; v = (zr * math.cos(t) + zi * math.sin(t)) / c["step"]; w = (zi * math.cos(t) - zr * math.sin(t)) / c["step"]; t_ = p["trit"][k]; q = p["q"][k]
        out.append(dict(file=rowfile, group=p["group"], cell=cell, slot=k, trit=t_, q=q, y_P=p["y"][k][1], y_N=n["y"][k][1], v_by_hand=v, w_by_hand=w, v_reader=float(R["v"][cell - 1, k - 1]), w_reader=float(R["w"][cell - 1, k - 1]), count=t_ * q, count_reader=float(R["c"][cell - 1, k - 1])))
    return out


if __name__ == "__main__":
    print(json.dumps(by_hand(*sys.argv[2:4]), indent=1))
