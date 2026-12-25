# -*- coding: utf-8 -*-
"""The driver's module (second\\cell3.py, array version, on the processor) for Part VI's cell with the drift: one held bit from rest through slot 0, with the plan's noise for 0.686 um and with the same random numbers
at a tenth of the strength (W = 68.6 um).  Bit 0 uses the seeds of the stored test rows (arm B, pairs 0 to R-1), so its slot 0 must come out as stored.
    driver_direct.py <M|G> [random rows per bit, default 32]     -> driver_direct_<law>.json"""
import json, math, os, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second"))
import cell3 as C
from second_reading import everything, group, HERE, READ_ENDS, SLOT

torch.set_num_threads(2); torch.set_grad_enabled(False); LAW = sys.argv[1]; R = int(sys.argv[2]) if len(sys.argv) > 2 else 32; name = "P6D-" + LAW; D = everything("b_rows"); P = group(D, name, "test", 1, 0.06); tic = time.time()
row = lambda b, W=None, seed=None: C.row({"Ss": [(-0.20, 0.40)[b]] * 17}, [("T", 1, 0.06)], "P", law=LAW, tau=3.4359, J=0.05975, W=W, seed=seed, sigma=15.0)
rows = [row(0), row(1)] + [row(b, W, P[i][1]["seed"] + (7000000 if b else 0)) for b in (0, 1) for W in (0.686, 68.6) for i in range(R)]
g = C.quarter(240, (136.056, 85.290, 136.056), k_edge=10.0); k = C.Cell3(g, rows); print("%s  %s: %d rows, %d cells, m %d" % (time.strftime("%H:%M:%S"), name, len(rows), g.n, k.T.m), flush=True)
o = k.run(SLOT - 0.5, lambda *a: print(*a, flush=True)); z = C.reads(o, k.T, 17, names=("y",), slots=range(1))["y"][:, 0, :, 0]
np.savez_compressed(os.path.join(HERE, "driver_direct_%s_record.npz" % LAW), t=o["t"], dt=o["dt"], ar=o["ar"], br=o["br"], y=z); out = dict(set=name, random_rows_per_bit=R, reads=[]); q = lambda z: math.sqrt((abs(z) ** 2).mean() / 2); cov = lambda z: (np.stack([z.real, z.imag]) @ np.stack([z.real, z.imag]).T / z.size).tolist(); w = lambda z: "%.5f, %.5f" % tuple(np.sqrt(np.linalg.eigvalsh(cov(z))))
st = np.array([[complex(P[i][1]["y"][0][e]) for e in range(5)] for i in range(R)]); print("bit 0 at the plan's strength against the stored slot 0: largest difference %.1e" % abs(z[2:2 + R] - st).max())
for e in range(5):
    for b in (0, 1):
        s = 2 + 2 * R * b; one, small = z[s:s + R, e] - z[b, e], 10 * (z[s + R:s + 2 * R, e] - z[b, e]); out["reads"].append(dict(read_end=READ_ENDS[e], bit=b, y_free=[z[b, e].real, z[b, e].imag], full=q(one), tenth=q(small), cov_full=cov(one), cov_tenth=cov(small), difference=q(one - small)))
        print("  read end %.3f bit %d: |y| %.4f | per quadrature, 0.686 um: plan's strength %.5f (directions %s), a tenth of it, times ten %.5f (%s), chance error %.1f %%; the two differ row by row by %.5f" % (READ_ENDS[e], b, abs(z[b, e]), q(one), w(one), q(small), w(small), 50 / math.sqrt(R), q(one - small)), flush=True)
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "driver_direct_%s.json" % LAW), "w", encoding="utf-8"), indent=1); print("%s  %.0f s" % (out["written"], time.time() - tic))
