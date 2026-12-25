# -*- coding: utf-8 -*-
"""The batches of the contact test in Part VI's second code.  Every batch is stored raw in raw/<name>.json: per row its settings, the drain phasors of
every slot at the five read ends, the largest fluid speed in the grid cells (as Part VI takes it) and at x = 0 itself.

usage:  python runs.py <name> [<name> ...] [cpu]          (graphics processor with a CUDA graph; run it through common/with_gpu.py)
names:  t1_held t1_rows                 T1: Part VI's own conditions, stored rows again
        t2_120 t2_240 t2_480            T2: no contact, every correction of the ends alone and together
        held_240 held_480               step 1: held bit states, all contacts and clocks
        small                           step 1: small clock, for the drift gain
        rest                            step 2: noise at rest
        t6                              T6: rows of 17 slots at 200 and 1000 ohm um with thermal noise
A batch that is stored already is not run again (delete raw/<name>.json to repeat it)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import json
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C
RAW = os.path.join(HERE, "raw"); PL = C.PLAN
CONT = PL["contact_ohm_um"]; LEV = [PL["levels"]["bit0"], PL["levels"]["bit1"]]; DES = PL["designs"]
BITS = dict(A=[0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], B=[0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
CASES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]


def go(name, items, nslot, ncell=240, m=None, published=False, dev="cuda", tail=1.0, fast=False, traces=False):
    """items: [(settings to store, row)].  Runs one batch and stores it.  fast: with contact_fast.py, the faster way to write the same step (T7).
    traces: keep the drain density against time as well (raw/<name>_traces.npz)"""
    fn = os.path.join(RAW, name + ".json")
    if os.path.exists(fn):
        C.log(name, "is there already"); return
    if fast:
        import contact_fast as CF
    t0 = time.time(); rows = [r for _, r in items]; eng = CF.FastEngine(rows, dev=dev, ncell=ncell, m=m) if fast else C.Engine(rows, dev=dev, ncell=ncell, m=m, published=published)
    if eng.m < eng.m_need:
        raise SystemExit("time step too long for a row: m %d, needed %d" % (eng.m, eng.m_need))
    C.log(name, "rows", len(items), "grid cells", ncell, "m", eng.m, "needed", eng.m_need, "Newton", max(eng.newton_res)); t1 = time.time()
    res = eng.run(nslot * C.P.SLOT + tail, use_graph=dev == "cuda", log=C.log); t2 = time.time()
    Z, um, uf = C.read_rows(eng, res, nslot)
    out = dict(name=name, device=dev, cells=ncell, m=eng.m, m_need=eng.m_need, dt=eng.dt, nsteps=res["nsteps"], seconds_setup=t1 - t0, seconds_run=t2 - t1, ms_per_step=1000 * (t2 - t1) / res["nsteps"],
               read_ends=C.RT, slot=C.P.SLOT, nslot=nslot, published=published, engine="contact_fast.FastEngine" if fast else "contact_second.Engine", rows=[])
    for i, (meta, r) in enumerate(items):
        out["rows"].append(dict(meta, J=r["J"], l1=r["l1"], clk=r["clk"], noise=r["noise"], ends={k: r[k] for k in ("R", "Rlaw", "form", "drain", "face") if k in r},
                                Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]], umax=float(um[i]), umax_x0=float(uf[i]), umax_all=float(res["um"][i].max()), bad=bool(res["bad"][i])))
    os.makedirs(RAW, exist_ok=True)
    if traces:
        assert np.ptp(res["t"], axis=0).max() == 0; np.savez(os.path.join(RAW, name + "_traces.npz"), t=res["t"][0], y=res["y"].astype(np.float32))
    json.dump(out, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    C.log(name, "stored; %.3f ms per step, %.0f s in all; blown up: %d rows" % (out["ms_per_step"], time.time() - t0, sum(r["bad"] for r in out["rows"])))


def arm(a):
    return [LEV[b] for b in BITS[a]]


# ---------------------------------------------------------------- the batches
def t1_held(name, dev):
    go(name, [(dict(case=t), C.row(s, c, f)) for t, f, c, s in CASES], 3, published=True, dev=dev)


def t1_rows(name, dev):
    """stored rows of the package: final design (phase/r3/runs/arm_A.json: G09 and D1_test), control (control/second/tune.json: C5, C4), each noise-free and with noise"""
    items = []
    def add(src, group, kind, row, mult, seedbase, f, clock):
        for ia, a in enumerate("AB"):
            items.append((dict(src=src, group=group, kind=kind, row=row, arm=a), C.row(0, clock, f, levels=arm(a), noise=mult * C.NOISE, seed=seedbase + ia)))
    for f_, groups in (("phase/r3/runs/arm_A.json", ("G09", "D1_test")), ("control/second/tune.json", ("C5", "C4"))):
        cfg = json.load(open(os.path.join(C.PKG, *f_.split("/"))))["cfg"]; g = {x["group"]: x for x in cfg["groups"]}
        for n in groups:
            rows = g[n]["rows"]
            pick = [r for r in rows if r["mult"] == 0][:1] + [r for r in rows if r["mult"] == 1][:2] + [r for r in rows if r["mult"] == 4][:1]
            for r in pick:
                add(f_, n, r["kind"], r["row"], r["mult"], r.get("seedbase", 0), g[n]["f"], g[n]["A_clk"])
    go(name, items, 17, m=1751, published=True, dev=dev)


T2V = [("density", "published", "start"), ("density", "end", "start"), ("density", "published", "mid"), ("density", "end", "mid"),
       ("pressure", "published", "start"), ("pressure", "end", "mid"), ("both_end", "published", "start"), ("both_end", "end", "mid")]


def t2(name, dev):
    n = int(name.split("_")[1]); v = T2V if n == 240 else T2V[:6] if n == 480 else [T2V[0], T2V[3], T2V[5]]
    go(name, [(dict(case=t, form=a, drain=b, face=c_), C.row(s, c, f, form=a, drain=b, face=c_)) for a, b, c_ in v for t, f, c, s in CASES], 3, ncell=n, dev=dev)


def held(name, dev):
    """step 1: both designs, all contacts and clocks (on 480 grid cells 0 and 57.2 ohm um only); on 240 also the two variants of the plan"""
    n = int(name.split("_")[1]); items = []
    for d in ("N", "D"):
        for r in (CONT if n == 240 else [0, 57.2]):
            for c in DES[d]["held_clocks"]:
                for b in (0, 1):
                    items.append((dict(design=d, contact=r, clock=c, bit=b, variant="main"), C.row(LEV[b], c, DES[d]["bias_of_threshold"], R=r)))
        if n == 240:
            for c in DES[d]["held_clocks"]:
                for b in (0, 1):
                    items.append((dict(design=d, contact=57.2, clock=c, bit=b, variant="contact follows the density"), C.row(LEV[b], c, DES[d]["bias_of_threshold"], R=57.2, Rlaw=0.5)))
                    items += [(dict(design=d, contact=r, clock=c, bit=b, variant="pressure form"), C.row(LEV[b], c, DES[d]["bias_of_threshold"], R=r, form="pressure")) for r in (0, 57.2)]
    go(name, items, 3, ncell=n, m=1751 * n // 240, dev=dev)


def small(name, dev):
    """step 1: clock 0.002, levels 0, -0.20, +0.40, bias 0, 0.5, 0.7; clock on all the time ("steady") and in the slot window ("slot"); six slots"""
    ss = PL["small_signal"]; items = []
    for w in (False, True):
        for r in CONT:
            for f in ss["bias_of_threshold"]:
                for s in ss["levels"]:
                    items.append((dict(contact=r, bias=f, level=s, clock=ss["clock"], drive="slot" if w else "steady"), C.row(s, ss["clock"], f, nslot=6, win=w, R=r)))
    go(name, items, 6, m=1751, dev=dev)


def rest(name, dev):
    """step 2: no clock, no drift, each level held, 8 rows of 17 slots per level and contact; and once more with twice the noise at 57.2 ohm um"""
    items = []
    for ir, r in enumerate(CONT):
        for l in (0, 1):
            base = 9900000 + 10000 * ir + 1000 * l
            for mult in (1, 2) if r == 57.2 else (1,):
                for p in range(1, 9):
                    items.append((dict(contact=r, bit=l, mult=mult, row=p, seed=base + 10 * p), C.row(LEV[l], 0.0, 0.0, nslot=17, noise=mult * C.NOISE, seed=base + 10 * p, R=r)))
    go(name, items, 17, m=1751, dev=dev, fast=True, traces=True)


def t6(name, dev):
    """both designs at their published clocks and at the last clock of their lists, 200 and 1000 ohm um, thermal noise, both arms"""
    items = []
    for d, clocks in (("N", (0.140, 0.400)), ("D", (0.060, 0.320))):
        for r in (200, 1000):
            for c in clocks:
                for ia, a in enumerate("AB"):
                    items.append((dict(design=d, contact=r, clock=c, arm=a), C.row(0, c, DES[d]["bias_of_threshold"], levels=arm(a), noise=C.NOISE, seed=9990000 + ia, R=r)))
    go(name, items, 17, m=1751, dev=dev, fast=True)


JOBS = dict(t1_held=t1_held, t1_rows=t1_rows, t2_120=t2, t2_240=t2, t2_480=t2, held_240=held, held_480=held, small=small, rest=rest, t6=t6)

if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "cpu"]
    if not names or any(n not in JOBS for n in names):
        sys.exit(__doc__)
    for n in names:
        JOBS[n](n, "cpu" if "cpu" in sys.argv else "cuda")
