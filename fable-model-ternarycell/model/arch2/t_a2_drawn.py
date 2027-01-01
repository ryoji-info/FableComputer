# -*- coding: utf-8 -*-
"""t_a2_drawn.py (lane arch, second sitting): two bits per slot with the noise of hot arms that depends on the size of the burst, by DRAWN reads (own loop, shares no line with make_error_model2.expected_dB).
Question: do rows of 16 (and taps of 4) stand above or below Part III's line, for activations like the model's (Student-t, blocks of 32) and for uniform digits?
usage: PY_VENV -B -X utf8 t_a2_drawn.py out\\t_a2_drawn.json"""
import json
import math
import os
import sys
import time
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "physics", "p2_rows_summary.json"), encoding="utf-8"))["friction"]
N3 = json.load(open(os.path.join(HERE, "..", "physics", "p2_noise_summary.json"), encoding="utf-8"))
rng = np.random.default_rng(777)
rows = []
for ps in ("0.85", "0.40"):
    sm, fu = P[ps]["two_bits_arms"]["small"], P[ps]["two_bits_arms"]["full"]
    for K in (16, 4):
        for per, g in ((1, 1.0), (3, N3[ps]["cell_spread_1_period"] / N3[ps]["cell_spread_3_periods"])):
            for kind in ("like the model's", "uniform digits"):
                T, wrong, reads, e2, s2, e8 = 0, 0, 0, 0.0, 0.0, 0.0
                while T < 3000:
                    n = 500
                    t = rng.integers(-1, 2, (n, 5120))
                    if kind == "uniform digits":
                        a = rng.integers(0, 256, (n, 5120)); d = np.ones((n, 160)); x = (2 * a - 255).astype(float)
                    else:
                        x = rng.standard_t(4, (n, 5120))
                        d = np.abs(x.reshape(n, 160, 32)).max(-1) / 255.0
                        a = np.clip(np.rint((x.reshape(n, 160, 32) / d[..., None] + 255) / 2), 0, 255).astype(int).reshape(n, 5120)
                    err = np.zeros((n, 160))
                    for k in range(4):
                        dig = 2 * ((a >> (2 * k)) & 3) - 3                                       # -3 -1 1 3
                        c = (t * dig).reshape(n, 5120 // K, K).sum(-1)
                        var = np.where(np.abs(dig) == 3, 2 * fu ** 2, 2 * sm ** 2).reshape(n, 5120 // K, K).sum(-1)      # steps^2, two arms per cell (also cells of weight zero: both arms run)
                        v = c + rng.normal(size=c.shape) * np.sqrt(var) / g * 3                     # in thirds of a step
                        nz = (t != 0).reshape(n, 5120 // K, K).sum(-1)
                        dec = nz - 2 * np.floor((nz - v) / 2 + 0.5)
                        w = dec - c
                        wrong += int(np.count_nonzero(w)); reads += w.size
                        err += 4 ** k * w.reshape(n, 160, 32 // K).sum(-1)
                    e2 += float((((err * d).sum(-1)) ** 2).sum()); s2 += float((((t * x).sum(-1)) ** 2).sum())
                    q8 = ((t * (2 * a - 255)).reshape(n, 160, 32).sum(-1) * d).sum(-1) - (t * x).sum(-1)
                    e8 += float((q8 ** 2).sum())
                    T += n
                rows.append(dict(friction_ps=ps, K=K, periods=per, activations=kind, reads=reads, wrong=wrong, share=wrong / reads, dB=10 * math.log10(s2 / e2) if e2 else None, dB_of_the_8_bit_blocks=10 * math.log10(s2 / e8) if e8 > 1e-9 else None, chance_error_dB=4.34 * math.sqrt(2.0 / max(1, wrong) + 2.0 / T)))
                r = rows[-1]
                print("%s ps K %2d, %d period(s), %-17s: %9d reads, %7d wrong (%.2e), %s dB (chance error %.1f) ; 8-bit blocks %s dB" % (ps, K, per, kind, reads, wrong, r["share"], "-" if r["dB"] is None else "%.1f" % r["dB"], r["chance_error_dB"], "-" if r["dB_of_the_8_bit_blocks"] is None else "%.1f" % r["dB_of_the_8_bit_blocks"]), flush=True)
json.dump(dict(made_by="lane arch, second sitting, t_a2_drawn.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program) on the noise of one kinetic program; drawn reads", rows=rows), open(sys.argv[1], "w", encoding="utf-8"), indent=1)
