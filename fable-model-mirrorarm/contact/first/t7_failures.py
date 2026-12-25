# -*- coding: utf-8 -*-
"""Why do held rows of design D, bit 1, fail at large clocks with no or a small contact?  The same rows with
  wave        the source end of this test
  published   the package itself, Part VI's published conditions
  density     the package with control/source_forms.py, form "density" (right number of conditions, even mirror)
and, for every row, where and when the speed first passes 0.7 (place, time in the slot, flow direction at the source end), with the profile at that moment.
usage: t7_failures.py <ends> [cells]      processor"""
import json, os, sys
os.environ["HA_DEVICE"] = os.environ.get("HA_DEVICE", "cpu")
import numpy as np
import contact_first as C, held as H
C.torch.set_num_threads(2); torch, E = C.torch, C.E
HERE = os.path.dirname(os.path.abspath(__file__)); ends = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 99; J = 0.05975
rows = [dict(J=J, A=a, s=0.4, R=0.0) for a in (0.10, 0.14, 0.17, 0.20, 0.26, 0.32)]
if ends == "wave":
    rows += [dict(J=J, A=a, s=0.4, R=r) for r, a in ((10.0, 0.20), (10.0, 0.26), (20.0, 0.26), (20.0, 0.32), (30.0, 0.32))]
if ends == "density":
    sys.path.insert(0, os.path.join(C.PACK, "control")); import source_forms as F; F.first(C.G, "density")
B = len(rows); st = dict(first=[None] * B, ring=[], big=np.zeros(B), prof=[None] * B)


def hook(sim, h, q):
    if sim.n % 4:
        return
    u = (q / h)[:, 0, 1:N + 2]; m, i = u.abs().max(1); m = torch.nan_to_num(m, nan=1e9)
    st["ring"] = (st["ring"] + [(sim.n * sim.dt, h[:, 0, 1:N + 2].clone(), q[:, 0, 1:N + 2].clone(), sim.Pi[:, 0, 1:N + 2].clone())])[-60:]
    for b in np.nonzero((m > 0.7).numpy())[0]:
        if st["first"][b] is None:
            t = sim.n * sim.dt; st["first"][b] = dict(t=float(t), slot=float((t - 150) / E.SLOT), node=int(i[b]), q_end=float(q[b, 0, 1]))
            st["prof"][b] = [(tt, a[b].numpy().tolist(), c[b].numpy().tolist(), p[b].numpy().tolist()) for tt, a, c, p in st["ring"]]


r = H.run_held(rows, N=N, ends="wave" if ends == "wave" else "package", hook=hook)
x = np.linspace(0, 1, N + 1)
print("\nsource end: %s, %d grid cells, %.0f s" % (ends, N, r["seconds"]))
print("| contact | clock | failed | |Z| slots 1, 2, 3 (42.864) | largest speed | first time that a speed passes 0.7 |")
for b, c in enumerate(rows):
    f = st["first"][b]
    print("| %g | %.2f | %s | %s | %.3g | %s |" % (c["R"], c["A"], "yes" if r["dead"][b] else "no", ", ".join("%.4f" % v for v in np.abs(r["Z"][b, 1])), r["umax"][b], "-" if f is None else "slot %.3f, node %d of %d, q(0) = %+.3f" % (f["slot"], f["node"] + 1, N + 1, f["q_end"])))
json.dump(dict(rows=rows, first=st["first"], prof=st["prof"], umax=r["umax"].tolist(), dead=r["dead"].tolist()), open(os.path.join(HERE, "t7_%s_%d.json" % (ends, N)), "w"))
