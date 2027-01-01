# the estimate of F from the spread of the pair's early swing, held against counted wrong decisions (the retimed pair alone)
import os; import sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from statistics import NormalDist
import joint as J
amp, N, m, ton = float(sys.argv[1]) * 1e-3, int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
seed_no = int(sys.argv[5]) if len(sys.argv) > 5 else 5
B = 2 + 2 * N
sd = np.r_[amp, -amp, np.full(N, amp), np.full(N, -amp)]
nz = np.r_[0.0, 0.0, np.ones(2 * N)]
P = [dict(m=m, V=0.94, pump=0.25, theta=math.radians(45.0), ton=ton, edge=3.0, seed=sd, seed_ph=5.0, seed_t0=0.0, seed_t1=11.59, seed_tau=0.5)]
tr = J.run(B, 0.85, [], P, ton + 14.0, noise=nz, seed=seed_no)
t = tr["t"]
z = J.sliding(t, tr["Vp"][:, 0].astype(float))
f = J.fstat(t, z[:, 0], z[:, 1], z[:, 2:2 + N], z[:, 2 + N:])
zf = z[-1]
w = ((zf[2:2 + N] * np.conj(zf[0])).real < 0).sum() + ((zf[2 + N:] * np.conj(zf[1])).real < 0).sum()
p = w / (2 * N)
Fc = -NormalDist().inv_cdf(max(p, 0.5 / (2 * N)))
print("input %.0f uA x m %.0f, %d runs, switch-on %.0f ps: wrong at the end %d = %.2f %% -> F %.2f (counted)  [%.0f s]" % (amp * 1e3, m, 2 * N, ton, w, 100 * p, Fc, tr["seconds"]))
for tt in np.arange(ton - 3, ton + 8.01, 1.0):
    i = np.searchsorted(t, tt)
    print("  %5.1f ps: half distance %7.2f mV, spread %6.2f %6.2f mV, F %.2f, wrong sign now %.2f %%" % (tt, f["d"][i] * 1e3, f["s0"][i] * 1e3, f["s1"][i] * 1e3, f["F"][i], 50 * (f["wrong0"][i] + f["wrong1"][i])))
