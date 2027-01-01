# -*- coding: utf-8 -*-
"""Is the noise of noise8.Tile the noise of cell8.Tile?  (1) covariance of the smoothed fields, from the matrices; (2) the random increments themselves over many draws at a fixed state: variances and correlations of force, stress and
contact current, and between them, both forms; (3) speed of a draw.  noise_law.py <draws>"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, torch
torch.set_num_threads(1); torch.set_grad_enabled(False)
import cell4 as C, cell8 as E, noise8 as N
nd = int(sys.argv[1]); H = dict(Si=1.0, SoL=0.2, SoR=0.2); lev = {k: [H[k]] * 2 for k in H}; geo = E.geometry(); B = 16; rows = [E.model_row(lev, 0.26, "P", 3.4359, 0.686, 7100 + i) for i in range(B)]; rec = {}
for name, M in (("601 lanes", E), ("72 and 32 numbers", N)):
    k = M.Tile(geo, rows, np.ones((B, 2)), 2, "f4"); n = k.n; pick = [0, 5, 40, 41, 130, 220, 258, 259, 260, 300, 400, 517]; pc = [0, 30, 95, 96, 191]; X = []; t = time.time()
    for _ in range(nd):
        k.draw(); X.append(np.concatenate([(k.nw - k.w0).reshape(n, B)[pick], k.ns.reshape(n + 1, B)[[1] + pick[1:]], k.nh.reshape(-1, B)[pc]]))
    X = np.concatenate(X, 1).astype(float); rec[name] = (X.var(1), np.corrcoef(X), X.shape[1], (time.time() - t) / nd)
a, b = rec["601 lanes"], rec["72 and 32 numbers"]; ns = a[2]; r = b[0] / a[0]; dc = (b[1] - a[1])[np.triu_indices(len(a[0]), 1)]; chance = np.sqrt(2 * 2 / ns); sc = np.sqrt(2.0 / ns)
print("draws per place", ns); print("ratio of the variances, new over old: mean %.4f, from %.4f to %.4f; root mean square of (ratio - 1) %.4f, chance %.4f" % (r.mean(), r.min(), r.max(), np.sqrt(((r - 1) ** 2).mean()), chance)); print("correlations between places and fields: root mean square of the difference %.4f (chance at most %.4f), largest %.4f" % (np.sqrt((dc ** 2).mean()), sc, np.abs(dc).max()))
print("neighbouring faces 40, 41: correlation old %.5f new %.5f; 258, 259: %.5f %.5f" % (a[1][2, 3], b[1][2, 3], a[1][6, 7], b[1][6, 7])); print("error of the covariance from the matrices: %.1e" % k.law_error); print("time of a draw with %d rows: %.0f us old, %.0f us new" % (B, 1e6 * a[3], 1e6 * b[3]))
print("correlation of one draw with the next (new): ", end=""); k = N.Tile(geo, rows, np.ones((B, 2)), 2, "f4"); Y = []
for _ in range(2000):
    k.draw(); Y.append((k.nw - k.w0).reshape(n, B)[[40, 259]].ravel().copy())
Y = np.array(Y); Y -= Y.mean(0); print("%.4f (chance %.4f)" % ((Y[1:] * Y[:-1]).mean() / (Y ** 2).mean(), 1 / np.sqrt(Y.size)))
json.dump(dict(name="noise of the production engine (72 and 32 independent numbers) against the noise of Part VII's program (601 lanes)", passed=bool(k.law_error < 1e-6 and np.sqrt(((r - 1) ** 2).mean()) < 2 * chance and np.sqrt((dc ** 2).mean()) < 2 * sc), detail="largest error of any variance or covariance of the smoothed field, from the matrices, %.1e of a variance; increments over %d draws per place: ratio of the variances %.4f (chance of one ratio %.4f), root mean square difference of the correlations %.4f (chance %.4f)" % (k.law_error, ns, r.mean(), chance, np.sqrt((dc ** 2).mean()), sc)), open(os.path.join(HERE, "noise_law.json"), "w"), indent=1)
