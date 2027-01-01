# -*- coding: utf-8 -*-
"""g_g1b.py: G1b of lane err's second sitting: the first sitting's own network (net\\ternary.npz), its list of cases finished on the card.

usage: with_gpu.py err_g1b PY_VENV -B -X utf8 g_g1b.py [minutes]       -> card\\g1b_cases.jsonl   (goes on where it stopped)
Runs, in this order, with the first sitting's own rule for draws, positions and seeds (d1_cases.py):
  1. the 45 cases of the first sitting's list that it never reached (fixed errors of D16, D16 without parity and A2: 4 windows,
     512 scored positions, 20 patterns of cell errors, each with its own thermal noise; seeds seed_of(id, draw), cell errors seed + 17);
  2. the cases that it placed by their rate without a run and whose rate lies inside the sweep (1e-9 to 1e-1): 16 windows,
     2,048 positions, 20 draws;
  3. the new cases of the final form of physics\\REPORT.md (card\\g_cases.json, marked new) whose rate lies inside the sweep, and its
     new A8 cases; the others are written with their place (expected wrong reads, or 'above the sweep').
The case list is card\\g_cases.json (made by g_cases.py from the files as they stood at 10:33).  Label: a small ternary network (one program)."""
import os
os.environ["OMP_NUM_THREADS"] = "2"; os.environ["MKL_NUM_THREADS"] = "2"; os.environ["OPENBLAS_NUM_THREADS"] = "2"
import sys, json, time
import torch
import g_common as GC
import g_engine as G

minutes = float(sys.argv[1]) if len(sys.argv) > 1 else 7.0
late = GC.stop_after(minutes)
cs = json.load(open(os.path.join(GC.CARD, "g_cases.json"), encoding="utf-8"))["cases"]
first = {}
for n in sorted(os.listdir(os.path.join(GC.HERE, "out"))):
    if n.startswith("d1_cases_ternary") and n.endswith(".jsonl"):
        for l in open(os.path.join(GC.HERE, "out", n), encoding="utf-8"):
            if l.strip():
                r = json.loads(l); first[r["key"]] = r
st = GC.Store("g1b_cases")
eng = G.Engine("ternary"); e80 = G.Engine("ternary", form="q80")
parts, pos, idx, tgt = GC.held()
z0 = eng.forward(idx); z80 = e80.forward(idx)
h2, h4 = slice(0, None, 2), slice(0, None, 4)
zh2, zh2_80, zh4 = eng.forward(idx[h2]), e80.forward(idx[h2]), eng.forward(idx[h4])
blocks_per_token = sum(m.M * m.N // 32 for m in eng.m.values())


def in_sweep(c):
    return c["kind"] == "reads" and 1e-9 <= c["rate_normal_estimate"] <= 1e-1


todo = []
for c in cs:                                                                   # 1. never reached
    if not c.get("new") and c["id"] not in first:
        todo.append(("never reached by the first sitting", c))
for c in cs:                                                                   # 2. placed, inside the sweep
    r = first.get(c["id"])
    if r is not None and "not_run" in r and in_sweep(c):
        todo.append(("placed by the first sitting, rate inside the sweep", c))
for c in cs:                                                                   # 3. new cases of physics' final form
    if c.get("new"):
        todo.append(("new (physics' final form)", c))
print(len(todo), "cases to do;", sum(1 for _, c in todo if st.has(c["id"])), "done before", flush=True)

for why, c in todo:
    key = c["id"]
    if st.has(key):
        continue
    if late():
        print("time limit of this job reached", flush=True); break
    ex = {k: v for k, v in c.items() if k not in ("table",)}
    ex["why_on_the_card"] = why
    if c["kind"] == "analogue":
        r = GC.run_case(eng, idx, tgt, z0, lambda s: G.Analogue(c["sigma_cell"], s), key, 20, ex, tap=True)
    elif c["kind"] == "reads":
        code, K, mode = G.VERSIONS[c["version"]]; form = G.CODES[code]["form"]
        pm = G.trim_pmf(G.normal_pmf(c["sigma_row"], 2.0 if mode == "parity" else 1.0), 1e-15)
        n = G.Reads(pm, c["version"], 0)
        reads = blocks_per_token * n.rows * n.slots * idx.numel() * 20
        if n.p < 1e-9:
            r = dict(not_run="rate below 1e-9: below the lowest rate of the sweep", reads=int(reads), expected_wrong_reads=n.p * reads, draws=20, positions=2048, **ex)
        elif n.p > 1e-1:
            r = dict(not_run="rate above 1e-1: above the sweep (D16 at p = 1e-1 changes the top byte at 17 % of positions)", d16_equivalent_rate=n.p * 16 / K if code == "SG1" else None, reads=int(reads), draws=20, positions=2048, **ex)
        else:
            r = GC.run_case(eng if form == "odd" else e80, idx, tgt, z0 if form == "odd" else z80, lambda s: G.Reads(pm, c["version"], s), key, 20, dict(ex, expected_wrong_reads=n.p * reads), tap=True)
    else:
        if c["version"] == "A8":
            r = GC.run_case(eng, idx[h2], tgt[h2], zh2, lambda s: G.Analogue(c["sigma_cell"], s, offsets=G.case_offsets(eng, c, s + 17)), key, 20, dict(ex, windows=8))
        else:
            r = GC.run_case(eng, idx[h4], tgt[h4], zh4, lambda s: G.Fixed(G.case_offsets(eng, c, s + 17), c["version"], c["sigma_cell"], s), key, 20, dict(ex, windows=4))
    st.put(key, r)
    print(GC.line(key, r) if "kl" in r else "%-50s not run: %s" % (key, r["not_run"][:50]), flush=True)
print("left:", sum(1 for _, c in todo if not st.has(c["id"])), time.strftime("%H:%M:%S"), flush=True)
