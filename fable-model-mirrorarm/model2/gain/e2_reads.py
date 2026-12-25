# -*- coding: utf-8 -*-
"""E2(iv), addition: how early can the arm be read?  M, read noise and wrong bits for read periods that end 14.864 to 42.864 after the start of the slot (steps of one carrier period), nominal clock, thermal noise of scale 1.
Rows: Part VI's order of 17 slots (inputs a and b), noise-free and nr times with noise.
usage: e2_reads.py <arm> <friction ps> <clock> <grid> <out name> [rows=32]"""
from e2_tools import *

arm, tps, clock, grid, name = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
opt = dict(a.split("=") for a in sys.argv[6:] if "=" in a)
nr = int(opt.get("rows", 32))
R = [14.864 + 4.0 * k for k in range(8)]
t0 = time.time()
sw = np.array([[b[0] for b in SEQ], [b[1] for b in SEQ]], float)
r = run_arm(arm, clock, np.concatenate([sw, np.repeat(sw, nr, 0)]), noise=np.r_[0.0, 0.0, np.full(2 * nr, 1.0)], seed=21, m=grid, tps=tps, reads=R)
bits, out = sw.T[1:].astype(bool), []
for j, te in enumerate(R):
    Z = r["y"][1:, j, :2]
    a, th, M = axis_of(Z[~bits], Z[bits])
    X = proj(r["y"][1:, j, 2:], a, th)
    d, B = X - np.repeat(proj(Z, a, th), nr, 1), np.repeat(bits, nr, 1)
    s = float(np.sqrt((d ** 2).mean()))
    out.append(dict(read_end=te, M=float(M), sigma=s, F=float(M / s), wrong=int(((X > 0) != B).sum()), slots=int(X.size), ps_to_edge_start=(51.0 - te) * 0.24735))
    print("%s %.2f ps clock %.3f: read end %.3f (%.2f ps before the edge starts): M %.4f, noise %.4f, F %.1f, wrong %d of %d" % (arm, tps, clock, te, out[-1]["ps_to_edge_start"], M, s, M / s, out[-1]["wrong"], X.size), flush=True)
print("%.0f s, grid %s, %d steps per period, lost rows %d" % (time.time() - t0, grid, r["npp"], int((~np.isnan(r["dead"])).sum())))
dump(dict(arm=arm, tau_ps=tps, clock=clock, grid=grid, reads=out), "e2_reads_%s.json" % name)
