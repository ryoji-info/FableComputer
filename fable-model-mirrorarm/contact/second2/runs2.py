# -*- coding: utf-8 -*-
"""The batches without noise of the second part: regression against this morning, the added held states, the small clock with more drift.

usage (through common/with_gpu.py):   python runs2.py regress held2          the regression; the held states are run only if it passes
                                      python runs2.py small2
Results raw: raw/<name>.json.  A batch that is stored is not run again.  held2_second.json and small2_second.json are written by tables2.py.
Same engine as this morning for these batches: contact_second.Engine (here with the smallest density added, engine2.Ref2), 240 grid cells, m = 1751 (small2: 1843).
Subagent "second2", 23 December 2026 (Claude Opus 5.6)."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import torch

torch.set_num_threads(2)
import engine2 as E

C = E.C
RAW = os.path.join(HERE, "raw"); OLD = os.path.join(HERE, "..", "second", "raw")
PL = C.PLAN; ADD = PL["added_2026_12_23"]
LEV = [PL["levels"]["bit0"], PL["levels"]["bit1"]]; DES = PL["designs"]


def go(name, items, nslot, engine=E.Ref2, dev="cuda", keep=True, m=1751):
    """items: [(settings to store, row)]"""
    fn = os.path.join(RAW, name + ".json")
    if keep and os.path.exists(fn):
        C.log(name, "is there already"); return json.load(open(fn, encoding="utf-8"))
    t0 = time.time(); eng = engine([r for _, r in items], dev=dev, ncell=240, m=m)
    if eng.m < eng.m_need:
        raise SystemExit("time step too long for a row: m %d, needed %d" % (eng.m, eng.m_need))
    C.log(name, "rows", len(items), "m", eng.m, "needed", eng.m_need, "Newton", max(eng.newton_res)); t1 = time.time()
    res = eng.run(nslot * C.P.SLOT + 1.0, use_graph=dev == "cuda", log=C.log); t2 = time.time()
    rows = [dict(meta, J=r["J"], l1=r["l1"], clk=r["clk"], noise=r["noise"], ends={k: r[k] for k in ("R", "Rlaw") if k in r}, **x) for (meta, r), x in zip(items, E.read(eng, res, nslot))]
    out = dict(name=name, device=dev, engine=engine.__name__, cells=240, m=eng.m, m_need=eng.m_need, dt=eng.dt, nsteps=res["nsteps"], seconds_setup=t1 - t0, seconds_run=t2 - t1, ms_per_step=1000 * (t2 - t1) / res["nsteps"],
               read_ends=C.RT, slot=C.P.SLOT, nslot=nslot, finished=time.strftime("%Y-%m-%d %H:%M:%S"), rows=rows)
    os.makedirs(RAW, exist_ok=True)
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    C.log(name, "stored; %.3f ms per step, %.0f s in all; failed: %d rows" % (out["ms_per_step"], time.time() - t0, sum(r["failed"] for r in rows)))
    return out


def held_row(d, R, law, clock, bit):
    kw = dict(R=R, Rlaw=law) if law else dict(R=R)
    return C.row(LEV[bit], clock, DES[d]["bias_of_threshold"], **kw)


# ---------------------------------------------------------------- A: this morning's numbers again
def regress():
    old = {(r["design"], r["contact"], r["clock"], r["bit"], r["variant"]): r for r in json.load(open(os.path.join(OLD, "held_240.json"), encoding="utf-8"))["rows"]}
    want = [(d, R, law, c, b) for d, clocks0, clocks in (("N", (0.140, 0.400), (0.140, 0.320)), ("D", (0.060, 0.140), (0.060, 0.260)))
            for R, law, cl in ((0, 0, clocks0), (57.2, 0, clocks), (57.2, 0.5, clocks)) for c in cl for b in (0, 1)]
    items = [(dict(design=d, contact=R, law=law, clock=c, bit=b), held_row(d, R, law, c, b)) for d, R, law, c, b in want]
    cz = lambda r: np.array([[complex(*z) for z in zk] for zk in r["Z"]]); ok = True
    ref = go("regress_reference", items, 3); fast = go("regress_fast", items, 3, engine=E.Fast2)
    worst = [0, 0, 0, 0, 0]
    print("\nregression: %d held rows of this morning's raw/held_240.json (graphics processor both times), three slots, five read ends" % len(items))
    for i, w in enumerate(want):
        o = old[w[0], w[1], w[3], w[4], "contact follows the density" if w[2] else "main"]; a, f = ref["rows"][i], fast["rows"][i]
        d = [np.abs(cz(a) - cz(o)).max(), abs(a["umax_run"] - o["umax_all"]), abs(a["umax_x0"] - o["umax_x0"]), np.abs(cz(f) - cz(o)).max(), abs(f["umax_run"] - o["umax_all"])]
        same_input = a["l1"] == o["l1"] and a["J"] == o["J"] and a["clk"] == o["clk"] and {k: v for k, v in a["ends"].items() if v} == {k: v for k, v in o["ends"].items() if v}
        ok &= same_input and max(d[:3]) <= 1e-12 and d[3] < 1e-7 and not a["failed"]; worst = [max(x, y) for x, y in zip(worst, d)]
        print("  %s %5g ohm um, law %.1f, clock %.3f, bit %d: drain wave %.1e, fluid speed %.1e, at x = 0 %.1e | faster step: drain wave %.1e, fluid speed %.1e%s | smallest density %.3f" % (*w, *d, "" if same_input else "  INPUT DIFFERS", a["density_min"]))
    print("largest differences: reference step: drain wave %.1e, fluid speed %.1e, at x = 0 %.1e; faster step: drain wave %.1e, fluid speed %.1e" % tuple(worst))
    print("regression " + ("passed (limit 1e-12 for the reference step)" if ok else "FAILED"), flush=True)
    if not ok:
        raise SystemExit("regression failed: nothing new is run")


# ---------------------------------------------------------------- B: added held states
def held2():
    H = ADD["held_states_added"]; items = []
    cases = [(R, 0) for R in H["one_R"]] + [(R, a) for a in H["law_exponents"] for R in H["law_contacts"]]
    for d in "ND":
        for R, law in cases:
            for c in DES[d]["held_clocks"]:
                for b in (0, 1):
                    items.append((dict(design=d, contact=R, law=law, clock=c, bit=b), held_row(d, R, law, c, b)))
    go("held2", items, 3)


# ---------------------------------------------------------------- C: small clock with more drift
def small2():
    S = ADD["small_signal_added"]; items = []
    for J in (0.0, S["J"]):
        for R in S["contacts"]:
            for s in S["levels"]:
                r = C.row(s, S["clock"], 0.0, nslot=6, win=False, R=R); r["J"] = J
                items.append((dict(contact=R, level=s, clock=S["clock"], drive="steady"), r))
    go("small2", items, 6, m=1843)                                              # the code's own rule for the time step (p6core.dt_for) asks for 1843 steps per half carrier period with J = 0.123 and the level -0.20


if __name__ == "__main__":
    J = dict(regress=regress, held2=held2, small2=small2); names = sys.argv[1:]
    if not names or any(n not in J for n in names):
        sys.exit(__doc__)
    for n in names:
        J[n]()
