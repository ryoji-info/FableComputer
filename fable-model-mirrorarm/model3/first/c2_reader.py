# -*- coding: utf-8 -*-
"""Second reader of part 2 (analogue unit 2.4, stored state 2.3), written from the text of PLAN3.md with plain loops, apart from the driver's programs: it imports none of them (no c2_*, no ladder4, no arms4).
It reads the raw held rows (c2_held_raw*.json, c2_held_x.json) and the row files in c2_rows\\, makes axis, zero, gains, thresholds, tables and cuts anew, counts everything, and compares with the driver's c2_analogue.json, c2_loops.json, c2_cases.json, c2_cut_*.json.
Written 24 December 2026 by the second subagent of part 2.      usage: c2_reader.py [folder]      (default: this folder; with a folder of made-up rows for the dry run)      writes c2_reader.json there"""
import cmath
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else HERE; ROWS = os.path.join(ROOT, "c2_rows")
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); there = lambda *p: os.path.exists(os.path.join(*p))
E = 1                                                                 # place of the read end 42.864 in 38.864, 42.864, 46.864
B_SEQ = "001011000101001101000010"                                    # Part V, Appendix A.9
far = [0.0]; notes = []


def same(name, a, b, tol=1e-9):
    """compare a number of this reader with the driver's; None only equals None"""
    if a is None or b is None:
        ok = a is None and b is None; d = 0.0 if ok else float("inf")
    else:
        d = abs(a - b); ok = d <= tol
    far[0] = max(far[0], d if d < float("inf") else 0.0)
    if not ok:
        notes.append("%s: %s here, %s in the driver's file" % (name, a, b))
    return ok


# ------------------------------------------------------------------ tables, inverse, cases
def slopes(x, y):
    """derivatives at the nodes of the monotone cubic (Fritsch and Butland's weighted harmonic mean; three-point formula with the usual limits at the two ends)"""
    n = len(x); h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    for i, j, k in ((0, 0, 1), (n - 1, n - 2, n - 3)):
        v = ((2 * h[j] + h[k]) * d[j] - h[j] * d[k]) / (h[j] + h[k])
        if v * d[j] <= 0:
            v = 0.0
        elif d[j] * d[k] <= 0 and abs(v) > 3 * abs(d[j]):
            v = 3 * d[j]
        m[i] = v
    return m


class Tab:
    def __init__(self, rows):
        rows = sorted(rows, key=lambda r: r["lam"]); self.lam = [r["lam"] for r in rows]; y = [complex(*r["y"][E]) for r in rows]; assert len(y) == 41 and all(abs(l - k / 40) < 1e-12 for k, l in enumerate(self.lam))
        self.P0, self.P1 = y[0], y[-1]; self.th = cmath.phase(self.P1 - self.P0); self.M = abs(self.P1 - self.P0) / 2; self.u = [self.of(z) for z in y]; assert all(b > a for a, b in zip(self.u, self.u[1:])); self.s = slopes(self.u, self.lam)

    def of(self, z):
        return ((z - (self.P0 + self.P1) / 2) * cmath.exp(-1j * self.th)).real / self.M

    def level(self, x):
        u = self.u; x = min(max(x, u[0]), u[-1]); i = 0
        while i < 39 and x > u[i + 1]:
            i += 1
        h = u[i + 1] - u[i]; t = (x - u[i]) / h; a, b = self.lam[i], self.lam[i + 1]; return min(max((1 + 2 * t) * (1 - t) ** 2 * a + t * (1 - t) ** 2 * h * self.s[i] + t * t * (3 - 2 * t) * b + t * t * (t - 1) * h * self.s[i + 1], 0.0), 1.0)


def read_tables():
    T = {}
    for f in ("c2_held_raw.json", "c2_held_raw_strip.json"):
        if there(ROOT, f):
            d = J(ROOT, f); by = {}
            for r in d["rows"]:
                by.setdefault((d["arm"], r["friction_ps"], r["W_over_W0"]), []).append(r)
            T.update({k: Tab(v) for k, v in by.items()})
    return T


def case(T, H, geo, ps, w, corrected):
    WA, WB = (1.0, 1.0) if w == 0.5 else (1.2088, 0.7912); a = (math.sqrt(w), math.sqrt(1 - w)); tA, tB = T[(geo, ps, WA)], T[(geo, ps, WB)]
    th = cmath.phase(WA * (tA.P1 - tA.P0) + WB * (tB.P1 - tB.P0)); G = (WA * tA.M * math.cos(tA.th - th) / a[0], WB * tB.M * math.cos(tB.th - th) / a[1]); unit = min(G); g = (unit / G[0], unit / G[1]) if corrected else (1.0, 1.0)
    zero = lambda W: complex(*[h["y"] for h in H if (h["arm"], h["friction_ps"], h["W_over_W0"], h["x"]) == (geo, ps, W, 0 if corrected else None)][0]); v0 = ((WA * zero(WA) + WB * zero(WB)) * cmath.exp(-1j * th)).real
    return dict(W=(WA, WB), a=a, t=(tA, tB), th=th, G=G, unit=unit, g=g, v0=v0, T=(a[0] + a[1]) / 3)


# ------------------------------------------------------------------ the analogue rows
def rows_file(f):
    d = J(ROWS, f); n = len(d["rows"][0]["levels"]); y = [[None if d["y_re"][i][E][k] is None else complex(d["y_re"][i][E][k], d["y_im"][i][E][k]) for k in range(n)] for i in range(len(d["rows"]))]; return d, y


def pairs(d, y):
    """groups (scale, number) -> (row A, y A, row B, y B)"""
    out = {}
    for r, z in zip(d["rows"], y):
        out.setdefault((r["noise_scale"], r["group"]), {})[r["arm"]] = (r, z)
    return out


def analogue(T, H):
    res = dict(Q1=[], Q2=[], Q3=[]); lev = 0.0; hist = 0
    for f in sorted(os.listdir(ROWS)):
        q = f.split("_")[1] if f.startswith("c2_Q") else None
        if q in ("Q2", "Q3", "Q3n", "Q3S"):
            d, y = rows_file(f); g0 = pairs(d, y); r0 = d["rows"][0]; ps, w, cor, sB, geo = r0["friction_ps"], r0["w"], r0["variant"] == "corrected", r0["sign_B"], d["job"]["arm"]; c = case(T, H, geo, ps, w, cor)
            for s in sorted({k[0] for k in g0}):
                num = wrong = 0; miss = {}; per = {}; f8 = [0, 0]; near = [0, 0, set()]; oth = [0, 0, set()]; big = None; dev = []; zeroed = 0
                for (sc, _), p in g0.items():
                    if sc != s:
                        continue
                    (ra, ya), (rb, yb) = p["A"], p["B"]; assert (ra["W_over_W0"], rb["W_over_W0"]) == c["W"] and ra["counted"] == rb["counted"] and ra["counted"][0] == 0 and (s == 0 or ra["seed"] != rb["seed"]); xa, xb = ra["x_of_slot"], rb["x_of_slot"]
                    for k in range(17):
                        if k:
                            hist += xa[k] == xa[k - 1] or xb[k] == xb[k - 1]
                        want = (c["t"][0].level(c["g"][0] * xa[k]), c["t"][1].level(c["g"][1] * sB * xb[k])) if cor else ((xa[k] + 1) / 2, (sB * xb[k] + 1) / 2); lev = max(lev, abs(ra["levels"][k] - want[0]), abs(rb["levels"][k] - want[1]))
                        if not ra["counted"][k] or ya[k] is None or yb[k] is None:
                            continue
                        v = ((c["W"][0] * ya[k] + c["W"][1] * yb[k]) * cmath.exp(-1j * c["th"])).real - c["v0"]; Y = c["a"][0] * xa[k] + sB * c["a"][1] * xb[k]; dev.append(v / c["unit"] - Y); pt = (xa[k], xb[k])
                        if q == "Q2":
                            if abs(Y) < 1e-9:
                                zeroed += 1; continue
                            good = (v > 0) == (Y > 0); box = near if abs(Y) < 0.02 else oth; box[0] += 1; box[1] += good; box[2].add(pt)
                        else:
                            got = 0 if v < -c["T"] * c["unit"] else 1 if v < c["T"] * c["unit"] else 2; true = 0 if Y < -c["T"] else 1 if Y < c["T"] else 2; good = got == true
                            if ra["read_number"][k] < 8 * 25:
                                f8[0] += 1; f8[1] += not good
                        num += 1; per[pt] = per.get(pt, 0) + 1
                        if not good:
                            wrong += 1; miss[pt] = miss.get(pt, 0) + 1; big = max(big or 0.0, abs(Y))
                n = len(dev); m = sum(dev) / n
                e = dict(file=f, arm=geo, friction_ps=ps, w=w, sign_B=sB, variant=r0["variant"], grid=r0["grid"], noise_scale=s, reads=num, wrong=wrong, misses=sorted([a, b, t] for (a, b), t in miss.items()), points=len(per), reads_per_point=sorted(set(per.values())), mean_dev=m, rms_dev=math.sqrt(sum(x * x for x in dev) / n), v_unit=c["unit"], g=list(c["g"]), theta_deg=math.degrees(c["th"]), v0=c["v0"], first8=f8 if q != "Q2" else None, near=[near[0], near[1], len(near[2])], others=[oth[0], oth[1], len(oth[2])], largest_y_of_a_miss=big, zero_points_left_out=zeroed)
                res["Q2" if q == "Q2" else "Q3"].append(e)
        elif q == "Q1":
            d, y = rows_file(f); ps = d["rows"][0]["friction_ps"]; t = T[("A85", ps, 1.0)]; z0 = complex(*[h["y"] for h in H if (h["arm"], h["friction_ps"], h["W_over_W0"], h["x"]) == ("A85", ps, 1.0, 0)][0]); u0 = t.of(z0)
            for s in (0, 1, 2):
                per = {}; al = []
                for r, z in zip(d["rows"], y):
                    if r["noise_scale"] != s:
                        continue
                    for k in range(17):
                        hist += k > 0 and r["x_of_slot"][k] == r["x_of_slot"][k - 1]; lev = max(lev, abs(r["levels"][k] - t.level(r["x_of_slot"][k])))
                        if k and z[k] is not None:
                            u = t.of(z[k]); per.setdefault(r["x_of_slot"][k], []).append(u); al.append(u - r["x_of_slot"][k])
                mean = lambda a: sum(a) / len(a); std = lambda a: math.sqrt(sum((x - mean(a)) ** 2 for x in a) / len(a)); thr = []
                for r in (-2 / 3, -1 / 3, 0.0, 1 / 3, 2 / 3):
                    share = [mean([float(u > u0 + r) for u in per[x]]) for x in sorted(per)]; thr.append(dict(r=r, share=share, on=sum(0.02 < v < 0.98 for v in share)))
                res["Q1"].append(dict(file=f, friction_ps=ps, noise_scale=s, reads=len(al), width=std(al), shift=mean(al), per_x=[[x, len(per[x]), mean(per[x]), std(per[x])] for x in sorted(per)], thresholds=thr))
    return res, lev, hist


# ------------------------------------------------------------------ the loops
def cut_of(S):
    """axis, thresholds, margins, spread by amendment A2 from the tuning rows at 42.864, plain loops over 720 axes"""
    d, y = rows_file("c2_tune_%s.json" % S); n = len({r["arm"] for r in d["rows"]}); free = {}; noisy = {}
    for r, z in zip(d["rows"], y):
        (noisy if r["noise_scale"] else free).setdefault(r["group"], {})[r["arm_number"]] = (r["levels"], z)
    one = [(l[k], z[k]) for g in free.values() for l, z in g.values() for k in range(1, 17)]; best = None
    for i in range(720):
        rot = cmath.exp(-1j * math.radians(i / 2)); p = [(b, (z * rot).real) for b, z in one]; a0 = [v for b, v in p if b == 0]; a1 = [v for b, v in p if b == 1]; a0n, a0x, a1n, a1x = min(a0), max(a0), min(a1), max(a1)
        L = [j * a1n + (n - j) * a0n for j in range(n + 1)]; U = [j * a1x + (n - j) * a0x for j in range(n + 1)]; m = [(L[j] - U[j - 1]) / 2 for j in range(1, n + 1)]
        if best is None or min(m) > min(best["m"]) + 1e-15:
            best = dict(theta=i / 2, c=[(U[j - 1] + L[j]) / 2 for j in range(1, n + 1)], m=m, L=L, U=U)
    rot = cmath.exp(-1j * math.radians(best["theta"])); dd = []; bad = 0; out = 0
    for g in free:
        for k in range(1, 17):
            v0, v1 = (sum((q[g][a][1][k] * rot).real for a in range(n)) for q in (free, noisy)); true = sum(free[g][a][0][k] for a in range(n)); assert all(free[g][a][0] == noisy[g][a][0] for a in range(n)); dd.append(v1 - v0); bad += sum(v0 > c for c in best["c"]) != true; out += not best["L"][int(true)] - 1e-12 <= v0 <= best["U"][int(true)] + 1e-12
    best.update(spread=math.sqrt(sum(x * x for x in dd) / len(dd)), wrong_noise_free=bad, outside_bounds=out, n=n); return best


def loops():
    res = []
    for S in ("ACC-85", "ACC-40", "SER-85", "SER-40"):
        if not there(ROWS, "c2_tune_%s.json" % S):
            continue
        c = cut_of(S); n = c["n"]; rot = cmath.exp(-1j * math.radians(c["theta"])); s = dict(name=S, theta_deg=c["theta"], thresholds=c["c"], margins=c["m"], spread=c["spread"], wrong_noise_free=c["wrong_noise_free"], outside_bounds=c["outside_bounds"], tests=[]); res.append(s)
        for f in ("c2_loop_%s.json" % S, "c2_loop96_%s.json" % S):
            if not there(ROWS, f):
                continue
            d, y = rows_file(f); ns = d["job"]["slots"]; box = {}
            for i, g in enumerate(d["groups"]):
                R = d["rows"][n * i:n * i + n]; Yr = y[n * i:n * i + n]; assert [r["group"] for r in R] == [i] * n and [r["arm"] for r in R] == list("abc")[:n] and all(r["W_over_W0"] == 1 and r["noise_scale"] == g["noise_scale"] for r in R); lv = [r["levels"] for r in R]; assert g["noise_scale"] == 0 or len({r["seed"] for r in R}) == n
                t = box.setdefault((g["kind"], g["noise_scale"], g["s_stage"]), dict(groups=0, slots=0, wrong_level=0, wrong_updates=0, wrong_first=0, wrong_reads=0, wrong_sum=0, wrong_carry=0, wrong_words=0, words=0, decisions_off=0, written_off=0, number_off=0.0, v_off=0.0, lost=0, start1=0)); t["groups"] += 1; t["lost"] += sum(d["lost"][n * i:n * i + n]); dec = []
                for k in range(ns):
                    if any(z[k] is None for z in Yr):
                        dec.append(None); continue
                    v = sum((z[k] * rot).real for z in Yr); add = g["s_stage"] * c["spread"] * g["stage_unit_normal"][k]; t["number_off"] = max(t["number_off"], abs(add - g["stage_number"][k])); t["v_off"] = max(t["v_off"], abs(v - g["v"][k])); got = sum(v + add > x for x in c["c"]); dec.append(got); t["decisions_off"] += got != g["decoded_level"][k]
                    if k + 1 < ns:                                    # the level that the stage had to write for the next slot
                        w = int(got == 1) if n == 2 else 0 if k + 1 in (1, 9) else int(got >= 2); t["written_off"] += not (w == g["written_for_next_slot"][k] == lv[0 if n == 2 else 2][k + 1])
                    if k:
                        t["slots"] += 1; t["wrong_level"] += got != sum(z[k] for z in lv)
                if n == 2:
                    a, b = lv; assert b[0] == 0 and a[0] == g["start"] and [int(x) for x in b[1:]] == ([int(x) for x in B_SEQ] if g["kind"] == "toggle" else [0] * (ns - 1)); ideal = g["start"]; t["start1"] += g["start"]; t["wrong_first"] += dec[0] is not None and int(dec[0] == 1) != g["start"]
                    for k in range(1, ns):
                        ideal ^= int(b[k])
                        if dec[k] is not None:
                            bit = int(dec[k] == 1); t["wrong_updates"] += bit != (int(a[k]) ^ int(b[k])); t["wrong_reads"] += bit != ideal
                else:
                    assert lv[0][0] == lv[1][0] == lv[2][0] == lv[2][1] == lv[2][9] == 0
                    for word in (0, 1):
                        q = list(range(1 + 8 * word, 9 + 8 * word)); A, B = (sum(int(lv[z][k]) << j for j, k in enumerate(q)) for z in (0, 1)); assert [[(A >> j) & 1 for j in range(8)], [(B >> j) & 1 for j in range(8)]] == g["words"][word]; tot = A + B; bad = False
                        if any(dec[k] is None for k in q):
                            continue
                        t["words"] += 1
                        for j, k in enumerate(q):
                            carry = ((A & (2 << j) - 1) + (B & (2 << j) - 1)) >> (j + 1); ws = dec[k] % 2 != (tot >> j) & 1; wc = int(dec[k] >= 2) != carry; t["wrong_sum"] += ws; t["wrong_carry"] += wc; bad |= ws or (wc and j == 7)
                        t["wrong_words"] += bad
            s["tests"] += [dict(kind=k[0], noise_scale=k[1], s_stage=k[2], **v) for k, v in box.items()]
    return res


# ------------------------------------------------------------------ against the driver
def compare(A, L):
    if there(ROOT, "c2_analogue.json"):
        D = J(ROOT, "c2_analogue.json")
        for e in A["Q3"] + A["Q2"]:
            q = "Q2" if "_Q2_" in e["file"] else "Q3"; x = [z for z in D[q] if (z["arm"], z["friction_ps"], z["w"], z["sign_B"], z["variant"], z["grid"], z["noise_scale"]) == tuple(e[k] for k in ("arm", "friction_ps", "w", "sign_B", "variant", "grid", "noise_scale"))]; assert len(x) == 1; x = x[0]; n = "%s scale %d " % (e["file"], e["noise_scale"])
            same(n + "reads", e["reads"], x["reads"], 0); same(n + "wrong", e["wrong"], x["wrong"], 0); same(n + "v_unit", e["v_unit"], x["v_unit"]); same(n + "v0", e["v0"], x["v0"]); same(n + "mean", e["mean_dev"], x["mean_of_the_read_less_y"]); same(n + "rms", e["rms_dev"], x["rms_of_the_read_less_y"]); [same(n + "g", a, b) for a, b in zip(e["g"], x["g"])]
            same(n + "misses", 0, int(e["misses"] != sorted([m["x_A"], m["x_B"], m["times"]] for m in x["misses"])), 0)
            if q == "Q2":
                same(n + "largest y", e["largest_y_of_a_miss"], x["largest_abs_y_of_a_miss"]); [same(n + k, a, x[k2][k3], 0) for k, k2 in (("near", "near_zero"), ("others", "others")) for a, k3 in zip(e[k], ("reads", "right", "points"))]
            elif "first_8_per_point" in x:
                same(n + "first 8 reads", e["first8"][0], x["first_8_per_point"]["reads"], 0); same(n + "first 8 wrong", e["first8"][1], x["first_8_per_point"]["wrong"], 0)
        for e in A["Q1"]:
            x = [z for z in D["Q1"] if (z["friction_ps"], z["noise_scale"]) == (e["friction_ps"], e["noise_scale"])][0]; n = "Q1 %s scale %d " % (e["friction_ps"], e["noise_scale"]); same(n + "reads", e["reads"], x["reads"], 0); same(n + "width", e["width"], x["width_std_u_minus_x"]); same(n + "shift", e["shift"], x["shift_mean_u_minus_x"])
            for a, b in zip(e["per_x"], x["per_x"]):
                same(n + "x", a[0], b["x"]); same(n + "n", a[1], b["reads"], 0); same(n + "mean u", a[2], b["mean_u"]); same(n + "std u", a[3], b["std_u"])
            for a, b in zip(e["thresholds"], x["thresholds"]):
                same(n + "on the slope", a["on"], b["inputs_on_the_slope"], 0); [same(n + "share", p, q) for p, q in zip(a["share"], b["share_above"])]
    if there(ROOT, "c2_loops.json"):
        D = {s["name"]: s for s in J(ROOT, "c2_loops.json")["sets"]}
        for s in L:
            x = D[s["name"]]; [same(s["name"] + " " + k, s[k], x[k]) for k in ("theta_deg", "spread")]; [same(s["name"] + " " + k, a, b) for k in ("thresholds", "margins") for a, b in zip(s[k], x[k])]
            for t in s["tests"]:
                z = [q for q in x["tests"] if (q["kind"], q["noise_scale"], q["s_stage"]) == (t["kind"], t["noise_scale"], t["s_stage"])]; assert len(z) == 1; z = z[0]; n = "%s %s %d %d " % (s["name"], t["kind"], t["noise_scale"], t["s_stage"]); same(n + "groups", t["groups"], z["groups"], 0); same(n + "slots", t["slots"], z["slots_read"], 0); same(n + "wrong level", t["wrong_level"], z["wrong_level"], 0); same(n + "rows lost", t["lost"], z["rows_lost"], 0)
                for k in (("wrong_updates", "wrong_first_writes", "reads") if s["name"][0] == "A" else ("wrong_sum_bits", "wrong_carries", "words", "wrong_words")):
                    same(n + k, dict(wrong_updates=t["wrong_updates"], wrong_first_writes=t["wrong_first"], reads=t["wrong_reads"], wrong_sum_bits=t["wrong_sum"], wrong_carries=t["wrong_carry"], words=t["words"], wrong_words=t["wrong_words"])[k], z["reads_against_ideal_sequence"]["wrong"] if k == "reads" else z[k], 0)


if __name__ == "__main__":
    T = read_tables(); H = J(ROOT, "c2_held_x.json")["rows"]; A, lev, hist = analogue(T, H); L = loops(); compare(A, L)
    print("levels that were run against Lambda(g x) made here: largest difference %.1e; slots in which an arm kept its input: %d" % (lev, hist))
    for s in L:
        print(s["name"], "theta %.1f spread %.6f thresholds %s, wrong without noise %d, levels outside the bounds %d" % (s["theta_deg"], s["spread"], [round(v, 5) for v in s["thresholds"]], s["wrong_noise_free"], s["outside_bounds"]))
        for t in s["tests"]:
            print("  ", {k: v for k, v in t.items() if v or k in ("wrong_level",)})
    print("counted here: %d entries of Q3, %d of Q2, %d of Q1, %d loop tests" % (len(A["Q3"]), len(A["Q2"]), len(A["Q1"]), sum(len(s["tests"]) for s in L)))
    print("against the driver's numbers: %s; largest difference of a number %.1e" % ("ALL THE SAME" if not notes else "%d DIFFER" % len(notes), far[0])); [print("   ", x) for x in notes[:40]]
    json.dump(dict(analogue=A, loops=L, levels_run_against_own_tables=lev, slots_with_an_unchanged_input=int(hist), differences=notes, largest_difference=far[0], time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(ROOT, "c2_reader.json"), "w", encoding="utf-8"), indent=1)
