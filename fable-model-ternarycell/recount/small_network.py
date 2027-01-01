# -*- coding: utf-8 -*-
"""small_network.py -- the small ternary networks of the paper's Section 10, on the processor, from the packed files alone.

    python recount/small_network.py             the network of 2.75 million parameters: clean pass; then errors in its reads, two stored cases of 20 draws each (about 40 s)
    python recount/small_network.py checker      the same network in the independent check's own program (numpy; about 20 s)
    python recount/small_network.py others       a clean pass of every other packed network (about 1 min)

Needs PyTorch (the processor is enough) for the first and the third.  The 16 windows of 256 bytes on which the study scored its networks come from model/check/out/c2_tokens.npz; the texts of the papers are not needed.
These are small networks trained on the published Parts of this series.  They are not the language model of the request.
"""
import json
import os
import sys
import time

os.environ["ERR_DEVICE"] = "cpu"
os.environ.setdefault("CHECK_THREADS", "1")
M = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model"))
sys.path[:0] = [os.path.join(M, "err"), os.path.join(M, "check")]
sys.dont_write_bytecode = True
import numpy as np                                                     # noqa: E402

J = lambda *p: json.load(open(os.path.join(M, *p), encoding="utf-8"))
L = lambda *p: {r["key"]: r for r in (json.loads(x) for x in open(os.path.join(M, *p), encoding="utf-8") if x.strip())}
Z = np.load(os.path.join(M, "check", "out", "c2_tokens.npz"))
S = 128                                                                # the first half of a window is not scored


def ternary():
    import torch
    import common8 as C
    import unitnet8 as U
    idx, tgt = torch.from_numpy(Z["x"]), torch.from_numpy(Z["y"])
    loss = lambda q: float(-torch.log_softmax(q[:, S:].double(), -1).gather(-1, tgt[:, S:, None]).mean())
    eng = U.Engine("ternary")
    q = eng.forward(idx)
    v = J("err", "out", "reference8_ternary.json")["loss_scored_positions_nats_per_byte"]
    print("network of 2.75 million parameters, no errors: loss %.6f nats per byte (stored %.6f), PyTorch %s" % (loss(q), v, torch.__version__))
    D = L("err", "out", "d1_ternary.jsonl")
    for key, name, make in (("analogue 20.0 dB", "one slot per activation, dense noise of 20 dB", lambda s: U.Analogue(C.sigma_of_db(20), s)), ("rate D16 p=1e-03", "one wrong count in 1,000 reads of 16 cells", lambda s: U.Reads(U.rate_pmf(1e-3), "D16", s))):
        t0 = time.time()
        r, k = C.run_case(eng, idx, tgt, q, make, key, 20), D[key]
        print("%s, 20 draws: KL divergence per byte %.4e (stored %.4e), same top byte %.4f (stored %.4f), wrong reads %s of %s (stored %s); %.0f s"
              % (name, r["kl"]["mean"], k["kl"]["mean"], r["same_top"]["mean"], k["same_top"]["mean"], "{:,}".format(r["wrong_reads"]), "{:,}".format(r["reads"]), "{:,}".format(k["wrong_reads"]), time.time() - t0))


def checker():
    import c2_net as N
    B = J("check", "out", "c2_base.json")["loss"]
    for name, form, key in (("ternary", "odd", "odd32"), ("ternary", None, "none"), ("full", None, "full")):
        lp = N.logp(N.Net(name, np.float32).forward(Z["x"], form)[:, slice(S, 256)])
        v = float(-np.take_along_axis(lp, Z["y"][:, slice(S, 256)][..., None], -1).mean())
        print("the check's program, %s network, 8-bit blocks %s: loss %.6f (stored %.6f)" % (name, {"odd": "without a zero", None: "off"}[form], v, B[key]))


def others():
    import torch
    import g_engine as G
    idx, tgt = torch.from_numpy(Z["x"]), torch.from_numpy(Z["y"])
    have = {n: L("err", "card", "eval_%s.jsonl" % n)["base"]["loss on the scored positions, nats per byte"] for n in ("t6x384", "t8x512", "t4c1_best")}
    names = [f[:-4] for d in (("err", "card", "net"), ("err", "net")) for f in sorted(os.listdir(os.path.join(M, *d))) if f.endswith(".npz") and not f.startswith(("ternary", "full"))]
    for n in names:
        q = G.Engine(n).forward(idx)
        v = float(-torch.log_softmax(q[:, S:].double(), -1).gather(-1, tgt[:, S:, None]).mean())
        print("%-10s loss %.6f%s" % (n, v, " (stored, graphics card or processor: %.6f)" % have[n] if n in have else " (no loss on these positions alone is stored)"))


if __name__ == "__main__":
    for f in sys.argv[1:] or ["ternary"]:
        {"ternary": ternary, "checker": checker, "others": others}[f]()
