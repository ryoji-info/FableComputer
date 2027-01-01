# -*- coding: utf-8 -*-
"""d1_sweep.py: D1 of PLAN8.md, Section 7: what errors of the reads do to the output of the small ternary network.
usage: d1_sweep.py <network> [part ...]      parts: base rates analogue where cases
Every case: 16 held-out windows of 256 bytes, 2,048 scored positions, 20 draws of the errors.  Results: out\\d1_<network>.jsonl"""
import sys, time
import numpy as np
import common8 as C
import unitnet8 as U
import torch

net = sys.argv[1]; todo = sys.argv[2:] or ["base", "rates", "analogue", "where", "cases"]
eng = U.Engine(net); e80 = U.Engine(net, form="q80"); ef = U.Engine(net, blocks8=False)
st = C.Store("d1_" + net)
parts, pos, idx, tgt = C.held()
z0 = eng.forward(idx); z80 = e80.forward(idx)
flat = lambda z: z[:, C.FROM:].reshape(-1, 256)
print("windows", len(pos), "scored positions", flat(z0).shape[0], flush=True)


def case(key, make, form="odd", draws=20, extra=None, tap=False):
    if st.has(key):
        return st.d[key]
    r = C.run_case(eng if form == "odd" else e80, idx, tgt, z0 if form == "odd" else z80, make, key, draws, extra, tap)
    st.put(key, r); print(C.line(key, r), flush=True)
    return r


if "base" in todo and not st.has("base"):
    zf = ef.forward(idx); tg = tgt[:, C.FROM:].reshape(-1)
    o = {}
    for n, a, b in (("8-bit blocks (odd form) against no 8-bit blocks", zf, z0), ("8-bit blocks (Q8_0 form) against no 8-bit blocks", zf, z80), ("Q8_0 form against odd form", z0, z80), ("the same pass again", z0, eng.forward(idx))):
        c = U.compare(flat(a), flat(b), tg)
        o[n] = dict(kl=float(c["kl"].mean()), same_top=float(c["same"].mean()), loss_a=float(c["loss0"].mean()), loss_b=float(c["loss1"].mean()))
    # sizes of the logits and of the sums, for the report
    p = torch.softmax(flat(z0).double(), -1)
    o["entropy of the output, nats"] = float(-(p * torch.log(p.clamp_min(1e-300))).sum(-1).mean()); o["mean largest probability"] = float(p.max(-1).values.mean())
    # Part III's pass line in this network's own terms: signal to error of the 8-bit blocks, matrix by matrix, on the clean pass
    for nm_, e_ in (("odd form", eng), ("Q8_0 form", e80)):
        tp = {"blocks_probe": True}; e_.forward(idx, tap=tp)
        bl = tp["blocks"]; o["signal to error of the 8-bit blocks, dB, " + nm_] = {k: 10 * float(np.log10(a / b)) for k, (a, b) in bl.items()}
        o["signal to error of the 8-bit blocks, dB, %s, all matrices (power mean)" % nm_] = float(-10 * np.log10(np.mean([b / a for a, b in bl.values()])))
    st.put("base", o); print(o, flush=True)

if "rates" in todo:
    for p in (1e-9, 1e-8, 1e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        case("rate D16 p=%.0e" % p, lambda s: U.Reads(U.rate_pmf(p), "D16", s), extra=dict(version="D16", p=p), tap=p >= 1e-5)
    for p in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
        case("rate A2 p=%.0e" % p, lambda s: U.Reads(U.rate_pmf(p), "A2", s), extra=dict(version="A2", p=p), tap=p >= 1e-5)
    for p in (1e-7, 1e-6, 1e-5, 1e-4, 1e-3):
        case("rate D1 p=%.0e" % p, lambda s: U.Reads(U.rate_pmf(p), "D1", s), form="q80", extra=dict(version="D1", p=p), tap=p >= 1e-5)
    # the pass line of lane arch for every version
    for v in ("D1", "D8", "D16", "D32", "A2"):
        p = C.EM["versions"][v]["pass_rate"]
        case("pass line %s" % v, lambda s: U.Reads(U.rate_pmf(p), v, s), form=U.CODES[U.VERSIONS[v][0]]["form"], extra=dict(version=v, p=p), tap=True)

if "analogue" in todo:
    for db in (5, 10, 15, 20, 25, 30, 35, 40, 42.5, 45, 50):
        s_ = C.sigma_of_db(db)
        case("analogue %.1f dB" % db, lambda s: U.Analogue(s_, s), extra=dict(version="A8", nominal_dB=db, sigma_cell=s_), tap=True)

if "where" in todo:                                              # errors in one place only
    kinds = {k: ["b%d.%s" % (i, k) for i in range(eng.L)] for k in ("q", "k", "v", "o", "gate", "up", "down")}
    places = {"block %d" % i: ["b%d.%s" % (i, k) for k in kinds] for i in range(eng.L)}
    places.update({"all " + k: v for k, v in kinds.items()}); places["head"] = ["head"]; places["all but the head"] = eng.names[:-1]
    for nm, on in places.items():
        case("where D16 p=1e-03 " + nm, lambda s: U.Reads(U.rate_pmf(1e-3), "D16", s, only=on), extra=dict(version="D16", p=1e-3, only=nm))
        s_ = C.sigma_of_db(25)
        case("where analogue 25 dB " + nm, lambda s: U.Analogue(s_, s, only=on), extra=dict(version="A8", nominal_dB=25, only=nm))
print("done", time.strftime("%H:%M:%S"))
