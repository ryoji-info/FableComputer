# -*- coding: utf-8 -*-
"""The sets of round 3 with the first code (cell4.py, card4.py), read with the ladder read (ladder4.py).  Written 24 December 2026.
Sets: G3-85, G3-40 (three equal arms a, b, p), G7-85, G7-40 (seven), HS-85, HS-40 (two arms A85S, strip read, three tuning clocks).

usage   (run and time only through common\\with_gpu.py)
  rows4.py time                     a small batch: 24 rows of G3-85's tuning, not stored
  rows4.py run <set>:<what> ...     what = tune      8 groups without noise and the same 8 at scale 1, at every clock of the set                     rows\\tune_<set>.json
                                           random1, random2                64 groups at noise scale 1 or 2, and the same groups without noise (twins)       rows\\random1_<set>.json ...
                                           mode1_1, mode1_2, mode2_1, mode2_2   program modes 1 and 2 (32 groups) at scale 1 or 2, with twins               rows\\mode1_1_<set>.json ...
  rows4.py freeze <set> ...         reads the tuning rows, writes cut_<set>.json: axis, thresholds, margins at every clock and read end (frozen for the test rows)
  rows4.py result                   reads all rows again, writes result3_first.json (with C0 from c0_first.json) and prints the tables
  rows4.py seeds                    all rows with noise have different seeds

Seeds and bits: notes.md ("Seeds") and seed_of, bits_of below.
A row file (JSON): "job" (what all rows share), "rows" (a list: what each row is), "y_re", "y_im" [row][read end][slot], for strip arms also "wall_re", "wall_im" (the wall read of the same run), "umax", "hmin", "lost", "lost_at"."""
import hashlib
import json
import os
import sys
import time

import numpy as np

import cell4 as M
import ladder4 as L
from arms4 import ARM, FR, READ, READS, STRIP, V

HERE = M.HERE; ROWS = os.path.join(HERE, "rows"); NS, NG, NT, NP, RE = 17, 8, 64, 32, READS.index(READ)
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")
KIND = dict(tune=0, random=1, mode1=2, mode2=3); LONG = dict(random="random", mode1="program_mode_1", mode2="program_mode_2")
UCAP, HCAP = 0.36, 0.45                                               # the limits of plan 2, 1.6: reported, not used


class Set:
    def __init__(self, i, name, arm, fr, n):
        self.i, self.name, self.arm, self.fr, self.n = i, name, ARM[arm], fr, n; self.names = {2: "ab", 3: "abp"}.get(n) or ["a%d" % (k + 1) for k in range(n)]
        self.clocks, self.nominal = (STRIP[fr]["clocks"], STRIP[fr]["nominal"]) if self.arm.has_strip else ([FR[fr]["clock"]], FR[fr]["clock"])


SETS = [Set(1, "G3-85", "A85", "0.85", 3), Set(2, "G3-40", "A85", "0.40", 3), Set(3, "G7-85", "A85", "0.85", 7), Set(4, "G7-40", "A85", "0.40", 7), Set(5, "HS-85", "A85S", "0.85", 2), Set(6, "HS-40", "A85S", "0.40", 2)]
BY = {s.name: s for s in SETS}
for _s in SETS:                                                       # the plan's own list says the same
    _v = [x for x in V["sets"] if x["name"] == _s.name][0]; assert (_v["arm"], _v["arms"], _v["friction_ps"]) == (_s.arm.name, _s.n, FR[_s.fr]["ps"])


def seed_of(s, kind, clock, scale, group, arm):
    return 5000000000 + 100000000 * s.i + 10000000 * KIND[kind] + 1000000 * s.clocks.index(clock) + 100000 * {1: 0, 2: 1}[scale] + 100 * group + arm


def bits_of(s, kind, scale, group):
    """bits [arm, slot] of a group"""
    r = np.random.default_rng(6000000000 + 100000000 * s.i + 10000000 * KIND[kind] + 100000 * {1: 0, 2: 1}[scale] + group); k = np.arange(NS)
    if kind in ("tune", "random"):
        return r.integers(0, 2, (s.n, NS))
    if kind == "mode1":                                               # the program p changes every slot, a and b every second slot
        return np.vstack([r.integers(0, 2, (2, 9))[:, (k + 1) // 2], (k + group) % 2])
    p = 1 - ((k - 1) // 4 + group) % 2; p[0] = 1 - p[1]               # mode2: p changes every 4 slots, a and b every slot
    return np.vstack([r.integers(0, 2, (2, NS)), p])


def rows_of(s, kind, clock, scale, groups, twin=False):
    """the arm rows of the groups 0 ... groups - 1 (group by group); twin: the same levels without noise"""
    out = []
    for g in range(groups):
        b = bits_of(s, kind, scale, g)
        for a in range(s.n):
            nz = 0 if twin else scale; sd = 0 if twin else seed_of(s, kind, clock, scale, g, a); lam = [float(x) for x in b[a]]
            out.append(dict(s.arm.row(clock, lam=lam, fr=s.fr, noise=nz, seed=sd), tag="%s_c%.3f_%s%s_g%d_%s" % (s.name, clock, kind, "_nf" if twin and kind == "tune" else "_twin%d" % scale if twin else "_n%d" % scale, g, s.names[a]), set=s.name, kind=kind, group=g, arm=s.names[a], arm_number=a, W_over_W0=1.0, friction_ps=FR[s.fr]["ps"], clock=clock, noise_scale=nz, twin_of_scale=scale if twin else None, bits_of_slot=[int(x) for x in b[a]]))
    return out


def plan(what, s):
    """rows of a job"""
    if what == "tune":
        return sum([rows_of(s, "tune", c, 1, NG, True) + rows_of(s, "tune", c, 1, NG) for c in s.clocks], [])
    kind, scale = (what[:-1], int(what[-1])) if what.startswith("random") else what.split("_"); scale = int(scale); n = NT if kind == "random" else NP; assert kind == "random" or s.n == 3
    return rows_of(s, kind, s.nominal, scale, n) + rows_of(s, kind, s.nominal, scale, n, True)


# ------------------------------------------------------------------ running
def num(a, digits=12):
    a = np.asarray(a, float)
    return [num(x, digits) for x in a] if a.ndim else float("%.*g" % (digits, a)) if np.isfinite(a) else None


LABELS = ("tag", "set", "kind", "group", "arm", "arm_number", "W_over_W0", "friction_ps", "clock", "noise_scale", "twin_of_scale", "seed", "bits_of_slot"); PHYS = ("form", "fast", "lv0", "lv1", "gc", "lc", "kappa", "tau", "W")


def store(f, s, job, r, extra=None):
    """row file; the output y of a slot is null when the row was lost before the end of its read period"""
    c = job.cell; ends = job.reads.reshape(len(M.TR5), job.nslots)[:3]; gone = np.array([ends > t if np.isfinite(t) else np.zeros_like(ends, bool) for t in r["dead_t"]]); z = lambda k: np.where(gone, np.nan, r[k][:, :3])
    d = dict(what="arm rows of the set %s, first code, round 3" % s.name, job=dict(code="first", program="cell4.py + card4.py", set=s.name, arm=s.arm.name, law=job.law, friction_ps=FR[s.fr]["ps"], read="strip over the last %g nm of each end, odd part (plan 3, 1.4)" % c.strip if c.strip else "wall, odd part (plan 2, 1.5)", read_ends=READS, slots=job.nslots, slot=M.SLOT, Tset=job.Tset, cells=c.N, dx_nm=c.dx * M.LU,
             lengths_nm=list(c.lengths), stack_nm=list(c.stack), k_edge_nm=c.edge, strip_nm=c.strip, slit_nm=c.slit, steps_per_half_period=job.npp, dt=job.dt, hold_steps=job.hold, noise_sigma_nm=job.sigma, layout="y_re, y_im: [row][read end][slot]; y = Im((y_re + i y_im) exp(i w0 t))", **(extra or {})), rows=[dict({k: x[k] for k in LABELS}, levels=x["lam"], **{k: x[k] for k in PHYS}) for x in job.rows])
    y = z(s.arm.out); d["y_re"], d["y_im"] = num(y.real), num(y.imag)
    if c.strip:
        w = z("Z"); d["wall_re"], d["wall_im"] = num(w.real), num(w.imag)
    d.update(umax=num(r["umax"]), hmin=num(r["hmin"]), lost=[bool(x) for x in r["dead"]], lost_at=num(r["dead_t"]), seconds_on_the_card=r["seconds"], time=now()); os.makedirs(ROWS, exist_ok=True)
    json.dump(d, open(f + ".part", "w", encoding="utf-8"), allow_nan=False); os.replace(f + ".part", f)
    print("%s: %d rows on %d cells, %.1f s on the card, rows lost %d, largest speed %.4f, lowest density %.4f, %s, sha256 %s" % (os.path.basename(f), job.B, c.N, r["seconds"], int(r["dead"].sum()), np.nanmax(r["umax"]), np.nanmin(r["hmin"]), now(), hashlib.sha256(open(f, "rb").read()).hexdigest()), flush=True)


def seeds():
    return [r["seed"] for f in sorted(os.listdir(ROWS)) if f.endswith(".json") for r in load(ROWS, f)["rows"] if r["noise_scale"]] if os.path.isdir(ROWS) else []


def check_new(rows):
    a = seeds(); n = [r["seed"] for r in rows if r["noise_scale"]]; assert len(set(a + n)) == len(a) + len(n) and all(5000000000 <= x < 5700000000 for x in a + n), "seeds are not all different"
    return len(a) + len(n)


def run(jobs):
    import card4
    for j in jobs:
        name, what = j.split(":"); s = BY[name]; f = os.path.join(ROWS, "%s_%s.json" % (what, name))
        if os.path.exists(f):
            print(os.path.basename(f), "is there already"); continue
        rows = plan(what, s); check_new(rows); job = M.Job(s.arm.cell(), rows, "G", nslots=NS); store(f, s, job, card4.run(job, two=False))


def small():
    import card4
    s = BY["G3-85"]; job = M.Job(s.arm.cell(), rows_of(s, "tune", s.nominal, 1, NG), "G", nslots=NS); r = card4.run(job, two=False); print("24 rows of 17 slots: %.1f s on the card, lost %d, largest speed %.4f" % (r["seconds"], r["dead"].sum(), r["umax"].max()), flush=True)


# ------------------------------------------------------------------ reading (from the row files alone)
_cache = {}


def groups(f, kind, clock, noise, twin=None):
    """groups of a row file: dict(Y[read end, group, arm, slot], bits[group, arm, slot], ok[read end, group, slot], rows, u, h, lost)"""
    if f not in _cache:
        d = load(ROWS, f); nan = lambda a: np.array(a, float); _cache[f] = (d, nan(d["y_re"]) + 1j * nan(d["y_im"]))
    d, y = _cache[f]; k = [i for i, r in enumerate(d["rows"]) if r["kind"] == kind and r["clock"] == clock and r["noise_scale"] == noise and r["twin_of_scale"] == twin]; n = 1 + max(d["rows"][i]["arm_number"] for i in k); G = 1 + max(d["rows"][i]["group"] for i in k)
    assert len(k) == n * G and all((d["rows"][i]["group"], d["rows"][i]["arm_number"]) == divmod(m, n) for m, i in enumerate(k)); Y = y[k].reshape(G, n, len(READS), NS).transpose(2, 0, 1, 3)
    bits = np.array([d["rows"][i]["levels"] for i in k]).reshape(G, n, NS); assert (bits == bits.astype(int)).all() and all(d["rows"][i]["W_over_W0"] == 1.0 for i in k)
    return dict(Y=Y, bits=bits.astype(int), ok=np.isfinite(Y).all(2), rows=[d["rows"][i] for i in k], u=[d["umax"][i] for i in k], h=[d["hmin"][i] for i in k], lost=[(d["rows"][i]["tag"], d["lost_at"][i]) for i in k if d["lost"][i]])


CNT = slice(1, None)                                                  # slot 0 is the warm-up
mx = lambda a: num(max(x for x in a if x is not None))
mn = lambda a: num(min(x for x in a if x is not None))


def one_cut(s, clock, e):
    """axis, thresholds, margins at one clock and read end from the tuning rows; spread and F from the tuning rows with noise"""
    f = "tune_%s.json" % s.name; nf, t = groups(f, "tune", clock, 0, 1), groups(f, "tune", clock, 1); assert (nf["bits"] == t["bits"]).all()
    if nf["lost"]:
        return dict(clock=clock, read_end=READS[e], lost_without_noise=nf["lost"])
    y, b = nf["Y"][e][:, :, CNT], nf["bits"][:, :, CNT]; cut = L.rule_A2(y, b, s.n); true = b.sum(1); Z0 = L.total(y); r0 = L.tally(cut, Z0, true); occ = L.occurred(r0["v"], true, s.n); r = L.tally(cut, L.total(np.nan_to_num(t["Y"][e]))[:, CNT], true, t["ok"][e][:, CNT], Z0); x = L.rule_11(Z0, true, s.n); fl = lambda a: [float(v) for v in a]
    p = [y[b == k].mean() for k in (0, 1)]; u, h = mx(nf["u"]), mn(nf["h"])
    d = dict(clock=clock, read_end=READS[e], theta_deg=cut["theta"], thresholds=fl(cut["c"]), margins=fl(cut["m"]), smallest_margin=float(cut["m"].min()), single_arm=dict(cut["single"], slots_bit0=cut["slots"][0], slots_bit1=cut["slots"][1]), level_bounds=[dict(level=j, L=float(cut["L"][j]), U=float(cut["U"][j])) for j in range(s.n + 1)], levels_noise_free=occ, occurred_levels_inside_bounds=L.inside(occ, cut),
             rule_1_1=dict(theta_deg=x["theta"], thresholds=fl(x["c"]), margins=fl(x["m"])) if x else None, spread=r["spread"], mean_shift=r["mean_shift"], F=r["F"], F_min=min(r["F"]), wrong_noise_free=dict(r0["wrong"], level=r0["wrong_level"]), slots_noise_free=r0["slots"], wrong_tuning=dict(r["wrong"], level=r["wrong_level"]), slots_tuning=r["slots"], rows_lost_tuning=len(t["lost"]), lost_rows=t["lost"],
             size0=float(abs(p[0])), size1=float(abs(p[1])), angle_deg=float(np.degrees(np.angle(p[1] / p[0]))), wave_unequal=float(abs(p[1] - p[0])), speed_noise_free=u, density_min_noise_free=h, speed_with_noise=mx(t["u"]), density_min_with_noise=mn(t["h"]), inside_the_limits_of_plan_2=bool(u <= UCAP and h >= HCAP))
    return d


def cut_of(d):
    return dict(theta=d["theta_deg"], c=np.array(d["thresholds"]), m=np.array(d["margins"]))


def freeze(names):
    for n in names:
        s = BY[n]; d = dict(set=n, arm=s.arm.name, arms=s.n, nominal_clock=s.nominal, read_end=READ, tuning_rows_sha256=hashlib.sha256(open(os.path.join(ROWS, "tune_%s.json" % n), "rb").read()).hexdigest(), clocks=[[one_cut(s, c, e) for e in range(len(READS))] for c in s.clocks], layout="clocks[clock][read end 38.864, 42.864, 46.864]"); d = json.loads(json.dumps(d)); f = os.path.join(HERE, "cut_%s.json" % n)
        if os.path.exists(f):
            old = load(f); old.pop("frozen_at"); assert old == d, "cut_%s.json is there with other numbers" % n; print("cut_%s.json is there with the same numbers" % n)
        else:
            json.dump(dict(d, frozen_at=now()), open(f, "w", encoding="utf-8"), indent=1, allow_nan=False); print("cut_%s.json frozen %s sha256 %s" % (n, now(), hashlib.sha256(open(f, "rb").read()).hexdigest()))
        for c in d["clocks"]:
            x = c[RE]; print("%s clock %.3f: theta %.1f, thresholds %s, margins %s; spread %.5f, F %s; inside the bounds %s; rule of 1.1 %s; wrong without noise %s of %d, with noise %s of %d; speed %.4f, density %.4f" % (n, x["clock"], x["theta_deg"], np.round(x["thresholds"], 4).tolist(), np.round(x["margins"], 4).tolist(), x["spread"], np.round(x["F"], 2).tolist(), x["occurred_levels_inside_bounds"], np.round(x["rule_1_1"]["margins"], 4).tolist() if x["rule_1_1"] else None, x["wrong_noise_free"], x["slots_noise_free"], x["wrong_tuning"], x["slots_tuning"], x["speed_noise_free"], x["density_min_noise_free"]), flush=True)


def tested(s, what, frozen):
    """a test file read with the frozen axis and thresholds of the nominal clock at 42.864"""
    f = "%s_%s.json" % (what, s.name)
    if not os.path.exists(os.path.join(ROWS, f)):
        return None
    kind, scale = (what[:-1], int(what[-1])) if what.startswith("random") else (what[:5], int(what[-1])); t, w = groups(f, kind, s.nominal, scale), groups(f, kind, s.nominal, 0, scale); assert (t["bits"] == w["bits"]).all() and not w["lost"]
    cut = cut_of(frozen); b = t["bits"][:, :, CNT]; true = b.sum(1); ok = t["ok"][RE][:, CNT]; Z, Z0 = L.total(np.nan_to_num(t["Y"][RE]))[:, CNT], L.total(w["Y"][RE])[:, CNT]; r, r0 = L.tally(cut, Z, true, ok, Z0), L.tally(cut, Z0, true); n = true.size; lb = frozen["level_bounds"]; far = max(max(lb[j]["L"] - x, x - lb[j]["U"], 0.0) for j, x in zip(true.ravel(), r0["v"].ravel())); ins = far <= 1e-12
    out = dict(kind=LONG[kind], noise_scale=scale, s_stage=None, groups=len(true), slots_planned=n, slots_read=r["slots"], rows_lost=len(t["lost"]), slots_lost=n - r["slots"], lost_rows=t["lost"], wrong_level=r["wrong_level"], wrong=r["wrong"], lowest_right=r["lowest_right"], F=r["F"], F_min=min(r["F"]), spread=r["spread"], mean_shift=r["mean_shift"], speed_with_noise=mx(t["u"]), density_min_with_noise=mn(t["h"]), slots_per_level=np.bincount(true.ravel(), minlength=s.n + 1).tolist(),
               wrong_slots=[[int(g), int(k) + 1, int(true[g, k]), int(r["got"][g, k])] for g, k in np.argwhere(r["bad"])], twins_without_noise=dict(wrong_level=r0["wrong_level"], wrong=r0["wrong"], inside_the_bounds_of_the_tuning_rows=bool(ins), largest_distance_outside_the_bounds=float(far), speed=mx(w["u"]), density_min=mn(w["h"])))
    oth = []
    for e in (0, 2):                                                  # the other two read ends, with their own frozen axis: reported, not used
        q = L.tally(cut_of(frozen["_ends"][e]), L.total(np.nan_to_num(t["Y"][e]))[:, CNT], true, t["ok"][e][:, CNT], L.total(w["Y"][e])[:, CNT]); oth.append(dict(read_end=READS[e], wrong_level=q["wrong_level"], spread=q["spread"], F_min=min(q["F"])))
    out["other_read_ends"] = oth
    if kind != "random":                                              # p is the program: level >= 2 is a AND b while p = 0 and a OR b while p = 1
        g, p = r["got"] >= 2, b[:, 2]; a_, b_ = b[:, 0], b[:, 1]; want = np.where(p == 1, a_ | b_, a_ & b_) == 1; bad = (g != want) & ok; full = t["bits"][:, 2]; ch = (full[:, 1:] != full[:, :-1]); assert ((true >= 2) == want).all()
        out.update(wrong_AND=int((bad & (p == 0)).sum()), slots_AND=int((ok & (p == 0)).sum()), wrong_OR=int((bad & (p == 1)).sum()), slots_OR=int((ok & (p == 1)).sum()), first_slots_after_a_change=dict(slots=int((ch & ok).sum()), wrong=int((bad & ch).sum()), wrong_level=int((r["bad"] & ch).sum())), inputs_times_program={"a%d b%d p%d" % (i, j, k): int(((a_ == i) & (b_ == j) & (p == k)).sum()) for i in (0, 1) for j in (0, 1) for k in (0, 1)})
    return out


TESTS = ("random1", "random2", "mode1_1", "mode1_2", "mode2_1", "mode2_2")


def full(s):
    z = load(HERE, "cut_%s.json" % s.name); i = s.clocks.index(s.nominal); x = z["clocks"][i][RE]; fr = dict(x, _ends=z["clocks"][i]); tests = [t for t in (tested(s, w, fr) for w in (TESTS if s.n == 3 else TESTS[:2])) if t]
    d = dict(name=s.name, arm=s.arm.name, friction_ps=FR[s.fr]["ps"], clock=s.nominal, law="G", kappa=0.45, noise_sigma_nm=15, W_um=0.686, cells=214, arms=[dict(name=a, W_over_W0=1.0) for a in s.names], read_end=READ, **{k: x[k] for k in ("theta_deg", "thresholds", "margins", "smallest_margin", "single_arm", "level_bounds", "levels_noise_free", "occurred_levels_inside_bounds", "rule_1_1", "spread", "F", "F_min", "wrong_noise_free", "slots_noise_free", "wrong_tuning", "slots_tuning", "rows_lost_tuning", "size0", "size1", "angle_deg", "wave_unequal", "speed_noise_free", "density_min_noise_free", "speed_with_noise", "density_min_with_noise", "inside_the_limits_of_plan_2")},
             other_read_ends=[{k: z["clocks"][i][e][k] for k in ("read_end", "theta_deg", "margins", "spread", "F_min")} for e in (0, 2)], frozen_at=z["frozen_at"], tests=tests)
    if s.arm.has_strip:
        three = lambda a: dict(SUM=min(a), CARRY=a[1], OR=a[0]); d["nominal_clock"] = s.nominal
        d["clocks"] = [dict(q[RE], margin=three(q[RE]["margins"]), F=three(q[RE]["F"]), F_of_the_thresholds=q[RE]["F"], other_read_ends=[{k: q[e][k] for k in ("read_end", "margins", "spread", "F_min")} for e in (0, 2)], admissible=bool(q[RE]["inside_the_limits_of_plan_2"] and not q[RE]["wrong_noise_free"]["level"] and not q[RE]["rows_lost_tuning"])) for q in z["clocks"]]
    one = [t for t in tests if t["noise_scale"] == 1]; d["works"] = bool(not x["wrong_noise_free"]["level"] and all(not t["rows_lost"] and not sum(t["wrong"].values()) and not t["wrong_level"] for t in one)) if one else None
    return d


def result():
    c0 = load(HERE, "c0_first.json")["sets"]; done = [s for s in SETS if os.path.exists(os.path.join(HERE, "cut_%s.json" % s.name))]; sets = c0 + [full(s) for s in done]
    json.dump(dict(code="first", made_by="driver", time=now(), sets=sets, analogue={}), open(os.path.join(HERE, "result3_first.json"), "w", encoding="utf-8"), indent=1, allow_nan=False); return sets


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "run":
        run(sys.argv[2:])
    elif what == "time":
        small()
    elif what == "freeze":
        freeze(sys.argv[2:])
    elif what == "result":
        for d in result():
            print(d["name"], "works:", d["works"], "| F", np.round(d["F"], 2).tolist(), "|", [(t["kind"], t["noise_scale"], t["slots_read"], t["rows_lost"], t["wrong_level"], t["wrong"], round(min(t["F"]), 2), round(t["lowest_right"], 3)) for t in d["tests"]])
    elif what == "seeds":
        print("rows with noise: %d, all seeds different" % check_new([]))
    else:
        sys.exit(__doc__)
