# -*- coding: utf-8 -*-
"""common8.py: what the drivers of lane err share: the held-out positions, the seeds of the errors, a store of results that
survives a cut-off (one JSON line per finished case), and the runner of one case."""
import os, json, time, hashlib, sys
import numpy as np
import unitnet8 as U
import data8
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
T, FROM = 256, 128                 # windows of 256 tokens; positions 128 ... 255 are scored (each has at least 128 tokens of context)
EM = json.load(open(os.path.join(HERE, "..", "arch", "error_model.json"), encoding="utf-8"))
PASS_SIGMA = EM["versions"]["A8"]["pass_sigma_cell_steps"]                      # 0.0018486 steps: 42.5 dB


def sigma_of_db(db):
    """nominal ratio in dB of lane arch's yardstick (42.5 dB at the pass line) -> noise of one cell in steps (A8)"""
    return PASS_SIGMA * 10 ** ((42.5 - db) / 20)


def db_of_sigma(s):
    return 42.5 - 20 * np.log10(s / PASS_SIGMA)


def held(per_part=2):
    parts = data8.load()
    pos = data8.windows(parts, T, per_part)
    w = torch.from_numpy(data8.fetch(parts, pos, T))
    return parts, pos, w[:, :-1], w[:, 1:]


def write_positions():
    parts, pos, idx, tgt = held()
    d = dict(what="held-out positions of lane err: windows of T + 1 bytes of the published Parts; the network sees bytes first ... first + T - 1; positions FROM ... T - 1 are scored (the byte after each is the target)",
             T=T, scored_from=FROM, windows=[dict(part=parts[i]["name"], file=parts[i]["path"], first_byte=int(s)) for i, s in pos], scored_positions=len(pos) * (T - FROM),
             files=[dict(part=p["name"], file=p["path"], sha256=p["sha256"], bytes=p["bytes"], held_out_from=p["cut"]) for p in parts])
    json.dump(d, open(os.path.join(HERE, "net", "positions8.json"), "w", encoding="utf-8"), indent=1)
    return d


def seed_of(key, draw):
    """seed of the errors of one draw of one case: the first 8 hex digits of SHA-256(key) plus 1000003 times the draw"""
    return (int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) + 1000003 * draw) % (2 ** 62)


class Store:
    def __init__(self, name):
        self.path = os.path.join(HERE, "out", name + ".jsonl"); self.d = {}
        if os.path.exists(self.path):
            for l in open(self.path, encoding="utf-8"):
                if l.strip():
                    r = json.loads(l); self.d[r["key"]] = r

    def has(self, k):
        return k in self.d

    def put(self, k, r):
        r = dict(key=k, **r, at=time.strftime("%Y-%m-%d %H:%M:%S"))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(r) + "\n")
        self.d[k] = r


def stat(a):
    a = np.asarray(a, dtype=np.float64)
    return dict(mean=float(a.mean()), sd=float(a.std(ddof=1)) if len(a) > 1 else 0.0, lowest=float(a.min()), largest=float(a.max()))


def run_case(eng, idx, tgt, z0, make, key, draws=20, extra=None, tap=False):
    """draws passes over all windows with new errors each; make(seed) -> error object.  Means over the scored positions, spread over the draws."""
    draws = int(os.environ.get("ERR_DRAWS", draws))                                 # only for short tests of the programs
    a0 = z0[:, FROM:].reshape(-1, 256); tg = tgt[:, FROM:].reshape(-1)
    kl, same, l1, wrong, reads, klpos = [], [], [], 0, 0, 0
    l0 = None; t0 = time.time(); sn = {}
    for r in range(draws):
        e = make(seed_of(key, r)); tp = {} if tap else None
        c = U.compare(a0, eng.forward(idx, e, tap=tp)[:, FROM:].reshape(-1, 256), tg)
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
    return "%-46s KL %.3e +- %.1e  same top %.4f +- %.4f  loss %+.5f  wrong %d of %.3g  (%.0f s)" % (k, r["kl"]["mean"], r["kl"]["sd"], r["same_top"]["mean"], r["same_top"]["sd"], r["loss_added"]["mean"], r["wrong_reads"], r["reads"], r["seconds"])
