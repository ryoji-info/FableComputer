# -*- coding: utf-8 -*-
"""Where do the 7 % of P6N-G, bit 0, come from?  The recount's own program forward in time with random numbers at a tenth of the plan's strength, one held bit, every random row in three forms with the SAME
random numbers, which differ only in the stress condition at the source end of the quarter cell:
  hard    switched by the sign of the row's own flow (as in own_direct.py, the stored rows and the plan);
  smooth  switched within a speed of 0.01 (as in the backward calculation, option soft=0.01);
  frozen  switched by the flow of the row without noise (what a backward calculation with the hard switch sees).
    own_direct_switch.py <job> <bit> [random rows, default 256]     -> own_direct_switch_<job>_bit<b>.json"""
import json, math, os, sys, time
import numpy as np
import torch
import own_model2 as M

job, bit = sys.argv[1], int(sys.argv[2]); R = int(sys.argv[3]) if len(sys.argv) > 3 else 256; base = M.JOBS[job]; tic = time.time(); torch.set_grad_enabled(False); D = torch.float64; HERE = M.HERE; NAMES = ("hard", "smooth", "frozen"); STR = 0.1
kind, lengths, law, two = M.rows_of(job, [base[3]]); one = [two[bit]]; c1 = M.Cell(kind, lengths, law, one, 2.0, 15.0); X1 = c1.start()
c = M.Cell(kind, lengths, law, one * (3 * R + 2), 2.0, 15.0); X = tuple(x.repeat(3 * R + 2, 1) for x in X1); H, S = 3 * R, 3 * R + 1          # the last two rows have no noise: hard, smooth
amp = torch.full((3 * R + 2, 1), STR / math.sqrt(0.686), dtype=D); amp[H:] = 0; sm = c.smooth; c.smooth = lambda z: z; gen = torch.Generator().manual_seed(1224001 + sum(map(ord, job)) + bit)


class Switch:
    """stands in the place of own_model2's number `soft`: -u0 / Switch -> the argument of the sigmoid, row by row"""
    def __bool__(self): return True

    def __rtruediv__(self, x):
        y = x * 1e12; y[R:2 * R] = x[R:2 * R] / 0.01; y[S] = x[S] / 0.01; y[2 * R:3 * R] = x[H] * 1e12; return y


c.soft = Switch()


def field(k):
    r = sm(torch.randn(R, k, generator=gen, dtype=D)); return torch.cat([r, r, r, 0 * r[:2]]) * amp


end = base[4]; N = int(round(end / c.dt)); off = end - N * c.dt; ts = lambda i: off + i * c.dt; v = []; none = torch.zeros(1, 1, dtype=D); assert float(c.G.abs().max()) == 0
for i in range(N):
    if i >= N - c.steps: v.append(c.volt(X, ts(i)))
    X = c.advance(ts(i), X, (field(c.lanes[0]), field(c.lanes[1]), none))
v = torch.stack(v).numpy(); t = np.array([ts(i) for i in range(N - c.steps, N)]); W = 2j / c.steps * np.exp(-1j * M.W0 * t); Zv = np.tensordot(W, v, 1); a = (W @ np.array([M.envelope(x) * math.sin(M.W0 * x) for x in t])) * c.clock.numpy() * c.Aw; r = c.mw / c.hw; y = ((Zv - r * c.nus * a) / (c.mw * c.Kw + r * c.nus))[:, 0]
q = lambda z: math.sqrt((abs(z) ** 2).mean() / 2); dev = {"hard": (y[:R] - y[H]) / STR, "smooth": (y[R:2 * R] - y[S]) / STR, "frozen": (y[2 * R:3 * R] - y[H]) / STR}; out = dict(job=job, bit=bit, random_rows=R, strength=STR, cells=c.n, steps_per_period=c.steps, read_end=end, y_free_hard=[y[H].real, y[H].imag], y_free_smooth=[y[S].real, y[S].imag], per_quadrature={}, directions={})
for n in NAMES:
    z = dev[n]; ok = np.isfinite(z); cov = np.cov(np.stack([z[ok].real, z[ok].imag]), bias=True); out["per_quadrature"][n] = q(z[ok]); out["directions"][n] = [float(x) for x in np.sqrt(np.linalg.eigvalsh(cov))]; print("%s bit %d, %-6s: per quadrature, 0.686 um: %.5f (directions %.5f, %.5f), chance error %.1f %%; rows not finite %d; over 'hard': %.4f" % (job, bit, n, out["per_quadrature"][n], *out["directions"][n], 50 / math.sqrt(R), int((~ok).sum()), out["per_quadrature"][n] / out["per_quadrature"]["hard"]), flush=True)
b = np.random.default_rng(1).integers(0, R, (2000, R)); rat = {n: [q(dev[n][k]) / q(dev["hard"][k]) for k in b] for n in ("smooth", "frozen")}; out["ratio_error"] = {n: float(np.std(v)) for n, v in rat.items()}; print("chance error of the ratios to 'hard' (same random numbers, rows drawn again 2000 times): smooth %.4f, frozen %.4f; |y| without noise: hard %.4f, smooth %.4f" % (out["ratio_error"]["smooth"], out["ratio_error"]["frozen"], abs(y[H]), abs(y[S])))
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "own_direct_switch_%s_bit%d.json" % (job, bit)), "w", encoding="utf-8"), indent=1); print("%s  %.0f s" % (out["written"], time.time() - tic))