# -*- coding: utf-8 -*-
"""Checks step 2 by another route.  The cell's answer H(f) to each noise tone comes from one short push of the density at the source end.  With the known phases of the 256 tones of
every row this predicts every single drain phasor of rest_first.json.
What it cannot give exactly: without drift the condition on the stress at x = 0 is there only while fluid flows in.  The answer then grows in proportion to the noise, but the
answer to many tones is not the sum of the answers to each.  So a few percent remain.
Use: the chance of the 8 rows is in the measured and in the predicted k alike.  k_expected x (measured / predicted) is therefore k with this chance taken out ("smoothed").
Writes rest_check.json.  Processor, about two minutes."""
import json, os
os.environ["HA_DEVICE"] = "cpu"
import numpy as np
import contact_first as C, held as H
import g2_row, g3_row
C.torch.set_num_threads(2); E, L = C.E, C.L
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, "rest_first.json"), encoding="utf-8"))
RS = sorted({x["contact"] for x in D["rows"]}); q = [(R, l) for R in RS for l in (0, 1)]; T0, W, a = 30.0, 0.4, 1e-3
p = H.run_held([dict(J=0.0, s=(-0.2, 0.4)[l], R=R) for R, l in q], nsl=3, keep=True, Tset=0.0, noise=lambda t: np.repeat((a * np.exp(-((t - T0) / W) ** 2) * np.sin(E.W0 * (t - T0)))[:, None, None], len(q), 1))
t, y = p["t"], p["y"]; ex = np.exp(-1j * 2 * np.pi * np.outer(g3_row.NF, t)); Hf = (ex @ y) / (ex @ (a * np.exp(-((t - T0) / W) ** 2) * np.sin(E.W0 * (t - T0))))[:, None]
dt = t[1] - t[0]; print("rest of the answer at the end of the push run (part of its peak): %.1e" % (np.abs(y[-400:]).max() / np.abs(y).max()))
print("| contact | bit | k measured | k from the prediction | k expected over all phases | rms of (measured - predicted) / rms |"); worst = 0; tab = {}
for i, (R, l) in enumerate(q):
    rows = [x for x in D["rows"] if x["contact"] == R and x["bit"] == l and x["size"] == D["noise_size"]]; Zm, Zp = [], []
    for x in rows:
        c = Hf[:, i] * np.exp(1j * g2_row.tone_phases(x["seed"])) * x["size"] / 16.0; P = np.zeros((5, 16), complex)
        for e, tr in enumerate(H.TR5):
            for j in range(1, 17):
                t1 = 150.0 + j * E.SLOT + tr; n = np.arange(int(np.floor((t1 - E.TC) / dt)) - 2, int(np.ceil(t1 / dt)) + 3); tt = n * dt             # the window of L.ph ends at t1
                P[e, j - 1] = L.ph(tt, (np.exp(1j * 2 * np.pi * np.outer(tt, g3_row.NF)) @ c).imag, E.W0, t1, 1)
        Zp.append(P / x["size"]); Zm.append((np.array(x["Zre"]) + 1j * np.array(x["Zim"]))[:, 1:] / x["size"])
    Zm, Zp = np.array(Zm), np.array(Zp); k = lambda Z: np.sqrt((np.abs(Z) ** 2).mean() / 2); e = np.sqrt((np.abs(Zm - Zp) ** 2).mean() / (np.abs(Zm) ** 2).mean()); worst = max(worst, e)
    kx = [v["k_exp"] for v in D["expected"] if v["contact"] == R and v["bit"] == l][0]; tab[R, l] = dict(measured=float(k(Zm)), predicted=float(k(Zp)), expected=kx, smoothed=float(kx * k(Zm) / k(Zp)))
    print("| %g | %d | %.4f | %.4f | %.4f | %.1e |" % (R, l, k(Zm), k(Zp), kx, e))
print("largest relative difference between predicted and measured phasors (rms over 640 phasors of a case): %.1e" % worst)
m = lambda f, R: float(np.sqrt(0.5 * (tab[R, 0][f] ** 2 + tab[R, 1][f] ** 2))); both = []
print("\nboth bit states together (mean square)\n| contact | k measured | k smoothed | k(0)/k(R) measured | k(0)/k(R) smoothed | difference |")
for R in RS:
    a, b = m("measured", RS[0]) / m("measured", R), m("smoothed", RS[0]) / m("smoothed", R); both.append(dict(contact=R, k_measured=m("measured", R), k_smoothed=m("smoothed", R), k0_over_k_measured=a, k0_over_k_smoothed=b))
    print("| %g | %.4f | %.4f | %.4f | %.4f | %+.1f %% |" % (R, m("measured", R), m("smoothed", R), a, b, 100 * (b / a - 1)))
json.dump(dict(what="k(R) of step 2 with the chance of the seeds taken out (check_rest.py)", cases=[dict(contact=R, bit=l, **v) for (R, l), v in tab.items()], both_states=both), open(os.path.join(HERE, "rest_check.json"), "w"), indent=1)
