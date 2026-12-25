# -*- coding: utf-8 -*-
"""Stage B, part B3: the closed pumped cells (mirrored, no contact) under the laws M and G.  Written 24 December 2026.  Only through common\\with_gpu.py, except "table".
  b_closed.py run [cell ...]     cells run_B, cell_W (plan2_values.json) and law_G_closed, law_G_loaded (gain\\cells_law_G.json; law_G_loaded without its load, which this code does not have)       b_B3_<cell>.json
  b_closed.py fine [cell ...]    the same on twice the cells                                                                                                                               b_B3_<cell>_fine.json
  b_closed.py table [cell ...]   prints what the files hold

(a) steady pump (raised cosine of 6 units, then constant): state that repeats itself without a 1-THz wave, matrix of one pump period for the odd waves, phasors of a small odd wave period by period, run from rest with an odd
    start wave of 0.002 sin(pi x / 2 L) (b_pump.analyse);
(b) one slot from rest inside the clock's window: input +a on SoR, -a on SoL, 1 THz, a = 0.01, phases 0 and 90 degrees; output = odd part of y (Part VI's y) over the carrier period that ends at 38.864, less the run
    without an input, over a; singular values of the 2 x 2 response.  Stored: the phasor for 14 carrier periods, the tenth ends at 38.864."""
import json
import os
import sys
import time

import numpy as np

import b_card as C
import b_pump as B
import card3
import cell3 as M
import pump3
from cell3 import HERE, TC

LANE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gain", "cells_law_G.json")
PLAN = {"law_G_loaded": dict(rate_scales=[0, 1.0], slot_scales=[0, 0.9, 1.0, 1.05])}
READ, KREAD = 38.864, 9


def block(name):
    if name in ("run_B", "cell_W"):
        return pump3.pumped(name)[2]
    d = json.load(open(LANE, encoding="utf-8")); assert d["status"] == "READY"
    return dict(d[name], **PLAN.get(name, {}))


def build(name, k=1):
    d = block(name); ln = d["half_lengths_nm"]; g = lambda N: M.Cell("mirror", (ln["Si"], ln["gap"], ln["So"]), d["stack_nm"], N=N); c = g(None); c = g(c.N * k) if k > 1 else c
    row = lambda s: dict(form="V", lv0=dict(d["levels"]), fast=[dict(v, a=v["a"] * s) for v in d["voltages_at_scale_1"] if s]); hs = 1.0 + sum(np.abs(c.W[e]) * max(a, 0) for e, a in d["levels"].items()); npp = pump3.steps_for(c, hmax=max(1.5, 1.35 * float(hs.max())))
    return c, row, d, npp


def slots(c, row, scales, law, npp, a=0.01):
    rows = []; f = npp // 400
    for s in scales:
        for ph in (None, 0.0, 90.0):
            r = row(s); rows.append(dict(r, fast=list(r["fast"]) + ([] if ph is None else [dict(electrode="SoR", THz=1, a=a, phase_deg=ph), dict(electrode="SoL", THz=1, a=-a, phase_deg=ph)])))
    reads = M.TSET + READ + (np.arange(14) - KREAD) * TC; job = M.Job(c, rows, law, nslots=1, npp=npp, dec=2 * f, env="slots", reads=reads, tend=M.TSET + 58.0); q = card3.run(job, chunk=2 * npp); out = []
    for i, s in enumerate(scales):
        k = slice(3 * i, 3 * i + 3); Y = q["Y"][k]; d = (Y[1:, KREAD] - Y[0, KREAD]) / a; ok = bool(np.isfinite(d).all()); sv = np.linalg.svd(np.array([[d[0].real, d[1].real], [d[0].imag, d[1].imag]]), compute_uv=False) if ok else (None, None)
        out.append(dict(scale=float(s), input_a=a, rows=["no input", "phase 0", "phase 90"], read_ends_after_the_start_of_the_slot=(reads - M.TSET).tolist(), read_index=KREAD, Y=[B.cx(y) for y in Y], Y_right=[B.cx(y) for y in q["Yr"][k]], Y_left=[B.cx(y) for y in q["Yl"][k]], response=[[float(x.real), float(x.imag)] for x in d] if ok else None,
                        gain_largest=B.num(sv[0]), gain_smallest=B.num(sv[1]), umax=float(q["umax"][k].max()), density_min=float(q["hmin"][k].min()), umax_per_carrier_period=q["um"][:, k].max(1).tolist(), lost=bool(q["dead"][k].any())))
    return out


def run(names, k=1):
    for name in names:
        c, row, d, npp = build(name, k); npp *= 1 if k == 1 else 1; t = time.time(); res = []; f = os.path.join(HERE, "b_B3_%s%s.json" % (name, "" if k == 1 else "_fine"))
        for law in "MG":
            job = C.steady(c, [row(s) for s in d["rate_scales"]], law, npp); a = B.analyse(job, 0.0, odd=True, runs=79 if k == 1 else 0); res.append(dict(law=law, rates=[dict(scale=float(s), **x) for s, x in zip(d["rate_scales"], a)], one_slot=slots(c, row, d["slot_scales"], law, npp)))
        json.dump(dict(cell=name, cells=c.N, npp=npp, k_edge_nm=10, plan=d, time=time.strftime("%Y-%m-%d %H:%M:%S"), laws=res), open(f, "w", encoding="utf-8"), allow_nan=False); print("%s: %d cells, %d steps per half period, %.0f s" % (os.path.basename(f), c.N, npp, time.time() - t), flush=True); table([name], k)


def table(names, k=1):
    v = lambda x, f="%.4f": "-" if x is None else f % x
    for name in names:
        x = json.load(open(os.path.join(HERE, "b_B3_%s%s.json" % (name, "" if k == 1 else "_fine")), encoding="utf-8")); e = x["plan"].get("expected_law_M") or x["plan"].get("expected_law_G") or x["plan"].get("law_G") or {}; print("\n%s, %d cells, %d steps; expected: %s" % (name, x["cells"], x["npp"], json.dumps(e)[:900]))
        for l in x["laws"]:
            for r in l["rates"]:
                z = lambda n, a, b: B.slope_of(r[n], a, b) if n in r else None
                print("  law %s rate, scale %.2f: matrix %s per ps at %s THz%s | phasors, sine start %s (periods 20-39), wave start %s (0-9) | speed %s, density %s, residual %s | from rest: speed %s, density %s%s | other waves %s" % (l["law"], r["scale"], v(r.get("rate_matrix"), "%+.4f"), v(r.get("frequency_THz"), "%.3f"), " (in step)" if r.get("in_step_with_the_pump") else "",
                      v(z("Z_sine_start", 20, 40), "%+.4f"), v(z("Z_wave_start", 0, 10), "%+.4f"), v(r["umax"]), v(r["density_min"], "%.3f"), v(r["residual"], "%.0e"), v(r["run_from_rest"]["umax"]) if "run_from_rest" in r else "-", v(r["run_from_rest"]["density_min"], "%.3f") if "run_from_rest" in r else "-", " LOST" if r.get("run_from_rest", {}).get("lost") else "", [["%.2f" % p, "%.2f" % q] for p, q in r.get("rates", [])[:4]]))
            for s in l["one_slot"]:
                print("  law %s slot, scale %.2f: gain %s, %s; response %s; speed %.4f, density %.3f%s" % (l["law"], s["scale"], v(s["gain_largest"], "%.3f"), v(s["gain_smallest"], "%.3f"), [["%.3f" % p for p in q] for q in s["response"] or []], s["umax"], s["density_min"], " LOST" if s["lost"] else ""))


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:] or ["run_B", "cell_W", "law_G_closed"]
    if what in ("run", "fine"):
        run(rest, 2 if what == "fine" else 1)
    elif what == "table":
        table(rest)
    else:
        sys.exit(__doc__)
