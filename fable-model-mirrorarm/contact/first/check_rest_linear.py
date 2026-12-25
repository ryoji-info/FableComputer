# -*- coding: utf-8 -*-
"""Why does the prediction of check_rest.py hold only within a few percent?  Claim: because the stress condition at x = 0 is there only while fluid flows in.
Test: the same prediction for rows without a contact, once with the source end of this test ("wave") and once with Part VI's published end ("copy"), where the stress condition holds
at all times and the cell is linear for small signals.  Same noise, seeds of step 2, 8 rows per bit, 5 slots.  Processor, a few minutes."""
import os
os.environ["HA_DEVICE"] = "cpu"
import numpy as np
import contact_first as C, held as H
import g2_row, g3_row
C.torch.set_num_threads(2); E, L = C.E, C.L; T0, W, a, NS, A0 = 30.0, 0.4, 1e-3, 5, 0.0038
rows = [(l, 7900000 + 1000 * l + k) for l in (0, 1) for k in range(8)]; CPH = np.array([np.exp(1j * g2_row.tone_phases(s)) for _, s in rows]).T
push = lambda t: a * np.exp(-((t - T0) / W) ** 2) * np.sin(E.W0 * (t - T0))
print("| source end | bit | k measured | k from the prediction | rms of (measured - predicted) / rms |")
for ends in ("wave", "copy"):
    p = H.run_held([dict(J=0.0, s=s) for s in (-0.2, 0.4)], nsl=3, keep=True, Tset=0.0, ends=ends, noise=lambda t: np.repeat(push(t)[:, None, None], 2, 1))
    t, y = p["t"], p["y"]; dt = t[1] - t[0]; ex = np.exp(-1j * 2 * np.pi * np.outer(g3_row.NF, t)); Hf = (ex @ y) / (ex @ push(t))[:, None]
    r = H.run_held([dict(J=0.0, s=(-0.2, 0.4)[l]) for l, _ in rows], nsl=NS, ends=ends, noise=lambda t: ((np.exp(1j * 2 * np.pi * np.outer(t, g3_row.NF)) @ CPH).imag * (A0 / 16.0))[:, :, None])
    for l in (0, 1):
        Zm, Zp = [], []
        for i, (b, s) in enumerate(rows):
            if b != l:
                continue
            c = Hf[:, l] * CPH[:, i] / 16.0; P = np.zeros((5, NS - 1), complex)
            for e, tr in enumerate(H.TR5):
                for j in range(1, NS):
                    t1 = 150.0 + j * E.SLOT + tr; n = np.arange(int(np.floor((t1 - E.TC) / dt)) - 2, int(np.ceil(t1 / dt)) + 3); tt = n * dt
                    P[e, j - 1] = L.ph(tt, (np.exp(1j * 2 * np.pi * np.outer(tt, g3_row.NF)) @ c).imag, E.W0, t1, 1)
            Zp.append(P); Zm.append(r["Z"][i][:, 1:] / A0)
        Zm, Zp = np.array(Zm), np.array(Zp); k = lambda Z: np.sqrt((np.abs(Z) ** 2).mean() / 2)
        print("| %s | %d | %.4f | %.4f | %.1e |" % ({"wave": "this test (stress condition only while fluid flows in)", "copy": "Part VI's published end (at all times)"}[ends], l, k(Zm), k(Zp), np.sqrt((np.abs(Zm - Zp) ** 2).mean() / (np.abs(Zm) ** 2).mean())), flush=True)
