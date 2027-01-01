# pooled F of the joined rows against the pair alone with the same random numbers
import os; import sys, glob, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
stem, tag = sys.argv[1], sys.argv[2]            # e.g. out/a85  m1   (files <stem>_noise_<tag>_s*.npz and <stem>_open_noise_<tag>_s*.npz)
def load(pat):
    X0, X1, ref = [], [], None
    for f in sorted(glob.glob(pat)):
        d = np.load(f)
        t, z = d["t"], d["z"].astype(complex)
        N = (z.shape[1] - 2) // 2
        mid, dif = 0.5 * (z[:, 0] + z[:, 1]), z[:, 0] - z[:, 1]
        u = dif / np.maximum(np.abs(dif), 1e-30)
        X0.append(((z[:, 2:2 + N] - mid[:, None]) * np.conj(u)[:, None]).real)
        X1.append(((z[:, 2 + N:] - mid[:, None]) * np.conj(u)[:, None]).real)
        ref = np.abs(dif) / 2
    return t, ref, np.concatenate(X0, 1), np.concatenate(X1, 1)
t, dj, j0, j1 = load("%s_noise_%s_s*.npz" % (stem, tag))
to, do, o0, o1 = load("%s_open_noise_%s_s*.npz" % (stem, tag))
n = min(len(t), len(to)); t = t[:n]
F = lambda a, b: (a.mean(1) - b.mean(1)) / (a.std(1, ddof=1) + b.std(1, ddof=1))
Fj, Fo = F(j0[:n], j1[:n]), F(o0[:n], o1[:n])
dmj, dmo = (j0[:n].mean(1) - j1[:n].mean(1)) / 2, (o0[:n].mean(1) - o1[:n].mean(1)) / 2
sj, so = (j0[:n].std(1, ddof=1) + j1[:n].std(1, ddof=1)) / 2, (o0[:n].std(1, ddof=1) + o1[:n].std(1, ddof=1)) / 2
print("%s %s: %d rows with noise per bit, joined and pair alone" % (stem, tag, j0.shape[1]))
print("   time   | joined: half distance, spread, F | pair alone: half distance, spread, F | ratio of F | rows alike (correlation of the noise parts)")
for tt in np.arange(t[0] + 2.0, t[-1] + 0.01, 0.5):
    i = min(np.searchsorted(t, tt), n - 1)
    c = np.corrcoef(np.r_[j0[i] - j0[i].mean(), j1[i] - j1[i].mean()], np.r_[o0[i] - o0[i].mean(), o1[i] - o1[i].mean()])[0, 1]
    print("  %5.1f ps | %7.2f %6.2f %5.2f | %7.2f %6.2f %5.2f | %5.2f | %.2f" % (tt, dmj[i] * 1e3, sj[i] * 1e3, Fj[i], dmo[i] * 1e3, so[i] * 1e3, Fo[i], Fj[i] / Fo[i], c))
res = {}
for lo, hi in ((0.010, 0.025), (0.025, 0.050), (0.050, 0.080)):
    wj, wo = (dmj > lo) & (dmj < hi), (dmo > lo) & (dmo < hi)
    if wj.any() and wo.any():
        res["%d-%d" % (lo * 1e3, hi * 1e3)] = (float(Fj[wj].mean()), float(Fo[wo].mean()))
        print("  half distance %2.0f to %2.0f mV: joined F %.2f (%.2f to %.2f ps), pair alone F %.2f (%.2f to %.2f ps), ratio %.2f" % (lo * 1e3, hi * 1e3, Fj[wj].mean(), t[wj][0], t[wj][-1], Fo[wo].mean(), t[wo][0], t[wo][-1], Fj[wj].mean() / Fo[wo].mean()))
json.dump(res, open("%s_pool_%s.json" % (stem, tag), "w"))
