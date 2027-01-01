# -*- coding: utf-8 -*-
"""g_common.py: what the drivers of lane err's second sitting share (on the graphics card).

The held-out positions, the seed rule of the error draws and the measures are the first sitting's (common8.py, read-only use);
results go into card\\<name>.jsonl (one JSON line per finished case, so that a cut-off loses at most the running case)."""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import json, time, sys
import numpy as np
import torch
import common8 as C8                      # first sitting: held(), seed_of(), stat(), sigma_of_db(), EM (read-only use)
import g_engine as G

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.path.join(HERE, "card")
os.makedirs(CARD, exist_ok=True)
T, FROM = C8.T, C8.FROM
EM = C8.EM
seed_of, stat, sigma_of_db, db_of_sigma = C8.seed_of, C8.stat, C8.sigma_of_db, C8.db_of_sigma
LABEL = "a small ternary network (one program)"
CAVEAT = ("a small network trained on the series' own papers on this computer, not the 27-billion-parameter language model of the "
          "request; what holds for it need not hold for 27 billion parameters")


def held(per_part=2):
    return C8.held(per_part)


class Store:
    def __init__(self, name):
        self.path = os.path.join(CARD, name + ".jsonl"); self.d = {}
        if os.path.exists(self.path):
            for l in open(self.path, encoding="utf-8"):
                if l.strip():
                    r = json.loads(l); self.d[r["key"]] = r

    def has(self, k):
        return k in self.d

    def put(self, k, r):
        r = dict(key=k, **r, at=time.strftime("%Y-%m-%d %H:%M:%S"), engine=G.device_note())
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(r) + "\n")
        self.d[k] = r


def run_case(eng, idx, tgt, z0, make, key, draws=20, extra=None, tap=False):
    """as common8.run_case: draws passes with new errors each; make(seed) -> error object; means over the scored positions,
    spread over the draws"""
    draws = int(os.environ.get("ERR_DRAWS", draws))
    a0 = z0[:, FROM:].reshape(-1, 256); tg = tgt[:, FROM:].reshape(-1)
    kl, same, l1, wrong, reads, klpos = [], [], [], 0, 0, 0
    l0 = None; t0 = time.time(); sn = {}
    for r in range(draws):
        e = make(seed_of(key, r)); tp = {} if tap else None
        c = G.compare(a0, eng.forward(idx, e, tap=tp)[:, FROM:].reshape(-1, 256), tg)
        kl.append(float(c["kl"].mean())); same.append(float(c["same"].mean())); l1.append(float(c["loss1"].mean())); l0 = float(c["loss0"].mean()); klpos = klpos + c["kl"]
        wrong += e.wrong; reads += e.reads
        if tap:
            for n, (s, n2) in tp.get("mat", {}).items():
                a = sn.setdefault(n, [0.0, 0.0]); a[0] += s; a[1] += n2
    klpos = (klpos / draws).numpy()
    o = dict(kl=stat(kl), same_top=stat(same), loss_clean=l0, loss=stat(l1), loss_added=stat(np.array(l1) - l0), positions=int(len(tg)), draws=draws, reads=int(reads), wrong_reads=int(wrong),
             kl_median_position=float(np.median(klpos)), kl_90th_percent_position=float(np.quantile(klpos, 0.9)), kl_largest_position=float(klpos.max()), seconds=round(time.time() - t0, 1))
    if tap:
        o["signal_to_error_dB"] = {n: float(10 * np.log10(a / b)) if b > 0 else None for n, (a, b) in sn.items()}
        g = [a / b for a, b in sn.values() if b > 0]
        o["signal_to_error_dB_all"] = float(-10 * np.log10(np.mean([1 / x for x in g]))) if g else None
    if extra:
        o.update(extra)
    return o


def line(k, r):
    return "%-50s KL %.3e +- %.1e  same top %.4f +- %.4f  loss %+.5f  wrong %d of %.3g  (%.1f s)" % (k, r["kl"]["mean"], r["kl"]["sd"], r["same_top"]["mean"], r["same_top"]["sd"], r["loss_added"]["mean"], r["wrong_reads"], r["reads"], r["seconds"])


def stop_after(minutes):
    """a function that says True once the job has run so many minutes (jobs on the card stay under about 8 minutes)"""
    t0 = time.time()
    return lambda: (time.time() - t0) / 60 > minutes


def libs():
    return dict(python=sys.version.split()[0], torch=torch.__version__, numpy=np.__version__, cuda=torch.version.cuda, device=G.device_note())
