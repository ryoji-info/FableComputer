import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import torch
torch.set_num_threads(1)
import p6core as P
c = P.G1()
for B in (10, 40, 120):
    rows = [dict(cell=c, J=0.0835, visc=True, init=None, s1=0.0, s2=0.0, sched=dict(l1=[0.0, 0.1], l2=[0.0, 0.0], slot=P.SLOT, tc=50.0, te=8.0),
                 drive=dict(kind="bits", amp=0.005, ph=0.0, bits=[1, 1], slot=P.SLOT), noise=dict(amp=0.00384, seed=i)) for i in range(B)]
    e = P.TEngine(rows, 240, sample=0.04); e.pk = 8
    e.t = torch.zeros(B, dtype=torch.float64); e.blk_um = torch.zeros(B, dtype=torch.float64)
    t0 = time.time()
    for _ in range(500):
        e._one()
    print(B, "ms/step %.2f" % ((time.time() - t0) / 500 * 1e3), "m", e.m, flush=True)
