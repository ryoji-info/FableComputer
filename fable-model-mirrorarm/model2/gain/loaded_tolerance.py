# -*- coding: utf-8 -*-
"""Second sitting.  How exactly must the loaded cell of cells_law_G.json (gain 3 into the next gate) be built?  Copies with random errors (normal, standard deviation e in percent) of every length, gate distance and voltage, e percentage points of the rest density, e degrees of the pump's phase.
One slot of the plan from rest, next gate as load (e1c_slope_load.py, class Slot; law G, 0.85 ps, 57.2 ohm um).  Two numbers per copy: the gain at the best input phase of that copy, and the gain at the input phase that is best for the exact cell (the phase cannot be set for every cell one by one).
usage: loaded_tolerance.py <out> <file>:<key> [e=1,2,5] [copies=64] [n=63] [seed=7]"""
import e1c_slope_load as L
from e1c_slope_load import *


class Mat(L.Slot):
    def matrix(self, tend=L.TEND):
        T0, y, um, ts, U = 1 / F0, self.y, np.zeros(self.B), [], []
        for i in range(int(round((tend + 0.02) / self.dt))):
            t = i * self.dt
            if t > tend - T0 - 0.1:
                a = self.drive(t)
                ts.append(t)
                U.append(((0.5 * float(self.v2) / np.sqrt(y[0][-1]) + self.Es[-1]) * y[3][:, -1] - np.array(a)[:, None] * self.D[-1]).astype(float))
            if i % 4 == 0:
                um = np.fmax(um, np.abs(u_of(y[1][1:-1], y[0][:-1] * self.wl + y[0][1:] * self.wr)).max(0))
            y = self.step(y, t)
        ts, U = np.array(ts), np.array(U)
        s = (ts > tend - T0 + 1e-9) & (ts <= tend + 1e-9)
        Z = 2j * (U[s] * np.exp(-1j * self.w0 * ts[s])[:, None, None]).mean(0) * self.fac
        return np.array([[Z[0].real, Z[1].real], [Z[0].imag, Z[1].imag]]).transpose(2, 0, 1), um      # copies x 2 x 2


opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
f, k = sys.argv[2].rsplit(":", 1)
d = json.load(open(os.path.join(HERE, f), encoding="utf-8"))
c = d[k].get("cell", d[k])
c = dict(stack=tuple(c["stack"]), len=tuple(c["len"]), lev=c["lev"], tau=TAU, pump=[(p[0], 2, p[2], p[3]) for p in c["pump"]])
N_, n, t0, out = int(opt.get("copies", 64)), int(opt.get("n", 63)), time.time(), []
M, u = Mat([c], [counts_of(c["len"], n)], sm=0.05).matrix()
v0 = np.linalg.svd(M[0])[2][0]
print("the cell itself: gain %.3f (best phase), %.3f (worst), speed %.3f" % (*np.linalg.svd(M[0], compute_uv=False), u[0]), flush=True)
rng = np.random.default_rng(int(opt.get("seed", 7)))
for e in [float(v) for v in opt.get("e", "1,2,5").split(",")]:
    z = rng.standard_normal
    q = lambda v: tuple(x * (1 + 0.01 * e * z()) for x in v)
    rows = [dict(stack=q(c["stack"]), len=q(c["len"]), lev={a: v + 0.01 * e * z() for a, v in c["lev"].items()}, tau=TAU, pump=[(p[0], 2, p[2] * (1 + 0.01 * e * z()), p[3] + e * z()) for p in c["pump"]]) for _ in range(N_)]
    M, u = Mat(rows, [counts_of(x["len"], n) for x in rows], sm=0.05).matrix()
    ok = np.isfinite(M).all((1, 2))
    g = np.array([np.linalg.svd(m, compute_uv=False)[0] if o else np.nan for m, o in zip(M, ok)])
    h = np.array([np.linalg.norm(m @ v0) if o else np.nan for m, o in zip(M, ok)])
    r = dict(error_percent=e, copies=N_, lost=int((~ok).sum()), gain_best_phase=[float(np.nanmean(g)), float(np.nanstd(g)), float(np.nanmin(g)), float(np.nanmax(g))], gain_fixed_phase=[float(np.nanmean(h)), float(np.nanstd(h)), float(np.nanmin(h)), float(np.nanmax(h))], speed=[float(np.nanmean(u[ok])), float(np.nanstd(u[ok])), float(np.nanmax(u[ok]))], over_the_speed_limit=int((u[ok] > 0.36).sum()), gains=g.tolist(), gains_fixed=h.tolist(), speeds=u.tolist())
    out.append(r)
    print("errors of %g percent: gain at the best phase of each copy %.2f +- %.2f (%.2f to %.2f); at the fixed phase %.2f +- %.2f (%.2f to %.2f); speed %.3f +- %.3f, over 0.36: %d of %d; lost %d | %.0f s" % (e, *r["gain_best_phase"], *r["gain_fixed_phase"], r["speed"][0], r["speed"][1], r["over_the_speed_limit"], N_, r["lost"], time.time() - t0), flush=True)
dump(dict(source=sys.argv[2], cell=c, cells_per_half=n, cases=out), "check_best_loaded_tolerance_%s.json" % sys.argv[1])
