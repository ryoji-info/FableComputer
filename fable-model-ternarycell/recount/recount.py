# -*- coding: utf-8 -*-
"""recount.py -- the counts of "The Fable Computer, Part VIII" again, from the stored arm rows of both codes.  Needs Python and numpy, nothing else.

    python recount/recount.py                 every part; prints the tables as the paper has them and writes recount.json beside this file (7 to 20 s)
    python recount/recount.py cell            one part alone: cell, rows, swapped, twobit, activation, unequal, trim, added, predictions
    python recount/recount.py -o <file>       writes the result there and not beside this file

What it reads: model/first/rows/ and model/second/rows/ (the arm rows), model/second/raw/ (the second code's rows without a count: held arms, histories, clock sizes, arms of another length), and for the
part "predictions" model/design/predictions8.json.  It opens no result file of the codes.  Every .json may also stand as .json.gz, as it does in the repository.

Where it comes from.  The rules are those of the study's plan (model/PLAN8.md, Sections 1.2, 1.3 and 2) and of the paper's Appendix C.  The two ways to read the row files follow the programs of the two blind
recounts (model/recount_first/, model/recount_second/); the program was written for the package on 31 December 2026 by the AI subagent that made it.  It is not blind: its author knew every number of the paper.
The part "added" makes the counts that no blind recount had made; the checkers of the paper's text had counted them with programs of their own.

compare_recount.py sets the result beside both codes' result files, both blind recounts and the tables and sentences of the paper as printed.

Names: first ; second = the first code ; the second code.  85, 40 = friction time 0.85 ps, 0.40 ps.  A row of K cells is a run of K neighbouring cells; 32, 64 and 128 cells join 2, 4 and 8 groups of 16.
"""
import glob
import gzip
import json
import math
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.normpath(os.path.join(HERE, "..", "model"))
CODES = ("first", "second")
FT = ("85", "40")
PS = {"85": "0.85 ps", "40": "0.40 ps"}
E = 1                                                                  # index of the read end 42.864 in every stored row
KIND = {"P": 0, "N": 1}
FAMILY = {"R-SG": "sign", "R-OO": "on_off", "S-SG": "sign", "U": "sign", "B2-SG": "digit", "B2-OO": "digit", "A8": "number"}      # the study's names of the sets; model/PLAN8.md, Section 2
AXIS_FROM = {"R-SG": "R-SG", "R-OO": "R-OO", "S-SG": "S-SG", "U": "R-SG", "B2-SG": "R-SG", "B2-OO": "R-OO", "A8": "R-SG"}            # whose tuning rows give step and axis
PART1 = {"tune0": "tune_nf", "tune1": "tune_n1", "test1": "test_n1", "test2": "test_n2", "twin1": "twin_nf"}                           # the first code's names of the parts


# ------------------------------------------------------------------------------------------------ files
def load(path):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    with gzip.open(path + ".gz", "rt", encoding="utf-8") as f:
        return json.load(f)


def files(folder, pattern):
    """names without .gz of the .json files of a folder that fit a pattern, sorted"""
    L = {os.path.basename(p)[:-3] if p.endswith(".gz") else os.path.basename(p) for q in ("", ".gz") for p in glob.glob(os.path.join(folder, pattern + q))}
    return [os.path.join(folder, f) for f in sorted(L)]


class Arms:
    """the arm rows of one part of one set as arrays [group, cell, arm (0 = P, 1 = N), slot]: y (output at 42.864), g (clock factor), high (level set), t (weight), q (what the input stands for, per cell);
    per arm: eps, lost, hmin (lowest density), umax (largest speed)"""

    def __init__(self, n):
        s = (n, 16, 2)
        self.n = n
        self.y = np.full(s + (17,), np.nan + 1j * np.nan)
        self.g, self.t, self.q = (np.full(s + (17,), np.nan) for _ in range(3))
        self.high = np.zeros(s + (17,), bool)
        self.eps, self.hmin, self.umax = (np.full(s, np.nan) for _ in range(3))
        self.lost = np.zeros(s, bool)
        self.done = np.zeros(s, int)

    def finish(self, name):
        if not (self.done == 1).all():
            raise SystemExit("arm rows missing or twice in " + name)
        if not np.array_equal(self.t[:, :, 0], self.t[:, :, 1]) or not np.array_equal(self.q[:, :, 0, 1:], self.q[:, :, 1, 1:]):
            raise SystemExit("the two arms of a cell differ in weight or input: " + name)
        return self


def value(x, family):
    """what a stored input of the first code stands for"""
    x = np.array([np.nan if v is None else v for v in x], float)
    return {"sign": 2 * x - 1, "on_off": x, "digit": x, "number": (2 * x - 255) / 255}[FAMILY[family]]


_first = {}


def first_rows(name):
    if name not in _first:
        _first.clear()                                                 # one set at a time in memory
        _first[name] = [r for p in files(os.path.join(MODEL, "first", "rows", name), "*.json") for r in load(p)["rows"]]
    return _first[name]


def arms(code, name, part):
    fam = name.rsplit("-", 1)[0]
    if code == "first":
        rows = [r for r in first_rows(name) if r["what"] == PART1[part]]
        if not rows:
            return None
        A = Arms(max(r["group"] for r in rows))
        for r in rows:
            i = (r["group"] - 1, r["cell"] - 1, KIND[r["kind"]])
            A.y[i] = np.array(r["y_re"][E], float) + 1j * np.array(r["y_im"][E], float)
            A.g[i], A.t[i], A.q[i] = r["g"], r["trit"], value(r["input"], fam)
            A.high[i] = [x == "H" for x in r["levels"]]
            A.eps[i], A.hmin[i], A.umax[i], A.lost[i] = r["eps"], r["hmin"], r["umax"], bool(r["lost"])
            A.done[i] += 1
        return A.finish(name)
    P = files(os.path.join(MODEL, "second", "rows"), "%s_%s_g*.json" % (name, part))
    if not P:
        return None
    A = Arms(len(P))
    for p in P:
        for r in load(p)["rows"]:
            i = (r["group"] - 1, r["cell"] - 1, KIND[r["kind"]])
            A.y[i] = [complex(np.nan, np.nan) if s[E][0] is None else complex(*s[E]) for s in r["y"]]
            A.g[i], A.t[i], A.q[i] = r["g"], r["trit"], r["q"]
            A.high[i] = [x == "H" for x in r["states"]]
            A.eps[i], A.hmin[i], A.umax[i], A.lost[i] = r["eps"], r["density_min"], r["umax"], bool(r["lost"]) or r["lost_at"] is not None
            A.done[i] += 1
    return A.finish(name)


# ------------------------------------------------------------------------------------------------ step, axis, reads (the paper's Appendix C.2 and C.3)
def frame(a):
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    return dict(step=abs(S), angle=math.degrees(np.angle(S)), rot=np.exp(-1j * np.angle(S)) / abs(S), a=a)


def axis(A):
    """step and read axis from tuning rows without noise: mean of output over clock factor in the counted slots with a full burst, for each of the four states of an arm"""
    a = {}
    for k, i in KIND.items():
        for lv in "HL":
            m = (np.abs(A.g[:, :, i, 1:]) == 1) & (A.high[:, :, i, 1:] == (lv == "H"))
            a[k + lv] = (A.y[:, :, i, 1:][m] / A.g[:, :, i, 1:][m]).mean()
    return frame(a)


nearest = lambda x: np.floor(x + 0.5)
parity = lambda x, n: n - 2 * np.floor((n - x) / 2 + 0.5)


def joined(x, K):
    """[group, cell, slot] -> sums over runs of K cells [read, slot 1 to 16]"""
    m = x.shape[0] * 16 // K
    return x.reshape(-1, 17)[:m * K].reshape(m, K, 17).sum(1)[:, 1:]


class Reads:
    """all reads of K cells: v along the axis, w across it (steps times unit), c the count, n the number of cells whose weight is not zero"""

    def __init__(self, A, ax, K, unit=1, y=None):
        z = (A.y if y is None else y).sum(2)                           # a cell is the sum of its two arms
        Z = joined(z, K) * ax["rot"] * unit
        self.ok = np.isfinite(Z.real)                                  # a read with a lost arm does not count
        self.v, self.w = Z.real, Z.imag
        self.c, self.n = joined(A.t[:, :, 0] * A.q[:, :, 0], K), joined((A.t[:, :, 0] != 0).astype(float), K)
        self.d = (self.v - self.c)[self.ok]

    def count(self, par):
        ok = self.ok
        r = dict(reads=int(ok.sum()), wrong_nearest=int((nearest(self.v[ok]) != self.c[ok]).sum()), wrong_parity=int((parity(self.v[ok], self.n[ok]) != self.c[ok]).sum()) if par else None)
        r["spread"] = float(np.sqrt((self.d ** 2).mean()))
        r["across"] = float(np.sqrt((self.w[ok] ** 2).mean()))
        r["largest"] = float(np.abs(self.d).max())
        r["F_nearest"], r["F_parity"] = 0.5 / r["spread"], (1.0 / r["spread"] if par else None)
        return r


_axes = {}


def axis_of(code, name):
    """step and axis that a set uses (Appendix C.2)"""
    fam, ft = name.rsplit("-", 1)
    k = (code, "%s-%s" % (AXIS_FROM[fam], ft))
    if k not in _axes:
        _axes[k] = axis(arms(code, k[1], "tune0"))
    return _axes[k]


# ------------------------------------------------------------------------------------------------ single arms without noise
def held_rows(code, ft):
    """the rows of single arms (the plan's T0) in one form: lists of dict(state, before, g, y, outer, umax, hmin, sort)"""
    out = {k: [] for k in ("held", "history", "change", "size", "random", "inner")}
    if code == "first":
        for r in first_rows("T0-" + ft):
            sort = {"a": "held", "b": "history", "c": "change", "e": "inner"}.get(r["what"]) or ("size" if r["tag"].startswith("size") else "random")
            y = np.array(r["y_re"][E]) + 1j * np.array(r["y_im"][E])
            lv = r["levels"]
            if sort == "change":                                       # the levels change between the slots 1 and 2; the first slot after the change is slot 2
                o = dict(before=r["kind"] + lv[1], state=r["kind"] + lv[2], y=y[2], g=r["g"][2])
            else:
                o = dict(state=r["kind"] + lv[0], g=r["g"], y=y, tag=r["tag"], outer=(r.get("gate_levels") or {"H": {"SoL": None}})["H"]["SoL"])
            out[sort].append(dict(o, umax=r["umax"], hmin=r["hmin"]))
    else:
        for sort in out:
            for p in files(os.path.join(MODEL, "second", "raw"), "t0_%s_%s_*.json" % (sort, ft)):
                for r in load(p)["rows"]:
                    y = np.array([complex(*s[E]) for s in r["y"]])
                    o = dict(before=r["before"], state=r["state"], y=y[3], g=r["g"][3]) if sort == "change" else dict(state=r["state"], g=r["g"], y=y, outer=r.get("outer_level"), code=r.get("code"))
                    out[sort].append(dict(o, umax=r["umax"], hmin=r["density_min"]))
    return out


CELL = {"+1": ("PH", "NL"), "-1": ("PL", "NH"), "0 high": ("PH", "NH"), "0 low": ("PL", "NL")}                                          # Table 3


def cell_part():
    """Table 7 and Table B9: one arm and one cell without noise; the clock sizes; the weight on the inner gate alone"""
    out = {}
    for code in CODES:
        for ft in FT:
            T = held_rows(code, ft)
            H = {(r["state"], r["g"][3]): r["y"] for r in T["held"]}
            a = {X: np.concatenate([H[(X, 1.0)][1:4], -H[(X, -1.0)][1:4]]).mean() for X in ("PH", "PL", "NH", "NL")}
            ax = frame(a)
            rot, s = ax["rot"], ax["step"]
            o = dict(step=s, axis_deg=ax["angle"], arm_high=[abs(a["PH"]), math.degrees(np.angle(a["PH"]))], arm_low=[abs(a["PL"]), math.degrees(np.angle(a["PL"]))],
                     n_against_minus_p=max(abs(H[("N" + lv, 1.0)][k] + H[("P" + lv, 1.0)][k]) for lv in "HL" for k in (1, 2, 3)) / s)
            h = [(r["y"][3] - (H[(r["state"], r["g"][3])][3] if r["g"][3] else 0)) * rot for r in T["history"]]
            o["histories_along"], o["histories_across"], o["history_rows"] = max(abs(x.real) for x in h), max(abs(x.imag) for x in h), len(h)
            C = {(r["before"], r["state"], r["g"]): r["y"] for r in T["change"]}
            along, across = [], []
            for g in (1.0, -1.0):
                for b in CELL.values():
                    for e in CELL.values():
                        z = sum((C[(p, q, g)] - H[(q, g)][3]) for p, q in zip(b, e) if (p, q, g) in C) * rot
                        along.append(abs(np.real(z)))
                        across.append(abs(np.imag(z)))
            o["changed_weight_along"], o["changed_weight_across"] = float(max(along)), float(max(across))
            o["largest_speed"] = max(r["umax"] for k in T for r in T[k] if k != "inner")
            o["lowest_density"] = min(r["hmin"] for k in T for r in T[k] if k != "inner")
            size = {(r["state"], round(r["g"][3], 4)): r["y"][3] for r in T["size"]}
            gs = [round(0.05 * i, 2) for i in range(21)]
            z = np.array([size[("PH", g)] + size[("NL", g)] for g in gs]) * rot
            o["sizes"], o["along"], o["across"] = gs, list(z.real), list(z.imag)
            o["size_for_one_third"], o["size_for_two_thirds"] = (float(pchip(z.real, gs, x)) for x in (1 / 3, 2 / 3))
            I = {}
            for r in T["inner"]:
                I.setdefault(r["outer"], {})[r["state"]] = r["y"][1:4].mean() / r["g"][3]
            o["inner_gate_alone"] = {("%+.2f" % lv): frame(I[lv])["step"] / s for lv in sorted(I)}
            o["inner_gate_alone_speed"] = max(r["umax"] for r in T["inner"] if abs(r["outer"] - 0.2) < 1e-9)
            out[code + " " + ft] = o
    return out


def pchip(x, y, at):
    """monotone cubic interpolation (Fritsch and Carlson; the formula of scipy's PchipInterpolator)"""
    x, y, at = np.asarray(x, float), np.asarray(y, float), np.asarray(at, float)
    h, m = np.diff(x), np.diff(y) / np.diff(x)
    d = np.zeros(len(x))
    s = np.sign(m[:-1]) * np.sign(m[1:]) > 0
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    d[1:-1][s] = (w1 + w2)[s] / (w1[s] / m[:-1][s] + w2[s] / m[1:][s])
    for i, h0, h1, m0, m1 in ((0, h[0], h[1], m[0], m[1]), (-1, h[-1], h[-2], m[-1], m[-2])):
        e = ((2 * h0 + h1) * m0 - h0 * m1) / (h0 + h1)
        d[i] = 0 if np.sign(e) != np.sign(m0) else 3 * m0 if np.sign(m0) != np.sign(m1) and abs(e) > 3 * abs(m0) else e
    k = np.clip(np.searchsorted(x, at, side="right") - 1, 0, len(h) - 1)
    t = (at - x[k]) / h[k]
    return y[k] * (1 + 2 * t) * (1 - t) ** 2 + h[k] * d[k] * t * (1 - t) ** 2 + y[k + 1] * t * t * (3 - 2 * t) - h[k] * d[k + 1] * t * t * (1 - t)


# ------------------------------------------------------------------------------------------------ counted rows
def count_set(name, Ks, unit=1, par=True, parts=("test1", "test2")):
    """{code: {part: {K: counts}, step, rows}}"""
    out = {}
    for code in CODES:
        ax = axis_of(code, name)
        o, T = dict(step=ax["step"], axis_deg=ax["angle"], rows={}, lost={}), {}
        for part in ("tune0", "tune1") + tuple(parts):
            A = T[part] = arms(code, name, part)
            if A is None:
                continue
            o["rows"][part], o["lost"][part] = A.n * 32, int(A.lost.sum())
            o[part] = {str(K): Reads(A, ax, K, unit).count(par) for K in Ks if A.n * 16 >= K and (K <= 16 or A.n * 256 // K >= 64)}
        for K in o.get("tune1", {}):                                   # the plan's spread of the tuning rows (model/PLAN8.md, Section 1.3): the noise alone, a read with noise less the same read without
            a, b = Reads(T["tune1"], ax, int(K), unit), Reads(T["tune0"], ax, int(K), unit)
            o["tune1"][K]["spread_of_the_noise"] = float(np.sqrt(((a.v - b.v)[a.ok & b.ok] ** 2).mean()))
        out[code] = o
    return out


KS = (1, 2, 4, 8, 16, 32, 64)


def rows_part():
    return {"%s-%s" % (f, t): count_set("%s-%s" % (f, t), KS, par=f == "R-SG") for f in ("R-SG", "R-OO") for t in FT}


def swapped_part():
    return {"S-SG-" + t: count_set("S-SG-" + t, KS) for t in FT}


def twobit_part(cell=None):
    cell = cell or cell_part()
    out = {"%s-%s" % (f, t): count_set("%s-%s" % (f, t), KS[:5], 3, f == "B2-SG", ("test1",)) for f in ("B2-SG", "B2-OO") for t in FT}
    for t in FT:                                                       # the same rows if a third of a step were asked for by a third of the burst: reads without noise, from the table of sizes
        for code in CODES:
            c = cell[code + " " + t]
            u = dict(zip((1, 2, 3), (float(pchip(c["sizes"], c["along"], 1 / 3)), float(pchip(c["sizes"], c["along"], 2 / 3)), 1.0)))
            A = arms(code, "B2-SG-" + t, "test1")
            d = np.nan_to_num(A.q[:, :, 0])
            v = 3 * joined(A.t[:, :, 0] * np.sign(d) * np.vectorize(lambda x: u.get(int(x), 0.0))(np.abs(d)), 16)
            cnt, n = joined(A.t[:, :, 0] * d, 16), joined((A.t[:, :, 0] != 0).astype(float), 16)
            out["B2-SG-" + t][code]["without_the_table_wrong_parity_16"] = int((parity(v, n) != cnt).sum())
    return out


def activation_part():
    """Table B6: error and ratio of rows of 16 and 64 cells, not rounded"""
    out = {}
    for t in FT:
        for code in CODES:
            ax = axis_of(code, "A8-" + t)
            N, Z = arms(code, "A8-" + t, "test1"), arms(code, "A8-" + t, "twin1")
            o = dict(rows={"test1": N.n * 32, "twin1": Z.n * 32})
            for K in (16, 64):
                r1, r0 = Reads(N, ax, K), Reads(Z, ax, K)
                sq = float((r1.c ** 2).mean())
                e1, e0 = float((r1.d ** 2).mean()), float((r0.d ** 2).mean())
                expected = K * (2 / 3) * (256 ** 2 - 1) / 3 / 255 ** 2                                                                    # mean square of the sum for these inputs
                o[str(K)] = dict(reads=int(r1.ok.sum()), error_with_noise=math.sqrt(e1), ratio_without_noise=10 * math.log10(sq / e0), ratio_with_noise=10 * math.log10(sq / e1), ratio_with_the_expected_sum=10 * math.log10(expected / e1))
            out.setdefault("A8-" + t, {})[code] = o
    return out


def length_table(code, ft):
    """held outputs of arms of five lengths: {(kind, level, length error in %, g): y of the third counted slot}"""
    tab = {}
    if code == "first":
        for r in first_rows("U-" + ft):
            if r["what"] == "table":
                tab[(r["kind"], r["levels"][0], round(100 * r["eps"]), int(r["g"][0]))] = complex(r["y_re"][E][3], r["y_im"][E][3])
    else:
        for p in files(os.path.join(MODEL, "second", "raw"), "u_table_%s_eps*.json" % ft):
            for r in load(p)["rows"]:
                tab[(r["kind"], r["states"][3], round(100 * r["eps"]), int(r["g"][3]))] = complex(*r["y"][3][E])
    if len(tab) != 40:
        raise SystemExit("table of lengths: %d entries in place of 40" % len(tab))
    return tab


def unequal_part():
    out = {}
    for t in FT:
        for code in CODES:
            ax, A, tab = axis_of(code, "U-" + t), arms(code, "U-" + t, "test1"), length_table(code, t)
            y0 = np.empty_like(A.y)
            for i in np.ndindex(A.n, 16, 2):
                for k in range(17):
                    y0[i + (k,)] = tab[("PN"[i[2]], "LH"[int(A.high[i + (k,)])], round(100 * A.eps[i]), int(A.g[i + (k,)]))]
            o = dict(rows={"test1": A.n * 32}, lost={"test1": int(A.lost.sum())})
            for K in KS[:6]:
                o[str(K)] = dict(Reads(A, ax, K).count(True), without_noise=Reads(A, ax, K, y=y0).count(True))
            z = [(tab[("P", lv, e, 1)] + tab[("N", lv, 0, 1)]) * ax["rot"] for lv in "HL" for e in (-1, 1)] + [(tab[("P", lv, 0, 1)] + tab[("N", lv, e, 1)]) * ax["rot"] for lv in "HL" for e in (-1, 1)]
            o["zero_cell_with_one_arm_off_by_1_percent"] = [float(min(abs(x.real) for x in z)), float(max(abs(x.real) for x in z))]
            out.setdefault("U-" + t, {})[code] = o
    return out


def trim_part():
    """Table B8: the shift of the inner gate of arm P that makes a zero cell read zero along the axis: from the stored rows whose cell reads zero (below 1e-6 steps)"""
    out = {}
    for t in FT:
        for code in CODES:
            rot, tab = axis_of(code, "U-" + t)["rot"], length_table(code, t)
            D = {}
            if code == "first":
                for r in first_rows("U-" + t):
                    if r["what"] == "trim" and r.get("gate_levels"):
                        lv = r["levels"][0]
                        D.setdefault((round(100 * r["eps"]), lv), []).append((r["gate_levels"][lv]["Si"] - {"H": 1.0, "L": -0.2}[lv], complex(r["y_re"][E][3], r["y_im"][E][3]), r["umax"], r["hmin"]))
            else:
                for p in files(os.path.join(MODEL, "second", "raw"), "u_trim*_%s_eps*.json" % t):
                    for r in load(p)["rows"]:
                        if r["g"][3] == 1.0:
                            D.setdefault((round(100 * r["eps"]), r["states"][3]), []).append((r["d"], complex(*r["y"][3][E]), r["umax"], r["density_min"]))
            for e in (-2, -1, 1, 2):
                for lv in "HL":
                    z = [((y + tab[("N", lv, 0, 1)]) * rot, d, u, h) for d, y, u, h in D[(e, lv)]]
                    hit = [(d, x, u, h) for x, d, u, h in z if abs(x.real) < 1e-6]
                    if hit:                                            # the zero with the smallest shift, and of the rows at this zero the best one
                        d0 = min(hit, key=lambda q: abs(q[0]))[0]
                        d, x, u, h = min((q for q in hit if abs(q[0] - d0) < 0.01), key=lambda q: abs(q[1].real))
                    out.setdefault("%s %+d %s" % (t, e, lv), {})[code] = dict(shift=d, across=x.imag, speed=u, density=h) if hit else None
    return out


def added_part():
    """counts that no blind recount made (the paper's Sections 5.3, 6.2, 6.3, 6.7 and 8.2 and Appendix B.1)"""
    out = {}
    rms = lambda x: float(np.sqrt((x ** 2).mean()))
    one = {}
    for code in CODES:
        o = out[code] = {}
        for t in FT:
            A = arms(code, "U-" + t, "test1")
            o["unequal arms, 64 cells, " + PS[t]] = Reads(A, axis_of(code, "U-" + t), 64).count(True)
            o["two bits per slot, signed, 32 cells, " + PS[t]] = Reads(arms(code, "B2-SG-" + t, "test1"), axis_of(code, "B2-SG-" + t), 32, 3).count(True)
            A = arms(code, "R-OO-" + t, "test1")
            r = Reads(A, axis_of(code, "R-OO-" + t), 1)
            d, g = r.v - r.c, A.g[:, :, 0].reshape(-1, 17)[:, 1:]
            o["bursts on or off, one cell, noise of a slot without a burst over one with a burst, " + PS[t]] = rms(d[g == 0]) / rms(d[g == 1])
        far = n = 0
        low = {1: [], 2: []}
        for fam in ("R-SG", "R-OO", "S-SG"):
            for t in FT:
                ax = axis_of(code, fam + "-" + t)
                for s in (1, 2):
                    A = arms(code, "%s-%s" % (fam, t), "test%d" % s)
                    if fam == "R-SG":
                        o["equal arms, 128 cells, %s, noise x%d" % (PS[t], s)] = Reads(A, ax, 128).count(True)
                    r = Reads(A, ax, 1)
                    e = r.d
                    far += int((np.abs(e) > 4 * rms(e)).sum())
                    n += e.size
                    one[(code, fam, t, s)] = (rms(e), rms(r.w[r.ok]), e.size)
                    if t == "40" and fam != "S-SG":
                        low[s].append(A.hmin[~A.high[:, :, :, 1]])
        o["reads of one cell, one-bit sets"], o["of these beyond four spreads"], o["expected beyond four spreads"] = n, far, n * math.erfc(4 / math.sqrt(2))
        for s in (1, 2):
            x = np.concatenate(low[s])
            o["held weights, 0.40 ps, arms at the low set, noise x%d" % s] = dict(arms=int(x.size), median_of_the_lowest_density=float(np.median(x)), below_0_2=int((x < 0.2).sum()))
        for t in FT:                                                                                                                       # reads of 16 cells without noise, with weights that stay and that change
            for k, fams in (("stay", ("R-SG", "R-OO")), ("change", ("S-SG",))):
                o["16 cells without noise, weights that %s, largest distance from the count, %s" % (k, PS[t])] = max(Reads(arms(code, "%s-%s" % (f, t), "tune0"), axis_of(code, "%s-%s" % (f, t)), 16).count(True)["largest"] for f in fams)
    diff = out["second code against the first, noise of one cell, per cent"] = {}
    for t in FT:
        for k, nm in ((0, "along"), (1, "across")):
            w = a = 0.0
            lo, hi = 9.0, -9.0
            for fam in ("R-SG", "R-OO", "S-SG"):
                for s in (1, 2):
                    p, q = one[("first", fam, t, s)], one[("second", fam, t, s)]
                    d, c2 = math.log(q[k] / p[k]), 1 / (2 * p[2]) + 1 / (2 * q[2])
                    w, a, lo, hi = w + 1 / c2, a + d / c2, min(lo, d), max(hi, d)
            diff["%s %s" % (PS[t], nm)] = dict(mean=100 * a / w, chance_error=100 / math.sqrt(w), smallest=100 * lo, largest=100 * hi)
    d = math.log(one[("second", "R-SG", "40", 1)][0] / one[("first", "R-SG", "40", 1)][0])
    out["the same in the largest set at 0.40 ps, in chance errors"] = d / math.sqrt(2 / (2 * one[("first", "R-SG", "40", 1)][2]))
    return out


def predictions_part(R):
    """the wrong reads that the design program had stored as expected (95 % ranges, full size) against the counts made here"""
    P = load(os.path.join(MODEL, "design", "predictions8.json"))
    tot, outside = {}, []
    for s in P["sets"]:
        fam = s["name"].rsplit("-", 1)[0]
        for code in CODES:
            for q in (s["programs"].get(code) or {}).get("per_K", []):
                for e in q.get("expected_wrong", []):
                    if e["size"] != "full":
                        continue
                    c = R[s["name"]][code]
                    c = c.get(str(q["K"])) if fam == "U" else c.get("test%d" % e["noise_scale"], {}).get(str(q["K"]))
                    for way, col in (("plain", "wrong_nearest"), ("parity", "wrong_parity")):
                        rng = e.get(way + "_95")
                        if c is None or rng is None or c[col] is None:
                            continue
                        k = "%s, %s" % (code, {"plain": "nearest count", "parity": "parity rule"}[way])
                        t = tot.setdefault(k, [0, 0])
                        t[1] += 1
                        if rng[0] <= c[col] <= rng[1]:
                            t[0] += 1
                        else:
                            outside.append(dict(code=code, set=s["name"], cells=q["K"], noise=e["noise_scale"], way=way, counted=c[col], reads=c["reads"], range=rng))
    return dict(inside_and_compared=tot, outside=outside)


# ------------------------------------------------------------------------------------------------ the tables in the paper's form
MINUS = "\u2212"
sg = lambda x, d: ("%.*f" % (d, x if x else 0.0)).replace("-", MINUS)                  # a true zero has no sign
th = lambda n: "{:,}".format(n)
size3 = lambda x: "%.4f" % x if x < 0.09995 else "%.3f" % x                      # a spread with three digits


def two(a, b, f=str):
    return "%s ; %s" % (f(a), f(b))


def power(x, digits=0):
    """a small number as the paper writes it: 4 x 10^-10"""
    if x == 0:
        return "0"
    e = math.floor(math.log10(x))
    m = round(x / 10.0 ** e, digits)
    if m >= 10:
        m, e = m / 10, e + 1
    return "%.*f \u00d7 10<sup>%s%d</sup>" % (digits, m, MINUS, -e)


def tables(R):
    T = {}
    C = lambda ft, k: (R["cell"]["first " + ft][k], R["cell"]["second " + ft][k])
    if "cell" in R:
        arm = lambda ft, k: "%s at %s\u00b0" % (two(*(x[0] for x in C(ft, k)), f=lambda x: "%.3f" % x), two(*(x[1] for x in C(ft, k)), f=lambda x: sg(x, 1)))
        rows = [("step, in units of the rest density", lambda f: two(*C(f, "step"), f=lambda x: "%.4f" % x)), ("angle of the read axis", lambda f: two(*C(f, "axis_deg"), f=lambda x: sg(x, 1)) + "\u00b0"),
                ("wave of arm P at the high set: size, angle", lambda f: arm(f, "arm_high")), ("wave of arm P at the low set: size, angle", lambda f: arm(f, "arm_low")),
                ("arm N against minus arm P, largest difference", lambda f: two(*C(f, "n_against_minus_p"), f=power)), ("what the two slots before leave, at most", lambda f: two(*C(f, "histories_along"), f=lambda x: power(x, 1 if x > 1e-5 else 0))),
                ("what a weight that has just changed leaves: along; across the axis", lambda f: "%s, across %s" % (two(*C(f, "changed_weight_along"), f=lambda x: "%.4f" % x), two(*C(f, "changed_weight_across"), f=lambda x: "%.4f" % x))),
                ("largest fluid speed", lambda f: two(*C(f, "largest_speed"), f=lambda x: "%.3f" % x)), ("lowest density", lambda f: two(*C(f, "lowest_density"), f=lambda x: "%.3f" % x))]
        T["7"] = [[n, g("85"), g("40")] for n, g in rows]
        if "R-SG-85" in R:
            T["7"].append(["spread of the read at thermal noise"] + [two(*(R["R-SG-" + f][c]["test1"]["1"]["spread"] for c in CODES), f=size3) for f in FT])
        T["B9"] = [["%.1f" % R["cell"]["first 85"]["sizes"][i]] + [two(*(R["cell"]["%s %s" % (c, f)][k][i] for c in CODES), f=lambda x: sg(x, 4)) for f in FT for k in ("along", "across")] for i in range(0, 21, 2)]

    def long_table(sets, par, unit3=False):
        L = []
        for name in sets:
            ft = name[-2:]
            for part, noise in (("test1", "thermal"), ("test2", "twice")):
                a, b = (R[name][c].get(part) for c in CODES)
                if a is None:
                    continue
                for K in a:
                    p, q = a[K], b[K]
                    row = ["%s, %s" % (PS[ft], noise) if not unit3 else PS[ft], K, th(p["reads"]) if p["reads"] == q["reads"] else two(p["reads"], q["reads"], th), two(p["wrong_nearest"], q["wrong_nearest"])]
                    row += [two(p["wrong_parity"], q["wrong_parity"])] if par else []
                    row += [two(p["spread"], q["spread"], (lambda x: "%.3f" % x) if unit3 else size3), two(*((x["F_parity"] if unit3 and par else x["F_nearest"]) for x in (p, q)), f=lambda x: "%.1f" % x)]
                    L.append(row)
        return L
    if "R-SG-85" in R:
        T["B1"], T["B2"] = long_table(("R-SG-85", "R-SG-40"), True), long_table(("R-OO-85", "R-OO-40"), False)
    if "S-SG-85" in R:
        T["B3"] = long_table(("S-SG-85", "S-SG-40"), True)
    if "B2-SG-85" in R:
        T["B4"], T["B5"] = long_table(("B2-SG-85", "B2-SG-40"), True, True), long_table(("B2-OO-85", "B2-OO-40"), False, True)
    if "R-SG-85" in R and "S-SG-85" in R:
        T["8"] = []
        for noise, part in (("thermal", "test1"), ("twice", "test2")):
            for fam, nm in (("R-SG", "held, sign"), ("R-OO", "held, on or off"), ("S-SG", "swapped, sign")):
                for ft in FT:
                    a, b = (R["%s-%s" % (fam, ft)][c][part] for c in CODES)
                    w = lambda K: "%s of %s%s" % (two(a[K]["wrong_nearest"], b[K]["wrong_nearest"]), th(a[K]["reads"]), "" if a[K]["reads"] == b[K]["reads"] else " (%s)" % th(b[K]["reads"]))
                    T["8"].append(["%s, %s, %s" % (nm, PS[ft], noise)] + [two(a[K]["F_nearest"], b[K]["F_nearest"], lambda x: "%.1f" % x) for K in ("1", "16")] + [w(K) for K in ("16", "32", "64")])
        order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
        T["8"] = [T["8"][i] for i in order]
    if "A8-85" in R:
        T["B6"] = []
        for ft in FT:
            for K in ("16", "64"):
                a, b = (R["A8-" + ft][c][K] for c in CODES)
                T["B6"].append([PS[ft], K, th(a["reads"]), two(a["error_with_noise"], b["error_with_noise"], lambda x: "%.4f" % x), two(a["ratio_without_noise"], b["ratio_without_noise"], lambda x: "%.1f" % x), two(a["ratio_with_noise"], b["ratio_with_noise"], lambda x: "%.1f" % x)])
    if "U-85" in R:
        T["B7"], T["9"] = [], []
        for ft in FT:
            for K in KS[:6]:
                a, b = (R["U-" + ft][c][str(K)] for c in CODES)
                e0, e1 = two(a["without_noise"]["spread"], b["without_noise"]["spread"], lambda x: "%.3f" % x), two(a["spread"], b["spread"], lambda x: "%.3f" % x)
                T["B7"].append([PS[ft], str(K), th(a["reads"]), two(a["wrong_nearest"], b["wrong_nearest"]), two(a["wrong_parity"], b["wrong_parity"]), e0, e1])
                if K >= 8:
                    T["9"].append([PS[ft], str(K), th(a["reads"]), two(a["wrong_nearest"], b["wrong_nearest"]), e0, e1])
    if "trim" in R:
        T["B8"] = []
        sign = lambda x: "0" if abs(x) < 0.0005 else ("+" if x > 0 else MINUS) + "%.3f" % abs(x)
        for k, v in R["trim"].items():
            ft, e, lv = k.split()
            f = lambda q: two(*("none" if v[c] is None else sign(v[c][q]) for c in CODES))
            T["B8"].append([PS[ft], e.replace("-", MINUS) + " %", {"H": "high", "L": "low"}[lv], f("shift"), f("across")])
    return T


NUMBER = {"7": "7", "8": "8", "9": "9", "B1": "B1", "B2": "B2", "B3": "B3", "B4": "B4", "B5": "B5", "B6": "B6", "B7": "B7", "B8": "B8", "B9": "B9"}          # the numbers of the tables in the paper; the keys of this program are the numbers that they had when it was written
HEAD = {"7": "One arm and one cell (without noise but for the last row)", "8": "Rows with noise; nearest count", "9": "Rows of unequal arms", "B1": "Held weights, sign input", "B2": "Held weights, bursts on or off", "B3": "Swapped weights, sign input",
        "B4": "Two bits per slot, signed sizes; spread in thirds of a step", "B5": "Two bits per slot, sizes from zero; spread in thirds of a step", "B6": "One slot per activation, not rounded", "B7": "Arms whose lengths scatter by 1 %",
        "B8": "The trim of one arm, without noise", "B9": "What a held cell of weight +1 reads when the burst is smaller"}
COLUMNS = {"7": ["quantity", "0.85 ps", "0.40 ps"], "8": ["weights, input, friction time, noise", "F, 1 cell", "F, 16 cells", "wrong, 16 cells", "wrong, 32 cells", "wrong, 64 cells"], "9": ["friction time", "cells", "reads", "wrong, nearest", "fixed error", "error with noise"],
           "B1": ["friction time, noise", "cells", "reads", "wrong, nearest", "wrong, parity", "spread", "F, nearest"], "B2": ["friction time, noise", "cells", "reads", "wrong, nearest", "spread", "F, nearest"], "B4": ["friction time", "cells", "reads", "wrong, nearest", "wrong, parity", "spread", "F, parity"],
           "B5": ["friction time", "cells", "reads", "wrong, nearest", "spread", "F, nearest"], "B6": ["friction time", "cells", "reads", "error with noise", "dB without noise", "dB with noise"], "B7": ["friction time", "cells", "reads", "wrong, nearest", "wrong, parity", "error without noise", "error with noise"],
           "B8": ["friction time", "arm P longer by", "zero cell", "shift of the inner gate", "read left across"], "B9": ["clock factor", "0.85 along", "0.85 across", "0.40 along", "0.40 across"]}
COLUMNS["B3"] = COLUMNS["B1"]


def show(T, R):
    plain = lambda s: re.sub(r"<sup>(.*?)</sup>", r"^\1", s)
    for k in ("7", "8", "9", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9"):
        if k in T:
            L = [COLUMNS[k]] + [[plain(c) for c in r] for r in T[k]]
            w = [max(len(r[i]) for r in L) for i in range(len(L[0]))]
            print("\nTable %s. %s (first ; second code)" % (NUMBER[k], HEAD[k]))
            for r in L:
                print("  " + " | ".join(c.ljust(n) for c, n in zip(r, w)).rstrip())
    if "cell" in R:
        print("\nClock sizes and the weight on one gate (first ; second code)")
        for ft in FT:
            c = [R["cell"]["%s %s" % (x, ft)] for x in CODES]
            print("  %s: a third of a step asks for a burst of %.3f ; %.3f, two thirds for %.3f ; %.3f; half the burst gives %.2f ; %.2f of a step; weight on the inner gate alone, outer gates at +0.20: %.3f ; %.3f of the full step, speed %.3f ; %.3f"
                  % ((PS[ft],) + tuple(x[k] for k in ("size_for_one_third", "size_for_two_thirds") for x in c) + tuple(x["along"][10] for x in c) + tuple(x["inner_gate_alone"]["+0.20"] for x in c) + tuple(x["inner_gate_alone_speed"] for x in c)))
    if "B2-SG-85" in R:
        print("\nTwo bits per slot without the table of sizes, rows of 16, no noise, parity rule, wrong of 512: 0.85 ps %d ; %d, 0.40 ps %d ; %d" % tuple(R["B2-SG-" + f][c]["without_the_table_wrong_parity_16"] for f in FT for c in CODES))
    if "A8-85" in R:
        print("\nOne slot per activation, rows of 16, ratio with the expected size of the sums, dB: 0.85 ps %.1f ; %.1f, 0.40 ps %.1f ; %.1f" % tuple(R["A8-" + f][c]["16"]["ratio_with_the_expected_sum"] for f in FT for c in CODES))
    if "added" in R:
        print("\nCounts that no blind recount made")
        for k, v in R["added"]["first"].items():
            w = R["added"]["second"][k]
            f = lambda x: "%.6f" % x if isinstance(x, float) else ", ".join("%s %s" % (a, ("%.4f" % b) if isinstance(b, float) else b) for a, b in x.items() if b is not None and a in ("reads", "wrong_nearest", "wrong_parity", "arms", "median_of_the_lowest_density", "below_0_2")) if isinstance(x, dict) else str(x)
            print("  %s: %s ; %s" % (k, f(v), f(w)))
        for k, v in R["added"]["second code against the first, noise of one cell, per cent"].items():
            print("  noise of one cell, second code against the first, %s: %+.1f %% +- %.1f, from set to set %+.1f to %+.1f" % (k, v["mean"], v["chance_error"], v["smallest"], v["largest"]))
        print("  along the axis in the largest set at 0.40 ps: %.1f chance errors" % R["added"]["the same in the largest set at 0.40 ps, in chance errors"])
    if "predictions" in R:
        print("\nWrong reads inside the 95 % ranges that the design program had stored before (inside, compared)")
        for k, v in R["predictions"]["inside_and_compared"].items():
            print("  %s: %d of %d" % (k, v[0], v[1]))
        for x in R["predictions"]["outside"]:
            print("  outside: %(code)s code, %(set)s, %(cells)d cells, noise x%(noise)d, %(way)s: %(counted)d of %(reads)d, range %(range)s" % x)


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items() if k != "rot"}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.generic):
        return o.item()
    return o


def main():
    a = sys.argv[1:]
    dst = os.path.join(HERE, "recount.json")
    if "-o" in a:
        i = a.index("-o")
        dst = a[i + 1]
        del a[i:i + 2]
    parts = a or ["cell", "rows", "swapped", "twobit", "activation", "unequal", "trim", "added", "predictions"]
    t0, R = time.time(), {}
    if "cell" in parts:
        R["cell"] = cell_part()
    if "rows" in parts or "predictions" in parts:
        R.update(rows_part())
    if "swapped" in parts or "predictions" in parts:
        R.update(swapped_part())
    if "twobit" in parts or "predictions" in parts:
        R.update(twobit_part(R.get("cell")))
    if "activation" in parts:
        R.update(activation_part())
    if "unequal" in parts or "predictions" in parts:
        R.update(unequal_part())
    if "trim" in parts:
        R["trim"] = trim_part()
    if "added" in parts:
        R["added"] = added_part()
    if "predictions" in parts:
        R["predictions"] = predictions_part(R)
    T = tables(R)
    show(T, R)
    if not a or "-o" in sys.argv:
        out = clean(dict(what="the counts of Part VIII from the stored arm rows of both codes (recount.py)", parts=parts, results=R, tables=T))
        json.dump(out, open(dst, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    n = {c: sum(sum(v[c]["rows"].values()) for k, v in R.items() if isinstance(v, dict) and c in v and isinstance(v[c], dict) and isinstance(v[c].get("rows"), dict)) for c in CODES}
    if not a:
        print("\narm rows in the counted sets with their tuning rows: %s ; %s; time %.0f s" % (th(n["first"]), th(n["second"]), time.time() - t0))


if __name__ == "__main__":
    main()
