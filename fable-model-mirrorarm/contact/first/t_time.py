# -*- coding: utf-8 -*-
"""Time per step of the row runs of rows_first.py (g3_row.py with the class of contact_first.py) for batches of different size: real tuning rows of the driver, cut to a short
Tset and two slots, so that one run takes well under a minute.  The time of a full batch of 17 slots follows from the number of steps (227,000).
usage: t_time.py cuda | cpu     (cuda through with_gpu.py)"""
import json, os, shutil, sys, tempfile, time
dev = sys.argv[1]; os.environ["HA_DEVICE"] = dev
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
import rows_first as F
import g3_row
E = C.E; tmp = tempfile.mkdtemp(prefix="time_"); tf = os.path.join(tmp, "table.json")
json.dump(dict(A_n={"0": 0.0038, "20": 0.0038, "57.2": 0.0038, "100": 0.0038, "150": 0.0038}), open(tf, "w")); rows = F.tuning_rows(F.Table(tf))        # sizes for the timing only
dt = E.TP / 400; full = int(np.ceil((150.0 + 17 * E.SLOT + 1.0) / dt)); res = []
print("a full row (150 units, 17 slots) has about %d steps" % full)
for n in ((60, 180, 360, 512, 684) if dev == "cuda" else (12, 60, 180)):
    q = [dict(r, bits=r["bits"][:2]) for r in rows[:n]]; T0 = 20.0
    C.install(ends="wave", R=[r["R"] for r in q], graph=dev == "cuda")
    jf = os.path.join(tmp, "j.json"); json.dump(dict(cell="G1", N=99, npp=400, Tset=T0, nslots=2, feed="top", rows=q), open(jf, "w"))
    sys.argv = ["g3_row.py", jf, os.path.join(tmp, "o.json")]; t0 = time.time(); g3_row.main(); s = json.load(open(os.path.join(tmp, "o.json")))["seconds"]; k = int(np.ceil((T0 + 2 * E.SLOT + 1.0) / dt))
    res.append(dict(rows=n, steps=k, seconds=s, ms_per_step=1e3 * s / k, full_batch_s=s / k * full, full_per_row_s=s / k * full / n))
    print("%s: %3d rows, %d steps in %.1f s = %.3f ms per step; a full batch %.0f s, %.2f s per row" % (dev, n, k, s, 1e3 * s / k, res[-1]["full_batch_s"], res[-1]["full_per_row_s"]), flush=True)
json.dump(res, open(os.path.join(F.HERE, "t_time_%s.json" % dev), "w"), indent=1)
shutil.rmtree(tmp, ignore_errors=True)
