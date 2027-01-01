# -*- coding: utf-8 -*-
"""Recount of the first code: the stored rows against the plan (step 5 of the task).  Reads first\\rows\\ only.
Every check prints one line: OK or FAIL, with its numbers.  Results: check_rows8.json."""
import os

for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "2"
import collections
import json
import math
import time

import numpy as np
from scipy import stats
from scipy.interpolate import PchipInterpolator

from rows_in import CLOCK, E, FR, Block, read_set, yy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []
PLAN = {"R-SG": {"tune_nf": 4, "tune_n1": 4, "test_n1": 64, "test_n2": 32}, "R-OO": {"tune_nf": 4, "tune_n1": 4, "test_n1": 64, "test_n2": 32},
        "U": {"test_n1": 32}, "S-SG": {"tune_nf": 2, "tune_n1": 2, "test_n1": 32, "test_n2": 16}, "B2-SG": {"tune_nf": 2, "tune_n1": 2, "test_n1": 32},
        "B2-OO": {"tune_nf": 2, "tune_n1": 2, "test_n1": 16}, "A8": {"test_n1": 16, "twin_nf": 16}}
SCALE = {"tune_nf": 0, "twin_nf": 0, "tune_n1": 1, "test_n1": 1, "test_n2": 2}


def say(name, ok, detail):
    OUT.append({"name": name, "passed": bool(ok) if ok is not None else None, "detail": detail})
    print("%-5s %-46s %s" % ("OK" if ok else ("FAIL" if ok is not None else "info"), name, detail), flush=True)


def chi(counts, probs):
    n = sum(counts)
    e = [n * p for p in probs]
    x = sum((c - q) ** 2 / q for c, q in zip(counts, e))
    return x, float(stats.chi2.sf(x, len(counts) - 1))


def main():
    allrows, seeds, sig, blocks = {}, collections.defaultdict(list), collections.defaultdict(list), {}
    for fam in PLAN:
        for fr in ("85", "40"):
            allrows["%s-%s" % (fam, fr)] = read_set("%s-%s" % (fam, fr))
    for nm in ("T0-85", "T0-40", "tests", "fine"):
        allrows[nm] = read_set(nm)

    # ---- constants of the job and the engine
    jobs, eng = collections.Counter(), collections.Counter()
    for nm, R in allrows.items():
        for r in R:
            j = r["_job"]
            jobs[(nm == "fine",) + tuple(json.dumps(j.get(q)) for q in ("arm", "law", "kappa", "noise_sigma_nm", "read_ends", "slot", "Tset", "cells", "dt", "hold_steps", "noise_numbers", "read"))] += 1
            e = r["_engine"]
            eng[(nm == "fine", e["program"], e["device"], e["python"], e["numpy"], e["scipy"], tuple(sorted(e["sha256"].items())))] += 1
    main_jobs = [k for k in jobs if not k[0]]
    say("one set of job constants in all sets", len(main_jobs) == 1, "%s; 'fine' rows: %s" % (main_jobs[0][1:] if main_jobs else None, [k[8:11] for k in jobs if k[0]]))
    k = main_jobs[0]
    say("constants are the plan's", k[1:7] == ('"A85S"', '"G"', "0.45", "15.0", "[38.864, 42.864, 46.864]", "58.58"), "arm, law, kappa, noise 15 nm, read ends, slot")
    say("one engine in all sets", len([q for q in eng if not q[0]]) == 1, "; ".join("%s rows: %s" % (v, q[1:]) for q, v in eng.items() if not q[0]))
    say("engine of the 'fine' rows", None, "; ".join("%s rows: %s" % (v, q[1:]) for q, v in eng.items() if q[0]))

    # ---- table of clock sizes, my own
    inv, g12 = {}, {}
    for fr in ("85", "40"):
        T = allrows["T0-" + fr]
        held = {(r["kind"] + r["levels"][0], r["g"][0]): yy(r)[1:] for r in T if r["what"] == "a"}
        a = {X: np.concatenate([held[(X, 1.0)], -held[(X, -1.0)]]).mean() for X in ("PH", "PL", "NH", "NL")}
        S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
        size = {(r["kind"], round(r["g"][0], 4)): yy(r)[3] for r in T if r["what"] == "d" and r["tag"].startswith("size")}
        gg = [round(0.05 * i, 2) for i in range(21)]
        u = np.array([((size[("P", x)] + size[("N", x)]) * np.exp(-1j * np.angle(S)) / abs(S)).real for x in gg])
        G = PchipInterpolator(u, gg)
        inv[fr], g12[fr] = G, (float(G(1 / 3)), float(G(2 / 3)))

    for fam in PLAN:
        for fr in ("85", "40"):
            nm = "%s-%s" % (fam, fr)
            R = [r for r in allrows[nm] if r["what"] not in ("table", "trim")]
            cnt = collections.Counter(r["what"] for r in R)
            want = {w: 32 * g for w, g in PLAN[fam].items()}
            B = {w: Block(R, w) for w in PLAN[fam]}
            blocks[nm] = B
            say(nm + " rows and groups", dict(cnt) == want and all(b.G == PLAN[fam][w] for w, b in B.items()), "%d rows, %s groups, each (group, cell, kind) once" % (len(R), {w: b.G for w, b in B.items()}))
            bad = collections.Counter()
            gdev = 0.0
            for w, b in B.items():
                t, H, g, x = b.t, b.H, b.g, b.inp
                bad["trit not -1, 0, 1"] += int((~np.isin(t, (-1, 0, 1))).sum())
                bad["P and N differ in trit, factor or input"] += int((t[:, :, 0] != t[:, :, 1]).sum() + (g[:, :, 0] != g[:, :, 1]).sum() + (np.nan_to_num(x[:, :, 0], nan=-9) != np.nan_to_num(x[:, :, 1], nan=-9)).sum())
                bad["slot 0: factor not +1"] += int((g[..., 0] != 1).sum())
                bad["slot 0: not the levels and trit of slot 1"] += int((H[..., 0] != H[..., 1]).sum() + (t[..., 0] != t[..., 1]).sum())
                bad["slot 0 has an input"] += int((~np.isnan(x[..., 0])).sum())
                if fam != "S-SG":
                    bad["a held weight changes"] += int((t != t[..., :1]).sum() + (H != H[..., :1]).sum())
                # level sets from the trit
                wantP, wantN = np.where(t[:, :, 0] == 1, 1, 0), np.where(t[:, :, 1] == -1, 1, 0)
                z = t[:, :, 0] == 0
                if fam == "S-SG":
                    cell = np.arange(1, 17)[None, :, None]
                    slot = np.arange(17)[None, None, :].copy()
                    slot[..., 0] = 1                       # slot 0 has the levels of slot 1
                    zh = ((cell + slot) % 2 == 0) * np.ones_like(t[:, :, 0])
                else:
                    zc = z[..., 1]                         # [group, cell]
                    order = np.cumsum(zc, axis=1) - 1      # 0, 1, 2 ... in the order in which the zero cells occur
                    zh = ((order % 2 == 0)[..., None]) * np.ones_like(t[:, :, 0])
                wantP, wantN = np.where(z, zh, wantP), np.where(z, zh, wantN)
                bad["levels do not follow from the trit"] += int((H[:, :, 0] != wantP).sum() + (H[:, :, 1] != wantN).sum())
                # factors from the inputs
                xx, gg_ = x[..., 1:], g[..., 1:]
                if fam in ("R-SG", "S-SG", "U"):
                    bad["input not a bit"] += int((~np.isin(xx, (0, 1))).sum())
                    bad["factor is not that of the input"] += int((gg_ != 2 * xx - 1).sum())
                elif fam == "R-OO":
                    bad["input not a bit"] += int((~np.isin(xx, (0, 1))).sum())
                    bad["factor is not that of the input"] += int((gg_ != xx).sum())
                else:
                    if fam == "B2-SG":
                        bad["input not a digit"] += int((~np.isin(xx, (-3, -1, 1, 3))).sum())
                        w_ = np.where(np.abs(xx) == 1, np.sign(xx) * g12[fr][0], np.sign(xx))
                    elif fam == "B2-OO":
                        bad["input not a digit"] += int((~np.isin(xx, (0, 1, 2, 3))).sum())
                        w_ = np.select([xx == 0, xx == 1, xx == 2, xx == 3], [0.0, g12[fr][0], g12[fr][1], 1.0], np.nan)
                    else:
                        bad["input not 0 to 255"] += int((~np.isin(xx, np.arange(256))).sum())
                        X = (2 * xx - 255) / 255
                        w_ = np.sign(X) * inv[fr](np.abs(X))
                    gdev = max(gdev, float(np.abs(gg_ - w_).max()))
                    bad["factor is not that of my table (1e-6)"] += int((np.abs(gg_ - w_) > 1e-6).sum())
                bad["noise scale wrong"] += int((b.ns != SCALE[w]).sum())
                bad["length error in a set of equal arms"] += int((b.eps != 0).sum()) if fam != "U" else int((~np.isin(np.round(b.eps, 6), (-0.02, -0.01, 0, 0.01, 0.02))).sum())
                bad["lost"] += int(b.lost.sum())
                bad["output missing"] += int(np.isnan(b.y).sum())
                noisy = SCALE[w] > 0
                for i in np.ndindex(b.seed.shape):
                    s = b.seed[i]
                    if noisy and not isinstance(s, int):
                        bad["row with noise without seed"] += 1
                    elif not noisy and s is not None:
                        bad["row without noise with a seed"] += 1
                    elif noisy:
                        seeds[s].append((nm, w) + tuple(int(q) + 1 for q in i[:2]) + ("PN"[i[2]],))
                for q in range(b.G):
                    sig[(b.t[q, :, 0].tobytes(), np.nan_to_num(b.inp[q, :, 0], nan=-9).tobytes())].append((nm, w, q + 1))
            for r in R:
                if r["friction_ps"] != FR[fr] or r["clock"] != CLOCK[fr] or r["set"] != nm or len(r["g"]) != 17 or len(r["y_re"]) != 3 or any(len(q) != 17 for q in r["y_re"] + r["y_im"]):
                    bad["friction, clock, set name or length wrong"] += 1
            v = {k_: n for k_, n in bad.items() if n}
            say(nm + " trits, levels, inputs, factors", not v, "no exception%s" % ("; largest difference of a factor from my table %.1e" % gdev if fam in ("B2-SG", "B2-OO", "A8") else "") if not v else str(v))
            # distributions over all independent groups (twins once)
            ind = [b for w, b in B.items() if w not in ("tune_n1", "twin_nf")]
            if fam == "S-SG":
                tt = np.concatenate([b.t[:, :, 0, 1:].ravel() for b in ind])
            else:
                tt = np.concatenate([b.t[:, :, 0, 1].ravel() for b in ind])
            ct = [int((tt == q).sum()) for q in (-1, 0, 1)]
            xx = np.concatenate([b.inp[:, :, 0, 1:].ravel() for b in ind])
            vals = {"B2-SG": (-3, -1, 1, 3), "B2-OO": (0, 1, 2, 3), "A8": tuple(range(256))}.get(fam, (0, 1))
            cx = [int((xx == q).sum()) for q in vals]
            p1, p2 = chi(ct, [1 / 3] * 3)[1], chi(cx, [1 / len(vals)] * len(vals))[1]
            det = "trits -1, 0, +1: %s (p %.2f); inputs %s (p %.2f)" % (ct, p1, cx if len(cx) < 5 else "256 values, %d draws" % sum(cx), p2)
            pmin = min(p1, p2)
            if fam == "U":
                e = np.round(B["test_n1"].eps, 4).ravel()
                ce = [int((e == q).sum()) for q in (-0.02, -0.01, 0.0, 0.01, 0.02)]
                p3 = chi(ce, [1 / 16, 4 / 16, 6 / 16, 4 / 16, 1 / 16])[1]
                eP, eN = B["test_n1"].eps[..., 0].ravel(), B["test_n1"].eps[..., 1].ravel()
                det += "; length errors -2 to +2 %%: %s (p %.2f), correlation of P and N in a cell %+.3f (chance %.3f)" % (ce, p3, np.corrcoef(eP, eN)[0, 1], 1 / math.sqrt(eP.size))
                pmin = min(pmin, p3)
            say(nm + " draws look uniform", pmin > 0.001, det)
            # the largest speed and the lowest density
            say(nm + " speed and density", None, "; ".join("%s: %.4f, %.4f" % (w, b.um.max(), b.hm.min()) for w, b in B.items()))

    # ---- twins and repeated groups
    want = set()
    for fam in PLAN:
        for fr in ("85", "40"):
            nm = "%s-%s" % (fam, fr)
            if "tune_n1" in PLAN[fam]:
                want |= {((nm, "tune_nf", q), (nm, "tune_n1", q)) for q in range(1, PLAN[fam]["tune_n1"] + 1)}
            if fam == "A8":
                want |= {((nm, "test_n1", q), (nm, "twin_nf", q)) for q in range(1, 17)}
    got = [tuple(sorted(v, key=lambda q: (q[0], {"tune_nf": 0, "test_n1": 0}.get(q[1], 1), q[2]))) for v in sig.values() if len(v) > 1]
    extra = [v for v in got if v not in want]
    say("groups with the same trits and inputs", set(got) == want, "%d pairs of twins as planned; others: %s" % (len(want & set(got)), extra[:6]))

    # ---- seeds
    dup = {s: v for s, v in seeds.items() if len(v) > 1}
    nn = sum(len(v) for v in seeds.values())
    say("no seed used twice in all sets", not dup, "%d rows with noise, %d different seeds; twice: %s" % (nn, len(seeds), list(dup.items())[:4]))
    other = {}
    for nm in ("tests", "fine"):
        for r in allrows[nm]:
            if r["seed"] is not None:
                other.setdefault(r["seed"], []).append((nm, r["group"], r["cell"], r["kind"], r["friction_ps"]))
    both = [s for s in other if s in seeds]
    say("seeds of 'tests' and 'fine' against the sets", None, "%d seeds there, %d of them also in the sets (for example %s and %s)" % (len(other), len(both), other[both[0]][0] if both else None, seeds[both[0]][0] if both else None))

    # ---- no two rows with noise have the same output
    y = {}
    twice = 0
    for nm, B in blocks.items():
        for w, b in B.items():
            if SCALE[w] == 0:
                continue
            for i in np.ndindex(b.seed.shape):
                key = b.y[i][1].tobytes()
                twice += key in y
                y[key] = 1
    say("no two rows with noise have the same output", twice == 0, "%d rows, %d repeats" % (len(y) + twice, twice))

    # ---- the noise itself: tuning pairs (with noise minus without), in steps; is it independent between arms, cells, slots?
    rec = json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))
    fram = {s["name"]: s for s in rec["sets"] if "step" in s}
    for nm in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
        s = fram[nm]
        rot = np.exp(-1j * math.radians(s["theta_deg"])) / s["step"]
        B = blocks[nm]
        d = ((B["tune_n1"].y[:, :, :, E, 1:] - B["tune_nf"].y[:, :, :, E, 1:]) * rot).real           # [group, cell, kind, slot]
        c = lambda a, b: float((a * b).mean() / math.sqrt((a * a).mean() * (b * b).mean()))
        n = d.size
        H = B["tune_nf"].H[:, :, :, 1:]
        g = B["tune_nf"].g[:, :, :, 1:]
        z = d.sum(axis=2)
        det = "rms of one arm at H %.4f, at L %.4f steps%s; correlation P-N of a cell %+.3f (chance %.3f), slot to next slot %+.3f (%.3f), cell to next cell %+.3f (%.3f); mean %+.5f (%.5f)" % (
            math.sqrt((d[(H == 1) & (np.abs(g) == 1)] ** 2).mean()), math.sqrt((d[(H == 0) & (np.abs(g) == 1)] ** 2).mean()),
            (", with no burst %.4f" % math.sqrt((d[g == 0] ** 2).mean())) if (g == 0).any() else "",
            c(d[:, :, 0], d[:, :, 1]), 1 / math.sqrt(n / 2), c(d[..., :-1], d[..., 1:]), 1 / math.sqrt(n * 15 / 16), c(z[:, :-1], z[:, 1:]), 1 / math.sqrt(z[:, 1:].size),
            d.mean(), math.sqrt((d ** 2).mean() / n))
        ok = max(abs(c(d[:, :, 0], d[:, :, 1])) * math.sqrt(n / 2), abs(c(d[..., :-1], d[..., 1:])) * math.sqrt(n * 15 / 16), abs(c(z[:, :-1], z[:, 1:])) * math.sqrt(z[:, 1:].size)) < 4
        say(nm + " noise independent (4 chance errors)", ok, det)

    # ---- T0, table and trim rows: held levels and factors as tagged
    bad = 0
    for fr in ("85", "40"):
        T = allrows["T0-" + fr]
        c = collections.Counter(r["what"] for r in T)
        say("T0-%s rows" % fr, c == {"a": 8, "b": 64, "c": 16, "d": 50, "e": 12}, dict(c))
        ch = [r["g"][1:] for r in T if r["what"] == "d" and r["tag"].startswith("changing")]
        say("T0-%s changing sizes" % fr, None, "%d arm rows (P and N of %d draws), sizes used %d of 21" % (len(ch), len(ch) // 2, len(set(round(x, 4) for q in ch for x in q))))
        U = [r for r in allrows["U-" + fr] if r["what"] in ("table", "trim")]
        for r in U + [r for r in T if r["what"] in ("a", "e")]:
            if len(set(r["g"])) != 1 or len(set(r["levels"])) != 1 or r["noise_scale"] != 0 or r["lost"] or r["clock"] != CLOCK[fr] or r["friction_ps"] != FR[fr] or len(r["g"]) != 4:
                bad += 1
    say("held rows are held, without noise, 4 slots", bad == 0, "%d exceptions" % bad)

    json.dump({"what": "rows of the first code against the plan", "made_by": "recount", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "checks": OUT}, open(os.path.join(HERE, "check_rows8.json"), "w", encoding="utf-8"), indent=1)
    print("%d checks, %d failed" % (sum(o["passed"] is not None for o in OUT), sum(o["passed"] is False for o in OUT)))


if __name__ == "__main__":
    main()
