# -*- coding: utf-8 -*-
"""Lane B (Part VI's second code), Part VII model work, round 3, stage C part 1: the sets G3, G7 (PLAN3.md, 2.2) and HS (2.1 with amendment A3), read with the ladder read (1.1 with A1 and A2).

through with_gpu.py, one hold of the card; a step that would end after the limit is not begun:
    drive4.py go <limit in s> <step> ...
        ref                    8 noise-free reference rows per arm type, friction time and nominal clock (notes.md; only for spread and F of test rows)
        tune:<set>             8 groups without noise and the same 8 with thermal noise (scale 1), at every clock of the set
        freeze:<set>           writes rows\\choice_<set>.json (axis, thresholds, margins, spread, F at the three read ends) before any test row of the set
        test:<set>[:<kind>[:<scale>]]   the test rows of the plan at the nominal clock
without the card:
    drive4.py read             everything stored -> result3_second.json, logs\\tables3.md
    drive4.py check            seeds, bits, number of rows
Layout of the row files: ROWS3.md."""
import glob
import json
import os
import sys
import time

import numpy as np

import arms4 as A
import ladder as R
import read4 as Q

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "rows"); say = A.say; NS = A.NSLOT
G3 = dict(arm="A85", arms=("a", "b", "p"), outputs=("MAJ", "SUM", "CARRY"), tests=(("random", 64), ("program_mode_1", 32), ("program_mode_2", 32))); G7 = dict(arm="A85", arms=tuple("abcdefg"), outputs=("bit0", "bit1", "bit2"), tests=(("random", 64),)); HS = dict(arm="A85S", arms=("a", "b"), outputs=("SUM", "CARRY", "OR"), tests=(("random", 64),))
SETS = {"G3-85": dict(G3, S=0, friction=0.85, clocks=(0.185,), nominal=0.185), "G3-40": dict(G3, S=1, friction=0.40, clocks=(0.255,), nominal=0.255), "G7-85": dict(G7, S=2, friction=0.85, clocks=(0.185,), nominal=0.185), "G7-40": dict(G7, S=3, friction=0.40, clocks=(0.255,), nominal=0.255),
        "HS-85": dict(HS, S=4, friction=0.85, clocks=(0.236, 0.260, 0.267), nominal=0.260), "HS-40": dict(HS, S=5, friction=0.40, clocks=(0.338, 0.375, 0.380), nominal=0.375)}
KIND = {("tune", 1): 0, ("random", 1): 1, ("random", 2): 2, ("program_mode_1", 1): 3, ("program_mode_1", 2): 4, ("program_mode_2", 1): 5, ("program_mode_2", 2): 6}
REFS = (("A85", 0.85, 0.185), ("A85", 0.40, 0.255), ("A85S", 0.85, 0.260), ("A85S", 0.40, 0.375)); DB = (0, 0, 0, 1, 0, 1, 1, 1)


# ================================================================ rows
def seed(name, kind, scale, clock, group, i):
    s = SETS[name]; return 7000000000 + 10000000 * s["S"] + 1000000 * KIND[kind, scale] + 100000 * s["clocks"].index(clock) + 10 * group + i


def bits(name, kind, sd, i):
    """the 17 bits of an arm row from its seed (notes.md)"""
    g = np.random.default_rng([sd, 3]); p = SETS[name]["arms"][i] == "p"
    if kind == "program_mode_1":
        if p:
            s = int(g.integers(0, 2)); return [(s + k) % 2 for k in range(NS)]
        r = g.integers(0, 2, 9); return [int(r[(k + 1) // 2]) for k in range(NS)]
    if kind == "program_mode_2" and p:
        s = int(g.integers(0, 2)); return [(s + (k + 3) // 4 + 1) % 2 for k in range(NS)]
    return [int(x) for x in g.integers(0, 2, NS)]


def rows_of(name, kind, scale, clock, groups):
    """the arm rows of these groups; kind "tune" with scale 0: the noise-free row with the bits of the noisy tuning row of the same group and arm"""
    s = SETS[name]; out = []
    for g in groups:
        for i, a in enumerate(s["arms"]):
            sd = seed(name, kind, scale or 1, clock, g, i); b = bits(name, kind, sd, i); out.append(A.spec(s["arm"], b, s["friction"], clock, scale=scale, seed=sd if scale else None, set=name, kind=kind, group=g, arm=a, arm_index=i, bits=b, bit_seed=sd))
    return out


def ref_rows():
    return [A.spec(t, [DB[(k + s) % 8] for k in range(NS)], f, c, set="ref", kind="reference", group=s, arm="r", arm_index=0, bits=[DB[(k + s) % 8] for k in range(NS)], bit_seed=None) for t, f, c in REFS for s in range(8)]


key = lambda r: (r["set"], r["kind"], r["noise_scale"], r["clock"], r["group"], r["arm"], r["arm_type"], r["friction_ps"])
_F = {}


def stored():
    for f in sorted(glob.glob(os.path.join(OUT, "*.json"))):
        if f not in _F and not os.path.basename(f).startswith("choice"):
            _F[f] = {key(r): r for r in A.load(f)["rows"]}
    D = {}
    for f, x in _F.items():
        assert not set(D) & set(x), f; D.update(x)
    return D


def groups_of(D, name, kind, scale, clock, n):
    """[[row of each arm] per group] or None if a row is missing"""
    r = [D.get(key(x)) for x in rows_of(name, kind, scale, clock, range(n))]; k = len(SETS[name]["arms"]); return None if any(x is None for x in r) else [r[i:i + k] for i in range(0, len(r), k)]


# ================================================================ frozen thresholds
def tuned(D, name, clock):
    g0, g1 = groups_of(D, name, "tune", 0, clock, 8), groups_of(D, name, "tune", 1, clock, 8)
    if g0 is None or g1 is None:
        return None
    D0, D1 = Q.Data(g0), Q.Data(g1); assert np.array_equal(D0.B, D1.B); return D0, D1, Q.tune(D0, D1, np.arange(8))


def freeze(name):
    s = SETS[name]; D = stored(); fn = os.path.join(OUT, "choice_%s.json" % name); rec = dict(set=name, what="ladder read: axis, thresholds and margins of the single-arm rule (amendment A2), spread and F, from the tuning rows, frozen before any test row of the set was run; the read end 42.864 decides (A1)", nominal_clock=s["nominal"], clocks=[])
    for c in s["clocks"]:
        x = tuned(D, name, c)
        if x is None:
            raise SystemExit("tuning rows missing: %s at %.3f" % (name, c))
        rec["clocks"].append(dict(clock=c, read_ends=[x[2][e] for e in R.ENDS]))
    now = json.loads(json.dumps(rec, allow_nan=False))
    if os.path.exists(fn):
        old = json.load(open(fn)); assert {k: v for k, v in old.items() if k != "written"} == now, "the frozen choice of %s is another one" % name; say(name, "choice is frozen already and is the same"); return
    assert not [k for k in D if k[0] == name and k[1] != "tune"], "test rows of %s exist already" % name
    json.dump(dict(now, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(fn, "w"), indent=1); m = [c for c in rec["clocks"] if c["clock"] == s["nominal"]][0]["read_ends"][1]; say("%s frozen at the clock %.3f: axis %.1f deg, thresholds %s, margins %s, spread %.5f, F %s; SHA-256 %s" % (name, s["nominal"], m["theta_deg"], ["%.4f" % x for x in m["thresholds"]], ["%.4f" % x for x in m["margins"]], m["spread"], ["%.2f" % x for x in m["F"]], A.sha(fn)))


def frozen(name, clock=None):
    f = os.path.join(OUT, "choice_%s.json" % name)
    if not os.path.exists(f):
        return None
    c = [x for x in json.load(open(f))["clocks"] if x["clock"] == (clock or SETS[name]["nominal"])][0]; return {t["read_end"]: t for t in c["read_ends"]}


# ================================================================ steps on the card
def step_rows(step, D):
    p = step.split(":"); what = p[0]
    if what == "ref":
        R_ = ref_rows()
    elif what == "tune":
        R_ = [r for c in SETS[p[1]]["clocks"] for sc in (0, 1) for r in rows_of(p[1], "tune", sc, c, range(8))]
    elif what == "test":
        assert frozen(p[1]), "no frozen choice for " + p[1]; s = SETS[p[1]]; R_ = [r for k, n in s["tests"] for sc in (1, 2) if (len(p) < 3 or p[2] == k) and (len(p) < 4 or int(p[3]) == sc) for r in rows_of(p[1], k, sc, s["nominal"], range(n))]
    else:
        sys.exit("unknown step " + step)
    return [r for r in R_ if key(r) not in D]


def go(limit, steps):
    t0 = time.time()
    for s in steps:
        if s.startswith("freeze:"):
            freeze(s.split(":")[1]); continue
        X = step_rows(s, stored())
        if not X:
            say("%s: nothing to run" % s); continue
        sd = [r["seed"] for r in list(stored().values()) + X if r["seed"] is not None]; assert len(sd) == len(set(sd)), "seeds"
        parts = [X[i:i + A.PER] for i in range(0, len(X), A.PER)]
        for i, x in enumerate(parts):
            el, need = time.time() - t0, A.seconds(len(x)) + 6.0
            if el + need > limit:
                say("%s: %.0f s gone, part %d of %d (%d rows) needs about %.0f s: left for the next job" % (s, el, i + 1, len(parts), len(x), need)); return
            say("%s: %.0f s gone, part %d of %d, %d rows, about %.0f s" % (s, el, i + 1, len(parts), len(x), need)); r, info = A.run_rows(x); A.store("rows", "_".join(s.split(":")[:2]), r, info)
    say("all steps done, %.0f s" % (time.time() - t0))


# ================================================================ results
class Reference:
    """noise-free output of a single arm by slot number and by the bits of the slot and of the two slots before it, from the reference rows"""

    def __init__(self, D, arm, friction, clock):
        r = [x for k, x in D.items() if k[0] == "ref" and k[3] == clock and k[6] == arm and k[7] == friction]; self.ready = len(r) == 8
        if self.ready:
            B = np.array([x["bits"] for x in r]); Y = np.array([x["y"].T for x in r]); h = R.history(B); self.t = {}; assert not any(x["lost"] for x in r)          # Y[row][read end][slot]
            for k in range(NS):
                for v in np.unique(h[:, k]):
                    self.t[k, int(v)] = Y[h[:, k] == v, :, k].mean(0)

    def y(self, B):
        """[...][slot] bits -> [...][slot][read end]"""
        h = R.history(np.asarray(B)); out = np.full(h.shape + (len(R.ENDS),), np.nan, complex)
        for i in np.ndindex(h.shape):
            v = self.t.get((i[-1], int(h[i])))
            if v is not None:
                out[i] = v
        return out


def one_test(D, name, kind, scale, n, T, ref):
    g = groups_of(D, name, kind, scale, SETS[name]["nominal"], n)
    if g is None:
        return None
    X = Q.Data(g); v0 = None
    if ref.ready:
        v0 = R.turn(ref.y(X.B)[..., 1].sum(1), T[R.MAIN]["theta_deg"])
    t, x = Q.test(X, T, SETS[name]["outputs"], v0); t = dict(kind=kind, noise_scale=scale, s_stage=None, **t); t["lost"] = [dict(group=r["group"], arm=r["arm"], seed=r["seed"], lost_at=r["lost_at"], slot=int(r["lost_at"] // R.SLOT)) for r in X.lost]
    if v0 is not None:
        t["wrong_level_without_noise"] = int(((R.decode(v0, T[R.MAIN]["thresholds"]) != X.level) & X.count[None]).sum())           # from the reference rows: no row is run for it
    if kind.startswith("program"):
        a, b, p = X.B[:, 0], X.B[:, 1], X.B[:, 2]; gate = x["dec"] >= 2; ok = x["ok"]; bad_and, bad_or = ok & (p == 0) & (gate != ((a & b) == 1)), ok & (p == 1) & (gate != ((a | b) == 1)); new = np.zeros(p.shape, bool); new[:, 1:] = p[:, 1:] != p[:, :-1]; new &= X.count[None]
        t.update(wrong_AND=int(bad_and.sum()), wrong_OR=int(bad_or.sum()), slots_AND=int((ok & (p == 0)).sum()), slots_OR=int((ok & (p == 1)).sum()), first_slots_after_a_change=dict(slots=int((new & ok).sum()), wrong=int((new & (bad_and | bad_or)).sum()), wrong_level=int((new & x["bad"]).sum())))
    return t


def one_set(D, name):
    s = SETS[name]; T = frozen(name); x = {c: tuned(D, name, c) for c in s["clocks"]}
    if any(v is None for v in x.values()):
        return None
    D0, D1, now = x[s["nominal"]]; m = now[R.MAIN]; assert T is None or json.loads(json.dumps(now[R.MAIN])) == T[R.MAIN], "frozen thresholds and tuning rows of %s do not agree" % name; ref = Reference(D, s["arm"], s["friction"], s["nominal"]); T = T or now
    tests = [t for t in (one_test(D, name, k, sc, n, T, ref) for k, n in s["tests"] for sc in (1, 2)) if t]; w0 = Q.wrong_outputs(R.decode(R.turn(D0.Z[:, 1], m["theta_deg"]), m["thresholds"]), D0.level, s["outputs"], D0.ok_(1)); one = [t for t in tests if t["noise_scale"] == 1]; full = len(one) == len(s["tests"])
    works = None if not full else bool(max(w0.values()) == 0 and min(m["margins"]) > 0 and all(max(t["wrong"].values()) == 0 and t["rows_lost"] == 0 for t in one) and not D1.lost)
    q = dict(name=name, arm=s["arm"], friction_ps=s["friction"], clock=s["nominal"], law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=1.0) for a in s["arms"]], **m, wrong_noise_free=w0, speed_noise_free=D0.umax, density_min_noise_free=D0.low, speed_with_noise_tuning=D1.umax, density_min_with_noise_tuning=D1.low, rows_lost_tuning=len(D1.lost), tests=tests, works=works,
             other_read_ends=[{k: now[e][k] for k in ("read_end", "theta_deg", "margins", "spread", "F", "F_min")} for e in R.ENDS if e != R.MAIN])
    y, b = D0.Y[:, :, 1, 1:], D0.B[:, :, 1:]; p0, p1 = y[b == 0].mean(), y[b == 1].mean(); q["single_arm_outputs"] = dict(y0=[float(p0.real), float(p0.imag)], y1=[float(p1.real), float(p1.imag)], size0=float(abs(p0)), size1=float(abs(p1)), angle_deg=float(np.degrees(np.angle(p1 / p0))), difference=float(abs(p1 - p0)))
    if ref.ready:
        q["reference_rows_against_tuning_rows"] = float(np.abs(ref.y(D0.B)[:, :, 1:, 1] - D0.Y[:, :, 1, 1:]).max())
    if len(s["clocks"]) > 1:
        q["nominal_clock"] = s["nominal"]; q["clocks"] = []
        for c in s["clocks"]:
            a, b, t = x[c]; u = t[R.MAIN]; y, bt = a.Y[:, :, 1, 1:], a.B[:, :, 1:]; p0, p1 = y[bt == 0].mean(), y[bt == 1].mean(); r = [z for g in a.rows for z in g]; hi, lo = max(r, key=lambda z: z["umax"]), min(r, key=lambda z: z["density_min"])
            wn = lambda X: Q.wrong_outputs(R.decode(R.turn(X.Z[:, 1], u["theta_deg"]), u["thresholds"]), X.level, s["outputs"], X.ok_(1)); why = [x for x, no in (("an output is wrong without noise", max(wn(a).values()) > 0), ("speed above 0.36", a.umax > 0.36), ("density below 0.45", a.low < 0.45), ("a tuning row was lost", bool(b.lost))) if no]        # rule 1.6 of plan 2, reported only
            q["clocks"].append(dict(clock=c, read_end=R.MAIN, size0=float(abs(p0)), size1=float(abs(p1)), angle_deg=float(np.degrees(np.angle(p1 / p0))), wave_unequal=float(abs(p1 - p0)), **{k: u[k] for k in ("theta_deg", "thresholds", "margins", "rule_1_1", "spread", "F", "F_min", "wrong_level_noise_free", "wrong_level_tuning", "slots_tuning", "lowest_right_tuning", "occurred_levels_inside_bounds")},
                                    wrong_noise_free=wn(a), wrong_tuning=wn(b), rows_lost_tuning=len(b.lost), admissible=not why, why_not="; ".join(why), speed_noise_free=a.umax, density_min_noise_free=a.low, speed_with_noise=b.umax, density_min_with_noise=b.low, largest_speed_at=hi.get("umax_at"), lowest_density_at=lo.get("density_min_at"), other_read_ends=[{k: t[e][k] for k in ("read_end", "margins", "spread", "F_min")} for e in R.ENDS if e != R.MAIN]))
    return q


f4 = lambda v, d=4: "-" if v is None else "%.*f" % (d, v)


def tables(L):
    P = []; p = P.append
    p("| set | arms | friction (ps) | clock | read end | smallest margin and F (tuning) | largest speed, lowest density without noise | test rows | wrong outputs, wrong levels of slots read at scale 1 (rows lost) | at scale 2 (rows lost) | works |\n|---|---|---|---|---|---|---|---|---|---|---|")
    w = lambda t: "-" if t is None else "%s; %d of %d (%d)" % (" / ".join("%s %d" % (k, v) for k, v in t["wrong"].items()), t["wrong_level"], t["slots_read"], t["rows_lost"])
    for s in L:
        kinds = list(dict.fromkeys(t["kind"] for t in s["tests"])) or ["-"]
        for i, k in enumerate(kinds):
            t = {y["noise_scale"]: y for y in s["tests"] if y["kind"] == k}; h = "%s | %d x %s | %.2f | %.3f | %.3f | %.4f, %.2f | %s, %s" % (s["name"], len(s["arms"]), s["arm"], s["friction_ps"], s["clock"], s["read_end"], min(s["margins"]), s["F_min"], f4(s["speed_noise_free"]), f4(s["density_min_noise_free"], 3)); p("| %s | %s | %s | %s | %s |" % (h if i == 0 else " | | | | | |", k, w(t.get(1)), w(t.get(2)), {None: "-", True: "yes", False: "no"}[s["works"]] if i == 0 else ""))
    p("\n### Thresholds and margins (rule of A2, read end 42.864), and the levels that occurred\n\n| set | clock | axis (deg) | single arm: bit 0 from, to; bit 1 from, to | level: bounds L, U; occurred from, to (slots) | thresholds | margins | spread | F | rule of 1.1: axis, margins | inside the bounds |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        for c in s.get("clocks") or [s]:
            x = s if c["clock"] == s["clock"] else c; a = s["single_arm"]; r = x["rule_1_1"]; full = x is s
            p("| %s | %.3f | %.1f | %s | %s | %s | %s | %.5f | %s | %s | %s |" % (s["name"], c["clock"], x["theta_deg"], "%.4f, %.4f; %.4f, %.4f" % (a["a0_min"], a["a0_max"], a["a1_min"], a["a1_max"]) if full else "", "<br>".join("%d: %.4f, %.4f; %s, %s (%d)" % (b["level"], b["L"], b["U"], f4(o["v_min"]), f4(o["v_max"]), o["slots"]) for b, o in zip(s["level_bounds"], s["levels_noise_free"])) if full else "",
              ", ".join("%.4f" % v for v in x["thresholds"]), ", ".join("%.4f" % v for v in x["margins"]), x["spread"], ", ".join("%.2f" % v for v in x["F"]), "a level did not occur" if r is None else "%.1f; %s" % (r["theta_deg"], ", ".join("%.4f" % v for v in r["margins"])), "yes" if x["occurred_levels_inside_bounds"] else "NO"))
    p("\n### The other two read ends (reported, not used)\n\n| set | clock | read end | margins | spread | smallest F |\n|---|---|---|---|---|---|")
    for s in L:
        for c in s.get("clocks") or [s]:
            for o in [dict(read_end=R.MAIN, margins=c["margins"], spread=c["spread"], F_min=c["F_min"])] + c["other_read_ends"]:
                p("| %s | %.3f | %.3f%s | %s | %.5f | %.2f |" % (s["name"], c["clock"], o["read_end"], " (decides)" if o["read_end"] == R.MAIN else "", ", ".join("%.4f" % v for v in o["margins"]), o["spread"], o["F_min"]))
    p("\n### Test rows, one by one\n\n| set | rows | scale | groups | slots read of planned | rows lost, slots lost | wrong level | wrong outputs | lowest right | F of these rows | spread; per arm (over sqrt(n)) | largest speed, lowest density with noise | AND / OR wrong of slots; first slots after a change: wrong of slots |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        for t in s["tests"]:
            p("| %s | %s | %g | %d | %d of %d | %d, %d | %d | %s | %s | %s | %s; %s | %s, %s | %s |" % (s["name"], t["kind"], t["noise_scale"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["slots_lost"], t["wrong_level"], " / ".join("%s %d" % x for x in t["wrong"].items()), f4(t["lowest_right"], 3), "-" if t["F"] is None else ", ".join("%.2f" % v for v in t["F"]), f4(t["spread"], 5), f4(t["spread"] and t["spread"] / len(s["arms"]) ** 0.5, 5), f4(t["speed_with_noise"]), f4(t["density_min_with_noise"], 3),
              "%d / %d of %d / %d; %d of %d" % (t["wrong_AND"], t["wrong_OR"], t["slots_AND"], t["slots_OR"], t["first_slots_after_a_change"]["wrong"], t["first_slots_after_a_change"]["slots"]) if "wrong_AND" in t else ""))
    bad = [(s["name"], t) for s in L for t in s["tests"] if t["wrong_slots"]]; p("\nWrong slots, one by one: %s" % ("none" if not bad else "")); n = 0
    for name, t in bad:
        for z in t["wrong_slots"][:40]:
            p("- %s, %s, scale %g, group %d, slot %d: level %d read as %d (v = %.4f, thresholds in between %s)" % (name, t["kind"], t["noise_scale"], z["group"], z["slot"], z["true_level"], z["decoded_level"], z["v"], ", ".join("%.4f" % x for x in z["thresholds_passed_wrongly"])))
    lost = [(s["name"], t, r) for s in L for t in s["tests"] for r in t.get("lost", [])]; p("\nLost test rows: %s" % ("none" if not lost else ""))
    for name, t, r in lost:
        p("- %s, %s, scale %g, group %d, arm %s, seed %d: lost at t = %.1f (slot %d)" % (name, t["kind"], t["noise_scale"], r["group"], r["arm"], r["seed"], r["lost_at"], r["slot"]))
    C = [(s, c) for s in L if s.get("clocks") for c in s["clocks"]]
    if C:
        at = lambda a: "-" if not a else "x = %.0f nm, slot %d (bit %d)" % (a["x_nm"], a["slot"], a["bit"]); p("\n### The strip-read arm at its three clocks (tuning rows, read end 42.864)\n\n| set | clock | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins, rule of A2 | margins, rule of 1.1 | F | largest speed without noise, place | lowest density without noise, place | with noise: speed, density | rows lost | wrong levels without noise, with noise |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for s, c in C:
            p("| %s | %.3f%s | %.4f, %.4f | %.2f | %.4f | %s | %s | %s | %.4f; %s | %.4f; %s | %.4f, %.3f | %d | %d, %d of %d |" % (s["name"], c["clock"], " (nominal)" if c["clock"] == s["nominal_clock"] else "", c["size0"], c["size1"], c["angle_deg"], c["wave_unequal"], ", ".join("%.4f" % v for v in c["margins"]), "-" if c["rule_1_1"] is None else ", ".join("%.4f" % v for v in c["rule_1_1"]["margins"]), ", ".join("%.2f" % v for v in c["F"]),
              c["speed_noise_free"], at(c["largest_speed_at"]), c["density_min_noise_free"], at(c["lowest_density_at"]), c["speed_with_noise"], c["density_min_with_noise"], c["rows_lost_tuning"], c["wrong_level_noise_free"], c["wrong_level_tuning"], c["slots_tuning"]))
    return "\n".join(P)


def result():
    D = stored(); L = [s for s in (one_set(D, n) for n in SETS) if s]; c0 = os.path.join(HERE, "c0.json"); fn = os.path.join(HERE, "result3_second.json"); rec = dict(code="second", made_by="driver", time=time.strftime("%Y-%m-%d %H:%M:%S"), read="ladder read, PLAN3.md 1.1 with A1 and A2", row_files=[os.path.basename(f) for f in sorted(_F)], sets=(json.load(open(c0)) if os.path.exists(c0) else []) + L, analogue={})
    json.dump(rec, open(fn + ".tmp", "w"), indent=1, allow_nan=False); os.replace(fn + ".tmp", fn); t = tables(rec["sets"]) if L else "no set complete"; open(os.path.join(HERE, "logs", "tables3.md"), "w", encoding="utf-8").write(t + "\n"); print(t); say("result3_second.json: %d sets, SHA-256 %s" % (len(rec["sets"]), A.sha(fn)))


def check():
    sd = []; n = {}
    for name, s in SETS.items():
        x = [r for c in s["clocks"] for r in rows_of(name, "tune", 1, c, range(8))] + [r for k, m in s["tests"] for sc in (1, 2) for r in rows_of(name, k, sc, s["nominal"], range(m))]; sd += [r["seed"] for r in x]; n[name] = len(x) + 8 * len(s["arms"]) * len(s["clocks"]); b = np.array([r["bits"] for r in x]); print(name, "arm rows", n[name], "of which noise-free tuning rows", 8 * len(s["arms"]) * len(s["clocks"]), "; share of bits 1: %.3f" % b[:, 1:].mean())
        for k, m in s["tests"]:
            g = rows_of(name, k, 1, s["nominal"], range(3)); print("   ", k, "first group:", ["".join(map(str, r["bits"])) for r in g[:len(s["arms"])]])
    old = []
    for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(HERE)), "model2", "second", "rows", "*.json")) + glob.glob(os.path.join(os.path.dirname(os.path.dirname(HERE)), "model2", "second", "b_rows", "*.json")):
        d = json.load(open(f)); old += [r["seed"] for r in d.get("rows", []) if r.get("seed") is not None]
    print("rows in all", sum(n.values()), "+ %d reference rows; seeds %d, different %d, from %d to %d; round 2's stored rows have %d seeds from %d to %d; common to both: %d" % (len(ref_rows()), len(sd), len(set(sd)), min(sd), max(sd), len(old), min(old), max(old), len(set(sd) & set(old))))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    go(float(a[1]), a[2:]) if a[0] == "go" else dict(read=result, check=check)[a[0]]()
