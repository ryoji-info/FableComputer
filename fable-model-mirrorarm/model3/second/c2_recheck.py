# -*- coding: utf-8 -*-
"""Second count of my own of the sets of part 2 (Q1, Q2, Q3, Q3G, Q3S, ACC, SER): plain loops over the row files, written from the plan's text; it does not import c2_analogue.py, c2_state.py, c2_count.py, c2_tables.py,
ladder.py or read4.py.  It derives again from the rows: the tables (P0, P1, axis, M, u), the inverse (own formula of the monotone cubic), theta, gains, v_unit, v0, thresholds of every case, the level of every slot, the
thresholds of ACC and SER from their tuning rows, the stage's random numbers from their seeds, every decision and every written level; then the counts, and compares them with c2_result3_second.json.
    c2_recheck.py          -> logs\\c2_recheck.txt
It was written by the subagent that wrote the driver, so it is not the blind recount of the plan.  Subagent "second, part 2" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import cmath
import glob
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = os.path.join(HERE, "rows"); SLOT = 58.581193853837874; END = 42.864; LOG = []


def say(*a):
    t = " ".join(str(x) for x in a); LOG.append(t); print(t, flush=True)


def rows(prefix):
    out = []
    for f in sorted(glob.glob(os.path.join(ROWS, prefix + "_[0-9][0-9].json"))):
        out += json.load(open(f))["rows"]
    return out


def y_of(r, k):
    a, b = r["y"][k][1]; return None if a is None else complex(a, b)


def ok_slot(r, k):
    return y_of(r, k) is not None and (r["lost_at"] is None or k * SLOT + END <= r["lost_at"] - 0.05)


# ---------------------------------------------------------------- own monotone cubic (Fritsch and Carlson's slopes as in Fritsch and Butland 1984: weighted harmonic mean; one-sided three-point ends)
class Mono:
    def __init__(self, x, y):
        n = len(x); h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; s = [0.0] * n
        for i in range(1, n - 1):
            if d[i - 1] * d[i] > 0:
                a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; s[i] = (a + b) / (a / d[i - 1] + b / d[i])

        def end(h0, h1, d0, d1):
            v = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
            if v * d0 <= 0:
                return 0.0
            return 3 * d0 if d0 * d1 <= 0 and abs(v) > 3 * abs(d0) else v
        s[0], s[-1] = end(h[0], h[1], d[0], d[1]), end(h[-1], h[-2], d[-1], d[-2]); self.x, self.y, self.s = x, y, s

    def __call__(self, t):
        x, y, s = self.x, self.y, self.s; t = min(max(t, x[0]), x[-1]); i = 0
        while i < len(x) - 2 and t > x[i + 1]:
            i += 1
        h = x[i + 1] - x[i]; q = (t - x[i]) / h; return (1 + 2 * q) * (1 - q) ** 2 * y[i] + q * (1 - q) ** 2 * h * s[i] + q * q * (3 - 2 * q) * y[i + 1] + q * q * (q - 1) * h * s[i + 1]


def tables():
    T = {}
    for arm in ("A85", "A85S"):
        by = {}
        for r in rows("c2_table_" + arm):
            by.setdefault((arm, r["W_over_W0"], r["friction_ps"]), []).append(r)
        for k, R in by.items():
            R.sort(key=lambda r: r["lam"][0]); assert len(R) == 41 and all(r["noise_scale"] == 0 and len(set(r["lam"])) == 1 for r in R); y = [y_of(r, 2) for r in R]; lam = [r["lam"][0] for r in R]; P0, P1 = y[0], y[-1]; th = cmath.phase(P1 - P0); M = abs(P1 - P0) / 2; u = [((v - (P0 + P1) / 2) * cmath.exp(-1j * th)).real / M for v in y]; T[k] = dict(P0=P0, P1=P1, theta=th, M=M, u=u, lam=lam, f=Mono(u, lam))
    return T


def main():
    t0 = time.time(); res = json.load(open(os.path.join(HERE, "c2_result3_second.json"))); wrong = 0; T = tables(); d = 0.0

    def cmp(what, a, b, tol=0):
        nonlocal wrong
        good = a == b or (a is not None and b is not None and not isinstance(a, (list, dict, str)) and abs(a - b) <= tol)
        if not good:
            wrong += 1; say("DIFFERENT", what, a, b)
    for q in res["analogue"]["tables"]:
        t = T[q["arm_type"], q["W_over_W0"], q["friction_ps"]]; d = max([d, abs(complex(*q["P0"]) - t["P0"]), abs(complex(*q["P1"]) - t["P1"]), abs(math.radians(q["theta_deg"]) - t["theta"]), abs(q["M"] - t["M"])] + [abs(a - b) for a, b in zip(q["u"], t["u"])] + [abs(a - b) for a, b in zip(q["lambda"], t["lam"])])
    say("tables: %d arms; largest difference of P0, P1, axis, M, u, lambda from the frozen files: %.1e" % (len(res["analogue"]["tables"]), d)); wrong += d > 1e-12
    # ---- cases
    Z = rows("c2_zero"); zero = {(r["arm_type"], r["friction_ps"], r["variant"], r["W_over_W0"]): r for r in Z}; W = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}; memo = {}; dl = dc = 0.0

    def case(arm, f, w, sB, variant):
        k = (arm, f, w, sB, variant)
        if k not in memo:
            t = [T[arm, x, f] for x in W[w]]; a = [math.sqrt(w), math.sqrt(1 - w)]; th = cmath.phase(sum(x * (q["P1"] - q["P0"]) for x, q in zip(W[w], t))); G = [x * q["M"] * math.cos(q["theta"] - th) / v for x, q, v in zip(W[w], t, a)]; vu = min(G); g = [vu / x for x in G] if variant == "corrected" else [1.0, 1.0]
            z = sum(x * y_of(zero[arm, f, variant, x], 2) for x in W[w]); v0 = (z * cmath.exp(-1j * th)).real; memo[k] = dict(t=t, a=a, th=th, G=G, vu=vu, g=g, v0=v0, T=(a[0] + a[1]) / 3, W=W[w])
        return memo[k]
    for c in res["analogue"]["cases"]["cases"]:
        if c["name"] == "pair":
            m = case(c["arm_type"], c["friction_ps"], c["w"], c["sign_B"], c["variant"]); dc = max([dc, abs(m["vu"] - c["v_unit"]), abs(m["v0"] - c["v0"]), abs(m["T"] - c["T"]), abs(m["th"] - math.radians(c["theta_deg"])), abs(m["v0"] - m["T"] * m["vu"] - c["thresholds"][0]), abs(m["v0"] + m["T"] * m["vu"] - c["thresholds"][1])] + [abs(x - y) for x, y in zip(m["G"] + m["g"], c["G"] + c["g"])])
    say("cases: largest difference of theta, G, v_unit, g, v0, T, thresholds from c2_cases.json: %.1e" % dc); wrong += dc > 1e-12
    # ---- Q2 and Q3 from the rows
    P = {}
    for r in rows("c2_Q3-85") + rows("c2_Q3-40") + rows("c2_Q3G-85") + rows("c2_Q3G-40") + rows("c2_Q3S-85") + rows("c2_Q3S-40") + rows("c2_Q2-85") + rows("c2_Q2-40"):
        P.setdefault((r["set"].split("-")[0], r["arm_type"], r["friction_ps"], r["w"], r["sign_B"], r["variant"], r["noise_scale"]), {}).setdefault(r["group"], {})[r["arm"]] = r
    counted = skipped = 0; seeds = set(); nseed = 0; arms = 0; same_level = 0; slots = 0
    for k, G in sorted(P.items()):
        kind, arm, f, w, sB, variant, scale = k; m = case(arm, f, w, sB, variant); Tq = m["T"]; n = bad = n8 = bad8 = nz = nr = oz = orr = 0; big = None; per = {}; e = []
        for g in sorted(G):
            A, B = G[g]["A"], G[g]["B"]; assert (A["W_over_W0"], B["W_over_W0"]) == W[w]; arms += 2
            for i, r in enumerate((A, B)):
                if r["seed"] is not None:
                    seeds.add(r["seed"]); nseed += 1
                for q in range(17):
                    x = r["x"][q] * (1 if i == 0 else sB); l = m["t"][i]["f"](m["g"][i] * x) if variant == "corrected" else (x + 1) / 2; dl = max(dl, abs(l - r["lam"][q])); same_level += q > 0 and r["lam"][q] == r["lam"][q - 1]; slots += q > 0
            for q in range(17):
                if not A["counted"][q]:
                    continue
                xa, xb = A["x"][q], B["x"][q]; y = m["a"][0] * xa + sB * m["a"][1] * xb
                if not (ok_slot(A, q) and ok_slot(B, q)):
                    continue
                v = ((m["W"][0] * y_of(A, q) + m["W"][1] * y_of(B, q)) * cmath.exp(-1j * m["th"])).real - m["v0"]; e.append(v / m["vu"] - y)
                if kind == "Q2":
                    if abs(y) < 1e-9:
                        continue
                    right = (v > 0) == (y > 0); n += 1; bad += not right; big = abs(y) if not right and (big is None or abs(y) > big) else big
                    if abs(y) < 0.02:
                        nz += 1; nr += right
                    else:
                        oz += 1; orr += right
                else:
                    true = 0 if y < -Tq else 2 if y > Tq else 1; got = 0 if v < -Tq * m["vu"] else 2 if v > Tq * m["vu"] else 1; n += 1; bad += got != true; j = per.get((xa, xb), 0); per[xa, xb] = j + 1
                    if j < 8:
                        n8 += 1; bad8 += got != true
        counted += n; mean = sum(e) / len(e); sd = math.sqrt(sum((x - mean) ** 2 for x in e) / len(e)); name = "%s %s %.2f ps, w %.1f, sign of B %+d, %s, scale %d" % (kind, arm, f, w, sB, variant, scale)
        L = [q for q in res["analogue"]["Q2" if kind == "Q2" else "Q3"] if (q["friction_ps"], q["w"], q["variant"], q["noise_scale"]) == (f, w, variant, scale) and (q["sign_B"] == sB if kind == "Q2" else (q["grid"], q["arm"]) == ("9x9" if kind == "Q3G" else "5x5", arm))]
        if not L:
            say(name, "is not in the result file (incomplete)"); skipped += 1; continue
        if kind == "Q2":
            x = [q for q in res["analogue"]["Q2"] if (q["friction_ps"], q["w"], q["sign_B"], q["variant"], q["noise_scale"]) == (f, w, sB, variant, scale)][0]; cmp(name + " reads", n, x["reads"]); cmp(name + " right", n - bad, x["right"]); cmp(name + " near zero", [nz, nr], [x["near_zero"]["reads"], x["near_zero"]["right"]]); cmp(name + " others", [oz, orr], [x["others"]["reads"], x["others"]["right"]]); cmp(name + " largest y of a miss", big, x["largest_abs_y_of_a_miss"], 1e-12)
        else:
            x = [q for q in res["analogue"]["Q3"] if (q["friction_ps"], q["w"], q["grid"], q["arm"], q["variant"], q["noise_scale"]) == (f, w, "9x9" if kind == "Q3G" else "5x5", arm, variant, scale)][0]; cmp(name + " reads", n, x["reads"]); cmp(name + " wrong", bad, x["wrong"]); cmp(name + " first 8", [n8, bad8], [x["first_8_per_point"]["reads"], x["first_8_per_point"]["wrong"]]); cmp(name + " misses listed", sum(z["times"] for z in x["misses"]), bad)
        cmp(name + " mean error", mean, x["mean_error"], 1e-10); cmp(name + " standard deviation", sd, x["std_error"], 1e-10)
    say("Q2, Q3, Q3G, Q3S: %d cases, %d arm rows, %d counted reads; %d noise seeds, %d different; largest difference of a level lambda from Lambda_i(g_i s_i x_i): %.1e; slots in which an arm keeps its level: %d of %d" % (len(P), arms, counted, nseed, len(seeds), dl, same_level, slots)); wrong += dl > 1e-9
    entries = len(res["analogue"]["Q2"]) + len(res["analogue"]["Q3"]); cmp("number of entries", len(P) - skipped, entries)
    # ---- Q1
    for fr, f in (("85", 0.85), ("40", 0.40)):
        R = {}
        for r in rows("c2_Q1-" + fr):
            R.setdefault(r["noise_scale"], []).append(r)
        t = T["A85", 1.0, f]; v0 = (y_of(zero["A85", f, "corrected", 1.0], 2) * cmath.exp(-1j * t["theta"])).real
        for sc, X in R.items():
            e = []; above = {}
            for r in X:
                for q in range(1, 17):
                    dl = max(dl, abs(t["f"](r["x"][q]) - r["lam"][q]))
                    if ok_slot(r, q):
                        y = y_of(r, q); e.append(((y - (t["P0"] + t["P1"]) / 2) * cmath.exp(-1j * t["theta"])).real / t["M"] - r["x"][q]); v = (y * cmath.exp(-1j * t["theta"])).real
                        for j, h in enumerate((-2 / 3, -1 / 3, 0, 1 / 3, 2 / 3)):
                            a = above.setdefault((j, r["x"][q]), [0, 0]); a[0] += 1; a[1] += v > v0 + h * t["M"]
            mean = sum(e) / len(e); sd = math.sqrt(sum((x - mean) ** 2 for x in e) / len(e)); x = [q for q in res["analogue"]["Q1"] if q["friction_ps"] == f and q["noise_scale"] == sc][0]; name = "Q1 %.2f ps scale %d" % (f, sc); cmp(name + " reads", len(e), x["reads"]); cmp(name + " width", sd, x["width_std_u_minus_x"], 1e-10); cmp(name + " shift", mean, x["shift_mean_u_minus_x"], 1e-10)
            for j, h in enumerate(x["thresholds"]):
                on = 0
                for i, s in enumerate(h["share_above"]):
                    a = above.get((j, x["per_x"][i]["x"]), [0, 0]); cmp(name + " share", a[1] / max(a[0], 1), s, 1e-12); on += 0.02 < s < 0.98
                cmp(name + " inputs on the slope", on, h["inputs_on_the_slope"])
            say("%s: %d reads, width %.5f, shift %+.5f" % (name, len(e), sd, mean))
    # ---- ACC and SER
    S = {s["name"]: s for s in res["sets"]}; bseq = "0 0 1 0 1 1 0 0 0 1 0 1 0 0 1 1 0 1 0 0 0 0 1 0".split(); bseq = [int(b) for b in bseq]; dr = dv = 0.0; dec = 0
    for name in ("ACC-85", "ACC-40", "SER-85", "SER-40"):
        if name not in S:
            continue
        s = S[name]; names = [a["name"] for a in s["arms"]]; n = len(names); tr = [r for r in rows("c2_tune_" + name)]; free = [r for r in tr if r["noise_scale"] == 0]; pts = [(y_of(r, q), r["bits"][q]) for r in free for q in range(1, 17)]; best = None
        for i in range(720):
            c = cmath.exp(-1j * math.radians(0.5 * i)); a = [(y * c).real for y, b in pts if b == 0]; b = [(y * c).real for y, b in pts if b == 1]; L = [j * min(b) + (n - j) * min(a) for j in range(n + 1)]; U = [j * max(b) + (n - j) * max(a) for j in range(n + 1)]; m = [(L[j] - U[j - 1]) / 2 for j in range(1, n + 1)]
            if best is None or min(m) > best[0]:
                best = (min(m), 0.5 * i, [(L[j] + U[j - 1]) / 2 for j in range(1, n + 1)], m)
        _, theta, thr, mar = best; cmp(name + " axis", theta, s["theta_deg"], 1e-9); [cmp(name + " threshold", a, b, 1e-12) for a, b in zip(thr + mar, s["thresholds"] + s["margins"])]; c = cmath.exp(-1j * math.radians(theta)); key = {(r["noise_scale"], r["group"], r["arm"]): r for r in tr}; q2 = []
        for g in range(8):
            for q in range(1, 17):
                q2.append(sum(((y_of(key[1, g, a], q) - y_of(key[0, g, a], q)) * c).real for a in names) ** 2)
        spread = math.sqrt(sum(q2) / len(q2)); cmp(name + " spread", spread, s["spread"], 1e-12); G = {}
        for r in rows("c2_" + name):
            G.setdefault((r["kind"], r["noise_scale"], r["s_stage"]), {}).setdefault(r["group"], {})[r["arm"]] = r
        for (kind, sc, st), gs in sorted(G.items()):
            if sc == 0:
                continue
            C = dict(level=0, upd=0, updbad=0, upd0=0, read=0, readbad=0, rows=0, sums=0, sumbad=0, car=0, carbad=0, words=0, wordbad=0, low=9e9, lost=0)
            for g, R in gs.items():
                r0 = R[names[0]]; K = len(r0["lam"]); normal = np.random.default_rng([r0["seed"], 5]).standard_normal(K); bad_row = False; course = {a: R[a]["lam"] for a in names}; assert all(set(course[a]) <= {0.0, 1.0} for a in names); C["lost"] += sum(R[a]["lost"] for a in names)
                if name.startswith("ACC"):
                    a0 = int(course["a"][0]); ideal = [a0]; b_ = [0] + (bseq if kind == "toggle" else [0] * (K - 1)); assert [int(x) for x in course["b"]] == b_ and a0 == 1 - g % 2
                    for x in b_[:-1]:
                        ideal.append(ideal[-1] ^ x)
                level = []
                for q in range(K):
                    y = [y_of(R[a], q) for a in names]; v = sum((x * c).real for x in y); rnd = float(normal[q]) * (st * spread) if st else 0.0; dr = max(dr, abs(rnd - r0["stage_random"][q])); dv = max(dv, abs(v - r0["stage_v"][q])); x = v + rnd; lev = sum(x > t for t in thr); level.append(lev); dec += 1; held = int(sum(course[a][q] for a in names)); cmp(name + " decoded level", lev, r0["stage_level"][q])
                    if q + 1 < K:
                        if name.startswith("ACC"):
                            w = 1 if lev == 1 else 0; cmp(name + " level written into a", w, int(course["a"][q + 1]))
                        else:
                            w = 0 if q in (0, 8) else 1 if lev >= 2 else 0; cmp(name + " level written into c", w, int(course["c"][q + 1]))
                        cmp(name + " record of the level written", w, r0["stage_written"][q])
                    if q == 0:
                        C["upd0"] += name.startswith("ACC") and (lev == 1) != (held == 1); continue
                    C["level"] += lev != held; j = min(range(n), key=lambda i: abs(x - thr[i])); C["low"] = min(C["low"], abs(x - thr[j]) / mar[j]) if lev == held else C["low"]
                    if name.startswith("ACC"):
                        a, b = int(course["a"][q]), int(course["b"][q]); C["upd"] += 1; e1 = (lev == 1) != (a != b); e2 = (lev == 1) != (ideal[q] != b); C["updbad"] += e1; C["read"] += 1; C["readbad"] += e2; bad_row |= e1 or e2
                if name.startswith("SER"):
                    for w0 in (1, 9):
                        A = sum(int(course["a"][w0 + i]) << i for i in range(8)); B = sum(int(course["b"][w0 + i]) << i for i in range(8)); tot = A + B; wb = False; cy = 0
                        for i in range(8):
                            lev = level[w0 + i]; su = (tot >> i) & 1; cy = ((A & ((2 << i) - 1)) + (B & ((2 << i) - 1))) >> (i + 1); eb = (lev in (1, 3)) != bool(su); ec = (lev >= 2) != bool(cy); C["sums"] += 1; C["sumbad"] += eb; C["car"] += 1; C["carbad"] += ec; wb |= eb or (i == 7 and ec); bad_row |= eb or ec
                        C["words"] += 1; C["wordbad"] += wb
                C["rows"] += bad_row
            t = [z for z in s["tests"] if (z["kind"], z["noise_scale"], z["s_stage"]) == (kind, sc, st)]
            if not t:
                say(name, kind, sc, st, "not in the result file (incomplete)"); continue
            t = t[0]; w = "%s %s scale %d s_stage %d" % (name, kind, sc, st); cmp(w + " groups", len(gs), t["groups"]); cmp(w + " lost", C["lost"], t["rows_lost"]); cmp(w + " wrong level", C["level"], t["wrong_level"]); cmp(w + " lowest right", C["low"], t["lowest_right"], 1e-9)
            if name.startswith("ACC"):
                cmp(w + " updates", [C["upd"], C["updbad"]], [t["updates"], t["wrong_updates"]]); cmp(w + " slot 0", C["upd0"], t["update_of_slot_0"]["wrong"]); cmp(w + " reads", [C["read"], C["readbad"]], [t["reads_against_ideal_sequence"]["reads"], t["reads_against_ideal_sequence"]["wrong"]])
            else:
                cmp(w + " sum bits", [C["sums"], C["sumbad"]], [t["sum_bits"], t["wrong_sum_bits"]]); cmp(w + " carries", [C["car"], C["carbad"]], [t["carries_decided"], t["wrong_carries"]]); cmp(w + " words", [C["words"], C["wordbad"]], [t["words"], t["wrong_words"]])
            cmp(w + " rows with an error", C["rows"], t["rows_with_an_error"]); say(w + ": wrong levels %d, %s, lowest right %.3f" % (C["level"], "wrong updates %d of %d (slot 0: %d), wrong reads %d of %d" % (C["updbad"], C["upd"], C["upd0"], C["readbad"], C["read"]) if name.startswith("ACC") else "wrong sum bits %d of %d, wrong carries %d of %d, wrong words %d of %d" % (C["sumbad"], C["sums"], C["carbad"], C["car"], C["wordbad"], C["words"]), C["low"]))
    say("stage: %d decisions made again; largest difference of the stage's random number from its seed: %.1e, of v: %.1e" % (dec, dr, dv)); wrong += dr > 1e-12 or dv > 1e-10
    say("%d differences; %.0f s; %s" % (wrong, time.time() - t0, time.strftime("%Y-%m-%d %H:%M:%S"))); open(os.path.join(HERE, "logs", "c2_recheck.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n"); return wrong


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
