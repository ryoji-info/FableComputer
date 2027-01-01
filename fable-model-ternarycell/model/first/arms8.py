# -*- coding: utf-8 -*-
"""The arm of Part VIII (PLAN8, 1.2 and 1.4): A85S of Part VII, kinds P and N, level sets H and L, a clock factor per slot, an error eps of the length.  Written 27 December 2026.
Values: common\\plan8_values.json (Part VIII) and, for the arm itself, part7\\model3\\common\\plan3_values.json (read only).
  cell(eps)                            the cell (cell8.Cell) of an arm whose every length along the arm is (1 + eps) times the nominal one; the same 214 cells of the grid for every eps
  row(kind, levels, g, fr, ...)        one arm row (a dict for cell8.Job); levels: "H" or "L" per slot (one letter: held), or numbers from 0 (L) to 1 (H); g: clock factor per slot
Side contact of an arm with eps: the contact is (1 + eps) times as long and keeps its 150 ohm um at each edge, so g_c = 0.5279 (1 + eps) and the conductance per area under it is unchanged (a reading of 1.4: notes.md)."""
import json
import os

import cell8 as M

COMMON8 = os.path.normpath(os.path.join(M.HERE, "..", "common")); COMMON3 = os.path.normpath(os.path.join(M.HERE, "..", "..", "..", "part7", "model3", "common"))
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
V8, V3 = load(COMMON8, "plan8_values.json"), load(COMMON3, "plan3_values.json"); MOD = V8["model"]
READS, READ = [float(x) for x in MOD["read_ends_stored"]], float(MOD["read_end"]); RE = READS.index(READ)
FR = {k: dict(ps=float(k), tau=float(v["tau_units"]), clock=float(v["clock_A85S"])) for k, v in MOD["friction"].items()}
KINDS = {k: {e: float(a) for e, a in v.items()} for k, v in V8["arm"]["kinds"].items()}
SETS_LV = {k: {e: float(v[e]) for e in ("Si", "SoL", "SoR")} for k, v in V8["arm"]["level_sets"].items()}
LAM = {"L": 0.0, "H": 1.0}
_d, _s = V3["arm_A85"], V3["arm_A85S"]; LENGTHS = tuple(float(_d["lengths_nm"][k]) for k in ("inner_S", "gap", "outer_S")); STACK = tuple(float(v) for v in _d["stack_nm"]); GC, LC = float(_d["contact"]["g_c_at_W0"]), float(_d["contact"]["l_c_nm"]); STRIP, SLIT = float(_s["strip_nm"]), float(_s["slit_nm"]); CELLS = 214
# the plan of Part VIII says the same as Part VII's
assert READS == M.TR5[:3] and M.SLOT == MOD["slot_units"] and FR["0.85"]["tau"] == M.TAU["85"] and FR["0.40"]["tau"] == M.TAU["40"] and MOD["law"] == "G" and _d["clock"]["form"] == "V"
assert KINDS["P"] == {k: float(v) for k, v in _d["clock"]["electrodes"].items()} and KINDS["N"] == {k: -v for k, v in KINDS["P"].items()}
assert SETS_LV["L"] == {k: float(v) for k, v in _d["levels"]["bit0"].items()} and SETS_LV["H"] == {k: float(v) for k, v in _d["levels"]["bit1"].items()}
assert all(FR[k]["clock"] == V3["amendments"]["A3_strip_clocks"][k]["nominal_clock"] for k in FR) and STRIP + SLIT == _s["clock_ends_before_each_end_nm"] and V3["model"]["noise_sigma_nm"] == MOD["noise_sigma_nm"] == 15


def cell(eps=0.0, k=1):
    f = 1.0 + eps; c = M.Cell("mirror", tuple(v * f for v in LENGTHS), STACK, N=k * CELLS, strip=STRIP * f, slit=SLIT * f)
    if eps == 0 and k == 1:
        assert M.Cell("mirror", LENGTHS, STACK, strip=STRIP, slit=SLIT).N == CELLS
    return c


def row(kind, levels, g, fr="0.85", eps=0.0, noise=0.0, seed=0, clock=None, lv0=None, lv1=None, **kw):
    """levels and g: one value per slot"""
    clock = FR[fr]["clock"] if clock is None else clock; lam = [LAM[v] if isinstance(v, str) else float(v) for v in levels]; assert len(lam) == len(g)
    r = dict(form="V", fast={e: a * clock for e, a in KINDS[kind].items()}, lv0=lv0 or SETS_LV["L"], lv1=lv1 or SETS_LV["H"], lam=lam, g=[float(x) for x in g], gc=GC * (1 + eps), lc=LC * (1 + eps), kappa=float(MOD["kappa"]), W=float(MOD["W0_um"]), tau=FR[fr]["tau"], noise=float(noise), seed=int(seed))
    r.update(kw)
    return r


def job(rows, eps=0.0, nslots=17, k=1):
    return M.Job(cell(eps, k), rows, "G", nslots=nslots, npp=400 * k, dec=2 * k, hold=None)


if __name__ == "__main__":
    for e in (-0.02, 0.0, 0.02):
        c = cell(e); print("eps %+.2f: %d cells of %.5f nm, half length %.3f nm, strip weights %d (sum %.15f), contact %.4f long, integral of its profile %.9f, step/cell %.5f" % (e, c.N, c.dx * M.LU, c.L * M.LU, len(c.sw), c.sw.sum(), LC * (1 + e), c.contact(LC * (1 + e)).sum() * c.dx, M.TP / 400 / c.dx))
    print("friction", FR, "kinds", KINDS, "levels", SETS_LV)
