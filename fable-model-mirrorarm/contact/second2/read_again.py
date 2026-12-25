# -*- coding: utf-8 -*-
"""A second read of the stored rows, written from the text of Part VI's Appendix C (rules 1 to 9) and Section 6.1, without the package's recount.py and without drive2.py.
Compares every number with result_second.json.  numpy only.
usage: python read_again.py [folder of the rows] [result file]          (default: rows, result_second.json)
Subagent "second2", 23 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PL = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8")); ADD = PL["added_2026_12_23"]
PAIRS = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]        # Section 6.1, slot 0 to 16
A = np.array([p[0] for p in PAIRS])[1:]; B = np.array([p[1] for p in PAIRS])[1:]
ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]
TRUE = dict(SUM=A + B == 1, CARRY=A + B == 2, OR=A + B >= 1); NAMES = ("SUM", "CARRY", "OR")


def widest(z, up):
    """axis in steps of 0.5 degrees with the widest gap between the smallest projection of the slots "up" and the largest of the others"""
    th = np.arange(720) * 0.5; v = np.real(z[None] * np.exp(-1j * np.deg2rad(th))[:, None]); gap = v[:, up].min(1) - v[:, ~up].max(1); i = int(np.argmax(gap))
    return th[i], 0.5 * (v[i, up].min() + v[i, ~up].max()), 0.5 * gap[i]


def axes(ZA, ZB):
    d, s = ZA - ZB, ZA + ZB; t = np.angle(d[(A == 1) & (B == 0)].mean()); v = np.abs(np.real(d * np.exp(-1j * t))); lo, hi = v[A != B].min(), v[A == B].max()
    return dict(SUM=(np.degrees(t), 0.5 * (lo + hi), 0.5 * (lo - hi)), CARRY=widest(s, TRUE["CARRY"]), OR=widest(s, TRUE["OR"]))


def values(ax, ZA, ZB):
    return {n: np.real((ZA - ZB if n == "SUM" else ZA + ZB) * np.exp(-1j * math.radians(ax[n][0]))) for n in NAMES}


def judge(ax, nf, rows):
    v0 = values(ax, *nf); out = {}
    for n in NAMES:
        th, c, m = ax[n]; wrong = 0; low = math.inf; q = []
        for r in rows:
            v = values(ax, *r)[n]; x = np.abs(v) if n == "SUM" else v; right = (x > c) == TRUE[n]; wrong += int((~right).sum()); q.append(v - v0[n])
            if right.any():
                low = min(low, float((np.abs(x - c)[right] / m).min()))
        sp = math.sqrt(np.mean(np.concatenate(q) ** 2)); out[n] = dict(wrong=wrong, low=low, spread=sp, F=m / sp if sp > 0 else math.inf)
    return out


def main(folder, result):
    D = {}
    for f in sorted(os.listdir(folder)):
        if f.endswith(".json") and not f.endswith(".job.json") and f[:5] in ("tune_", "test_", "less_"):
            for r in json.load(open(os.path.join(folder, f), encoding="utf-8"))["rows"]:
                z = np.array(r["Z"], float); k = (r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"]); assert k not in D; D[k] = (z[1:, :, 0] + 1j * z[1:, :, 1], r)          # slot 0 is not counted
    res = json.load(open(result, encoding="utf-8")); n = 0; worst = [0.0, ""]; differ = []

    def cmp(a, b, text):
        nonlocal n
        n += 1
        if (a is None) != (b is None):
            differ.append(text + ": %s against %s" % (a, b)); return
        if a is None:
            return
        if isinstance(a, (str, bool)) or isinstance(b, (str, bool)):
            if a != b:
                differ.append(text + ": %s against %s" % (a, b))
            return
        d = abs(a - b)
        if not d <= 1e-9:
            differ.append(text + ": %r against %r" % (a, b))
        if d > worst[0]:
            worst[:] = [d, text]
    for s in res["sets"]:
        name = s["set"]; fz = {}
        for c in s["clocks"]:
            g = lambda sc, p, a: D[name, c["clock"], "tune", sc, p, a]; text = "%s, clock %.3f, " % (name, c["clock"]); ps = sorted({k[4] for k in D if k[:4] == (name, c["clock"], "tune", 1)}); assert len(ps) == 8
            bad = [k for k in D if k[:3] == (name, c["clock"], "tune") and (D[k][1]["failed"] or not np.isfinite(D[k][0]).all())]; cmp(len(bad), c["rows_failed"], text + "rows failed")
            good = [p for p in ps if not any(k[3] == 1 and k[4] == p for k in bad)]; nfok = not any(k[3] == 0 for k in bad)
            if not good or not nfok:
                cmp(None, c["F"], text + "F"); cmp(False, c["admissible"], text + "admissible"); fz[c["clock"]] = (None, None, None, False, bool(bad)); continue
            best = None
            for j in range(5):
                nf = (g(0, 0, "A")[0][:, j], g(0, 0, "B")[0][:, j]); ax = axes(*nf); q = judge(ax, nf, [(g(1, p, "A")[0][:, j], g(1, p, "B")[0][:, j]) for p in good]); mn = min(q["SUM"]["F"], q["CARRY"]["F"])
                if best is None or mn > best[0]:
                    best = (mn, j, ax, q, nf)
            mn, j, ax, q, nf = best; cmp(ENDS[j], c["read_end"], text + "read end"); z = nf[1]; b0, b1 = z[B == 0].mean(), z[B == 1].mean()
            for a, b, t in ((abs(b0), c["size0"], "size 0"), (abs(b1), c["size1"], "size 1"), (math.degrees(np.angle(b1 / b0)), c["angle_deg"], "angle"), (abs(b1 - b0), c["wave_unequal"], "wave for unequal bits"), (16 * len(good), c["slots_tuning"], "slots")):
                cmp(float(a), b, text + t)
            q0 = judge(ax, nf, [nf]); wn = {o: max(q0[o]["wrong"], int(not ax[o][2] > 0)) for o in NAMES}
            for o in NAMES:
                for a, b, t in ((ax[o][2], c["margin"][o], "margin"), (q[o]["F"], c["F"][o], "F"), (q[o]["wrong"], c["wrong_tuning"][o], "wrong"), (wn[o], c["wrong_noise_free"][o], "wrong without noise")):
                    cmp(float(a), b, text + t + " " + o)
            um = max(g(1, p, a)[1]["umax"] for p in good for a in "AB"); cmp(um, c["speed_thermal"], text + "speed"); cmp(max(g(0, 0, a)[1]["umax"] for a in "AB"), c["speed_noise_free"], text + "speed without noise")
            adm = max(wn.values()) == 0 and um <= PL["speed_limit_of_the_rule"] and c["slowest_wave"] >= PL["velocity_ceiling"] and not bad; cmp(adm, c["admissible"], text + "admissible"); fz[c["clock"]] = (mn, j, ax, adm, bool(bad))
        ok = [c for c in fz if fz[c][3]]; rest = [c for c in fz if fz[c][0] is not None and not fz[c][4]] or [c for c in fz if fz[c][0] is not None]; ch = max(ok or rest, key=lambda c: fz[c][0]); cmp(ch, s["chosen_clock"], name + ": chosen clock")
        cmp("none admissible, best one anyway" if not ok else "at the end of the list" if len(fz) > 1 and ch == max(fz) else "", s["chosen_note"], name + ": note")
        mn, j, ax, _, _ = fz[ch]; nf = tuple(D[name, ch, "tune", 0, 0, a][0][:, j] for a in "AB")
        for y in s["test"]:
            what = "test" if y["noise_scale"] >= 1 else "less"; ks = sorted({k[4] for k in D if k[:4] == (name, ch, what, y["noise_scale"])}); text = "%s, %s x %g, " % (name, what, y["noise_scale"]); cmp(len(ks), y["pairs"], text + "pairs")
            bad = [k for k in D if k[:4] == (name, ch, what, y["noise_scale"]) and (D[k][1]["failed"] or not np.isfinite(D[k][0]).all())]; cmp(len(bad), y["rows_failed"], text + "rows failed"); good = [p for p in ks if not any(k[4] == p for k in bad)]
            q = judge(ax, nf, [tuple(D[name, ch, what, y["noise_scale"], p, a][0][:, j] for a in "AB") for p in good]); cmp(16 * len(good), y["slots"], text + "slots")
            for o in NAMES:
                cmp(q[o]["wrong"], y["wrong"][o], text + "wrong " + o); cmp(q[o]["low"] if math.isfinite(q[o]["low"]) else None, y["lowest_right"][o], text + "lowest right " + o); cmp(q[o]["F"], y["F"][o], text + "F " + o)
            cmp(max(D[name, ch, what, y["noise_scale"], p, a][1]["umax"] for p in good for a in "AB"), y["speed"], text + "speed")
            sizes = {D[k][1]["noise"] for k in D if k[:4] == (name, ch, what, y["noise_scale"])}; assert len(sizes) == 1; cmp(sizes.pop(), y["A_n"], text + "noise size")
            if y["noise_scale"] == 1:
                cmp(bool(not bad and max(q[o]["wrong"] for o in NAMES) == 0 and max(c for x in s["clocks"] if x["clock"] == ch for c in x["wrong_noise_free"].values()) == 0), s["works"], name + ": works")
        if not s["test"]:
            cmp(None, s["works"], name + ": works")
    print("second read: %d sets, %d rows, %d values compared; largest difference %.1e (%s); values that differ by more than 1e-9: %d" % (len(res["sets"]), len(D), n, worst[0], worst[1], len(differ)))
    for x in differ[:40]:
        print("   " + x)
    return not differ


if __name__ == "__main__":
    a = sys.argv[1:]; sys.exit(0 if main(a[0] if a else os.path.join(HERE, "rows"), a[1] if len(a) > 1 else os.path.join(HERE, "result_second.json")) else 1)
