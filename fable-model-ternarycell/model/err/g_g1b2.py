# -*- coding: utf-8 -*-
# g_g1b2.py: copied from g_g1b.py (this sitting's first subagent) by the second subagent with the same task (about 17:01 JST, 27 December 2026, by the file's time).
# Changed: the case list is card\g_cases2.json (files as they stand at 17:00 JST); a case already in card\g1b_cases.jsonl counts as done only
# if its numbers are the same as in the list of 10:33 (against_1033 == "same numbers"); cases that the first sitting ran but whose numbers
# have changed in the files since (the first code's A8 sets, now in full size) are run again under the key "<id> | files of 17:00";
# the kinetic cases of G1c (noise of hot arms from physics P2) come before the strip-as-a-line cases.
"""g_g1b2.py: G1b and G1c of lane err's second sitting on the first sitting's own network (net\\ternary.npz), on the card.

usage: with_gpu.py err_g1b PY_VENV -B -X utf8 g_g1b2.py [minutes]       -> card\\g1b_cases.jsonl   (goes on where it stopped)
Order: 1. the cases of the first sitting's list that it never reached (fixed errors: 4 windows, 512 scored positions, 20 patterns
          of cell errors, each with its own thermal noise; seeds seed_of(id, draw), cell errors seed + 17, as d1_cases.py);
       2. the cases that it placed by their rate without a run and whose rate lies inside the sweep (1e-9 ... 1e-1): 16 windows,
          2,048 positions, 20 draws;
       3. the cases that it ran but whose numbers have changed in the files since (key "<id> | files of 17:00");
       4. the new cases: kinetic noise of hot arms (G1c), then the rest (strip as a line, D16-OO); reads cases outside the sweep
          are written with their place only.
Label: a small ternary network (one program)."""
import os
_th = os.environ.get("ERR_THREADS", "2")              # 1 for a processor job beside a card job of this lane (added 18:01)
os.environ["OMP_NUM_THREADS"] = _th; os.environ["MKL_NUM_THREADS"] = _th; os.environ["OPENBLAS_NUM_THREADS"] = _th
import sys, json, time
import torch
import g_common as GC
import g_engine as G

minutes = float(sys.argv[1]) if len(sys.argv) > 1 else 7.0
part = sys.argv[2] if len(sys.argv) > 2 else "all"                             # "196": only items 1 to 3 (the first sitting's list)
late = GC.stop_after(minutes)
cs = json.load(open(os.path.join(GC.CARD, "g_cases2.json"), encoding="utf-8"))["cases"]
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
zh2, zh4 = eng.forward(idx[h2]), eng.forward(idx[h4])
blocks_per_token = sum(m.M * m.N // 32 for m in eng.m.values())


def in_sweep(c):
    return c["kind"] == "reads" and 1e-9 <= c["rate_normal_estimate"] <= 1e-1


def numbers_changed(c):
    """the first sitting ran this id, but a number of the case is not the same in the files as they stand now"""
    o = c.get("origin", "")
    if not o.startswith("first sitting's list, changed"):
        return False
    return any(w in o for w in ("sigma_row", "sigma_cell", "rate_normal_estimate", "table of U", "eps_rms", "cell_rms"))


todo = []
for c in cs:                                                                   # 1. never reached
    if not c.get("new") and c["id"] not in first:
        todo.append(("never reached by the first sitting", c["id"], c))
for c in cs:                                                                   # 2. placed, inside the sweep
    r = first.get(c["id"])
    if not c.get("new") and r is not None and "not_run" in r and in_sweep(c):
        todo.append(("placed by the first sitting, rate inside the sweep", c["id"], c))
for c in cs:                                                                   # 3. run by the first sitting with numbers that have changed since
    r = first.get(c["id"])
    if not c.get("new") and r is not None and "kl" in r and numbers_changed(c):
        todo.append(("run by the first sitting with the numbers of the files as they stood then; numbers changed since", c["id"] + " | files of 17:00", c))
def wanted(c):
    """parts (added 17:18): fast = the new cases that are not fixed errors; d16 = the fast ones and the new fixed cases of D16 and A8;
    all = every new case"""
    if part == "all":
        return True
    if part == "fast":
        return c["kind"] != "fixed"
    if part == "d16":
        return c["kind"] != "fixed" or c["version"] in ("D16", "A8")
    if part == "a8":                     # added 19:03: on the processor only the A8 fixed cases are quick (14 s; rounded reads 8 min)
        return c["kind"] != "fixed" or c["version"] == "A8"
    return False


for c in cs:                                                                   # 4a. kinetic noise of hot arms (G1c)
    if wanted(c) and c.get("new") and c.get("kinetic_of"):
        todo.append(("G1c: kinetic noise of hot arms (physics P2) in place of Part VII's F = 24 / 16", c["id"], c))
for c in cs:                                                                   # 4b. the other new cases
    if wanted(c) and c.get("new") and not c.get("kinetic_of"):
        todo.append(("new (physics' final form)", c["id"], c))


def valid(key, c):
    """a stored result counts only if it was made with the numbers of the case as they stand now"""
    if not st.has(key):
        return False
    return c.get("against_1033", "").startswith("same numbers") or st.d[key].get("case_list") == "g_cases2.json"


print(len(todo), "cases to do;", sum(1 for _, k, c in todo if valid(k, c)), "done before", flush=True)
for why, key, c in todo:
    if valid(key, c):
        continue
    if late():
        print("time limit of this job reached", flush=True); break
    if st.has(key):
        key = key + " | files of 17:00"
        if st.has(key):
            continue
    ex = {k: v for k, v in c.items() if k not in ("table",)}
    ex["why_on_the_card"] = why; ex["case_list"] = "g_cases2.json"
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
    print(GC.line(key[:50], r) if "kl" in r else "%-50s not run: %s" % (key[:50], r["not_run"][:50]), flush=True)
left = [k for _, k, c in todo if not valid(k, c) and not st.has(k + " | files of 17:00")]
print("left:", len(left), time.strftime("%H:%M:%S"), flush=True)
print(({"all": "ALL DONE", "196": "PART 196 DONE"}.get(part, "PART %s DONE" % part.upper())) if not left else "NOT DONE", flush=True)
