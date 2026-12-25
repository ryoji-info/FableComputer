import os, sys, time, importlib
import numpy as np
import torch
torch.set_num_threads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *
import rules
base = dict(R=0.0, form="P", Si=[-0.2, 0.4], A=0.12)
held = lambda b: dict(base, Si=[-0.2, 0.4][b])
sw = lambda arm: rules.rows_of(base, arm)
th = THETA1 / 0.686 * 4
def go(name, mod, rows, **kw):
    m = importlib.import_module(mod)
    t = time.time()
    o = m.run(rows, N=100, geom="quarter", theta=np.full(len(rows), th), quiet_nm=15.0, dtype=torch.float32, stop_after=SLOT * 0.62, read_slots=(0,), reads=(30.0,), **kw)
    d = o["dead"] / SLOT
    print("%-46s lost %d of %d, times %s, largest speed before %.2f, lowest %.3f, %d steps per period, %.0f s" % (name, np.isfinite(d).sum(), len(rows), np.round(np.sort(d[np.isfinite(d)]), 3)[:8], o["umax"].max(), o["hmin"].min(), o["npp"], time.time() - t), flush=True)
r1 = [held(b) for b in (0, 1) for _ in range(5)]
r2 = [sw(a) for a in (0, 1) for _ in range(5)]
f = 1.5 * 577 / 1186
print({k: v for k, v in r2[0].items()})
go("held bits, mir5, every 1", "mir5", r1, nslot=1, seed=5, every=1, dt_factor=f)
go("held bits, mir3, every 2", "mir3", r1, nslot=1, seed=5, every=2, dt_factor=f)
go("switching rows, mir3, every 2, 17 slots", "mir3", r2, nslot=17, seed=5, every=2, dt_factor=f)
