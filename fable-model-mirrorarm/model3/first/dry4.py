# -*- coding: utf-8 -*-
"""Dry run of the chain store -> freeze -> count -> second reader on made-up outputs with a known answer.  No run of the cell, no real number.  Written 24 December 2026.
Everything goes into the folder dry\\ (its files are marked as made up).  Made-up outputs: y = P0 or P1 (strip: other ones), plus 0.0005 x the bit before, plus noise of 0.004 per quadrature and arm at scale 1 (0.008 at scale 2).  Some slots are pushed over a threshold and one row is lost on purpose; the counts must find exactly these."""
import json
import os
import shutil

import numpy as np

import cell4 as M
import rows4 as R

DRY = os.path.join(M.HERE, "dry"); os.makedirs(DRY, exist_ok=True); R.ROWS = os.path.join(DRY, "rows"); R.HERE = DRY; R._cache.clear()
P0, P1 = 0.6177 * np.exp(-1j * np.deg2rad(147.03)), 0.6826 * np.exp(-1j * np.deg2rad(90.58)); step = P1 - P0; push = {}


def fake(s, what):
    rows = R.plan(what, s); R.check_new(rows); job = M.Job(s.arm.cell(), rows, "G", nslots=R.NS); B = job.B; rng = np.random.default_rng(99); lam = np.array([r["lam"] for r in rows]); prev = np.concatenate([lam[:, :1], lam[:, :-1]], 1)
    y = np.repeat((P0 + lam * step + 0.0005 * prev)[:, None], 5, 1); nz = np.array([r["noise"] for r in rows])[:, None, None] * 0.004; y = y + nz * (rng.standard_normal(y.shape) + 1j * rng.standard_normal(y.shape)); dead_t = np.full(B, np.nan)
    if (s.name, what) == ("G3-85", "random1"):                        # group 3, slot 5: one level up; group 7, slot 9: two levels down or up; row of group 11, arm b lost at the start of slot 10
        t = lam[9:12, 5].sum(); d = 1 if t < 3 else -1; y[9, :, 5] += d * step; push["G3-85 random1"] = [[3, 5, int(t), int(t + d)]]
        t = lam[21:24, 9].sum(); d = 2 if t < 2 else -2; y[21, :, 9] += d * step; push["G3-85 random1"].append([7, 9, int(t), int(t + d)]); dead_t[34] = job.Tset + 10 * M.SLOT + 1.0
    z = dict(Z=y, S=y * 0.99 if s.arm.has_strip else y, umax=np.full(B, 0.35), hmin=np.full(B, 0.47), dead=~np.isnan(dead_t), dead_t=dead_t, seconds=0.0); f = os.path.join(R.ROWS, "%s_%s.json" % (what, s.name)); R.store(f, s, job, z, dict(MADE_UP="outputs of dry4.py, no run"))


if __name__ == "__main__":
    shutil.rmtree(R.ROWS, ignore_errors=True)
    for f in os.listdir(DRY):
        if f.endswith(".json"):
            os.remove(os.path.join(DRY, f))
    names = ["G3-85", "G7-40", "HS-85"]
    for n in names:
        s = R.BY[n]; fake(s, "tune"); R.freeze([n]); R.freeze([n])
        for w in R.TESTS if s.n == 3 else R.TESTS[:2]:
            fake(s, w)
    json.dump(dict(sets=[]), open(os.path.join(DRY, "c0_first.json"), "w")); d = {x["name"]: x for x in R.result()}
    for n in names:
        for t in d[n]["tests"]:
            print(n, t["kind"], t["noise_scale"], "read %d of %d, rows lost %d %s, wrong level %d, wrong %s, wrong slots %s, F %s, spread %.5f (expected near %.5f), lowest right %.3f" % (t["slots_read"], t["slots_planned"], t["rows_lost"], t["lost_rows"], t["wrong_level"], t["wrong"], t["wrong_slots"], np.round(t["F"], 1).tolist(), t["spread"], 0.004 * t["noise_scale"] * R.BY[n].n ** 0.5, t["lowest_right"]), {k: t[k] for k in ("wrong_AND", "slots_AND", "wrong_OR", "slots_OR", "first_slots_after_a_change") if k in t})
        print(n, "works:", d[n]["works"], "inside:", d[n]["occurred_levels_inside_bounds"])
    print("pushed on purpose [group, slot, true level, level after]:", push)
    import check_reader as C
    C.HERE = DRY; out = []
    for S in d.values():
        n = len(S["arms"]); nf = C.grouped(C.rows("tune_%s.json" % S["name"]), clock=S["clock"], noise_scale=0); c = C.cut(nf); print(S["name"], "second reader: largest difference of a threshold or margin %.1e, theta %s" % (max(abs(a - b) for a, b in zip(c[2] + c[3], S["thresholds"] + S["margins"])), c[0] == S["theta_deg"]))
        for T in S["tests"]:
            f = {"random": "random%d", "program_mode_1": "mode1_%d", "program_mode_2": "mode2_%d"}[T["kind"]] % T["noise_scale"]; r = C.rows("%s_%s.json" % (f, S["name"])); q = C.count(c, C.grouped(r, noise_scale=T["noise_scale"]), C.grouped(r, noise_scale=0), n); out.append(q["slots"] == T["slots_read"] and q["wrong_level"] == T["wrong_level"] and q["wrong"] == T["wrong"] and abs(q["spread"] / T["spread"] - 1) < 1e-9 and abs(q["lowest_right"] / T["lowest_right"] - 1) < 1e-9)
    print("second reader gives the driver's counts in %d of %d made-up tests" % (sum(out), len(out)))
