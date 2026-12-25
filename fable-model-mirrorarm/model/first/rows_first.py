# -*- coding: utf-8 -*-
"""Stage 3 of the plan: rows with thermal noise, Part VI's first code.  Read rules: Part VI, Appendix C, with the functions of the package's recount\\recount.py.
The sets, clocks, levels, widths and numbers of pairs come from common\\plan_values.json.

usage   (run ... only through common\\with_gpu.py)
  rows_first.py run tune  [set ...]      tuning rows: per clock one noise-free pair and 8 pairs with thermal noise
  rows_first.py choose                   reads the tuning rows, chooses the clocks by rule 9, writes choice.json (axes, thresholds, read ends, clocks frozen)
  rows_first.py run test  [set ...]      test rows at the chosen clocks: 64 pairs at noise scale 1 and 64 at scale 2
  rows_first.py run half  [set ...]      step 4b: 64 pairs at noise scale 0.5 for the sets whose thermal test rows show a wrong output
  rows_first.py result                   reads all rows again, writes result_first.json, prints the tables
  rows_first.py seeds                    lists the seeds of all rows that exist and checks that all are different

Names ending in "p" (QB0p, QB150p, QV150p): the same quarter-cell sets with the other form of the source end (pressure kept while fluid flows out); extra, not in the plan.

Two readings of the speed in rule 9: (a) the largest |q/h| at any node and any step, as Part VI's code takes it: this one decides; (b) the largest mean over 32 steps (40 fs) at any node.
If (b) gives another clock, the test rows are run at that clock too and stand under "second_reading_of_rule_9".

Seeds: 700,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair     (notes.md)
  set  QB0 0, QB150 1, QV150 2, M50 3, M220 4, MC1 5, MC2 6;   kind  0 tuning, 1 test, 2 step 4b, and + 3 for the sets with "p";   clock  place in the set's list;
  scale  0 for n = 1, 1 for n = 2, 2 for n = 0.5;   arm  A 0, B 1;   pair 0 ... 63"""
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np

import cellmodel as M

HERE = M.HERE; ROWS = os.path.join(HERE, "rows"); COMMON = os.path.join(HERE, "..", "common")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
V = load(COMMON, "plan_values.json")
B0, B1 = V["bit_levels"]["bit0"], V["bit_levels"]["bit1"]
CON = {k: (v["g_c"], float(v["l_c_nm"])) for k, v in V["contact_mirror"]["variants"].items()}
UCAP, W1 = V["model"]["speed_limit_rule_9"], V["widths_um"]["thermal"]
NT, NTEST, NHALF = V["rows"]["tuning_pairs_with_noise"], {float(k): n for k, n in V["rows"]["test_pairs"].items()}, {float(k): n for k, n in V["rows"]["step_4b_pairs"].items()}
NS = V["rows"]["slots"]
spec = importlib.util.spec_from_file_location("recount", os.path.join(M.PACK, "recount", "recount.py")); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
BITS = dict(A=[int(x) for x in RC.A_BITS], B=[int(x) for x in RC.B_BITS])
OUT3 = ("SUM", "CARRY", "OR"); ORDER = ["QB0", "QB150", "QV150", "M50", "M220", "MC1", "MC2"]; SCALE = {1.0: 0, 2.0: 1, 0.5: 2}; KIND = dict(tune=0, test=1, half=2)


class Set:
    def __init__(self, s, pressure=False):
        self.name, self.geometry, self.form, self.clocks = s["name"] + ("p" if pressure else ""), s["geometry"], s["form"], [float(c) for c in s["clocks"]]
        self.design, self.contact, self.R = s.get("design"), s.get("contact"), s.get("R_ohm_um"); self.pressure = pressure; self.index = ORDER.index(s["name"])
        self.lengths = tuple(s.get("lengths_nm", (M.S_NM, M.GAP_NM, M.S_NM)))
        if self.geometry == "mirror":
            self.gc, self.lc = s.get("g_c"), s.get("l_c_nm")
            if self.gc is None:
                self.gc, self.lc = CON[self.contact]
            self.fast = s.get("fast", {"TL": -1.0, "TR": 1.0})                       # signed amplitude per electrode, in units of the clock
            self.lv = s.get("levels", ({"Si": B0}, {"Si": B1}))
        else:
            self.gc = self.lc = 0.0; self.fast = {"T": 1.0}; self.lv = ({"S1": B0}, {"S1": B1})

    def row(self, kind, clk, arm, scale, pair):
        seed = 0
        if scale > 0:
            seed = 700000000 + 10000000 * self.index + 1000000 * (KIND[kind] + 3 * self.pressure) + 10000 * self.clocks.index(clk) + 1000 * SCALE[scale] + 500 * "AB".index(arm) + pair
        mark = "nf" if scale == 0 else "%s%g_%d" % ({"tune": "t", "test": "n", "half": "h"}[kind], scale, pair)
        return dict(tag="%s_c%.3f_%s_%s" % (self.name, clk, arm, mark), set=self.name, kind=kind, clock=clk, arm=arm, pair=pair, noise_scale=scale, W_um=W1, W_um_equivalent=W1 / scale ** 2 if scale else None, seed=seed,
                    form=self.form, fast={e: a * clk for e, a in self.fast.items()}, lv0=dict(self.lv[0]), lv1=dict(self.lv[1]), bits=BITS[arm], R=float(self.R or 0.0),
                    end="pressure" if self.pressure else "density", gc=float(self.gc), lc=float(self.lc), noise=scale, W=W1)

    def rows(self, kind, clocks=None):
        out = []
        for clk in clocks or self.clocks:
            if kind == "tune":
                out += [self.row(kind, clk, a, 0.0, 0) for a in "AB"] + [self.row(kind, clk, a, 1.0, k) for a in "AB" for k in range(NT)]
            else:
                out += [self.row(kind, clk, a, n, k) for n, np_ in (NTEST if kind == "test" else NHALF).items() for a in "AB" for k in range(np_)]
        return out


def all_sets():
    s = [Set(x) for x in V["sets_with_noise"]] + [Set(x, True) for x in V["sets_with_noise"] if x["geometry"] == "quarter"]
    f = os.path.join(HERE, "designs_lane_C.json")                                     # written by hand from mirror\design_choice.json, if that says READY
    if os.path.exists(f):
        s += [Set(x) for x in load(f)["sets"]]
    return s


SETS = all_sets(); BY = {s.name: s for s in SETS}


# ------------------------------------------------------------------ running
def run(kind, names):
    import card
    os.makedirs(ROWS, exist_ok=True); t0 = time.time(); n = 0
    ch = None if kind == "tune" else {c["name"]: c for c in load(HERE, "choice.json")["sets"]}
    for name in names:
        s = BY[name]; f = os.path.join(ROWS, "%s_%s.json" % (kind, name))
        clocks = s.clocks if kind == "tune" else clocks_of(ch[name])
        if kind == "half":
            clocks = [c for c in clocks if sum(tested(ch[name], "test", c)[0]["wrong"].values())]
            if not clocks:
                print(name, "no wrong output at noise scale 1: no step 4b"); continue
        rows = s.rows(kind, clocks); check_new(rows, f)
        if os.path.exists(f):
            old = load(f)["job"]["rows"]
            print(name, kind, "is there already, same rows:", old == json.loads(json.dumps(rows))); continue
        g = M.Geo(s.geometry, s.lengths); job = M.Job(g, rows, nslots=NS); r = card.run(job); n += len(rows)
        fin = lambda a: [None if not math.isfinite(x) else float(x) for x in np.asarray(a, float).ravel()]

        def arr(a):
            a = np.asarray(a, float)
            return [arr(x) for x in a] if a.ndim > 1 else fin(a)
        d = dict(job=dict(code="first", program="cellmodel.py + card.py", geometry=s.geometry, lengths_nm=list(s.lengths), cells=g.N, dx=g.dx, steps_per_period=job.npp, dt=job.dt, Tset=job.Tset, slots=NS, slot=M.SLOT, read_ends=M.TR5, hold_steps=job.hold,
                          mean_speed_steps=job.nmean, end_nodes=job.wall, rows=rows), Zre=arr(r["Z"].real), Zim=arr(r["Z"].imag))
        if g.mirror:
            d.update(Zright_re=arr(r["Zr"].real), Zright_im=arr(r["Zr"].imag), Zleft_re=arr(r["Zl"].real), Zleft_im=arr(r["Zl"].imag))
        d.update(umax=fin(r["umax"]), umean=fin(r["umean"]), hmin=fin(r["hmin"]), dead=[bool(x) for x in r["dead"]], dead_t=fin(r["dead_t"]), seconds=r["seconds"], time=time.strftime("%Y-%m-%d %H:%M:%S"))
        json.dump(d, open(f + ".part", "w", encoding="utf-8"), allow_nan=False); os.replace(f + ".part", f)
        print("%s %s: %d rows, clocks %s, %.1f s on the card, failed rows %d" % (name, kind, len(rows), clocks, r["seconds"], int(r["dead"].sum())), flush=True)
    print("%s: %d rows in %.0f s" % (kind, n, time.time() - t0))


def files():
    return [os.path.join(ROWS, f) for f in sorted(os.listdir(ROWS)) if f.endswith(".json")] if os.path.isdir(ROWS) else []


def check_new(rows, but=None):
    """all noisy rows of all files (except the file `but`) and these new ones have different seeds, all above 700,000,000 (earlier work: up to 100,071,563) and none of the tests' (790,000,000 and more)"""
    old = [r["seed"] for f in files() if f != but for r in load(f)["job"]["rows"] if r["noise_scale"] > 0]; new = [r["seed"] for r in rows if r["noise_scale"] > 0]
    assert len(set(old + new)) == len(old) + len(new) and min(new + [700000000]) >= 700000000 and max(new + [0]) < 790000000, "seeds are not all different"
    return len(old) + len(new)


# ------------------------------------------------------------------ reading
_cache = {}


def results(kind, name):
    f = os.path.join(ROWS, "%s_%s.json" % (kind, name))
    if f not in _cache:
        D = {}
        if os.path.exists(f):
            d = load(f); Z = np.array(d["Zre"], float) + 1j * np.array(d["Zim"], float)
            for k, r in enumerate(d["job"]["rows"]):
                bad = bool(d["dead"][k]) or not np.isfinite(Z[k]).all()                # a row that failed: its phasors are read as zero, and it is reported as failed
                D[r["tag"]] = dict(Z=np.nan_to_num(Z[k]), u=d["umax"][k], um=d["umean"][k], h=d["hmin"][k], dead=bad, row=r)
        _cache[f] = D
    return _cache[f]


num = lambda x: None if x is None or not math.isfinite(float(x)) else float(x)
three = lambda v, f=num: {k: f(x) for k, x in zip(OUT3, v)}


def largest(rows, key="u"):
    u = [x[key] for x in rows if not x["dead"]]
    return max(u) if u else None


def one_clock(s, clk):
    D = results("tune", s.name); g = "%s_c%.3f" % (s.name, clk); nA, nB = D[g + "_A_nf"], D[g + "_B_nf"]; tune = [(D["%s_A_t1_%d" % (g, k)], D["%s_B_t1_%d" % (g, k)]) for k in range(NT)]
    best, every = RC.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in tune]); mn, j, ax, cnt = best
    z = nB["Z"][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean(); m3 = [ax["m_S"], ax["m_C"], ax["m_O"]]; noisy = [x for pq in tune for x in pq]
    failed = [x["row"]["tag"] for x in noisy + [nA, nB] if x["dead"]]
    v = RC.proj(ax, *RC.ports(nA["Z"], nB["Z"], j)); dec = [np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]]; w0 = [int((d != t).sum()) for d, t in zip(dec, (RC.MNE, RC.M11, RC.MANY))]
    why0 = ["%s wrong without noise (margin %.4f)" % (k, m) for k, m, w in zip(OUT3, m3, w0) if m <= 0 or w]
    if failed:
        why0.append("rows that failed: " + ", ".join(failed))

    def why(u):
        return why0 + (["fluid speed %s above %.3f" % ("unknown" if u is None else "%.4f" % u, UCAP)] if u is None or u > UCAP else [])
    ua, ub = largest(noisy), largest(noisy, "um")
    return dict(clock=clk, read_end=RC.TR[j], size0=float(abs(b0)), size1=float(abs(b1)), angle_deg=float(np.degrees(np.angle(b1 / b0))) if abs(b0) > 0 else None, wave_unequal=float(abs(b1 - b0)), margin=three(m3), F=three(cnt["F"]),
                wrong_tuning=three(cnt["wrong"], int), slots_tuning=cnt["n"], wrong_noise_free=three(w0, int), speed_thermal=num(ua), speed_noise_free=num(largest([nA, nB])), rows_failed=len(failed), admissible=not why(ua), why_not="; ".join(why(ua)),
                speed_mean_32_steps=dict(thermal=num(ub), noise_free=num(largest([nA, nB], "um")), admissible=not why(ub), why_not="; ".join(why(ub))),
                more=dict(j=int(j), axes={k: float(x) for k, x in ax.items()}, spread=three(cnt["spread"]), lowest_right=three(cnt["lowest"]), min_F=float(mn), min_F_of_the_five_read_ends=[num(x[0]) for x in every], lowest_density=min(x["h"] for x in noisy + [nA, nB]), failed=failed))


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
        q = [one_clock(s, c) for c in s.clocks]; ca, na = pick(q, lambda x: x["admissible"]); cb, nb = pick(q, lambda x: x["speed_mean_32_steps"]["admissible"])
        out.append(dict(name=s.name, geometry=s.geometry, design=s.design, contact=s.contact, R_ohm_um=s.R, form=s.form, noise="thermal, section 4 of the plan", W_um=W1, source_end=None if s.geometry == "mirror" else "pressure kept" if s.pressure else "density kept",
                        clocks=q, chosen_clock=ca, chosen_note=na, chosen_clock_mean_speed=cb, chosen_note_mean_speed=nb))
    return out


clocks_of = lambda c: sorted({c["chosen_clock"], c["chosen_clock_mean_speed"]})


def count(c, clk, D, mark, scale, n):
    b = [x for x in c["clocks"] if x["clock"] == clk][0]; g = "%s_c%.3f" % (c["name"], clk); T = results("tune", c["name"]); j = b["more"]["j"]
    q = [(D["%s_A_%s%g_%d" % (g, mark, scale, k)], D["%s_B_%s%g_%d" % (g, mark, scale, k)]) for k in range(n)]; every = [y for p in q for y in p]
    x = RC.count(b["more"]["axes"], RC.ports(T[g + "_A_nf"]["Z"], T[g + "_B_nf"]["Z"], j), [RC.ports(p["Z"], r["Z"], j) for p, r in q], names=list(range(n)))
    return dict(noise_scale=scale, W_um=W1 / scale ** 2, pairs=n, slots=x["n"], wrong=three(x["wrong"], int), lowest_right=three(x["lowest"]), F=three(x["F"]), speed=num(largest(every)), rows_failed=sum(y["dead"] for y in every),
                speed_mean_32_steps=num(largest(every, "um")), more=dict(spread=three(x["spread"]), wrong_slots=x["wrong_slots"], lowest_density=min(y["h"] for y in every), failed=[y["row"]["tag"] for y in every if y["dead"]]))


def tested(c, kind, clk):
    D = results(kind, c["name"]); mark = "n" if kind == "test" else "h"; levels = NTEST if kind == "test" else NHALF
    return [count(c, clk, D, mark, n, k) for n, k in levels.items() if "%s_c%.3f_A_%s%g_0" % (c["name"], clk, mark, n) in D]


def works(c, clk, t):
    b = [x for x in c["clocks"] if x["clock"] == clk][0]
    return None if not t else bool(not sum(b["wrong_noise_free"].values()) and min(b["margin"].values()) > 0 and not sum(t[0]["wrong"].values()) and not t[0]["rows_failed"])


def result():
    ch = load(HERE, "choice.json")["sets"]; again = json.loads(json.dumps(choose())); have = {c["name"] for c in ch}
    assert ch == [c for c in again if c["name"] in have], "the tuning rows give another choice than choice.json"
    main, extra = [], []
    for c in ch:
        t = tested(c, "test", c["chosen_clock"]) + tested(c, "half", c["chosen_clock"]); c = dict(c, test=t, works=works(c, c["chosen_clock"], t))
        c["second_reading_of_rule_9"] = dict(speed="largest mean of the speed over 32 steps (40 fs) at a node", chosen_clock=c["chosen_clock_mean_speed"], chosen_note=c["chosen_note_mean_speed"])
        if c["chosen_clock_mean_speed"] != c["chosen_clock"]:
            u = tested(c, "test", c["chosen_clock_mean_speed"]) + tested(c, "half", c["chosen_clock_mean_speed"]); c["second_reading_of_rule_9"].update(test=u, works=works(c, c["chosen_clock_mean_speed"], u))
        (extra if BY[c["name"]].pressure else main).append(c)
    return dict(code="first", made_by="driver", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=main, extra_sets_pressure_kept=extra)


# ------------------------------------------------------------------ tables
t3 = lambda d, f="%.2f", sep=" / ": sep.join("-" if d[k] is None else f % d[k] for k in OUT3)
title = lambda c: "%s (%s, %s, form %s%s)" % (c["name"], c["geometry"], "contact " + c["contact"] if c["contact"] else "R = %g ohm um" % c["R_ohm_um"], c["form"], ", " + c["source_end"] if c["source_end"] else "")


def table_tuning(c):
    print("\n%s: tuning rows, %d counted slots per clock\n| clock | read end | sizes bit 0, bit 1 | angle | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong | largest fluid speed, thermal (noise-free) | mean over 32 steps, thermal (noise-free) | lowest density | admissible | by the mean speed |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|" % (title(c), c["clocks"][0]["slots_tuning"]))
    for x in c["clocks"]:
        b = x["speed_mean_32_steps"]; f = lambda v: "-" if v is None else "%.4f" % v
        print("| %.3f%s%s | %.3f | %.4f, %.4f | %.1f | %.4f | %s | %s | %s | %s (%s) | %s (%s) | %.3f | %s | %s |" % (x["clock"], " *" if x["clock"] == c["chosen_clock"] else "", " +" if x["clock"] == c["chosen_clock_mean_speed"] else "", x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"],
              t3(x["margin"], "%.4f"), t3(x["F"]), t3(x["wrong_tuning"], "%d", "/"), f(x["speed_thermal"]), f(x["speed_noise_free"]), f(b["thermal"]), f(b["noise_free"]), x["more"]["lowest_density"], "yes" if x["admissible"] else "no: " + x["why_not"], "yes" if b["admissible"] else "no: " + b["why_not"]))
    print("chosen (*): %.3f%s;   by the mean speed (+): %.3f%s" % (c["chosen_clock"], " (%s)" % c["chosen_note"] if c["chosen_note"] else "", c["chosen_clock_mean_speed"], " (%s)" % c["chosen_note_mean_speed"] if c["chosen_note_mean_speed"] else ""))


def table_tests(sets):
    print("\ntest rows, axes, thresholds and read end frozen from the tuning rows\n| set | clock | noise scale | slots | wrong SUM / CARRY / OR | lowest right | F | largest fluid speed | mean over 32 steps | lowest density | rows that failed |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for c in sets:
        for clk, T in [(c["chosen_clock"], c["test"])] + ([(c["chosen_clock_mean_speed"], c["second_reading_of_rule_9"]["test"])] if "test" in c["second_reading_of_rule_9"] else []):
            for x in T:
                print("| %s | %.3f | %g | %d | %s | %s | %s | %.4f | %.4f | %.3f | %d |" % (c["name"], clk, x["noise_scale"], x["slots"], t3(x["wrong"], "%d"), t3(x["lowest_right"], "%.3f"), t3(x["F"]), x["speed"] or float("nan"), x["speed_mean_32_steps"] or float("nan"), x["more"]["lowest_density"], x["rows_failed"]))


def write(name, obj):
    json.dump(obj, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1, allow_nan=False)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "run":
        run(sys.argv[2], sys.argv[3:] or [s.name for s in SETS])
    elif what == "choose":
        new = json.loads(json.dumps(choose())); f = os.path.join(HERE, "choice.json"); old = load(f)["sets"] if os.path.exists(f) else []
        assert all(o in new for o in old), "choice.json is there with another choice"
        write("choice.json", dict(what="tuning rows read by Part VI's Appendix C, clocks chosen by rule 9 as the plan's section 5 states it; axes, thresholds and read ends frozen for the test rows", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=new))
        for c in new:
            table_tuning(c)
    elif what == "result":
        r = result(); write("result_first.json", r)
        for c in r["sets"] + r["extra_sets_pressure_kept"]:
            table_tuning(c)
        table_tests(r["sets"] + r["extra_sets_pressure_kept"]); print("\nworks:", {c["name"]: c["works"] for c in r["sets"] + r["extra_sets_pressure_kept"]})
        print("works at the clock of the second reading, where it is another one:", {c["name"]: (c["chosen_clock_mean_speed"], c["second_reading_of_rule_9"]["works"]) for c in r["sets"] + r["extra_sets_pressure_kept"] if "works" in c["second_reading_of_rule_9"]})
    elif what == "seeds":
        n = check_new([]); print("rows with noise in %d files: %d, all seeds different" % (len(files()), n))
    else:
        sys.exit(__doc__)
