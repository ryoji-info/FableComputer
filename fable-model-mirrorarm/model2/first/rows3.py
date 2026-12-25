# -*- coding: utf-8 -*-
"""The half-adder sets of the plan's section 3 with the first code (cell3.py, card3.py).  Written 24 December 2026.
Read rules: Part VI, Appendix C, rules 1 to 9, with the functions of the package's recount\\recount.py (axes, scan, proj) and the read of the plan's 1.5; clock rule and lost rows: the plan's 1.6.

usage   (run ... only through common\\with_gpu.py)
  rows3.py run tune  <set> ...        per clock one noise-free pair and 8 pairs with thermal noise           rows\\tune_<set>.json
  rows3.py choose [set ...]           reads the tuning rows; writes choice_<set>.json (axes, thresholds, read end of every clock, own choice, nominal clock) and prints the table
  rows3.py run test  <set> ...        64 pairs at noise scale 1 and 64 at scale 2, at the own choice and at the nominal clock                        rows\\test_<set>_c<clock>.json
  rows3.py run half  <set> ...        64 pairs at scale 0.5 at every tested clock where scale 1 shows a wrong output (step 4b)                       rows\\half_<set>_c<clock>.json
  rows3.py run old   <set> ...        64 pairs at scale 1 at the nominal clock with the noise of round 1 (sigma_n = 0)                              rows\\old_<set>.json
  rows3.py run kap1  <set> ...        noise-free pair and 64 pairs at scale 1 at the nominal clock with kappa = 1                                   rows\\kap1_<set>.json
  rows3.py run fine  <set> ...        test T9: noise-free pair, 8 tuning pairs, 64 pairs on twice the cells, half the time step, at the nominal clock      rows\\fine_<set>.json
  rows3.py run bridge <set> ...       noise-free pair at the nominal clock with one change of the model at a time                                   rows\\bridge_<set>.json
  rows3.py result                     reads all rows again, writes result_first.json, prints the tables
  rows3.py seeds                      all rows with noise have different seeds

Seeds: 3,000,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair
  set: place in the plan's list (M220-M-85 0, MC2-M-85 1, M220-G-85 2, MC2-G-85 3, A85-G-85 4, A40-G-40 5, MC2-G-40 6, A85-G-40 7);  kind: tune 0, test 1, half 2, old 3, kap1 4, fine 5 (its tuning pairs) and 6 (its 64 pairs)
  clock: place in the set's list (a nominal clock that is not in the list comes last);  scale: 0 for 1, 1 for 2, 2 for 0.5;  arm: A 0, B 1;  pair 0 ... 63"""
import json
import math
import os
import sys
import time

import numpy as np

import arms3
import cell3 as M
from arms3 import BITS, RC, V, W1, load

HERE = M.HERE; ROWS = os.path.join(HERE, "rows"); OUT3 = ("SUM", "CARRY", "OR"); NS = 17; NT = 8; NTEST = 64
UCAP, HCAP = V["rules"]["speed_noise_free_at_most"], V["rules"]["density_noise_free_at_least"]
KIND = dict(tune=0, test=1, half=2, old=3, kap1=4, finet=5, fine=6); SCALE = {1.0: 0, 2.0: 1, 0.5: 2}; MARK = dict(tune="t", test="n", half="h", old="r", kap1="k", finet="ft", fine="fn")


class Set:
    def __init__(self, i, d, arms, design):
        self.i, self.name, self.arm, self.law, self.fr = i, d["name"], arms.get(d["arm"]), d["law"], d["friction"]; self.tau, self.ps = M.TAU[self.fr], V["friction_times"][self.fr]["ps"]
        self.bridge = d.get("bridge_to_round_1", False); x = design.get(self.name, {})
        self.clocks = [float(c) for c in (d["clocks"] if isinstance(d["clocks"], list) else x.get("clocks", []))]; self.listed = list(self.clocks)
        self.nominal = float(d["nominal"]) if not isinstance(d["nominal"], str) else x.get("nominal"); self.arm_name = d["arm"]
        if self.nominal is not None and self.clocks and self.nominal not in self.clocks:
            self.clocks.append(self.nominal)

    def row(self, kind, clk, a, scale, k, **kw):
        seed = 0 if scale == 0 else 3000000000 + 10000000 * self.i + 1000000 * KIND[kind] + 10000 * self.clocks.index(clk) + 1000 * SCALE[scale] + 500 * "AB".index(a) + k
        r = self.arm.row(clk, a, tau=self.tau, noise=scale, seed=seed, **kw)
        return dict(r, tag="%s_c%.3f_%s_%s" % (self.name, clk, a, "nf" if scale == 0 else "%s%g_%d" % (MARK[kind], scale, k)), set=self.name, kind=kind, clock=clk, arm=a, pair=k, noise_scale=scale, W_um_equivalent=W1 / scale ** 2 if scale else None)

    def pairs(self, kind, clk, scale, n, **kw):
        return [self.row(kind, clk, a, scale, k, **kw) for a in "AB" for k in range(n)]

    def nf(self, kind, clk, **kw):
        return [self.row(kind, clk, a, 0.0, 0, **kw) for a in "AB"]


def sets():
    """the eight sets; arms, clocks and nominal clocks that the plan leaves to lane C come from design_choice2.json by read_design()"""
    arms, design = dict(arms3.ARMS), {}; f = os.path.join(HERE, "design_taken.json")
    if os.path.exists(f):
        d = load(f); design = d["sets"]; arms.update({k: arms3.Arm(k, v) for k, v in d["arms"].items()})
    return [Set(i, d, arms, design) for i, d in enumerate(V["sets_stage_A"])]


SETS = sets(); BY = {s.name: s for s in SETS}


# ------------------------------------------------------------------ running
def num(a, digits=12):
    a = np.asarray(a, float)
    if a.ndim:
        return [num(x, digits) for x in a]
    return float("%.*g" % (digits, a)) if np.isfinite(a) else None


def store(f, name, job, r, extra=None):
    """row file: job (head with the rows), then per row and key [read end][slot]; after a row is lost its phasors are null"""
    c = job.cell; ends = job.reads.reshape(len(M.TR5), job.nslots); gone = np.array([ends > t if np.isfinite(t) else np.zeros_like(ends, bool) for t in r["dead_t"]])
    z = lambda a: np.where(gone, np.nan, a); keys = dict(Z="Z", Zright="Zr", Zleft="Zl", Y="Y", Z1="Z1")
    d = dict(job=dict(code="first", program="cell3.py + card3.py", set=name, law=job.law, cells=c.N, dx=c.dx, lengths_nm=list(c.lengths), stack_nm=list(c.stack), k_edge_nm=c.edge, steps_per_half_period=job.npp, dt=job.dt, hold_steps=job.hold, Tset=job.Tset, slots=job.nslots, slot=M.SLOT,
                      read_ends=M.TR5, noise_sigma_nm=job.sigma, entering_fluid_at_rest=job.carry, end_nodes=job.wall, rows=job.rows, **(extra or {})))
    for k, s in keys.items():
        a = z(r[s]); d[k + "_re"], d[k + "_im"] = num(a.real), num(a.imag)
    e2 = np.abs(z(r["two"]["E"])[:, 1]); d.update(second_harmonic_even_at_42_864=num(e2), umax=num(r["umax"]), hmin=num(r["hmin"]), lost=[bool(x) for x in r["dead"]], lost_at=num(r["dead_t"]), seconds=r["seconds"], time=time.strftime("%Y-%m-%d %H:%M:%S"))
    os.makedirs(ROWS, exist_ok=True); json.dump(d, open(f + ".part", "w", encoding="utf-8"), allow_nan=False); os.replace(f + ".part", f)
    print("%s: %d rows on %d cells, %.1f s on the card, rows lost %d, %s" % (os.path.basename(f), job.B, c.N, r["seconds"], int(r["dead"].sum()), time.strftime("%H:%M:%S")), flush=True)


def run(kind, names):
    import card3
    for name in names:
        s = BY[name]; F = lambda n: os.path.join(ROWS, n)
        if kind == "tune":
            todo = [(F("tune_%s.json" % name), sum([s.nf("tune", c) + s.pairs("tune", c, 1.0, NT) for c in s.clocks], []), {})]
        elif kind in ("test", "half"):
            open_ = not os.path.exists(os.path.join(HERE, "choice_%s.json" % name)); ch = choose(name) if open_ else choice(name); cl = [ch["chosen_clock"]] if open_ else sorted({ch["chosen_clock"], ch["nominal_clock"]}); todo = []          # without a choice file (nominal clock not known yet): own choice only
            for c in cl:
                if kind == "test":
                    todo.append((F("test_%s_c%.3f.json" % (name, c)), s.pairs("test", c, 1.0, NTEST) + s.pairs("test", c, 2.0, NTEST), {}))
                elif sum(tested(s, c, "test", 1.0)["wrong"].values()):
                    todo.append((F("half_%s_c%.3f.json" % (name, c)), s.pairs("half", c, 0.5, NTEST), {}))
                else:
                    print(name, c, "no wrong output at noise scale 1: no step 4b")
        elif kind == "old":
            todo = [(F("old_%s.json" % name), s.pairs("old", s.nominal, 1.0, NTEST), dict(sigma=0.0))]
        elif kind == "kap1":
            c = choice(name)["nominal_clock"]; todo = [(F("kap1_%s.json" % name), s.nf("kap1", c, kappa=1.0) + s.pairs("kap1", c, 1.0, NTEST, kappa=1.0), {})]
        elif kind == "fine":
            c = choice(name)["nominal_clock"]; todo = [(F("fine_%s.json" % name), s.nf("finet", c) + s.pairs("finet", c, 1.0, NT) + s.pairs("fine", c, 1.0, NTEST), dict(k=2))]
        else:
            sys.exit("unknown kind " + kind)
        for f, rows, kw in todo:
            if os.path.exists(f):
                print(os.path.basename(f), "is there already, same rows:", load(f)["job"]["rows"] == json.loads(json.dumps([dict(M.ROW, **r) for r in rows]))); continue
            check_new(rows); k = kw.pop("k", 1); job = M.Job(s.arm.cell(k), rows, s.law, nslots=NS, npp=400 * k, dec=2 * k, **kw); store(f, name, job, card3.run(job))


def bridge(names):
    """noise-free pair at the nominal clock, one change of the model at a time; written as one file with one block per variant"""
    import card3
    for name in names:
        s = BY[name]; f = os.path.join(ROWS, "bridge_%s.json" % name); out = []
        for lab, edge, carry, kap, law in (("round 1", 0.0, False, 0.0, "M"), ("+ 10-nm edge of K and of the share", 10.0, False, 0.0, "M"), ("+ what leaving and entering fluid carries", 10.0, True, 0.0, "M"), ("+ exchange, kappa 0.45 (the model of round 2, law M)", 10.0, True, 0.45, "M"),
                                           ("kappa 1 in place of 0.45", 10.0, True, 1.0, "M"), ("law G in place of law M, kappa 0.45", 10.0, True, 0.45, "G")):
            job = M.Job(s.arm.cell(edge=edge), s.nf("tune", s.nominal, kappa=kap), law, nslots=NS, carry=carry); r = card3.run(job); z = lambda k: dict(re=num(r[k].real), im=num(r[k].imag))
            out.append(dict(variant=lab, k_edge_nm=edge, entering_fluid_at_rest=carry, kappa=kap, law=law, clock=s.nominal, cells=job.cell.N, rows=[x["tag"] for x in job.rows], Z=z("Z"), Z1=z("Z1"), Y=z("Y"), second_harmonic_even_at_42_864=num(np.abs(r["two"]["E"][:, 1])), umax=num(r["umax"]), hmin=num(r["hmin"]), lost=[bool(x) for x in r["dead"]]))
        json.dump(dict(set=name, read_ends=M.TR5, layout="Z, Z1, Y: [row A, row B][read end][slot]", variants=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(f, "w", encoding="utf-8"), allow_nan=False); print(os.path.basename(f), time.strftime("%H:%M:%S"), flush=True)


def seeds():
    return [r["seed"] for f in sorted(os.listdir(ROWS)) if f.endswith(".json") and not f.startswith("bridge") for r in load(ROWS, f)["job"]["rows"] if r["noise_scale"] > 0] if os.path.isdir(ROWS) else []


def check_new(rows):
    a = seeds(); n = [r["seed"] for r in rows if r["noise_scale"] > 0]; assert len(set(a + n)) == len(a) + len(n) and all(3000000000 <= x < 3080000000 for x in a + n), "seeds are not all different"
    return len(a) + len(n)


# ------------------------------------------------------------------ reading
_cache = {}


def results(name):
    """tag -> row of a file of rows\\ ; ok: slots read before a loss (read end, slot)"""
    f = os.path.join(ROWS, name)
    if f not in _cache:
        D = {}
        if os.path.exists(f):
            d = load(f); nan = lambda a: np.array(a, float); Z, Y = nan(d["Z_re"]) + 1j * nan(d["Z_im"]), nan(d["Y_re"]) + 1j * nan(d["Y_im"])
            for k, r in enumerate(d["job"]["rows"]):
                D[r["tag"]] = dict(Z=Z[k], Y=Y[k], ok=np.isfinite(Z[k]), u=d["umax"][k], h=d["hmin"][k], lost=d["lost"][k], at=d["lost_at"][k], row=r)
        _cache[f] = D
    return _cache[f]


def count(ax, nf, pairs, j):
    """Appendix C's count over the slots that were read (rule 6 to 8), with a mask for lost rows; without a lost row it is recount.count to the last digit (checked)"""
    p0 = RC.ports(nf[0]["Z"], nf[1]["Z"], j); v0 = RC.proj(ax, *p0); m = [ax["m_S"], ax["m_C"], ax["m_O"]]; w = [0, 0, 0]; d = [[], [], []]; low = [np.inf] * 3; n = lost = 0; where = []
    for k, (A, B) in enumerate(pairs):
        ok = (A["ok"][j] & B["ok"][j])[1:]; n += int(ok.sum()); lost += int((~ok).sum()); v = RC.proj(ax, *RC.ports(np.nan_to_num(A["Z"]), np.nan_to_num(B["Z"]), j))
        dec = [np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]]; lev = [np.abs(np.abs(v[0]) - ax["c_S"]) / m[0], np.abs(v[1] - ax["c_C"]) / m[1], np.abs(v[2] - ax["c_O"]) / m[2]]
        for q, tru in enumerate((RC.MNE, RC.M11, RC.MANY)):
            r = dec[q] == tru; w[q] += int((~r & ok).sum()); d[q].append((v[q] - v0[q])[ok])
            if (r & ok).any():
                low[q] = min(low[q], float(lev[q][r & ok].min()))
            where += [[k, int(s) + 1, OUT3[q]] for s in np.nonzero(~r & ok)[0]]
    sp = [float(np.sqrt(np.mean(np.concatenate(x) ** 2))) if n else math.nan for x in d]; out = dict(n=n, lost=lost, wrong=w, spread=sp, lowest=low, F=[a / b for a, b in zip(m, sp)], where=where)
    if not lost and pairs:
        c = RC.count(ax, p0, [RC.ports(A["Z"], B["Z"], j) for A, B in pairs]); assert c["wrong"] == w and np.allclose(c["F"], out["F"], rtol=1e-12) and np.allclose(c["lowest"], low, rtol=1e-12)
    return out


def three(v, f=num):
    return {k: f(x) if f is int or np.isfinite(x) else None for k, x in zip(OUT3, v)}


mx = lambda rows, k, f: num(f([x[k] for x in rows if x[k] is not None])) if rows else None


def one_clock(s, clk, D, marks=("nf", "t1"), n=NT):
    """rules 1 to 9 on the tuning rows of one clock"""
    g = "%s_c%.3f" % (s.name, clk); nf = [D["%s_%s_%s" % (g, a, marks[0])] for a in "AB"]; pairs = [(D["%s_A_%s_%d" % (g, marks[1], k)], D["%s_B_%s_%d" % (g, marks[1], k)]) for k in range(n)]; noisy = [x for p in pairs for x in p]
    best = None
    for j in range(5):
        if not (nf[0]["ok"][j].all() and nf[1]["ok"][j].all()):
            continue
        ax = RC.axes(*RC.ports(nf[0]["Z"], nf[1]["Z"], j)); c = count(ax, nf, pairs, j); f = np.nan_to_num(min(c["F"][:2]), nan=-1.0)
        if best is None or f > best[0]:
            best = (f, j, ax, c)
    if best is None:
        return dict(clock=clk, admissible=False, why_not="a row without noise is lost", min_F=-1.0, rows_lost_tuning=sum(x["lost"] for x in noisy), speed_noise_free=mx(nf, "u", max), density_min_noise_free=mx(nf, "h", min))
    f, j, ax, c = best; m = [ax["m_S"], ax["m_C"], ax["m_O"]]; v = RC.proj(ax, *RC.ports(nf[0]["Z"], nf[1]["Z"], j)); w0 = [int((d != t).sum()) for d, t in zip((np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]), (RC.MNE, RC.M11, RC.MANY))]
    z = nf[1]["Z"][j][1:]; y = nf[1]["Y"][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean(); lost = sum(x["lost"] for x in noisy); u, h, why = max(x["u"] for x in nf), min(x["h"] for x in nf), []
    why += ["%s wrong without noise" % k for k, a, e in zip(OUT3, m, w0) if a <= 0 or e]; why += ["largest fluid speed %.4f above %.2f" % (u, UCAP)] if u > UCAP else []; why += ["lowest density %.4f below %.2f" % (h, HCAP)] if h < HCAP else []; why += ["%d tuning rows lost" % lost] if lost else []
    return dict(clock=clk, read_end=RC.TR[j], size0=num(abs(b0)), size1=num(abs(b1)), angle_deg=num(np.degrees(np.angle(b1 / b0))), wave_unequal=num(abs(b1 - b0)), margin=three(m), F=three(c["F"]), wrong_tuning=three(c["wrong"], int), slots_tuning=c["n"], rows_lost_tuning=lost, wrong_noise_free=three(w0, int),
                speed_noise_free=num(u), density_min_noise_free=num(h), speed_with_noise=mx(noisy, "u", max), density_min_with_noise=mx(noisy, "h", min), admissible=not why, why_not="; ".join(why),
                min_F=num(f), read_index=j, axes={k: float(x) for k, x in ax.items()}, wave_unequal_part_VI_read=num(abs(y[RC.b == 1].mean() - y[RC.b == 0].mean())))


def choose(name):
    s = BY[name]; D = results("tune_%s.json" % name); q = [one_clock(s, c, D) for c in s.clocks]; listed = [x for x in q if x["clock"] in s.listed]; good = [x for x in listed if x["admissible"]]; b = max(good or listed, key=lambda x: x["min_F"])
    note = [] if good else ["no clock is admissible; the best one is taken all the same"]; note += ["at the end of the list"] if len(listed) > 1 and b["clock"] == max(s.listed) else []
    return dict(name=name, arm=s.arm_name, law=s.law, friction_ps=s.ps, kappa=0.45, noise_sigma_nm=15, W_um=W1, clocks=q, chosen_clock=b["clock"], nominal_clock=s.nominal if s.nominal is not None else b["clock"], nominal_from="the plan" if s.bridge else "design_choice2.json" if s.nominal is not None else "own choice (no design file)", chosen_note="; ".join(note))


def choice(name):
    return load(HERE, "choice_%s.json" % name)


def tested(s, clk, kind, scale, ch=None):
    """count of the test rows of a file with the axes, thresholds and read end of the tuning rows of their clock"""
    f = dict(test="test_%s_c%.3f.json" % (s.name, clk), half="half_%s_c%.3f.json" % (s.name, clk), old="old_%s.json" % s.name, kap1="kap1_%s.json" % s.name, fine="fine_%s.json" % s.name)[kind]; D = results(f)
    g = "%s_c%.3f" % (s.name, clk); mark = "%s%g" % (MARK[kind], scale)
    if "%s_A_%s_0" % (g, mark) not in D:
        return None
    pairs = [(D["%s_A_%s_%d" % (g, mark, k)], D["%s_B_%s_%d" % (g, mark, k)]) for k in range(NTEST)]; rows = [x for p in pairs for x in p]; b = [x for x in (ch or choice(s.name))["clocks"] if x["clock"] == clk][0]; extra = {}; T = results("tune_%s.json" % s.name)
    if kind == "kap1":                                                # axes and thresholds of its own noise-free pair, at the read end of the set's tuning rows
        nf = [D["%s_%s_nf" % (g, a)] for a in "AB"]; ax = RC.axes(*RC.ports(nf[0]["Z"], nf[1]["Z"], b["read_index"])); j = b["read_index"]; z = nf[1]["Z"][j][1:]
        extra = dict(noise_free=dict(wave_unequal=num(abs(z[RC.b == 1].mean() - z[RC.b == 0].mean())), margin=three([ax["m_S"], ax["m_C"], ax["m_O"]]), speed=mx(nf, "u", max), density_min=mx(nf, "h", min)), axes={k: float(x) for k, x in ax.items()})
    elif kind == "fine":                                              # the whole procedure on the finer grid
        t = one_clock(s, clk, D, ("nf", "ft1")); nf = [D["%s_%s_nf" % (g, a)] for a in "AB"]; ax, j = t["axes"], t["read_index"]; extra = dict(tuning=t)
    else:
        nf = [T["%s_%s_nf" % (g, a)] for a in "AB"]; ax, j = b["axes"], b["read_index"]
    c = count(ax, nf, pairs, j)
    return dict(clock=clk, noise_scale=scale, W_um=W1 / scale ** 2, pairs=NTEST, slots_planned=16 * NTEST, slots_read=c["n"], rows_lost=sum(x["lost"] for x in rows), slots_lost=c["lost"], wrong=three(c["wrong"], int), lowest_right=three(c["lowest"]), F=three(c["F"]), speed_with_noise=mx(rows, "u", max), density_min_with_noise=mx(rows, "h", min),
                variant=dict(old="noise of round 1", kap1="kappa 1", fine="twice the cells").get(kind, ""), read_end=RC.TR[j], spread=three(c["spread"]), wrong_slots=c["where"], lost_rows=[[x["row"]["tag"], x["at"]] for x in rows if x["lost"]], **extra)


def full(name):
    s = BY[name]; ch = choice(name); again = json.loads(json.dumps(choose(name))); assert again == ch, "the tuning rows give another choice than choice_%s.json" % name
    t = []; cl = sorted({ch["chosen_clock"], ch["nominal_clock"]}, key=lambda c: c != ch["nominal_clock"])
    for c in cl:
        why = "nominal and own choice" if len(cl) == 1 else "nominal" if c == ch["nominal_clock"] else "own choice"
        for kind, scales in (("test", (1.0, 2.0)), ("half", (0.5,)), ("old", (1.0,)), ("kap1", (1.0,)), ("fine", (1.0,))):
            for x in scales:
                r = tested(s, c, kind, x, ch)
                if r:
                    t.append(dict(r, why=why))
    b = [x for x in ch["clocks"] if x["clock"] == ch["nominal_clock"]][0]; main = [x for x in t if x["clock"] == ch["nominal_clock"] and x["noise_scale"] == 1 and not x["variant"]]
    works = None if not main else bool(not sum(b["wrong_noise_free"].values()) and min(b["margin"].values()) > 0 and not main[0]["rows_lost"] and not sum(main[0]["wrong"].values()))
    return dict(ch, tests=t, works=works, arm_details=s.arm.d)


def every():
    """all sets that have a choice file, in the order of the plan; lane C says A40 is A85: A85-G-40 is then a second name for the rows of A40-G-40"""
    cs = [full(n) for n in have()]; f = os.path.join(HERE, "design_taken.json"); twin = load(f)["sets"].get("A85-G-40", {}).get("same_rows_as") if os.path.exists(f) else None
    return cs + [dict(c, name="A85-G-40", arm="A85", same_rows_as=twin) for c in cs if c["name"] == twin and "A85-G-40" not in have()]


# ------------------------------------------------------------------ tables
t3 = lambda d, f="%.2f", sep=" / ": sep.join("-" if d is None or d[k] is None else f % d[k] for k in OUT3)
v4 = lambda x, f="%.4f": "-" if x is None else f % x


def table_tuning(c):
    print("\n**%s** (arm %s, law %s, %.2f ps): own choice %.3f%s, nominal %.3f (%s)\n\n| clock | read end | sizes, bit 0 and 1 | angle | wave for unequal bits | margin SUM / CARRY / OR | F SUM / CARRY / OR (8 pairs) | wrong of %d | largest speed, lowest density without noise | with noise | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|" % (
        c["name"], c["arm"], c["law"], c["friction_ps"], c["chosen_clock"], " (%s)" % c["chosen_note"] if c["chosen_note"] else "", c["nominal_clock"], c["nominal_from"], 16 * NT))
    for x in c["clocks"]:
        if "F" not in x:
            print("| %.3f | - | | | | | | | %s, %s | | no: %s |" % (x["clock"], v4(x["speed_noise_free"]), v4(x["density_min_noise_free"]), x["why_not"])); continue
        print("| %.3f%s | %.3f | %.4f, %.4f | %.1f | %.4f | %s | %s | %s | %.4f, %.4f | %s, %s | %s |" % (x["clock"], " *" if x["clock"] == c["chosen_clock"] else "", x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"], t3(x["margin"], "%.4f"), t3(x["F"]), t3(x["wrong_tuning"], "%d"), x["speed_noise_free"], x["density_min_noise_free"], v4(x["speed_with_noise"]), v4(x["density_min_with_noise"]),
              "yes" if x["admissible"] else "no: " + x["why_not"]))


def table_tests(cs):
    print("\n| set | clock | why | variant | noise scale | slots read of 1,024 | rows lost (slots) | wrong SUM / CARRY / OR | F | lowest right | largest speed, lowest density with noise |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cs:
        for x in c["tests"]:
            print("| %s | %.3f | %s | %s | %g | %d | %d (%d) | %s | %s | %s | %s, %s |" % (c["name"], x["clock"], x["why"], x["variant"], x["noise_scale"], x["slots_read"], x["rows_lost"], x["slots_lost"], t3(x["wrong"], "%d"), t3(x["F"]), t3(x["lowest_right"], "%.3f"), v4(x["speed_with_noise"]), v4(x["density_min_with_noise"])))
    for c in cs:
        for x in c["tests"]:
            if x["lost_rows"]:
                print("\nlost, %s at %.3f, scale %g%s: %s" % (c["name"], x["clock"], x["noise_scale"], ", " + x["variant"] if x["variant"] else "", "; ".join("%s at %.1f (slot %d)" % (k, a, (a - M.TSET) // M.SLOT) for k, a in x["lost_rows"])))


def table_first(cs):
    print("\n| set | arm | law | friction (ps) | own choice; nominal clock | wave for unequal bits | smaller F of SUM and CARRY, tuning; test | largest speed; lowest density, no noise | wrong SUM / CARRY / OR of 1,024 at scale 1 (rows lost) | at scale 2 (rows lost) | works |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cs:
        b = [x for x in c["clocks"] if x["clock"] == c["nominal_clock"]][0]; T = {x["noise_scale"]: x for x in c["tests"] if x["clock"] == c["nominal_clock"] and not x["variant"]}; w = lambda n: "%s (%d)" % (t3(T[n]["wrong"], "%d"), T[n]["rows_lost"]) if n in T else "-"; lo = lambda f: min(f["SUM"], f["CARRY"])
        print("| %s | %s | %s | %.2f | %.3f; %.3f | %.4f | %.2f; %s | %.4f; %.4f | %s | %s | %s |" % (c["name"], c["arm"], c["law"], c["friction_ps"], c["chosen_clock"], c["nominal_clock"], b["wave_unequal"], lo(b["F"]), "%.2f" % lo(T[1.0]["F"]) if 1.0 in T else "-", b["speed_noise_free"], b["density_min_noise_free"], w(1.0), w(2.0), {True: "yes", False: "no", None: "-"}[c["works"]]))


def table_bridge(name):
    f = os.path.join(ROWS, "bridge_%s.json" % name)
    if not os.path.exists(f):
        return []
    d = load(f); out = []; b = [x for x in choice(name)["clocks"] if x["clock"] == BY[name].nominal][0]; j = b["read_index"]
    print("\n**%s, noise-free pair at %.3f, one change at a time** (read end %.3f)\n\n| model | wave for unequal bits | margin SUM / CARRY / OR | sizes, bit 0 and 1 | angle | largest speed | lowest density | wave with round 1's read |\n|---|---|---|---|---|---|---|---|" % (name, BY[name].nominal, RC.TR[j]))
    for x in d["variants"]:
        Z, Z1 = (np.array(x[k]["re"]) + 1j * np.array(x[k]["im"]) for k in ("Z", "Z1")); ax = RC.axes(*RC.ports(Z[0], Z[1], j)); z, z1 = Z[1][j][1:], Z1[1][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean(); w1 = abs(z1[RC.b == 1].mean() - z1[RC.b == 0].mean())
        e = dict(variant=x["variant"], law=x["law"], kappa=x["kappa"], k_edge_nm=x["k_edge_nm"], entering_fluid_at_rest=x["entering_fluid_at_rest"], clock=x["clock"], read_end=RC.TR[j], wave_unequal=num(abs(b1 - b0)), margin=three([ax["m_S"], ax["m_C"], ax["m_O"]]), size0=num(abs(b0)), size1=num(abs(b1)), angle_deg=num(np.degrees(np.angle(b1 / b0))), speed=max(x["umax"]), density_min=min(x["hmin"]), wave_unequal_read_of_round_1=num(w1)); out.append(e)
        print("| %s | %.4f | %s | %.4f, %.4f | %.1f | %.4f | %.4f | %.4f |" % (e["variant"], e["wave_unequal"], t3(e["margin"], "%.4f"), e["size0"], e["size1"], e["angle_deg"], e["speed"], e["density_min"], w1))
    return out


def have():
    return [s.name for s in SETS if os.path.exists(os.path.join(HERE, "choice_%s.json" % s.name))]


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "run":
        (bridge if sys.argv[2] == "bridge" else lambda n: run(sys.argv[2], n))(sys.argv[3:])
    elif what == "choose":
        for n in sys.argv[2:] or have():
            c = json.loads(json.dumps(choose(n))); f = os.path.join(HERE, "choice_%s.json" % n)
            if os.path.exists(f) and load(f) != c:
                sys.exit("choice_%s.json is there with another choice" % n)
            json.dump(c, open(f, "w", encoding="utf-8"), indent=1); table_tuning(c)
    elif what == "result":
        cs = every(); own = [c for c in cs if "same_rows_as" not in c]; table_first(cs); table_tests(own); br = {}
        for c in own:
            table_tuning(c)
        for c in own:
            b = table_bridge(c["name"])
            if b:
                br[c["name"]] = b; c["one_change_at_a_time"] = b
        json.dump(dict(code="first", made_by="driver", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=cs), open(os.path.join(HERE, "result_first.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
        print("\nworks:", {c["name"]: c["works"] for c in cs})
    elif what == "seeds":
        print("rows with noise: %d, all seeds different" % check_new([]))
    else:
        sys.exit(__doc__)
