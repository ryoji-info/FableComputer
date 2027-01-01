# -*- coding: utf-8 -*-
"""d3_layers.py: how errors add from layer to layer, and whether the network damps them (D1 and D3 (c) of PLAN8.md, Section 7).
usage: d3_layers.py <network>      -> out\\d3_layers_<network>.json
Errors go into one block, or into all of them.  After every block the error of the residual stream (against the clean run) is set
against the stream itself: error power over signal power, mean over 2,048 scored positions and 20 draws."""
import sys, json, time, os
import numpy as np
import common8 as C
import unitnet8 as U
import torch

net = sys.argv[1]
eng = U.Engine(net); parts, pos, idx, tgt = C.held()
kinds = ("q", "k", "v", "o", "gate", "up", "down")
m = torch.zeros(idx.shape, dtype=torch.bool); m[:, C.FROM:] = True; m = m.view(-1)
t0 = {}; z0 = eng.forward(idx, tap=t0)
R0 = [r[m] for r in t0["res"]]; F0 = t0["final"][m]; Z0 = z0.view(-1, 256)[m]
Zc = Z0 - Z0.mean(-1, keepdim=True)
out = dict(what=__doc__, label="a small ternary network (one program)", network=net, time=time.strftime("%Y-%m-%d %H:%M:%S"), draws=int(os.environ.get("ERR_DRAWS", 20)), positions=int(m.sum()), signal_power_of_the_stream=[float((r ** 2).mean()) for r in R0], rows=[])
errs = {"D16 p=1e-3": lambda s, on: U.Reads(U.rate_pmf(1e-3), "D16", s, only=on), "analogue 25 dB": lambda s, on: U.Analogue(C.sigma_of_db(25), s, only=on), "analogue 15 dB": lambda s, on: U.Analogue(C.sigma_of_db(15), s, only=on)}
for en, mk in errs.items():
    for place in ["all blocks"] + ["block %d" % i for i in range(eng.L)]:
        on = eng.names[:-1] if place == "all blocks" else ["b%s.%s" % (place.split()[1], k) for k in kinds]
        ND = int(os.environ.get("ERR_DRAWS", 20)); acc = np.zeros((ND, eng.L + 2)); kls = []
        for r in range(ND):
            t = {}; z = eng.forward(idx, mk(C.seed_of("layers %s %s" % (en, place), r), on), tap=t)
            acc[r, :eng.L] = [float(((a[m] - b) ** 2).mean() / (b ** 2).mean()) for a, b in zip(t["res"], R0)]
            acc[r, eng.L] = float(((t["final"][m] - F0) ** 2).mean() / (F0 ** 2).mean())
            zz = z.view(-1, 256)[m]; dz = (zz - Z0); dz = dz - dz.mean(-1, keepdim=True); acc[r, eng.L + 1] = float((dz ** 2).mean() / (Zc ** 2).mean())
            kls.append(float(U.compare(Z0, zz)["kl"].mean()))
        out["rows"].append(dict(errors=en, put_into=place, error_over_signal_after_block=[float(x) for x in acc[:, :eng.L].mean(0)], sd=[float(x) for x in acc[:, :eng.L].std(0, ddof=1)], after_the_last_norm=float(acc[:, eng.L].mean()), logits=float(acc[:, eng.L + 1].mean()), kl=C.stat(kls)))
        print("%-16s into %-10s:" % (en, place), " ".join("%.2e" % x for x in acc.mean(0)), " KL %.2e" % np.mean(kls), flush=True)
    s = np.array([x["error_over_signal_after_block"] for x in out["rows"] if x["errors"] == en and x["put_into"] != "all blocks"]).sum(0); a = np.array([x for x in out["rows"] if x["errors"] == en][0]["error_over_signal_after_block"])
    k1 = sum(x["kl"]["mean"] for x in out["rows"] if x["errors"] == en and x["put_into"] != "all blocks"); ka = [x for x in out["rows"] if x["errors"] == en][0]["kl"]["mean"]
    out.setdefault("sum_rule", {})[en] = dict(sum_of_single_blocks=[float(x) for x in s], all_blocks_together=[float(x) for x in a], kl_sum_of_single_blocks=k1, kl_all_blocks=ka)
    print("   sum of the single blocks", " ".join("%.2e" % x for x in s), " KL %.2e against %.2e" % (k1, ka), flush=True)
json.dump(out, open(os.path.join(C.HERE, "out", "d3_layers_%s.json" % net), "w", encoding="utf-8"), indent=1)
