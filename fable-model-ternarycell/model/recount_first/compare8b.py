# -*- coding: utf-8 -*-
"""Recount of the first code, second comparison (after the driver's files were opened, so NOT blind; the counting is my own code all the same).

  A  seeds, trits, inputs and length errors made anew from the formula in the driver's notes.md
  B  frozen axes (cut8_*.json) and frozen table (table8.json): numbers, hashes of the tuning rows, order in time
  C  counts of the base size (sets_base.json) against my blind counts of the base size
  D  T0 and trim entries that the blind recount did not have
  E  the driver's additions: 128 cells, rms over root K, tails, read ends, noise against |g|, noise of single arms, shape, largest row, error of the
     weight, arithmetic with random length errors, fine grid
Output: compare8b.json and a printed list."""
import os

for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "2"
import collections
import hashlib
import json
import math
import time

import numpy as np
from scipy.special import erfcinv

from recount8 import Reads, frame_from, value
from rows_in import E, ENDS, FR, ROWS, Block, joined, read_set, yy

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.dirname(ROWS)
J = lambda n: json.load(open(os.path.join(FIRST, n), encoding="utf-8"))
OUT = []


def say(name, ok, detail):
    OUT.append(dict(name=name, passed=None if ok is None else bool(ok), detail=detail))
    print("%-5s %-52s %s" % ("OK" if ok else ("FAIL" if ok is not None else "info"), name, detail), flush=True)


class Diff:
    """collects differences of numbers"""

    def __init__(self):
        self.n, self.w = 0, (0.0, "", None, None)

    def add(self, a, b, where=""):
        self.n += 1
        if a is None and b is None:
            return
        d = abs(a - b) if a is not None and b is not None else float("inf")
        if d > self.w[0] or self.n == 1:
            self.w = (d, where, a, b)

    def text(self):
        return "%d numbers, largest difference %.1e (%s: %s against mine %s)" % ((self.n,) + self.w)


SETS = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "A8-85", "A8-40"]
R = {n: read_set(n) for n in SETS}
B = {}
for n in SETS:
    for w in ("tune_nf", "tune_n1", "test_n1", "test_n2", "twin_nf"):
        b = Block([r for r in R[n] if r["what"] not in ("table", "trim")], w)
        if b.G:
            B[n, w] = b
INP = {"R-SG": "sign", "R-OO": "on_off", "U": "sign", "S-SG": "sign", "B2-SG": "digit", "B2-OO": "digit", "A8": "number"}


def frame(b, e=E):
    a = {}
    for X, k, h in (("PH", 0, 1), ("PL", 0, 0), ("NH", 1, 1), ("NL", 1, 0)):
        y, g, H = b.y[:, :, k, e, 1:], b.g[:, :, k, 1:], b.H[:, :, k, 1:]
        m = (np.abs(g) == 1) & (H == h)
        a[X] = (y[m] / g[m]).mean()
    return frame_from(a)


F = {n: frame(B[n, "tune_nf"]) for n in SETS if (n, "tune_nf") in B and n[:2] in ("R-", "S-")}
for f in ("85", "40"):
    for k in ("U", "B2-SG", "A8"):
        F["%s-%s" % (k, f)] = F["R-SG-" + f]
    F["B2-OO-" + f] = F["R-OO-" + f]
rms = lambda x: float(np.sqrt((np.asarray(x) ** 2).mean()))

# ------------------------------------------------------------------------------------------------ A: seeds and draws
bad, total = [], 0
W_ = {"tune_n1": 1, "test_n1": 2, "test_n2": 3}
for i, n in enumerate(SETS):
    for r in R[n]:
        if r["seed"] is not None:
            total += 1
            s = 20_000_000_000 + 100_000_000 * (i + 1) + 1_000_000 * W_[r["what"]] + 1000 * r["group"] + 2 * r["cell"] + "PN".index(r["kind"])
            if s != r["seed"]:
                bad.append((n, r["what"], r["group"], r["cell"], r["kind"], r["seed"], s))
say("A seed of every row with noise from the formula", not bad, "%d rows, %d exceptions %s" % (total, len(bad), bad[:3]))
bad, ng = [], 0
tab = J("table8.json")["tables"]
from scipy.interpolate import PchipInterpolator
G_ = {"85": PchipInterpolator(tab["0.85"]["u"], tab["0.85"]["g"]), "40": PchipInterpolator(tab["0.40"]["u"], tab["0.40"]["g"])}
gd = 0.0
for i, n in enumerate(SETS):
    fam, fr = n.rsplit("-", 1)
    for w, code in (("tune_nf", 0), ("tune_n1", 0), ("test_n1", 2), ("twin_nf", 2), ("test_n2", 3)):
        if (n, w) not in B:
            continue
        b = B[n, w]
        for q in range(b.G):
            ng += 1
            rng = np.random.default_rng(30_000_000_000 + 100_000_000 * (i + 1) + 1_000_000 * code + 1000 * (q + 1))
            t = rng.integers(-1, 2, (16, 16)) if fam == "S-SG" else np.repeat(rng.integers(-1, 2, 16)[:, None], 16, 1)
            x = rng.integers(0, {"A8": 256, "B2-SG": 4, "B2-OO": 4}.get(fam, 2), (16, 16))
            x = {"B2-SG": np.array([-3, -1, 1, 3]), "B2-OO": np.arange(4)}[fam][x] if fam.startswith("B2") else x
            ok = np.array_equal(t, b.t[q, :, 0, 1:]) and np.array_equal(x, b.inp[q, :, 0, 1:])
            if fam == "U":
                e = rng.choice([-0.02, -0.01, 0.0, 0.01, 0.02], (16, 2), p=[1 / 16, 4 / 16, 6 / 16, 4 / 16, 1 / 16])
                ok = ok and np.allclose(e, b.eps[q], atol=1e-12)
            if fam == "A8":
                X = (2 * x - 255) / 255
                gd = max(gd, float(np.abs(np.sign(X) * G_[fr](np.abs(X)) - b.g[q, :, 0, 1:]).max()))
            if fam.startswith("B2"):
                want = np.where(np.abs(x) == 1, tab["0." + fr]["g_1"], np.where(np.abs(x) == 2, tab["0." + fr]["g_2"], np.where(x == 0, 0.0, 1.0))) * np.where(x < 0, -1, 1)
                gd = max(gd, float(np.abs(want - b.g[q, :, 0, 1:]).max()))
            if not ok:
                bad.append((n, w, q + 1))
say("A trits, inputs, length errors from the formula", not bad, "%d groups made anew with numpy's default_rng, %d exceptions %s" % (ng, len(bad), bad[:3]))
say("A factors of B2 and A8 from the frozen table", gd < 1e-10, "largest difference %.1e" % gd)

# ------------------------------------------------------------------------------------------------ B: frozen axes and table
D, late, hs = Diff(), [], []
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
    c = J("cut8_%s.json" % n)
    for e, q in enumerate(c["ends"]):
        f = frame(B[n, "tune_nf"], e)
        assert abs(q["read_end"] - ENDS[e]) < 1e-9
        D.add(q["step"], f["s"], n + " step at " + str(ENDS[e]))
        D.add(q["theta_rad"], f["theta"], n + " theta")
        for X in f["a"]:
            D.add(q["a"][X][0], f["a"][X].real, n + X)
            D.add(q["a"][X][1], f["a"][X].imag, n + X)
    for fn, h in c["tuning_rows_sha256"].items():
        got = hashlib.sha256(open(os.path.join(ROWS, n, fn), "rb").read()).hexdigest()
        if got != h:
            hs.append((n, fn))
    users = [n] + {"R-SG-85": ["U-85", "B2-SG-85", "A8-85"], "R-SG-40": ["U-40", "B2-SG-40", "A8-40"], "R-OO-85": ["B2-OO-85"], "R-OO-40": ["B2-OO-40"]}.get(n, [])
    first_noise = min(r["_time"] for m in users for r in R[m] if r["noise_scale"])
    last_nf = max(r["_time"] for r in R[n] if r["what"] == "tune_nf")
    if not (last_nf <= c["frozen_at"] <= first_noise):
        late.append((n, last_nf, c["frozen_at"], first_noise))
    print("      %s: last noise-free tuning file %s, frozen %s, first file with noise that uses it %s" % (n, last_nf, c["frozen_at"], first_noise))
say("B frozen axes at the three read ends", D.w[0] < 1e-12, D.text())
say("B tuning rows are those that were frozen (SHA-256)", not hs, "%s" % (hs or "24 files, all the same"))
say("B axes frozen after the noise-free rows and before any row with noise", not late, late or "all six")
h = hashlib.sha256(open(os.path.join(FIRST, "table8.json"), "rb").read()).hexdigest()
t8 = J("table8.json")
fb2 = min(r["_time"] for m in SETS if m[:2] in ("B2", "A8") for r in R[m])
say("B table8.json: hash and time", h == J("result8_first.json")["tables"]["clock_sizes"]["sha256"] and t8["frozen_at"] < fb2, "SHA-256 %s..., frozen %s, first B2 or A8 file %s" % (h[:12], t8["frozen_at"], fb2))
sup = {}
for fr in ("85", "40"):
    import glob
    a = {}
    for p in glob.glob(os.path.join(FIRST, "superseded", "T0-%s_run1" % fr, "*.json")):
        for r in json.load(open(p, encoding="utf-8"))["rows"]:
            a[r["tag"]] = (r["y_re"], r["y_im"])
    b = {r["tag"]: (r["y_re"], r["y_im"]) for r in read_set("T0-" + fr)}
    sup[fr] = (len(a), len(b), sum(a.get(k) == b[k] for k in b))
say("B first run of T0 (superseded) has the same outputs", all(v[0] == v[1] == v[2] for v in sup.values()), "rows of run 1, run 2, equal to the last digit: %s" % sup)

# ------------------------------------------------------------------------------------------------ C: base size
mine = {s["name"]: s for s in json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))["sets"]}
nb, wrong, D = 0, [], Diff()
for s in J("sets_base.json")["sets"]:
    m = mine[s["name"]]
    for e in s["per_K"]:
        if s["name"].startswith("A8"):
            f = [x for x in m["per_K_base"] if x["K"] == e["K"]][0]
            nb += 1
            if e["reads"] != f["reads"]:
                wrong.append((s["name"], e["K"], "reads"))
            D.add(e["rms_e_with_noise"], f["rms_e_with_noise"], s["name"])
            D.add(e["ratio_dB_with_noise"], f["ratio_dB_with_noise"], s["name"])
            continue
        f = [x for x in m["per_K"] if x["K"] == e["K"]][0]
        for o in e["tests"]:
            q = [x for x in f["tests_base"] if x["noise_scale"] == o["noise_scale"]]
            if not q:
                wrong.append((s["name"], e["K"], o["noise_scale"], "not in mine"))
                continue
            q = q[0]
            for k in ("reads", "wrong_plain") + (("wrong_parity",) if o.get("wrong_parity") is not None else ()):
                nb += 1
                if o[k] != q[k]:
                    wrong.append((s["name"], e["K"], o["noise_scale"], k, o[k], q[k]))
            D.add(o["rms_v_minus_c"], q["rms_v_minus_c"], s["name"])
            D.add(o["lowest_right_plain"], q["lowest_right_plain"], s["name"])
say("C counts of the base size (sets_base.json)", not wrong, "%d counts, different: %s; %s" % (nb, wrong, D.text()))

# ------------------------------------------------------------------------------------------------ D: rest of T0 and of the trim
res = J("result8_first.json")
D = Diff()
for t in res["T0"]:
    fr = "85" if t["friction_ps"] == 0.85 else "40"
    rows = read_set("T0-" + fr)
    for q in t["other_read_ends"]:
        e = [i for i, x in enumerate(ENDS) if abs(x - q["read_end"]) < 1e-9][0]
        a = {r["kind"] + r["levels"][0]: yy(r, e)[3] for r in rows if r["what"] == "a" and r["g"][0] == 1}
        f = frame_from(a)
        D.add(q["step"], f["s"], "T0-%s step at %s" % (fr, q["read_end"]))
        D.add(q["theta_deg"], math.degrees(f["theta"]), "T0-%s theta at %s" % (fr, q["read_end"]))
    a = {r["kind"] + r["levels"][0]: yy(r)[3] for r in rows if r["what"] == "a" and r["g"][0] == 1}
    f = frame_from(a)
    D.add(t["step"], f["s"], "T0-%s step from slot 3, g = +1" % fr)
    D.add(t["theta_deg"], math.degrees(f["theta"]), "T0-%s theta from slot 3" % fr)
    for q in t["inner_only"]:
        E_ = [r for r in rows if r["what"] == "e" and r["gate_levels"]["H"]["SoL"] == q["outer_level"]]
        for r in E_:
            D.add(q["sizes"][r["kind"] + r["levels"][0]], abs(yy(r)[3]), "inner only")
        D.add(q["speed"], max(r["umax"] for r in E_), "inner only speed")
        D.add(q["density_min"], min(r["hmin"] for r in E_), "inner only density")
        g = frame_from({r["kind"] + r["levels"][0]: yy(r)[3] for r in E_})
        D.add(q["step_fraction"], g["s"] / f["s"], "inner only fraction, frame of slot 3")
        D.add(q["angle_deg"], math.degrees(g["theta"] - f["theta"]), "inner only angle, frame of slot 3")
    D.add(t["speed"], max(r["umax"] for r in rows if r["what"] != "e"), "T0 speed without the rows (e)")
    D.add(t["density_min"], min(r["hmin"] for r in rows if r["what"] != "e"), "T0 density without the rows (e)")
    sz = {(r["kind"], round(r["g"][0], 2)): yy(r)[3] for r in rows if r["what"] == "d" and r["tag"].startswith("size")}
    u = [((sz["P", round(0.05 * i, 2)] + sz["N", round(0.05 * i, 2)]) * f["rot"]).real for i in range(21)]
    G1 = PchipInterpolator(u, [0.05 * i for i in range(21)])
    k = "0." + fr
    D.add(tab[k]["g_1"], float(G1(1 / 3)), "g_1, frame of slot 3")
    D.add(tab[k]["g_2"], float(G1(2 / 3)), "g_2, frame of slot 3")
    D.add(tab[k]["u_of_one_third"], u[6] + (1 / 3 - 0.3) / 0.05 * (u[7] - u[6]), "u(1/3) as a straight line between two points of the table")
say("D T0 with a_X from slot 3 and g = +1 alone", D.w[0] < 1e-9, D.text())
D, two = Diff(), []
mt = {(x["friction_ps"], round(x["eps_P"], 4), x["zero"]): x for x in json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))["U"]["trim"]}
mc = {(x["friction_ps"], round(x["eps_P"], 4), round(x["eps_N"], 4), x["trit"], x["g"]): x for x in json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))["U"]["cells"]}
for x in res["U"]["trim"]:
    k = (x["friction_ps"], round(x["eps_P"], 4), x["zero"])
    if "v_untrimmed_plus_cell" in x:
        D.add(x["v_untrimmed_plus_cell"], mc[k[0], k[1], 0.0, "+1", 1]["v"], str(k))
        D.add(x["v_untrimmed_minus_cell"], mc[k[0], k[1], 0.0, "-1", 1]["v"], str(k))
        o = mt[k[0], k[1], "zero-low" if k[2] == "zero-high" else "zero-high"]["d"]
        D.add(x["d_of_the_other_zero_cell"], o, str(k) + " other d")
    if len(mt[k].get("roots_in_the_range", [])) > 1:
        two.append("%s: d = %s, driver takes %+.4f" % (k, [round(q["d_from_the_scan_alone"], 4) for q in mt[k]["roots_in_the_range"]], x["d"]))
say("D trim: the rest of the entries", D.w[0] < 1e-9, D.text())
say("D trim: more than one zero in the range", None, "; ".join(two))

# ------------------------------------------------------------------------------------------------ E: additions
X = J("extra8.json")
RS = [n for n in SETS if n[:4] in ("R-SG", "R-OO", "S-SG")]
rd = lambda n, w, K, f=None: Reads(B[n, w], f or F[n], K, 1, value(B[n, w], INP[n.rsplit("-", 1)[0]]))
D, cnt, wr = Diff(), 0, []
seen = set()
for x in X["k128"]:
    n, w = x["set"], "test_n%d" % x["noise_scale"]
    seen.add((n, w))
    q = rd(n, w, 128).judge(x["wrong_parity"] is not None)
    for a in ("reads", "wrong_plain", "wrong_parity"):
        if x[a] is not None:
            cnt += 1
            if x[a] != q[a]:
                wr.append((n, w, a, x[a], q[a]))
    D.add(x["rms_v_minus_c"], q["rms_v_minus_c"], n)
    D.add(x["largest_abs_v_minus_c"], q["largest_abs_v_minus_c"], n)
full = {(n, w) for n in RS for w in ("test_n1", "test_n2") if B[n, w].G * 16 // 128 * 16 >= 64}
say("E reads of 128 cells", not wr and seen == full, "%d counts, different %s; %s" % (cnt, wr, D.text()))
D = Diff()
one = {}
for x in X["pooled"]:
    n, w = x["set"], "test_n%d" % x["noise_scale"]
    for K in (1, 2, 4, 8, 16, 32, 64):
        D.add(x["over_root_K"][str(K)], rms(rd(n, w, K).d) / math.sqrt(K), "%s %s K %d" % (n, w, K))
    one[n, w] = rms(rd(n, w, 1).d)
say("E rms over root K", D.w[0] < 1e-12, D.text())
wr, cnt = [], 0
for x in X["tails"]:
    K = x["K"]
    z = np.concatenate([np.abs(rd(n, w, K).d).ravel() / (one[n, w] * math.sqrt(K)) for n in RS for w in ("test_n1", "test_n2")])
    cnt += 1
    if z.size != x["reads"]:
        wr.append((K, "reads", x["reads"], z.size))
    for b in x["beyond"]:
        cnt += 1
        if int((z > b["times"]).sum()) != b["found"]:
            wr.append((K, b["times"], b["found"], int((z > b["times"]).sum())))
say("E reads beyond 2 to 4.5 times the rms", not wr, "%d counts, different: %s (rms of a read of K cells = root K times that of a cell of the same set and scale)" % (cnt, wr))
own = {}
for K in (1, 16, 64):
    z = np.concatenate([np.abs(rd(n, w, K).d).ravel() / rms(rd(n, w, K).d) for n in RS for w in ("test_n1", "test_n2")])
    own[K] = {c: int((z > c).sum()) for c in (3.5, 4.0, 4.5)}
say("E the same with the rms of the reads of K cells themselves", None, str(own))
D, wr = Diff(), []
for x in X["read_ends"]:
    n = x["set"]
    for i, q in enumerate(x["ends"]):
        f = frame(B[n, "tune_nf"], i)
        D.add(q["step"], f["s"], n)
        D.add(q["theta_deg"], math.degrees(f["theta"]), n)
        for p in q["per_K"]:
            b = B[n, "test_n1"]
            r = Reads(b, f, p["K"], 1, value(b, INP[n.rsplit("-", 1)[0]]), z=b.cells(i))
            j = r.judge(p["wrong_parity"] is not None)
            D.add(p["F_plain_from_rms"], 0.5 / j["rms_v_minus_c"], n)
            if (p["test_reads"], p["wrong_plain"], p["wrong_parity"]) != (j["reads"], j["wrong_plain"], j.get("wrong_parity")):
                wr.append((n, q["read_end"], p["K"]))
say("E the three read ends", not wr and D.w[0] < 1e-9, "wrong reads different: %s; %s" % (wr, D.text()))
D = Diff()
for x in X["noise_of_g"]:
    n = x["set"]
    a, b = (B[n, "test_n1"], B[n, "twin_nf"]) if n.startswith("A8") else (B[n, "tune_n1"], B[n, "tune_nf"])
    d = ((a.y[:, :, :, E, 1:] - b.y[:, :, :, E, 1:]) * F[n]["rot"]).real
    g = np.abs(a.g[:, :, 0, 1:])
    zc = d.sum(axis=2)
    for q in x["bins"]:
        lo, hi = q["size_from"], q["size_to"]
        m = (g <= 0.01) if hi <= 0.01 and lo == 0 else ((g > lo) & (g <= hi + (0.01 if hi == 1.0 else 0)))      # the driver's first bin is |g| up to 0.01 (A8 has no slot with g = 0)
        D.add(q["cell"], rms(zc[m]), "%s %.2f to %.2f" % (n, lo, hi))
        D.add(float(q["arm_reads"]), float(2 * m.sum()), "%s %.2f to %.2f reads" % (n, lo, hi))
say("E noise of a cell against the size of the burst", D.w[0] < 1e-9, D.text() + "; slots of A8 with g exactly 0: %s, with |g| up to 0.01: %s" % ([int((B[n, "test_n1"].g[:, :, 0, 1:] == 0).sum()) for n in ("A8-85", "A8-40")], [int((np.abs(B[n, "test_n1"].g[:, :, 0, 1:]) <= 0.01).sum()) for n in ("A8-85", "A8-40")]))
NZ = {x["set"]: x for x in J("noise8.json")["sets"]}
D = Diff()
for n, x in NZ.items():
    a, b = B[n, "tune_n1"], B[n, "tune_nf"]
    d = (a.y[:, :, :, E, 1:] - b.y[:, :, :, E, 1:]) * F[n]["rot"]
    g, H = a.g[..., 1:], a.H[..., 1:]
    for k, v in x["arm"].items():
        kd, lv, bu = "PN".index(k[0]), k[1] == "H", "no burst" not in k
        m = (H[:, :, kd] == lv) & ((np.abs(g[:, :, kd]) == 1) if bu else (g[:, :, kd] == 0))
        q = d[:, :, kd][m]
        for c, y in (("along", rms(q.real)), ("across", rms(q.imag)), ("mean_along", float(q.real.mean())), ("reads", int(m.sum()))):
            D.add(float(v[c]), float(y), "%s %s %s" % (n, k, c))
    zc = d.sum(axis=2)
    t, g0 = a.t[:, :, 0, 1:], g[:, :, 0]
    for k, v in x["cell"].items():
        m = ((t != 0) if "+-1" in k else (t == 0)) & ((g0 == 0) if "no burst" in k else (g0 != 0))
        D.add(v["along"], rms(zc[m].real), "%s %s" % (n, k))
        D.add(float(v["reads"]), float(m.sum()), "%s %s reads" % (n, k))
    D.add(x["neighbouring_slots"], float((zc[..., 1:].real * zc[..., :-1].real).mean() / (zc.real ** 2).mean()), n + " neighbouring slots")
    D.add(x["arms_of_a_cell"], float((d[:, :, 0].real * d[:, :, 1].real).mean() / math.sqrt((d[:, :, 0].real ** 2).mean() * (d[:, :, 1].real ** 2).mean())), n + " arms of a cell")
    for w, s in x["shape"].items():
        r = rd(n, w, 1)
        v, c = r.d.ravel(), r.c.ravel()
        u = (v - v.mean()) / v.std()
        D.add(s["skewness"], float((u ** 3).mean()), n + " skewness")
        D.add(s["excess_kurtosis"], float((u ** 4).mean() - 3), n + " kurtosis")
        D.add(s["gain_less_1"], float((v * c).sum() / (c ** 2).sum()), n + " gain")
say("E noise of single arms and cells, shape, gain", D.w[0] < 1e-9, D.text())
bad = []
FN = lambda p: math.sqrt(2) * float(erfcinv(p))
for x in X["largest_row"]["sets"]:
    n = x["set"].split()[0]
    sg = one[n, "test_n1"] if not n.startswith("U") else x["cell"]
    for key, half in (("plain", 0.5), ("parity", 1.0)):
        for p, K in (x[key] or {}).items():
            k = 1
            while half / (sg * math.sqrt(k + 1)) > FN(float(p)):
                k += 1
            if k != K:
                bad.append((n, key, p, K, k))
say("E largest row for a rate (searched by steps of one cell)", not bad, "%d sets, different: %s" % (len(X["largest_row"]["sets"]), bad))
pe = {-0.02: 1 / 16, -0.01: 4 / 16, 0.0: 6 / 16, 0.01: 4 / 16, 0.02: 1 / 16}
D = Diff()
for x in X["weight_error"]:
    tot = 0
    for t, v in x["states"].items():
        L = [(pe[k[1]] * pe[k[2]], c["v"] - {"+1": 1, "-1": -1}.get(t, 0)) for k, c in mc.items() if k[0] == x["friction_ps"] and k[3] == t and k[4] == 1]
        m, s2 = sum(p * d for p, d in L), sum(p * d * d for p, d in L)
        D.add(v["mean"], m, t)
        D.add(v["rms"], math.sqrt(s2), t)
        D.add(v["largest"], max(abs(d) for p, d in L), t)
        tot += s2 * (1 / 3 if t in ("+1", "-1") else 1 / 6)
    D.add(x["all_cells_rms"], math.sqrt(tot), "all cells")
say("E error of the weight by unequal arms", D.w[0] < 1e-12, D.text())

# arithmetic with random length errors: my own random rows, other numbers, one slot per row (independent reads)
rng = np.random.default_rng(20261227)
big = {}
for s in res["U"]["counted"]:
    fr = s["friction_ps"]
    eps = [-0.02, -0.01, 0.0, 0.01, 0.02]
    err = {t: np.array([[mc[fr, a, b, t, 1]["v"] - {"+1": 1, "-1": -1}.get(t, 0) for b in eps] for a in eps]) for t in ("+1", "-1", "0 zero-high", "0 zero-low")}
    sp1 = [e for e in s["per_K"] if e["K"] == 1][0]["spread_of_the_noise"]
    for x in s["from_the_table_with_random_draws"]:
        K = x["K"]
        if K not in (8, 16, 32, 64):
            continue
        N = 1_600_000 if K <= 16 else 800_000
        acc = [0, 0, 0, 0, 0.0, 0.0]
        for part in range(8):
            n = N // 8
            t = rng.integers(-1, 2, (n, K))
            z = t == 0
            zz = z.reshape(n, -1, min(K, 16))
            order = (np.cumsum(zz, axis=2) - 1).reshape(n, K)
            st = np.where(t == 1, 0, np.where(t == -1, 1, np.where(order % 2 == 0, 2, 3)))
            T4 = np.stack([err["+1"], err["-1"], err["0 zero-high"], err["0 zero-low"]])
            e = rng.choice(5, (n, K, 2), p=list(pe.values()))
            sg = 2 * rng.integers(0, 2, (n, K)) - 1
            a = (T4[st, e[..., 0], e[..., 1]] * sg).sum(axis=1)
            b = a + sp1 * math.sqrt(K) * rng.standard_normal(n)
            acc[0] += int((np.abs(a) >= 0.5).sum())
            acc[1] += int((np.abs(a) >= 1).sum())
            acc[2] += int((np.abs(b) >= 0.5).sum())
            acc[3] += int((np.abs(b) >= 1).sum())
            acc[4] += float((a ** 2).sum())
            acc[5] += float((b ** 2).sum())
        big[s["name"], K] = dict(N=N, plain_nf=acc[0] / N, parity_nf=acc[1] / N, plain=acc[2] / N, parity=acc[3] / N, rms_nf=math.sqrt(acc[4] / N), rms=math.sqrt(acc[5] / N))
        m = big[s["name"], K]
        rows = x["rows"]
        # chance of the driver's share: its reads come 16 to a row with the same arms; take the rows as the independent number (cautious)
        dev = []
        for a, b in (("wrong_plain_with_noise", "plain"), ("wrong_parity_with_noise", "parity"), ("wrong_plain_noise_free", "plain_nf")):
            p = m[b]
            c = math.sqrt(max(p, 1 / N) * (1 / rows + 1 / N))
            dev.append((x[a] - p) / c)
        say("E random length errors %s K %d" % (s["name"], K), max(abs(q) for q in dev) < 4 and abs(x["rms_with_noise"] / m["rms"] - 1) < 0.02,
            "rms %.4f and %.4f (mine %.4f, %.4f); wrong with noise: plain %.3e (mine %.3e), parity %.2e (mine %.2e); without noise plain %.3e (mine %.3e); differences in cautious chance errors %s"
            % (x["rms_noise_free"], x["rms_with_noise"], m["rms_nf"], m["rms"], x["wrong_plain_with_noise"], m["plain"], x["wrong_parity_with_noise"], m["parity"], x["wrong_plain_noise_free"], m["plain_nf"], " ".join("%+.1f" % q for q in dev)))

# fine grid
fine = J("fine8.json")
gr = J("test_grid.json")
rows = read_set("fine")
D, wr = Diff(), []
for x in fine["friction"]:
    fr = x["friction_ps"]
    Rf = [r for r in rows if r["friction_ps"] == fr]
    b = Block(Rf, Rf[0]["what"])
    g = [q for q in gr["friction"] if q["friction_ps"] == fr][0]
    q = [k for k in g["grids"] if k["cells"] == 428][0]
    a = {k: complex(*v) for k, v in q["a"].items()}
    f = frame_from(a)
    D.add(x["step"], f["s"], "step on 428 cells from test_grid.json")
    for p in x["per_K"]:
        r = Reads(b, f, p["K"], 1, value(b, "sign")).judge(True)
        D.add(p["rms_v_minus_c"], r["rms_v_minus_c"], "fine K %d" % p["K"])
        if (p["reads"], p["wrong_plain"], p["wrong_parity"]) != (r["reads"], r["wrong_plain"], r["wrong_parity"]):
            wr.append((fr, p["K"]))
    ratio = Reads(b, f, 1, 1, value(b, "sign")).judge(True)["rms_v_minus_c"] / one["R-SG-85" if fr == 0.85 else "R-SG-40", "test_n1"]
    D.add(x["ratio_to_214_cells"], ratio, "ratio")
say("E fine grid (428 cells, axis from the driver's test_grid.json)", not wr and D.w[0] < 1e-9, "wrong reads different: %s; %s" % (wr, D.text()))
# 2.7 (iv): the read by hand
hd = J("test_hand.json")
h = read_set("tests")
f = frame({True: B["R-SG-40", "tune_nf"]}[True])
y = sum(yy(r) for r in h) * f["rot"]
D = Diff()
for k in range(16):
    D.add(hd["v_by_hand"][k], float(y[k + 1].real), "slot %d" % (k + 1))
say("D test (iv): v of the read by hand, my axis of R-SG-40", None, D.text())
aa = {r["kind"] + r["levels"][0]: yy(r)[3] for r in read_set("T0-40") if r["what"] == "a" and r["g"][0] == 1}
f = frame_from(aa)
y = sum(yy(r) for r in h) * f["rot"]
D = Diff()
for k in range(16):
    D.add(hd["v_by_hand"][k], float(y[k + 1].real), "slot %d" % (k + 1))
say("D test (iv): the same with the axis of T0", D.w[0] < 1e-9, D.text())
json.dump(dict(what="second comparison, after the driver's files were opened", made_by="recount", code="first", time=time.strftime("%Y-%m-%d %H:%M:%S"), checks=OUT,
               random_length_errors={"%s K %d" % k: v for k, v in big.items()}), open(os.path.join(HERE, "compare8b.json"), "w", encoding="utf-8"), indent=1)
print("%d checks, %d failed" % (sum(o["passed"] is not None for o in OUT), sum(o["passed"] is False for o in OUT)))
