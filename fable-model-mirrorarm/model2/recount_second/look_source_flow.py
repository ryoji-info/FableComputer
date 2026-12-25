# -*- coding: utf-8 -*-
"""The flow at the source end of the quarter cells in the last carrier period before the read end (recount's own program, no noise): when does it turn round, and how steeply?
The backward calculation of the noise is good only where the flow crosses zero steeply.      look_source_flow.py <job> [<job> ...]   -> printed"""
import math, sys
import numpy as np
import torch
import own_model2 as M

torch.set_grad_enabled(False); torch.set_num_threads(1)
for job in sys.argv[1:]:
    b = M.JOBS[job]; kind, lengths, law, rows = M.rows_of(job, [b[3]]); c = M.Cell(kind, lengths, law, rows, 2.0, 15.0); X = c.start(); N = int(round(b[4] / c.dt)); off = b[4] - N * c.dt; U = []; Q = []
    for i in range(N):
        if i >= N - 2 * c.steps:
            h0 = c.hf[:, 0] + c.clock[:, 0] * M.envelope(off + i * c.dt) * math.sin(M.W0 * (off + i * c.dt)); w0 = X[1][:, 0]; y = (w0 / M.VF) ** 2; U.append((w0 / h0 if law == "M" else w0 / torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * h0 * h0)))).numpy().copy()); Q.append((1.5 * X[2][:, 0] - 0.5 * X[2][:, 1]).numpy().copy())
        X = c.advance(off + i * c.dt, X)
    U, Q = np.array(U), np.array(Q)
    for r in (0, 1):
        u = U[:, r]; du = np.gradient(u, c.dt); z = np.where(np.sign(u[1:]) != np.sign(u[:-1]))[0]; print("%s bit %d: speed at x = 0 from %.3f to %.3f; share of the time with |u| below 0.01: %.3f, below 0.03: %.3f; turns: %s" % (job, r, u.min(), u.max(), (abs(u) < 0.01).mean(), (abs(u) < 0.03).mean(), "; ".join("t %.3f of a period, slope %+.3f per unit time, stress just inside %+.5f" % (((off + (N - 2 * c.steps + k) * c.dt) * M.F0) % 1, du[k], Q[k, r]) for k in z)), flush=True)
