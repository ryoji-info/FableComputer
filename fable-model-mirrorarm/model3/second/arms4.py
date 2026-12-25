# -*- coding: utf-8 -*-
"""One arm row of round 3: the arm A85 (or A85S with the strip read), any width, any level per slot, any clock, friction time, noise scale and seed; run in batches on the card and stored.

    r = spec("A85", lam, friction_ps, clock, width=1.0, scale=0, seed=None, **labels)      lam: 17 (or any number of) levels lambda, 0 = bit 0, 1 = bit 1; labels: anything that is to be stored with the row
    rows = run_rows([r, ...])                                                                on the card (through with_gpu.py); the same rows, each with its outputs (keys below)
    f = store("rows", "name", rows, info)                                                    a row file (layout: ROWS3.md)

Model terms (PLAN3.md, 1.1 to 1.4):
  width W = width x W0: every random term times sqrt(W0/W) (the thermal strength is k_B T per width, so the program's width in um is 0.686 x width / scale^2), contact g_c = 0.5279 W0/W;
  level lambda: every S gate at (1 - lambda) x (bit-0 value) + lambda x (bit-1 value), so lambda = 0 and 1 are the bits to the last digit; between two slots the plan's edge (51.0 to 57.0);
  A85S: strip of 60 nm over each end, slit of 10 nm, clock's profile ends 70 nm before each end, read = odd part of the two strip means.
Outputs of a row: y[slot][read end] (complex; the read that decides), y_right, y_left (the two ends apart), for A85S also y_wall (odd part of the wall read of plan 2, 1.5), lost, lost_at, umax, density_min (all cells and steps up
to a loss), the same per slot.
Subagent "second" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import hashlib
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENDS = [38.864, 42.864, 46.864]                                             # the read ends that are stored
NSLOT, SLOT = 17, 58.581193853837874
W0_UM, GC0, LC, LENGTHS = 0.686, 0.5279, 160.0, (240.0, 60.0, 85.0)        # width of a standard arm, conductance and length of its contact, inner S gate / gap / outer S gate
BIT = dict(Si=(-0.20, 1.00), SoL=(1.00, 0.20), SoR=(1.00, 0.20))            # level at bit 0, at bit 1
TAU = {0.85: 3.4359, 0.40: 1.6169}
STRIP = dict(A85={}, A85S=dict(strip=60.0, slit=10.0))
PER = 272                                                                   # rows of one batch on the card (8 x 34)

say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()


def spec(arm_type, lam, friction_ps, clock, width=1.0, scale=0, seed=None, gc=None, **labels):
    assert arm_type in STRIP and friction_ps in TAU and (scale == 0) == (seed is None)
    return dict(labels, arm_type=arm_type,lam=[float(x) for x in lam], friction_ps=friction_ps, clock=float(clock), W_over_W0=float(width), noise_scale=scale, seed=None if seed is None else int(seed), g_c=float(GC0 / width if gc is None else gc),
                W_um_noise=None if scale == 0 else W0_UM * width / scale ** 2)


def levels(lam):
    return {g: [(1.0 - x) * a + x * b for x in lam] for g, (a, b) in BIT.items()}


def geometry(arm, times=1):
    import cell4 as C
    return C.mirror(C.cells_for(LENGTHS) * times, LENGTHS, **STRIP[arm])


def model_row(r):
    """the row in the terms of cell4.row"""
    import cell4 as C
    return C.row(levels(r["lam"]), [("TL", 1, -r["clock"]), ("TR", 1, r["clock"])] if r["clock"] else (), "V", law="G", tau=TAU[r["friction_ps"]], gc=r["g_c"], lc=LC, kappa=0.45, carry=True, W=r["W_um_noise"], seed=r["seed"], sigma=15.0)


def outputs(o, tab, geo, arm, nslot, ends=ENDS):
    """reads of one batch as arrays [row][slot][read end]: y, y_right, y_left and, with a strip, y_wall"""
    import cell4 as C
    z = C.reads(o, tab, nslot, names=("y", "strip") if geo.nstrip else ("y",), ends=ends); m = z["strip" if geo.nstrip else "y"]; d = dict(y=C.output(m, geo), y_right=m[..., 0], y_left=m[..., 1])
    if geo.nstrip:
        d["y_wall"] = C.output(z["y"], geo)
    return d


def run_rows(rows, times=1, m=None, nslot=NSLOT, tend=None, per=PER, ends=ENDS):
    """runs the rows on the card (rows of the two arm types in batches of their own) and returns them with their outputs, in the same order; also a list with the facts of every batch"""
    import torch
    torch.set_num_threads(2); torch.set_grad_enabled(False)
    import cell4 as C, cell4_gpu as G
    out = [None] * len(rows); info = []
    for arm in STRIP:
        ids = [i for i, r in enumerate(rows) if r["arm_type"] == arm]
        for a in range(0, len(ids), per):
            idx = ids[a:a + per]; g = geometry(arm, times); k = G.Kernel3(g, [model_row(rows[i]) for i in idx], m=m, nslot=nslot); o = k.run(nslot * C.SLOT + 1.0 if tend is None else tend, C.log); d = outputs(o, k.T, g, arm, nslot, ends); tl = C.lost_at(o); um, lo = C.extremes(o, tl)
            slot = np.minimum(((o["t"] - 0.5 * C.BLK * o["dt"]) // C.SLOT).astype(int), nslot); ums = np.stack([np.nanmax(o["umax"][slot == s], 0) for s in range(nslot)], 1); los = np.stack([np.nanmin(o["low"][slot == s], 0) for s in range(nslot)], 1)
            pl = C.place(o, g, tl) if g.nstrip else None                    # A85S: where and when the row has its largest speed and its lowest density
            for j, i in enumerate(idx):
                lost = bool(np.isfinite(tl[j])); f = lambda x: round(float(x), 6) if np.isfinite(x) else None; lam = rows[i]["lam"]
                at = {} if pl is None else {n: dict(x_nm=float(x[j]), t=float(t[j]), slot=int(t[j] // C.SLOT), bit=lam[min(int(t[j] // C.SLOT), len(lam) - 1)]) for n, (x, t) in zip(("umax_at", "density_min_at"), pl)}
                out[i] = dict(rows[i], lost=lost, lost_at=float(tl[j]) if lost else None, umax=float(um[j]), density_min=float(lo[j]), umax_slots=[f(x) for x in ums[j]], density_min_slots=[f(x) for x in los[j]], **at, **{n: v[j] for n, v in d.items()})
            info.append(dict(arm_type=arm, cells=g.n, dx_nm=g.dx * C.LU, blocks_per_row=k.parts, rows=len(idx), m=k.T.m, m_needed=k.T.m_need, dt=o["dt"], nsteps=int(o["nsteps"]), seconds=o["seconds"])); k.close()
            say("   %s: %d rows on %d cells (%d blocks per row), m %d (needed %d), %d steps, %.0f s, %d rows lost; largest speed %.4f, lowest density %.4f" % (arm, len(idx), g.n, info[-1]["blocks_per_row"], info[-1]["m"], info[-1]["m_needed"], o["nsteps"], o["seconds"], int(np.isfinite(tl).sum()), um.max(), lo.min()))
    return out, info


# ---------------------------------------------------------------- row files
def pack(z):
    """complex array -> nested lists [re, im] with 12 decimals; what is not finite -> [null, null]"""
    if np.ndim(z) == 0:
        return [round(float(z.real), 12), round(float(z.imag), 12)] if np.isfinite(z) else [None, None]
    return [pack(x) for x in z]


def unpack(v):
    a = np.array(v, float); return a[..., 0] + 1j * a[..., 1]


CPLX = ("y", "y_right", "y_left", "y_wall")


def store(folder, name, rows, info, **head):
    """writes rows of run_rows into <folder>\\<name>_NN.json (first free number); returns the file"""
    d = os.path.join(HERE, folder); os.makedirs(d, exist_ok=True); i = 1
    while os.path.exists(os.path.join(d, "%s_%02d.json" % (name, i))):
        i += 1
    f = os.path.join(d, "%s_%02d.json" % (name, i)); res = dict(code="second", made_by="driver", module="cell4_gpu.py", finished=time.strftime("%Y-%m-%d %H:%M:%S"), read_ends=ENDS, slot=SLOT, layout="rows[i].y[slot][read end] = [re, im]; see ROWS3.md", runs=info, **head)
    res["rows"] = [{k: (pack(v) if k in CPLX else v) for k, v in r.items()} for r in rows]; json.dump(res, open(f + ".tmp", "w"), allow_nan=False); os.replace(f + ".tmp", f); say("   stored %s, %d rows, SHA-256 %s" % (os.path.basename(f), len(rows), sha(f))); return f


def load(f):
    """rows of a file, the outputs as complex arrays [slot][read end]"""
    d = json.load(open(f, encoding="utf-8"))
    for r in d["rows"]:
        for k in CPLX:
            if k in r:
                r[k] = unpack(r[k])
        r["file"] = os.path.basename(f)
    return d


def seconds(nrows, slots=NSLOT, times=1):
    """estimate of the time on the card: 34 rows of 17 slots take about 21.6 s (round 2, 518 cells, law G)"""
    return 3.0 + 21.6 * math.ceil(nrows / 34) * slots / 17 * (times ** 2 * 2.6 / times if times > 1 else 1)
