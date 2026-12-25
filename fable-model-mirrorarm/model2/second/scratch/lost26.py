import os; import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, torch, cell3 as C
torch.set_num_threads(2); torch.set_grad_enabled(False)
for n in (480, 960):
    g = C.mirror(n); e = C.Cell3(g, [C.row(dict(Si=[-0.2]), [("TL", 1, -A), ("TR", 1, A)], "V", law="G", gc=0.7258, lc=220.0) for A in (0.22, 0.26)]); s, (kp, ki, ee) = e.T.times(int(9.5 / (C.BLK * e.dt))); steps = int(9.4 / e.dt); lowest = [(9.0, 0, 0.0)] * 2; dead = [None, None]
    for k in range(steps):
        if k % C.PK == 0 and k == 0:
            e._coef(0, 0, 0.0); e._ghosts()
        e.step(s[:, 2 * k], s[:, 2 * k + 1], False)
        if k % 8 == 0 or k > 6.5 / e.dt:
            h = e.h.numpy()
            for i in range(2):
                if dead[i] is None:
                    j = int(np.nanargmin(h[i])); v = h[i, j]
                    if v < lowest[i][0]:
                        lowest[i] = (float(v), (k + 1) * e.dt, float(g.x[j] * C.LU), float(e.Ux[i, j + 1] / C.VF))
                    if not np.isfinite(h[i]).all() or v <= 0:
                        dead[i] = ((k + 1) * e.dt, float(g.x[j] * C.LU))
    print(n, "cells:", [dict(clock=A, lowest="h %.4f at t %.3f, x %.1f nm, u/v_F %.4f" % l, lost=d) for A, l, d in zip((0.22, 0.26), lowest, dead)], flush=True)
