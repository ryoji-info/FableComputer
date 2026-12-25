# -*- coding: utf-8 -*-
"""Stage 3 of the plan, SECOND VERSION (second sitting, 23 December 2026, evening): rows with thermal noise, Part VI's first code, with the read of the plan's added part A and rule 9 as in part B.
The first version (rows_first.py, rows\\, choice.json) stays as it is.  Read rules: Part VI, Appendix C, with the functions of the package's recount\\recount.py.
Sets, clocks, levels, widths and numbers of pairs come from common\\plan_values.json; the designs of lane C from designs_lane_C.json (made from mirror\\design_choice.json by take_design.py).

usage   (run ... only through common\\with_gpu.py)
  rows2.py run tune  [set ...]      tuning rows: per clock one noise-free pair and 8 pairs with thermal noise
  rows2.py choose                   reads the tuning rows, chooses the clocks (part B), writes choice2.json: axes, thresholds, read ends and clocks frozen; sets that are in it already must come out the same
  rows2.py run test  [set ...]      test rows at the chosen clock: 64 pairs at noise scale 1 and 64 at scale 2
  rows2.py run half  [set ...]      step 4b: 64 pairs at noise scale 0.5 where scale 1 shows a wrong output
  rows2.py run more  [set ...]      extra, not in the main result: test rows (scale 1 and 2) at the other admissible clocks
  rows2.py run step|same|own|fine [set ...]    checks at the chosen clock, noise scale 1, the whole procedure (noise-free pair, 8 tuning pairs, 64 pairs), see GRID:
                                    step  the same cells, a quarter of the time step, the SAME noise as the tuning and test rows
                                    same  twice the cells, half the time step, the SAME noise as the tuning and test rows (random numbers of the coarse cells, linear between them)
                                    own   twice the cells, half the time step, random numbers of their own in every fine cell, new seeds (the first version's grid check)
                                    fine  as own, with the same noise as own, and an eighth of the time step
  rows2.py result                   reads all rows again, writes result2_first.json, prints the tables
  rows2.py seeds                    checks that the seeds of all rows are different

Names ending in "p" (QB0p, QB150p, QV150p): the quarter-cell sets with the pressure kept while fluid flows out; extra keys.

Seeds: 800,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair
  set  QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC1 5, MC2 6;   kind  0 tuning, 1 test, 2 step 4b, + 3 for the sets with "p"; 6 and 7 the 8 and the 64 pairs of the grid check "own" (8 and 9 for the sets with "p");
  clock  place in the set's list;   scale  0 for n = 1, 1 for n = 2, 2 for n = 0.5;   arm  A 0, B 1;   pair 0 ... 63.   The checks "step" and "same" have the seeds of the rows they repeat, "fine" has those of "own"."""
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np

import cell2 as M2
import cellmodel as M

HERE = M.HERE; ROWS = os.path.join(HERE, "rows2"); COMMON = os.path.join(HERE, "..", "common")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
V = load(COMMON, "plan_values.json")
B0, B1 = V["bit_levels"]["bit0"], V["bit_levels"]["bit1"]
CON = {k: (v["g_c"], float(v["l_c_nm"])) for k, v in V["contact_mirror"]["variants"].items()}
UFREE, UCAP, W1 = 0.36, V["model"]["speed_limit_rule_9"], V["widths_um"]["thermal"]          # part B: limit for the noise-free pair; the first rule's limit; width
NT, NTEST, NHALF = V["rows"]["tuning_pairs_with_noise"], {float(k): n for k, n in V["rows"]["test_pairs"].items()}, {float(k): n for k, n in V["rows"]["step_4b_pairs"].items()}
NS = V["rows"]["slots"]
spec = importlib.util.spec_from_file_location("recount", os.path.join(M.PACK, "recount", "recount.py")); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
BITS = dict(A=[int(x) for x in RC.A_BITS], B=[int(x) for x in RC.B_BITS])
OUT3 = ("SUM", "CARRY", "OR"); ORDER = ["QB0", "QB150", "QV150", "M50", "M220", "MC1", "MC2"]; SCALE = {1.0: 0, 2.0: 1, 0.5: 2}
KIND = dict(tune=0, test=1, half=2); PRE = dict(tune="t", test="n", half="h")
GRID = dict(step=(1, 4, 1), same=(2, 2, 2), own=(2, 2, 1), fine=(2, 8, 1))                    # checks: factor on the cells, on the steps per half period, random numbers at every nth node
LABEL = dict(step="same noise, time step 1/4", same="same noise, time step 1/2", own="own numbers per fine cell, time step 1/2", fine="own numbers per fine cell, time step 1/8")


class Set:
    """electrodes: fast {electrode: signed amplitude per unit clock, or [1 THz, 2 THz]}, lv the levels of the S gates for bit 0 and bit 1"""

    def __init__(self, s, pressure=False):
        self.name, self.geometry, self.form, self.clocks = s["name"] + ("p" if pressure else ""), s["geometry"], s["form"], [float(c) for c in s["clocks"]]
        self.design, self.contact, self.R = s.get("design"), s.get("contact"), s.get("R_ohm_um"); self.pressure = pressure; self.index = ORDER.index(s["name"])
        self.lengths = tuple(s.get("lengths_nm", (M.S_NM, M.GAP_NM, M.S_NM)))
        if self.geometry == "mirror":
            self.gc, self.lc = s.get("g_c"), s.get("l_c_nm")
            if self.gc is None:
                self.gc, self.lc = CON[self.contact]
            self.fast = s.get("fast", {"TL": -1.0, "TR": 1.0}); self.lv = s.get("levels", ({"Si": B0}, {"Si": B1}))
        else:
            self.gc = self.lc = 0.0; self.fast = {"T": 1.0}; self.lv = ({"S1": B0}, {"S1": B1})

    def geo(self, k=1):
        g = M.Geo(self.geometry, self.lengths)
        return g if k == 1 else M.Geo(self.geometry, self.lengths, N=k * g.N)

    def row(self, kind, clk, arm, scale, pair, own=False):
        """own: rows of the grid check with random numbers of their own"""
        seed = 0
        if scale > 0:
            kd = (dict(tune=6, test=7)[kind] + 2 * self.pressure) if own else KIND[kind] + 3 * self.pressure
            seed = 800000000 + 10000000 * self.index + 1000000 * kd + 10000 * self.clocks.index(clk) + 1000 * SCALE[scale] + 500 * "AB".index(arm) + pair
        mark = "nf" if scale == 0 else "%s%g_%d" % (PRE[kind], scale, pair)
        f = lambda a: [v * clk for v in a] if isinstance(a, (list, tuple)) else a * clk
        return dict(tag="%s_c%.3f_%s_%s" % (self.name, clk, arm, mark), set=self.name, kind=kind, clock=clk, arm=arm, pair=pair, noise_scale=scale, W_um=W1, W_um_equivalent=W1 / scale ** 2 if scale else None, seed=seed,
                    form=self.form, fast={e: f(a) for e, a in self.fast.items()}, lv0=dict(self.lv[0]), lv1=dict(self.lv[1]), bits=BITS[arm], R=float(self.R or 0.0),
                    end="pressure" if self.pressure else "density", gc=float(self.gc), lc=float(self.lc), noise=scale, W=W1)

    def rows(self, kind, clocks=None):
        out = []
        for clk in clocks or self.clocks:
            if kind == "tune":
                out += [self.row(kind, clk, a, 0.0, 0) for a in "AB"] + [self.row(kind, clk, a, 1.0, k) for a in "AB" for k in range(NT)]
            elif kind in GRID:
                own = kind in ("own", "fine")
                out += [self.row("tune", clk, a, 0.0, 0) for a in "AB"] + [self.row("tune", clk, a, 1.0, k, own) for a in "AB" for k in range(NT)] + [self.row("test", clk, a, 1.0, k, own) for a in "AB" for k in range(NTEST[1.0])]
            else:
                out += [self.row(kind, clk, a, n, k) for n, np_ in (NTEST if kind == "test" else NHALF).items() for a in "AB" for k in range(np_)]
        return out


def all_sets():
    s = [Set(x) for x in V["sets_with_noise"]] + [Set(x, True) for x in V["sets_with_noise"] if x["geometry"] == "quarter"]
    f = os.path.join(HERE, "designs_lane_C.json")
    if os.path.exists(f):
        s += [Set(x) for x in load(f)["sets"]]
    return s


SETS = all_sets(); BY = {s.name: s for s in SETS}


# ------------------------------------------------------------------ running
def run(kind, names):
    import card2
    os.makedirs(ROWS, exist_ok=True); t0 = time.time(); n = 0
    ch = None if kind == "tune" else {c["name"]: c for c in load(HERE, "choice2.json")["sets"]}
    for name in names:
        s = BY[name]; f = os.path.join(ROWS, "%s_%s.json" % (kind, name)); clocks = s.clocks if kind == "tune" else [ch[name]["chosen_clock"]] if kind != "more" else [x["clock"] for x in ch[name]["clocks"] if x["admissible"] and x["clock"] != ch[name]["chosen_clock"]]
        if not clocks:
            print(name, "has no other admissible clock"); continue
        if kind == "half" and not sum(tested(ch[name], "test")[0]["wrong"].values()):
            print(name, "no wrong output at noise scale 1: no step 4b"); continue
        rows = s.rows("test" if kind == "more" else kind, clocks)
        if kind not in ("step", "same", "fine"):
            check_new(rows, f)
        if os.path.exists(f):
            print(name, kind, "is there already, same rows:", load(f)["job"]["rows"] == json.loads(json.dumps(rows))); continue
        kx, kt, ni = GRID.get(kind, (1, 1, 1)); g = s.geo(kx); job = M2.Job(g, rows, nslots=NS, npp=400 * kt, dec=2 * kt, hold=M.HOLD * kt, nint=ni)
        r = card2.run(job, chunk=800 * kt); n += len(rows); fin = lambda a: [None if not math.isfinite(x) else float(x) for x in np.asarray(a, float).ravel()]

        def arr(a):
            a = np.asarray(a, float)
            return [arr(x) for x in a] if a.ndim > 1 else fin(a)
        cz = lambda key, a: {key + "_re": arr(a.real), key + "_im": arr(a.imag)}
        d = dict(job=dict(code="first", version="second version: read of the plan's added part A", program="cellmodel.py + cell2.py + card2.py", geometry=s.geometry, lengths_nm=list(s.lengths), cells=g.N, dx=g.dx, steps_per_half_period=job.npp, dt=job.dt, Tset=job.Tset, slots=NS, slot=M.SLOT,
                          read_ends=M.TR5, hold_steps=job.hold, random_numbers_every_nth_node=job.nint, no_random_stress_nm_from_source=None if g.mirror else job.clear_nm, mean_speed_steps=job.nmean, end_nodes=job.wall, rows=rows),
                 Zre=arr(r["Z"].real), Zim=arr(r["Z"].imag), **cz("Y", r["Y"]))
        if g.mirror:
            d.update(**cz("Zright", r["Zr"]), **cz("Zleft", r["Zl"]), **cz("Yright", r["Yr"]), **cz("Yleft", r["Yl"]))
        d.update(umax=fin(r["umax"]), umean=fin(r["umean"]), hmin=fin(r["hmin"]), dead=[bool(x) for x in r["dead"]], dead_t=fin(r["dead_t"]), seconds=r["seconds"], time=time.strftime("%Y-%m-%d %H:%M:%S"))
        json.dump(d, open(f + ".part", "w", encoding="utf-8"), allow_nan=False); os.replace(f + ".part", f)
        print("%s %s: %d rows on %d cells, clocks %s, %.1f s on the card, failed rows %d, %s" % (name, kind, len(rows), g.N, clocks, r["seconds"], int(r["dead"].sum()), time.strftime("%H:%M:%S")), flush=True)
    print("%s: %d rows in %.0f s" % (kind, n, time.time() - t0))


def files():
    return [os.path.join(ROWS, f) for f in sorted(os.listdir(ROWS)) if f.endswith(".json") and f.split("_")[0] not in ("step", "same", "fine")] if os.path.isdir(ROWS) else []


def check_new(rows, but=None):
    """all noisy rows of all files (except the file `but` and the checks "step", "same" and "fine", which repeat noise on purpose) and these new ones have different seeds, all in 800,000,000 ... 899,999,999 (first version: 700,000,000 ... 769,999,999; tests and looks: 780,000,000 ... 799,999,999)"""
    old = [r["seed"] for f in files() if f != but for r in load(f)["job"]["rows"] if r["noise_scale"] > 0]; new = [r["seed"] for r in rows if r["noise_scale"] > 0]
    assert len(set(old + new)) == len(old) + len(new) and min(new + [800000000]) >= 800000000 and max(new + [0]) < 900000000, "seeds are not all different"
    return len(old) + len(new)


# ------------------------------------------------------------------ reading
_cache = {}


def results(kind, name):
    f = os.path.join(ROWS, "%s_%s.json" % (kind, name))
    if f not in _cache:
        D = {}
        if os.path.exists(f):
            d = load(f); Z = np.array(d["Zre"], float) + 1j * np.array(d["Zim"], float); Y = np.array(d["Y_re"], float) + 1j * np.array(d["Y_im"], float)
            for k, r in enumerate(d["job"]["rows"]):
                bad = bool(d["dead"][k]) or not np.isfinite(Z[k]).all()                # a row that failed: its phasors are read as zero, and it is reported as failed
                D[r["tag"]] = dict(Z=np.nan_to_num(Z[k]), Y=np.nan_to_num(Y[k]), u=d["umax"][k], um=d["umean"][k], h=d["hmin"][k], dead=bad, dead_t=d["dead_t"][k], row=r)
        _cache[f] = D
    return _cache[f]


num = lambda x: None if x is None or not math.isfinite(float(x)) else float(x)
three = lambda v, f=num: {k: f(x) for k, x in zip(OUT3, v)}


def largest(rows, key="u"):
    u = [x[key] for x in rows if not x["dead"]]
    return max(u) if u else None


def about_mean(ax, rows, m3):
    """extra: F with the spread taken about the mean of the noisy rows of the same slot (a receiver whose axes are set with the noise on), and the mean shift itself: rms over the slots of the mean of (noisy v - noise-free v)"""
    v = [RC.proj(ax, *p) for p in rows]; a = [np.array([x[q] for x in v]) for q in range(3)]; n = len(rows)
    sp = [float(np.sqrt(np.mean(np.var(x, axis=0, ddof=1)))) for x in a] if n > 1 else [float("nan")] * 3
    return three([m / s for m, s in zip(m3, sp)]), [x.mean(0) for x in a]


def one_clock(s, clk, D=None):
    D = D or results("tune", s.name); g = "%s_c%.3f" % (s.name, clk); nA, nB = D[g + "_A_nf"], D[g + "_B_nf"]; tune = [(D["%s_A_t1_%d" % (g, k)], D["%s_B_t1_%d" % (g, k)]) for k in range(NT)]
    best, every = RC.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in tune]); mn, j, ax, cnt = best
    z = nB["Z"][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean(); m3 = [ax["m_S"], ax["m_C"], ax["m_O"]]; noisy = [x for pq in tune for x in pq]; y = nB["Y"][j][1:]
    failed = [x["row"]["tag"] for x in noisy + [nA, nB] if x["dead"]]
    v = RC.proj(ax, *RC.ports(nA["Z"], nB["Z"], j)); dec = [np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]]; w0 = [int((d != t).sum()) for d, t in zip(dec, (RC.MNE, RC.M11, RC.MANY))]
    why0 = ["%s wrong without noise (margin %.4f)" % (k, m) for k, m, w in zip(OUT3, m3, w0) if m <= 0 or w]
    if failed:
        why0.append("rows that failed: " + ", ".join(failed))
    lim = lambda u, c, what: ["%s %s above %.3f" % (what, "unknown" if u is None else "%.4f" % u, c)] if u is None or u > c else []
    un, uf, um = largest(noisy), largest([nA, nB]), largest(noisy, "um"); why = why0 + lim(uf, UFREE, "largest fluid speed of the noise-free pair")
    a1, a2 = why0 + lim(un, UCAP, "fluid speed with noise, any node and step,"), why0 + lim(um, UCAP, "fluid speed with noise, 40-fs mean,")
    return dict(clock=clk, read_end=RC.TR[j], size0=float(abs(b0)), size1=float(abs(b1)), angle_deg=float(np.degrees(np.angle(b1 / b0))) if abs(b0) > 0 else None, wave_unequal=float(abs(b1 - b0)), margin=three(m3), F=three(cnt["F"]),
                wrong_tuning=three(cnt["wrong"], int), slots_tuning=cnt["n"], wrong_noise_free=three(w0, int), speed_thermal=num(un), speed_noise_free=num(uf), rows_failed=len(failed), admissible=not why, why_not="; ".join(why),
                speed_thermal_mean_40fs=num(um), speed_noise_free_mean_40fs=num(largest([nA, nB], "um")), other_rules=dict(any_node_and_step=dict(admissible=not a1, why_not="; ".join(a1)), mean_40fs=dict(admissible=not a2, why_not="; ".join(a2))),
                more=dict(j=int(j), axes={k: float(x) for k, x in ax.items()}, spread=three(cnt["spread"]), lowest_right=three(cnt["lowest"]), min_F=float(mn), min_F_of_the_five_read_ends=[num(x[0]) for x in every], lowest_density=min([x["h"] for x in noisy + [nA, nB] if not x["dead"]] or [0.0]), failed=failed,
                          wave_unequal_with_part_VI_read=float(abs(y[RC.b == 1].mean() - y[RC.b == 0].mean())), sizes_with_part_VI_read=[float(abs(y[RC.b == b].mean())) for b in (0, 1)]))


def pick(q, ok):
    good = [x for x in q if ok(x)]; best = max(good or q, key=lambda x: x["more"]["min_F"]); note = [] if good else ["none admissible, best one anyway"]
    if len(q) > 1 and best["clock"] == max(x["clock"] for x in q):
        note.append("at the end of the list")
    return best["clock"], "; ".join(note)


def choose():
    out = []
    for s in SETS:
        if not results("tune", s.name):
            continue
        q = [one_clock(s, c) for c in s.clocks]; ca, na = pick(q, lambda x: x["admissible"]); o = {k: dict(zip(("clock", "note"), pick(q, lambda x: x["other_rules"][k]["admissible"]))) for k in ("any_node_and_step", "mean_40fs")}
        out.append(dict(name=s.name, geometry=s.geometry, design=s.design, contact=s.contact, R_ohm_um=s.R, form=s.form, noise="thermal, section 4 of the plan", W_um=W1, source_end=None if s.geometry == "mirror" else "pressure kept" if s.pressure else "density kept",
                        clocks=q, chosen_clock=ca, chosen_note=na, clocks_other_rules=o))
    return out


def count(c, D, mark, scale, n, b=None, nf=None):
    clk = c["chosen_clock"]; b = b or [x for x in c["clocks"] if x["clock"] == clk][0]; g = "%s_c%.3f" % (c["name"], clk); T = nf or results("tune", c["name"]); j = b["more"]["j"]; ax = b["more"]["axes"]
    q = [(D["%s_A_%s%g_%d" % (g, mark, scale, k)], D["%s_B_%s%g_%d" % (g, mark, scale, k)]) for k in range(n)]; every = [y for p in q for y in p]; pr = [RC.ports(p["Z"], r["Z"], j) for p, r in q]; p0 = RC.ports(T[g + "_A_nf"]["Z"], T[g + "_B_nf"]["Z"], j)
    whole = [k for k, p in enumerate(q) if not any(y["dead"] for y in p)]; w = RC.count(ax, p0, [pr[k] for k in whole], names=whole) if 0 < len(whole) < n else None          # the pairs without a failed row
    end = lambda s: M.TSET + s * M.SLOT + RC.TR[j]; lost = sum(any(y["dead"] and (y["dead_t"] is None or end(s) > y["dead_t"]) for y in p) for p in q for s in range(1, NS))          # counted slots whose read ends after the failure of one of the two rows
    x = RC.count(ax, p0, pr, names=list(range(n))); fm, mean = about_mean(ax, pr, [ax["m_S"], ax["m_C"], ax["m_O"]]); v0 = RC.proj(ax, *p0)
    return dict(noise_scale=scale, W_um=W1 / scale ** 2, pairs=n, slots=x["n"], wrong=three(x["wrong"], int), lowest_right=three(x["lowest"]), F=three(x["F"]), speed=num(largest(every)), rows_failed=sum(y["dead"] for y in every),
                speed_mean_40fs=num(largest(every, "um")), F_about_the_mean_of_the_noisy_rows=fm, mean_shift=three([float(np.sqrt(np.mean((m - v) ** 2))) for m, v in zip(mean, v0)]),
                more=dict(spread=three(x["spread"]), wrong_slots=x["wrong_slots"], lowest_density=min([y["h"] for y in every if not y["dead"]], default=None), failed=[y["row"]["tag"] for y in every if y["dead"]], failed_at=[y["dead_t"] for y in every if y["dead"]], slots_lost=lost,
                          without_the_failed_pairs=None if w is None else dict(pairs=len(whole), slots=w["n"], wrong=three(w["wrong"], int), F=three(w["F"]), lowest_right=three(w["lowest"]))))


def tested(c, kind):
    D = results(kind, c["name"]); mark = PRE[kind]; levels = NTEST if kind == "test" else NHALF
    return [count(c, D, mark, n, k) for n, k in levels.items() if "%s_c%.3f_A_%s%g_0" % (c["name"], c["chosen_clock"], mark, n) in D]


def grid(c):
    """the whole procedure (axes, thresholds, read end from the noise-free pair and the 8 tuning pairs, then 64 pairs) with other cells or time steps: GRID"""
    out = {}
    for kind in GRID:
        D = results(kind, c["name"])
        if D:
            b = one_clock(BY[c["name"]], c["chosen_clock"], D); b.update(cells=GRID[kind][0] * BY[c["name"]].geo().N, steps_per_half_period=400 * GRID[kind][1], noise_of_the_rows=LABEL[kind])
            t = count(c, D, "n", 1.0, NTEST[1.0], b=b, nf=D); out[kind] = dict(tuning=b, test=t)
            if kind != "own":                                                          # slot by slot against the rows with the same noise: the main rows; for "fine" the rows "own"
                A, B = (results("own", c["name"]),) * 2 if kind == "fine" else (results("test", c["name"]), results("tune", c["name"]))
                if not A:
                    continue
                j = b["more"]["j"]; d = [D[k]["Z"][j, 1:] - (A.get(k) or B.get(k))["Z"][j, 1:] for k in D if D[k]["row"]["noise_scale"] > 0]; d0 = [D[k]["Z"][j, 1:] - B[k]["Z"][j, 1:] for k in D if D[k]["row"]["noise_scale"] == 0]
                out[kind]["slot_by_slot"] = dict(rms_per_quadrature=float(np.sqrt(np.mean(np.abs(np.array(d)) ** 2) / 2)), without_noise=float(np.sqrt(np.mean(np.abs(np.array(d0)) ** 2) / 2)))
    return out


def others(c):
    """extra: test rows at the other admissible clocks, read with the axes, thresholds and read end of their own tuning rows"""
    D = results("more", c["name"]); out = []
    for x in c["clocks"]:
        if "%s_c%.3f_A_n1_0" % (c["name"], x["clock"]) in D:
            out.append(dict(clock=x["clock"], test=[count(dict(c, chosen_clock=x["clock"]), D, "n", n, k) for n, k in NTEST.items()]))
    return out


def works(c, t):
    b = [x for x in c["clocks"] if x["clock"] == c["chosen_clock"]][0]
    return None if not t else bool(not sum(b["wrong_noise_free"].values()) and min(b["margin"].values()) > 0 and not sum(t[0]["wrong"].values()) and not t[0]["rows_failed"])


def result():
    ch = load(HERE, "choice2.json")["sets"]; again = json.loads(json.dumps(choose())); have = {c["name"] for c in ch}
    assert ch == [c for c in again if c["name"] in have], "the tuning rows give another choice than choice2.json"
    main, extra = [], []
    for c in ch:
        t = tested(c, "test") + tested(c, "half"); s = BY[c["name"]]
        if s.name.startswith("MC"):                                                    # lane C's designs: the whole design in extra keys
            c = dict(c, design_details=dict(lengths_nm=list(s.lengths), cells=s.geo().N, g_c=s.gc, l_c_nm=s.lc, levels=dict(bit0=s.lv[0], bit1=s.lv[1]), clock_electrodes=s.fast))
        c = dict(c, test=t, works=works(c, t), checks_with_other_cells_and_steps=grid(c), other_admissible_clocks=others(c)); (extra if BY[c["name"]].pressure else main).append(c)
    return dict(code="first", made_by="driver", version="second version (second sitting): read of the plan's added part A, rule 9 as in part B", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=main, extra_sets_pressure_kept=extra)


# ------------------------------------------------------------------ tables
t3 = lambda d, f="%.2f", sep=" / ": sep.join("-" if d[k] is None else f % d[k] for k in OUT3)
title = lambda c: "%s (%s, %s, form %s%s)" % (c["name"], c["geometry"], "contact " + c["contact"] if c["contact"] else "R = %g ohm um" % (c["R_ohm_um"] or 0), c["form"], ", " + c["source_end"] if c["source_end"] else "")
val = lambda v, f="%.4f": "-" if v is None else f % v


def table_tuning(c):
    print("\n%s: tuning rows, %d counted slots per clock\n| clock | read end | sizes bit 0, bit 1 | angle | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong | largest speed of the noise-free pair | largest speed with noise, any node and step | with noise, 40-fs mean | lowest density | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|" % (title(c), c["clocks"][0]["slots_tuning"]))
    for x in c["clocks"]:
        print("| %.3f%s | %.3f | %.4f, %.4f | %.1f | %.4f | %s | %s | %s | %s | %s | %s | %.3f | %s |" % (x["clock"], " *" if x["clock"] == c["chosen_clock"] else "", x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"],
              t3(x["margin"], "%.4f"), t3(x["F"]), t3(x["wrong_tuning"], "%d", "/"), val(x["speed_noise_free"]), val(x["speed_thermal"]), val(x["speed_thermal_mean_40fs"]), x["more"]["lowest_density"], "yes" if x["admissible"] else "no: " + x["why_not"]))
    o = c["clocks_other_rules"]
    print("chosen (*): %.3f%s.   With the limit 0.386 on the speed with noise: any node and step %.3f%s; 40-fs mean %.3f%s" % (c["chosen_clock"], " (%s)" % c["chosen_note"] if c["chosen_note"] else "", o["any_node_and_step"]["clock"], " (%s)" % o["any_node_and_step"]["note"] if o["any_node_and_step"]["note"] else "", o["mean_40fs"]["clock"], " (%s)" % o["mean_40fs"]["note"] if o["mean_40fs"]["note"] else ""))


def ALL_FAILED(sets):
    """beginnings of the tags of the test rows of which every one failed (listed as a group)"""
    return ["%s_c%.3f" % (c["name"], c["chosen_clock"]) for c in sets for x in c["test"] if x["rows_failed"] == 2 * x["pairs"]]


def table_tests(sets):
    print("\ntest rows; axes, thresholds and read end frozen from the tuning rows\n| set | clock | noise scale | slots | wrong SUM / CARRY / OR | lowest right | F | F about the mean of the noisy rows | mean shift | largest speed, any node and step | 40-fs mean | lowest density (rows that did not fail) | rows that failed (slots lost) | without the pairs with a failed row: slots, wrong, F |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in sets:
        for x in c["test"]:
            print("| %s | %.3f | %g | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (c["name"], c["chosen_clock"], x["noise_scale"], x["slots"], t3(x["wrong"], "%d"), t3(x["lowest_right"], "%.3f"), t3(x["F"]), t3(x["F_about_the_mean_of_the_noisy_rows"]), t3(x["mean_shift"], "%.4f"), val(x["speed"]), val(x["speed_mean_40fs"]), val(x["more"]["lowest_density"], "%.3f"), "%d (%d)" % (x["rows_failed"], x["more"]["slots_lost"]) if x["rows_failed"] else "0", (lambda v: "" if not v else "%d, %s, %s" % (v["slots"], t3(v["wrong"], "%d"), t3(v["F"])))(x["more"]["without_the_failed_pairs"])))
    bad = [(k, a) for c in sets for x in c["test"] for k, a in zip(x["more"]["failed"], x["more"]["failed_at"])]
    where = lambda a: "before slot 0" if a < M.TSET else "slot %d" % int((a - M.TSET) // M.SLOT)
    if bad:
        few = [(k, a) for k, a in bad if not any(k.startswith(p) for p in ALL_FAILED(sets))]
        print("\nrows that failed (the density of a node reached zero), all listed: " + "; ".join("%s in %s" % (k, where(a)) for k, a in few))
        for p in ALL_FAILED(sets):
            v = [where(a) for k, a in bad if k.startswith(p)]; print("\n%s ...: all %d rows failed (arm A and B, pairs 0 to 63); " % (p, len(v)) + ", ".join("%d %s" % (v.count(x), ("in " if x != "before slot 0" else "") + x) for x in sorted(set(v), key=lambda x: (x != "before slot 0", int(x.split()[-1])))))


def table_more(sets):
    print("\nextra: test rows at the other admissible clocks (axes, thresholds and read end from their own tuning rows)\n| set | clock | noise scale | slots | wrong SUM / CARRY / OR | F | largest speed, any node and step | lowest density (rows that did not fail) | rows that failed (slots lost) |\n|---|---|---|---|---|---|---|---|---|")
    for c in sets:
        for o in c["other_admissible_clocks"]:
            for x in o["test"]:
                print("| %s | %.3f | %g | %d | %s | %s | %s | %s | %d (%d) |" % (c["name"], o["clock"], x["noise_scale"], x["slots"], t3(x["wrong"], "%d"), t3(x["F"]), val(x["speed"]), val(x["more"]["lowest_density"], "%.3f"), x["rows_failed"], x["more"]["slots_lost"]))


def table_grid(sets):
    print("\nchecks at the chosen clock, noise scale 1: the whole procedure with other cells and time steps\n| set | clock | cells, noise, time step | read end | wave for unequal bits | F, 64 pairs | F about the mean | mean shift | wrong | largest speed: noise-free pair, with noise, 40-fs mean | rows that failed | slot by slot against the rows with the same noise (noise-free pair) |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in sets:
        b = [x for x in c["clocks"] if x["clock"] == c["chosen_clock"]][0]
        for lab, b_, t, s in [("%d" % BY[c["name"]].geo().N, b, c["test"][0] if c["test"] else None, None)] + [("%d, %s" % (x["tuning"]["cells"], LABEL[k]), x["tuning"], x["test"], x.get("slot_by_slot")) for k, x in c["checks_with_other_cells_and_steps"].items()]:
            if t:
                print("| %s | %.3f | %s | %.3f | %.4f | %s | %s | %s | %s | %.4f, %.4f, %.4f | %d | %s |" % (c["name"], c["chosen_clock"], lab, b_["read_end"], b_["wave_unequal"], t3(t["F"]), t3(t["F_about_the_mean_of_the_noisy_rows"]), t3(t["mean_shift"], "%.4f"), t3(t["wrong"], "%d", "/"), b_["speed_noise_free"], t["speed"], t["speed_mean_40fs"], t["rows_failed"],
                      "-" if not s else "%.4f (%.4f)" % (s["rms_per_quadrature"], s["without_noise"])))


def write(name, obj):
    json.dump(obj, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1, allow_nan=False)


def read_difference(sets):
    """largest difference between the read of part A and Part VI's y over the noise-free rows, and what is left when the clock's swing at the wall is taken off (cell2.expected_difference)"""
    print("\nread of part A against Part VI's y, noise-free pairs\n| set | clock | largest difference | the clock's swing at the wall gives | what is left | wave for unequal bits, part A / Part VI |\n|---|---|---|---|---|---|")
    for c in sets:
        s = BY[c["name"]]; T = results("tune", c["name"])
        for x in c["clocks"]:
            g = "%s_c%.3f" % (c["name"], x["clock"]); e = [T[g + "_%s_nf" % a] for a in "AB"]; j = M2.Job(s.geo(), [s.row("tune", x["clock"], a, 0.0, 0) for a in "AB"]); add = M2.expected_difference(j)
            d = np.array([v["Z"] - v["Y"] for v in e])
            print("| %s | %.3f | %.5f | %.5f | %.5f | %.4f / %.4f |" % (c["name"], x["clock"], np.abs(d).max(), np.abs(add).max(), np.abs(d - add).max(), x["wave_unequal"], x["more"]["wave_unequal_with_part_VI_read"]))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "run":
        run(sys.argv[2], sys.argv[3:] or [s.name for s in SETS])
    elif what == "choose":
        new = json.loads(json.dumps(choose())); f = os.path.join(HERE, "choice2.json"); old = load(f)["sets"] if os.path.exists(f) else []
        assert all(o in new for o in old), "choice2.json is there with another choice"
        write("choice2.json", dict(what="tuning rows of the second version read by Part VI's Appendix C with the read of part A; clocks chosen by rule 9 as part B states it; axes, thresholds and read ends frozen for the test rows", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=new))
        for c in new:
            table_tuning(c)
        read_difference(new)
    elif what == "result":
        r = result(); write("result2_first.json", r); al = r["sets"] + r["extra_sets_pressure_kept"]
        for c in al:
            table_tuning(c)
        table_tests(al); table_more(al); table_grid(al); read_difference(al); print("\nworks:", {c["name"]: c["works"] for c in al})
    elif what == "seeds":
        n = check_new([]); print("rows with noise in %d files (without the grid check \"same\"): %d, all seeds different" % (len(files()), n))
    else:
        sys.exit(__doc__)
