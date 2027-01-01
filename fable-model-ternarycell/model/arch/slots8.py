# -*- coding: utf-8 -*-
"""slots8.py: the slots per read of machine8.json tested by drawn dot products (lane arch).
A read of a row of K cells with the noise of hot arms and of the reader of published parts (reader8.py, 0.5 fF; single cells also 0.2 fF), averaged over n slots:
the number n of the table must keep the error of the dot product at or above Part III's line, and n - 1 slots must fall below it.
usage: PY_VENV -B -X utf8 slots8.py out\\slots8.json [trials]"""
import json
import math
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import unit8 as U
import reader8 as RD

HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "out", "machine8.json"), encoding="utf-8"))["slots_per_read_against_load"]["value"]
TR = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
rng = np.random.default_rng(20261227_6)
t, x = U.make_data(TR, 5120, rng, "t4")
y = (t * x).sum(1)
rows, t0 = [], time.time()
for ver, code, K, mode, loads in (("D1", "OO1", 1, "plain", (0.2, 0.5)), ("D2", "SG1", 2, "parity", (0.5,)), ("D4", "SG1", 4, "parity", (0.5,)), ("D8", "SG1", 8, "parity", (0.5,)), ("D16", "SG1", 16, "parity", (0.5,)), ("D32", "SG1", 32, "parity", (0.5,))):
    q, d = U.quantise(x, U.CODES[code]["form"])
    ref = U.reference_block_sums(t, q)
    line = float(np.mean(((((ref * d).sum(-1)) - y)) ** 2))                          # error power of the 8-bit blocks for this sample
    for load in loads:
        for ps in ("0.85", "0.40"):
            n = M[ver][ps]["%.1f fF" % load]
            for m in ([n - 1, n] if n > 1 else [n]):
                a, b = RD.noise(K, load, ps)
                s = math.hypot(a, b) / math.sqrt(m) / math.sqrt(K)
                got, wr = U.unit_block_sums(t, q, code, K, mode=mode, sigma_cell=s, rng=rng)
                e = float(np.mean((((got - ref) * d).sum(-1)) ** 2))
                F = (0.5 if mode == "plain" else 1.0) / (s * math.sqrt(K))
                p = math.erfc(F / math.sqrt(2))
                rows.append(dict(version=ver, load_fF=load, friction_ps=float(ps), slots=m, in_table=bool(m == n), F=F, rate_normal=p, rate_allowed=U.allowed_rate(code, K, mode), wrong=wr, reads=int(t.size / K * 8), error_dB=U.dB(float(np.mean(y ** 2)), e), line_dB=U.dB(float(np.mean(y ** 2)), line), passes=bool(e <= line)))
                r = rows[-1]
                print("%-4s %.1f fF %s ps, %2d slots%s: F %.2f, wrong %.1e (normal %.1e, allowed %.1e), error %s dB against %.1f: %s" % (ver, load, ps, m, " (table)" if m == n else "        ", F, wr, p, r["rate_allowed"], "none" if r["error_dB"] is None else "%.1f" % r["error_dB"], r["line_dB"], "passes" if r["passes"] else "fails"), flush=True)
good = all(r["rate_normal"] <= r["rate_allowed"] for r in rows if r["in_table"]) and all(r["rate_normal"] > r["rate_allowed"] for r in rows if not r["in_table"])
drawn = sum(r["passes"] == r["in_table"] for r in rows)
near = [r for r in rows if r["passes"] != r["in_table"]]
print("normal estimate agrees with the table in every row:", good, "| drawn errors on the expected side of the line in %d of %d rows; the others:" % (drawn, len(rows)), [(r["version"], r["friction_ps"], r["slots"], None if r["error_dB"] is None else round(r["error_dB"], 1)) for r in near])
json.dump(dict(made_by="lane arch, slots8.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program)", trials=TR, rows=rows, normal_estimate_agrees=good, drawn_as_expected=drawn, seconds=time.time() - t0), open(sys.argv[1], "w", encoding="utf-8"), indent=1)
