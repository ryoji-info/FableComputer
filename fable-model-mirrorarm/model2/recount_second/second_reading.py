# -*- coding: utf-8 -*-
"""A second reading of all rows of stage A and part B1, written by the subagent that took over (24 December 2026, after 09:04), to check the first subagent's chain
(rowfiles.py + hread.py + recount.py -> recount_second.json, fixed at 07:32:57).  Nothing of those three programs is imported.  Rules: Part VI, Appendix C, 1 to 8; PLAN2.md, 1.5 and 1.6.
Written slot by slot with plain Python numbers, on purpose in another way than hread.py.

It is NOT blind: when I wrote it I had seen recount_second.json's numbers in the logs.  The blind reading is the first one.

    second_reading.py            -> second_reading.json, second_reading.log (printed)"""
import cmath, glob, hashlib, json, math, os, time

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); SEC = os.path.join(BASE, "second"); HERE = os.path.join(BASE, "recount_second")
PAIRS_AB = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]          # Part VI, Section 6.1
READ_ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]; SLOT = 58.581193853837874
TRUTH = dict(SUM=lambda a, b: a != b, CARRY=lambda a, b: a == 1 and b == 1, OR=lambda a, b: a == 1 or b == 1); COUNTED = range(1, 17)


def number(p):
    return None if p is None or p[0] is None or p[1] is None else complex(p[0], p[1])


def everything(folder):
    """{(set, what, scale, clock, pair, arm): row}; output y[slot][read end] made here from the two ends (mirror: odd part) or from the right end (quarter cell)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(SEC, folder, "*.json"))):
        if os.path.basename(f).startswith("choice"):
            continue
        d = json.load(open(f, encoding="utf-8"))
        for r in d["rows"]:
            mirror = d["sets"][r["set"]].get("kind", "mirror") == "mirror"; R, L = r["Z_ends"]["right"], r["Z_ends"]["left"]; y = []
            for s in range(17):
                y.append([])
                for e in range(5):
                    a, b = number(R[s][e]), number(L[s][e]); y[-1].append(None if a is None or (mirror and b is None) else ((a - b) / 2 if mirror else a))
            k = (r["set"], r["what"], float(r["scale"]), float(r["clock"]), r["pair"], r["arm"]); assert k not in out, k; r["y"] = y; r["file"] = os.path.basename(f); out[k] = r
    return out


def along(z, deg):
    return (z * cmath.exp(-1j * math.radians(deg))).real


def freeze(A, B, e):
    """axes, thresholds and margins from the noise-free pair at read end number e; None if a slot is missing"""
    if any(A["y"][s][e] is None or B["y"][s][e] is None for s in COUNTED) or A["lost"] or B["lost"]:
        return None
    diff = {s: A["y"][s][e] - B["y"][s][e] for s in COUNTED}; summ = {s: A["y"][s][e] + B["y"][s][e] for s in COUNTED}; f = {}
    mean = sum(diff[s] for s in COUNTED if PAIRS_AB[s] == (1, 0)) / sum(1 for s in COUNTED if PAIRS_AB[s] == (1, 0)); th = math.degrees(cmath.phase(mean)); v = {s: along(diff[s], th) for s in COUNTED}
    small = min(abs(v[s]) for s in COUNTED if TRUTH["SUM"](*PAIRS_AB[s])); large = max(abs(v[s]) for s in COUNTED if not TRUTH["SUM"](*PAIRS_AB[s])); f["SUM"] = (th, (small + large) / 2, (small - large) / 2, v)
    for o in ("CARRY", "OR"):
        best = None
        for i in range(720):
            t = 0.5 * i; v = {s: along(summ[s], t) for s in COUNTED}; small = min(v[s] for s in COUNTED if TRUTH[o](*PAIRS_AB[s])); large = max(v[s] for s in COUNTED if not TRUTH[o](*PAIRS_AB[s]))
            if best is None or small - large > 2 * best[2]:
                best = (t, (small + large) / 2, (small - large) / 2, v)
        f[o] = best
    return f


def lost_time(r):
    return math.inf if r["lost_at"] is None else r["lost_at"]


def count(f, pairs, e):
    """pairs: [(row A, row B)]; every slot whose read end lies before the loss of both arms is decided"""
    res = {}
    for o in ("SUM", "CARRY", "OR"):
        th, c, m, v0 = f[o]; wrong = 0; squares = []; lowest = None; where = []; n = 0
        for A, B in pairs:
            tl = min(lost_time(A), lost_time(B))
            for s in COUNTED:
                if not s * SLOT + READ_ENDS[e] < tl:
                    continue
                za, zb = A["y"][s][e], B["y"][s][e]; n += 1; v = along(za - zb if o == "SUM" else za + zb, th); squares.append((v - v0[s]) ** 2); level = abs(v) if o == "SUM" else v; says = level > c
                if says != TRUTH[o](*PAIRS_AB[s]):
                    wrong += 1; where.append((A["pair"], s))
                else:
                    d = abs(level - c) / m; lowest = d if lowest is None else min(lowest, d)
        spread = math.sqrt(math.fsum(squares) / len(squares)) if squares else None; res[o] = dict(wrong=wrong, n=n, spread=spread, F=m / spread if spread else None, lowest=lowest, where=where)
    return res


def free_wrong(f):
    w = {}
    for o in ("SUM", "CARRY", "OR"):
        th, c, m, v0 = f[o]; k = sum(1 for s in COUNTED if ((abs(v0[s]) if o == "SUM" else v0[s]) > c) != TRUTH[o](*PAIRS_AB[s])); w[o] = k if m > 0 else max(k, 1)
    return w


def sizes_of(B, e):
    z = {b: [B["y"][s][e] for s in COUNTED if PAIRS_AB[s][1] == b] for b in (0, 1)}; m0, m1 = (sum(z[b]) / len(z[b]) for b in (0, 1)); return dict(size0=abs(m0), size1=abs(m1), angle_deg=math.degrees(cmath.phase(m1 / m0)), wave_unequal=abs(m1 - m0))


def group(D, s, what, scale, clock):
    p = sorted({k[4] for k in D if k[:4] == (s, what, float(scale), float(clock))}); return [(D[s, what, float(scale), float(clock), i, "A"], D[s, what, float(scale), float(clock), i, "B"]) for i in p]


def smaller(c):
    return min(c["SUM"]["F"], c["CARRY"]["F"]) if c["SUM"]["F"] and c["CARRY"]["F"] else -1.0


if __name__ == "__main__":
    ME = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); D = everything("rows"); D.update(everything("b_rows")); n = dict(whole=0, other=0); bad = []; worst = (0.0, "")

    def same(a, b, where):
        """a: second reading, b: recount_second.json"""
        global worst
        if a is None or b is None:
            n["whole"] += 1; ok = a is b
        elif isinstance(b, (int, bool)) and not isinstance(b, float):
            n["whole"] += 1; ok = a == b
        else:
            n["other"] += 1; d = abs(math.remainder(a - b, 360.0)) if "axis" in where else abs(a - b); worst = max(worst, (d, where)); ok = d <= 1e-9 * max(1.0, abs(b)) * 100
        if not ok:
            bad.append((where, a, b))

    out = {}
    for S in ME["sets"] + ME["B1"]:
        src = "A40-G-40" if S["name"] == "A85-G-40" else S["name"]; keep = {}; best = None; o_ = out.setdefault(S["name"], dict(clocks=[], tests=[]))
        for C in S["clocks"]:
            c = C["clock"]; w = "%s %.3f " % (S["name"], c); free = group(D, src, "tune", 0, c)[0]; noisy = group(D, src, "tune", 1, c); rows = [r for p in noisy for r in p]; top = None
            for e in range(5):
                f = freeze(*free, e)
                if f:
                    q = count(f, noisy, e)
                    if top is None or smaller(q) > smaller(top[2]):
                        top = (e, f, q)
            u0, h0 = max(r["umax"] for r in free), min(r["density_min"] for r in free); lost = sum(r["lost"] for r in rows); same(u0, C["speed_noise_free"], w + "speed free"); same(h0, C["density_min_noise_free"], w + "density free")
            same(max(r["umax"] for r in rows), C["speed_with_noise"], w + "speed"); same(min(r["density_min"] for r in rows), C["density_min_with_noise"], w + "density"); same(lost, C["rows_lost_tuning"], w + "rows lost"); same(top and READ_ENDS[top[0]], C["read_end"], w + "read end"); ok = False
            if top:
                e, f, q = top; keep[c] = top; z = sizes_of(free[1], e); fw = free_wrong(f); [same(z[k], C[k], w + k) for k in z]
                for o in f:
                    same(f[o][0], C["axis_deg"][o], w + "axis " + o); same(f[o][1], C["threshold"][o], w + "threshold " + o); same(f[o][2], C["margin"][o], w + "margin " + o); same(q[o]["F"], C["F"][o], w + "F " + o); same(q[o]["wrong"], C["wrong_tuning"][o], w + "wrong " + o)
                    same(fw[o], C["wrong_noise_free"][o], w + "wrong free " + o); same(q[o]["spread"], C["spread"][o], w + "spread " + o); same(q[o]["lowest"], C["lowest_right_tuning"][o], w + "lowest right " + o); same(q[o]["n"], C["slots_read_tuning"], w + "slots read " + o)
                ok = not any(fw.values()) and u0 <= 0.36 and h0 >= 0.45 and lost == 0 and not any(r["lost"] for r in free)
                if ok and (best is None or smaller(q) > best[0]):
                    best = (smaller(q), c)
                o_["clocks"].append(dict(clock=c, read_end=READ_ENDS[e], F={o: q[o]["F"] for o in q}, **z))
            same(ok, C["admissible"], w + "admissible")
        same(best and best[1], S["chosen_clock"], S["name"] + " chosen clock")
        for T in S["tests"]:
            c, v = T["clock"], T["variant"]; w = "%s test %.3f x%g %s " % (S["name"], c, T["noise_scale"], v); e, f, _ = keep[c]; what = {"": "test" if T["noise_scale"] >= 1 else "less", "noise of round 1": "r1noise", "kappa 1": "kappa1", "twice the cells": "finetest"}[v]
            if v == "kappa 1":
                f = freeze(*group(D, src, "kappa1", 0, c)[0], e)
            if v == "twice the cells":
                top = None
                for e2 in range(5):
                    f2 = freeze(*group(D, src, "finetune", 0, c)[0], e2); q2 = count(f2, group(D, src, "finetune", 1, c), e2)
                    if top is None or smaller(q2) > smaller(top[2]):
                        top = (e2, f2, q2)
                e, f, _ = top
            P = group(D, src, what, T["noise_scale"], c); rows = [r for p in P for r in p]; q = count(f, P, e); same(len(P), T["pairs"], w + "pairs"); same(READ_ENDS[e], T["read_end"], w + "read end"); same(sum(r["lost"] for r in rows), T["rows_lost"], w + "rows lost")
            same(max(r["umax"] for r in rows), T["speed_with_noise"], w + "speed"); same(min(r["density_min"] for r in rows), T["density_min_with_noise"], w + "density")
            for o in q:
                same(q[o]["wrong"], T["wrong"][o], w + "wrong " + o); same(q[o]["n"], T["slots_read"], w + "slots read"); same(q[o]["F"], T["F"][o], w + "F " + o); same(q[o]["lowest"], T["lowest_right"][o], w + "lowest right " + o); same(q[o]["spread"], T["spread"][o], w + "spread " + o)
            o_["tests"].append(dict(clock=c, variant=v, scale=T["noise_scale"], wrong={o: q[o]["wrong"] for o in q}, F={o: q[o]["F"] for o in q}, rows_lost=sum(r["lost"] for r in rows)))
            if v == "" and T["noise_scale"] == 1 and c == S["nominal_clock"]:
                same(not any(free_wrong(keep[c][1]).values()) and not any(q[o]["wrong"] for o in q) and not any(r["lost"] for r in rows), S["works"], S["name"] + " works")
        for b in S.get("bridge", []):
            e = keep[S["nominal_clock"]][0]; P = group(D, src, b["what"], 0, S["nominal_clock"])[0]; f = freeze(*P, e); z = sizes_of(P[1], e); [same(z[k], b[k], "%s %s %s" % (S["name"], b["what"], k)) for k in z]; [same(f[o][2], b["margin"][o], "%s %s margin %s" % (S["name"], b["what"], o)) for o in f]
    json.dump(out, open(os.path.join(HERE, "second_reading.json"), "w", encoding="utf-8"), indent=1)
    print("second reading against recount_second.json (%s)   %s" % (hashlib.sha256(open(os.path.join(HERE, "recount_second.json"), "rb").read()).hexdigest()[:16], time.strftime("%Y-%m-%d %H:%M:%S")))
    print("rows read %d; compared %d whole numbers, truth values and empty entries, %d other numbers; %d differ; largest difference of another number %.1e (%s)" % (len(D), n["whole"], n["other"], len(bad), *worst))
    for x in bad[:60]:
        print("   ", x)
