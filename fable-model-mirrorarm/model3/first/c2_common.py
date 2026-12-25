# -*- coding: utf-8 -*-
"""Shared parts of stage C, part 2 (analogue unit 2.4, stored state 2.3), first code.  Written 24 December 2026.
Uses part 1's modules unchanged: cell4 (arm, rows, phasors), card4 / sim4 (the step), arms4 (A85, A85S), ladder4 (ladder read), loop4 (stop at the read end of every slot).

Seeds (all new; round 2 used 3.0e9 to 3.9e9, part 1 of this round 5.1e9 to 5.99e9 and 6.1e9 to 6.62e9):
  row_seed(part, fr, case, scale, group, arm) = 8,000,000,000 + 100,000,000 part + 50,000,000 (1 for 0.40 ps) + 1,000,000 case + 200,000 scale + 10 group + arm        the generator of an arm row (Philox key)
  set_seed(part, fr, case, scale, group)      = 9,000,000,000 + the same without arm                                                                              numpy.random.default_rng: order of the points, bits, words, the stage's random numbers
  part: Q1 1, Q2 2, Q3 (5 x 5) 3, Q3 (9 x 9) 4, Q3S 5, ACC 6, SER 7, tests 9"""
import hashlib
import json
import math
import os
import time

import numpy as np
from scipy.interpolate import PchipInterpolator

import cell4 as M
from arms4 import ARM, FR, READ, READS, STRIP, V

HERE = M.HERE; ROWS = os.path.join(HERE, "c2_rows"); RE = READS.index(READ); NSLOT = 17
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
WIDTHS = {"0.7": (float(V["analogue"]["widths_over_W0"]["0.7"][0]), float(V["analogue"]["widths_over_W0"]["0.7"][1])), "0.5": (1.0, 1.0)}
CLOCK = {("A85", f): FR[f]["clock"] for f in FR} | {("A85S", f): STRIP[f]["nominal"] for f in FR}
PART = dict(Q1=1, Q2=2, Q3=3, Q3n=4, Q3S=5, ACC=6, SER=7, test=9)


def row_seed(part, fr, case, scale, group, arm):
    assert 0 <= case < 50 and scale in (0, 1, 2) and 0 <= group < 20000 and 0 <= arm < 10
    return 8000000000 + 100000000 * PART[part] + 50000000 * (fr == "0.40") + 1000000 * case + 200000 * scale + 10 * group + arm


def set_seed(part, fr, case, scale, group=0):
    return row_seed(part, fr, case, scale, group, 0) + 1000000000


def num(a, digits=12):
    """nested lists of floats with 12 digits; not finite -> None"""
    a = np.asarray(a, float)
    return [num(x, digits) for x in a] if a.ndim else float("%.*g" % (digits, a)) if np.isfinite(a) else None


def write(f, d, indent=None):
    """JSON without NaN, first beside the name and then renamed; returns the hash.  An existing file is never overwritten"""
    assert not os.path.exists(f), f + " is there already"
    os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(d, open(f + ".part", "w", encoding="utf-8"), allow_nan=False, indent=indent); os.replace(f + ".part", f)
    return sha(f)


def frozen(name, what):
    """hash and time of a frozen file into c2_frozen.md and, above the mark, into REPORT_C2.md"""
    f = os.path.join(HERE, name); line = "| `%s` | %s | %s | `%s` |\n" % (name, what, now(), sha(f))
    with open(os.path.join(HERE, "c2_frozen.md"), "a", encoding="utf-8", newline="\n") as g:
        g.write(line)
    r = os.path.join(HERE, "REPORT_C2.md"); s = open(r, encoding="utf-8").read(); mark = "<!-- frozen files above -->"; assert s.count(mark) == 1
    open(r, "w", encoding="utf-8", newline="\n").write(s.replace(mark, line + mark)); print("FROZEN", line.strip(), flush=True)


# ------------------------------------------------------------------ the tables of 2.4
class Table:
    """one of the frozen tables: u(lambda) and its inverse Lambda(x), a monotone cubic (PCHIP, Fritsch and Carlson) through the 41 points (u_k, lambda_k)"""

    def __init__(self, e):
        self.e = e; self.P0, self.P1 = complex(*e["P0"]), complex(*e["P1"]); self.w = e["W_over_W0"]; self.fr = "%.2f" % e["friction_ps"]; self.theta = math.atan2((self.P1 - self.P0).imag, (self.P1 - self.P0).real); self.M = abs(self.P1 - self.P0) / 2
        self.lam, self.u = np.array(e["lambda"]), np.array(e["u"]); assert (np.diff(self.u) > 0).all() and (np.diff(self.lam) > 0).all(); self._inv = PchipInterpolator(self.u, self.lam)

    def u_of(self, y):
        """u of an output y (plan 2.4)"""
        return np.real((np.asarray(y) - (self.P0 + self.P1) / 2) * np.exp(-1j * self.theta)) / self.M

    def Lam(self, x):
        x = np.asarray(x, float); assert (np.abs(x) <= 1 + 1e-12).all()
        return np.clip(self._inv(np.clip(x, self.u[0], self.u[-1])), 0.0, 1.0)

    def Lam_linear(self, x):
        return np.interp(np.asarray(x, float), self.u, self.lam)


def tables(name="c2_tables.json"):
    return {(t["friction_ps"], t["W_over_W0"]): Table(t) for t in load(HERE, name)["tables"]}


def held_rows(arm, specs):
    """rows of three slots at one level; specs: (friction, width, lambda)"""
    return [arm.row(CLOCK[(arm.name, f)], lam=[float(l)] * 3, fr=f, width=w) for f, w, l in specs]


def run_held(run, arm, specs):
    """outputs y[row][read end] of the third slot, and the run"""
    r = run(M.Job(arm.cell(), held_rows(arm, specs), "G", nslots=3)); assert not r["dead"].any(); return r[arm.out][:, :3, 2], r


# ------------------------------------------------------------------ row files (as part 1's rows4.store, with the inputs x)
LABELS = ("tag", "set", "kind", "group", "arm", "arm_number", "W_over_W0", "friction_ps", "clock", "noise_scale", "seed"); PHYS = ("form", "fast", "lv0", "lv1", "gc", "lc", "kappa", "tau", "W")


def head(arm, job, **extra):
    c = job.cell
    return dict(code="first", program="cell4.py + card4.py", arm=arm.name, law=job.law, read="strip over the last %g nm of each end, odd part (plan 3, 1.4)" % c.strip if c.strip else "wall, odd part (plan 2, 1.5)", read_ends=READS, slots=job.nslots, slot=M.SLOT, Tset=job.Tset, cells=c.N, dx_nm=c.dx * M.LU, lengths_nm=list(c.lengths), stack_nm=list(c.stack), k_edge_nm=c.edge, strip_nm=c.strip, slit_nm=c.slit,
                steps_per_half_period=job.npp, dt=job.dt, hold_steps=job.hold, noise_sigma_nm=job.sigma, layout="y_re, y_im: [row][read end][slot]; y = Im((y_re + i y_im) exp(i w0 t))", **extra)


def store(name, what, arm, job, r, keys=(), extra=None, groups=None):
    """row file c2_rows\\<name>.json; keys: further labels of a row; the output of a slot is null when the row was lost before the end of its read period"""
    f = os.path.join(ROWS, name + ".json"); ends = job.reads.reshape(len(M.TR5), job.nslots)[:3]; gone = np.array([ends > t if np.isfinite(t) else np.zeros_like(ends, bool) for t in r["dead_t"]]); z = lambda k: np.where(gone, np.nan, r[k][:, :3]); y = z(arm.out)
    d = dict(what=what, job=head(arm, job, **(extra or {})), rows=[dict({k: x[k] for k in LABELS}, **{k: x[k] for k in keys}, levels=num(x["lam"], 15), **{k: x[k] for k in PHYS}) for x in job.rows], y_re=num(y.real), y_im=num(y.imag))
    if groups is not None:
        d["groups"] = groups
    if arm.has_strip:
        w = z("Z"); d["wall_re"], d["wall_im"] = num(w.real), num(w.imag)
    d.update(umax=num(r["umax"]), hmin=num(r["hmin"]), lost=[bool(x) for x in r["dead"]], lost_at=num(r["dead_t"]), seconds_on_the_card=r["seconds"], time=now()); h = write(f, d)
    print("c2_rows\\%s.json: %d rows of %d slots, %.1f s on the card, rows lost %d, largest speed %.4f, lowest density %.4f, %s, sha256 %s" % (name, job.B, job.nslots, r["seconds"], int(r["dead"].sum()), np.nanmax(r["umax"]), np.nanmin(r["hmin"]), now(), h), flush=True)


def rows_of(name):
    """a row file read back: (dictionary, y[row, read end, slot])"""
    d = load(ROWS, name + ".json"); a = lambda k: np.array(d[k], float); return d, a("y_re") + 1j * a("y_im")


def all_seeds():
    """seeds of every row with noise in c2_rows"""
    return [r["seed"] for f in sorted(os.listdir(ROWS)) if f.endswith(".json") for r in load(ROWS, f)["rows"] if r["noise_scale"]] if os.path.isdir(ROWS) else []


def check_new(rows):
    """before a run: every row with noise has a seed of its own"""
    a = all_seeds(); n = [r["seed"] for r in rows if r["noise"]]; assert len(set(a + n)) == len(a) + len(n) and all(8000000000 <= x < 9000000000 for x in a + n), "seeds are not all different"
    return len(a) + len(n)
