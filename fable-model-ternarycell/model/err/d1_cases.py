# -*- coding: utf-8 -*-
"""d1_cases.py: the cases of out\\cases8.json put into the small ternary network (D1 of PLAN8.md, Section 7).
usage: d1_cases.py <network> [stage ...]      stages: 1 2 3 (default all, in this order)      -> out\\d1_cases_<network>.jsonl
  stage 1: unrounded reads (A8) and rounded reads whose rate is at least 1e-9 (16 windows, 2,048 scored positions, 20 draws)
  stage 2: fixed errors of unequal arms or of the whole budget for version D16 (sign input, parity) and A8 (8 windows, one per
           Part, 1,024 scored positions, 20 patterns of cell errors = 20 'chips', each with its own thermal noise)
  stage 3: the same for D16 without the parity and for two bits per slot (A2), on four windows (512 scored positions), 20 draws
Rounded reads with a rate above 5e-2 are not run either (they ruin the output; placed on the sweep by equal error power).
Rounded reads with a rate below 1e-9 are not run: their effect is below that of the lowest rate of the sweep (d1_sweep.py, D16 at
p = 1e-9).  They are written with their expected number of wrong reads."""
import os, sys, json, time
import numpy as np
import common8 as C
import unitnet8 as U
import torch

net = sys.argv[1]; stages = sys.argv[2:] or ["1", "2", "3"]
eng = U.Engine(net); e80 = U.Engine(net, form="q80"); st = C.Store(os.environ.get("ERR_STORE", "d1_cases_" + net))
done_elsewhere = C.Store("d1_cases_" + net).d if os.environ.get("ERR_STORE") else {}                      # cases finished in the main store
parts, pos, idx, tgt = C.held(); z0 = eng.forward(idx); z80 = e80.forward(idx)
cs = json.load(open(os.path.join(C.HERE, "out", "cases8.json"), encoding="utf-8"))["cases"]
h = slice(0, None, 2)                                                                 # one window of every Part
h4 = slice(0, None, 4)                                                                # stage 3: four windows (Parts: Introduction, II, IV, VI)
zh, zh80 = eng.forward(idx[h]), e80.forward(idx[h])
zh4 = eng.forward(idx[h4])
blocks_per_token = sum(m.M * m.N // 32 for m in eng.m.values())


def from_table(tab, seed):
    """cell errors of set U: every arm draws its length error from -2 ... +2 % with 1/16, 4/16, 6/16, 4/16, 1/16; table: read of a
    cell minus its nominal value, by trit, zero-high or zero-low, eps_P, eps_N"""
    g = torch.Generator(); g.manual_seed(int(seed)); e = (-0.02, -0.01, 0.0, 0.01, 0.02); out = {}
    T = {t: torch.tensor([[tab["%s|%g|%g" % (t, a, b)] for b in e] for a in e], dtype=torch.float32) for t in ("+1", "-1", "0 zero-high", "0 zero-low")}
    pr = torch.tensor([1, 4, 6, 4, 1], dtype=torch.float32)
    for n, m in eng.m.items():
        t = m.t; zh_ = (t == 0) & ((t == 0).cumsum(1) % 2 == 1)
        a = torch.multinomial(pr, t.numel(), True, generator=g).view(t.shape); b = torch.multinomial(pr, t.numel(), True, generator=g).view(t.shape)
        out[n] = torch.where(t == 1, T["+1"][a, b], torch.where(t == -1, T["-1"][a, b], torch.where(zh_, T["0 zero-high"][a, b], T["0 zero-low"][a, b])))
    return out


def offsets(c, seed):
    if "table" in c:
        return from_table(c["table"], seed)
    if "slopes" in c:
        return U.draw_offsets(eng, c["slopes"], c["eps_rms_percent"], seed)
    g = torch.Generator(); g.manual_seed(int(seed))
    return {n: torch.randn(m.t.shape, generator=g) * c["cell_rms_steps"] for n, m in eng.m.items()}


def stage(c):
    if c["kind"] in ("analogue", "reads"):
        return "1"
    return "2" if c["version"] in ("D16", "A8") else "3"


STOP = os.environ.get("ERR_STOP_AT")                                                   # "HH:MM": no new case after this time of day
def badness(c):
    """order of stage 2: A8 first (fast), then the fixed errors that make wrong reads most likely"""
    w = c["what"]
    return (0 if c["version"] == "A8" else 1, -c.get("eps_rms_percent", 0) - (3 if "loose, no trim" in w else 0) - (1.5 if "set U" in w else 0) - (0.9 if "middle, no trim" in w else 0), -c["friction_ps"])
for sg in ("1", "2", "3"):
    if sg not in stages:
        continue
    for c in (sorted(cs, key=badness) if sg == "2" else cs):
        if STOP and time.strftime("%H:%M") >= STOP:
            print("stop time reached", flush=True); break
        key = c["id"]
        if os.environ.get("ERR_ONLY") and key not in os.environ["ERR_ONLY"].split("|"):
            continue
        if stage(c) != sg or st.has(key) or key in done_elsewhere:
            continue
        ex = {k: v for k, v in c.items() if k not in ("table",)}
        if c["kind"] == "analogue":
            r = C.run_case(eng, idx, tgt, z0, lambda s: U.Analogue(c["sigma_cell"], s), key, 20, ex, tap=True)
        elif c["kind"] == "reads":
            code, K, mode = U.VERSIONS[c["version"]]; form = U.CODES[code]["form"]
            pm = U.trim_pmf(U.normal_pmf(c["sigma_row"], 2.0 if mode == "parity" else 1.0), 1e-15)
            n = U.Reads(pm, c["version"], 0)
            reads = blocks_per_token * n.rows * n.slots * idx.numel() * 20
            if n.p < 1e-9:
                r = dict(not_run="rate below 1e-9: below the lowest rate of the sweep (D16 at p = 1e-9 gave a KL of the order of 1e-6)", reads=int(reads), expected_wrong_reads=n.p * reads, draws=20, positions=2048, **ex)
            elif n.p > 0.05:
                r = dict(not_run="rate above 5e-2: placed on the sweep by equal error power (D16 at p * 16 / K)", d16_equivalent_rate=n.p * 16 / K if code == "SG1" else None, reads=int(reads), draws=20, positions=2048, **ex)
            else:
                r = C.run_case(eng if form == "odd" else e80, idx, tgt, z0 if form == "odd" else z80, lambda s: U.Reads(pm, c["version"], s), key, 20, dict(ex, expected_wrong_reads=n.p * reads), tap=True)
        else:
            if c["version"] == "A8":
                mk = lambda s: U.Analogue(c["sigma_cell"], s, offsets=offsets(c, s + 17))
            else:
                mk = lambda s: U.Fixed(offsets(c, s + 17), c["version"], c["sigma_cell"], s)
            form = "odd" if c["version"] == "A8" else U.CODES[U.VERSIONS[c["version"]][0]]["form"]
            if sg == "3" or c["version"] != "A8":
                r = C.run_case(eng, idx[h4], tgt[h4], zh4, mk, key, 20, dict(ex, windows=4))
            else:
                r = C.run_case(eng if form == "odd" else e80, idx[h], tgt[h], zh if form == "odd" else zh80, mk, key, 20, dict(ex, windows=8))
        st.put(key, r)
        print(C.line(key, r) if "kl" in r else "%-46s not run: %s" % (key, r["not_run"][:40]), flush=True)
print("done", time.strftime("%H:%M:%S"))
