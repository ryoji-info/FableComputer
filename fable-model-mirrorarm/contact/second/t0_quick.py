# Quick checks of contact_second.py on the processor, before anything else:
#  1  the closed form of the wave speeds against numpy.roots
#  2  the state at x = 0: does it fulfil the conditions, for resistances from 0 to 1e6 ohm um and flow in and out?
#  3  with the settings of control/source_forms.py (drain in the ghost cell, state from the start of the step, no contact) the engine
#     must repeat that file's own step, forms density and pressure, over a short run
#  4  residual of the steady state for contacts of 0, 57.2 and 1000 ohm um
# usage: python t0_quick.py
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C

rng = np.random.default_rng(1); n = 4000
u = rng.uniform(-0.45, 0.45, n); u[:20] = np.linspace(-1e-9, 1e-9, 20); c2 = rng.uniform(0.15, 0.9, n); k = np.full(n, C.NU0_353 / C.TEE_353); k[:200] = 0.0
D = k + c2 - u * u
l, g = (x.numpy() for x in C.speeds(*(torch.tensor(v) for v in (u, D, k))))
w = np.array([np.sort(np.roots([1.0, -2 * a, -b, c * a]).real) for a, b, c in zip(u, D, k)])
sub = np.abs(u) < 0.9 * np.sqrt(c2)          # the fluid slower than the waves, as in every run (a random state without viscosity and faster than the waves has no fast wave out)
print("1 wave speeds: largest difference from numpy.roots, fast in %.1e, fast out %.1e; slow wave from the product of the three %.1e (%d of %d states, fluid slower than 0.9 of the waves)" % (
    np.abs(l - w[:, 2]).max(), np.abs(g - w[:, 0]).max(), np.abs(-k * u / (l * g) - w[:, 1])[sub].max(), sub.sum(), n))

R = 10.0 ** rng.uniform(-1, 6, n); R[:500] = 0
hi, qi, Pi = rng.uniform(0.5, 1.9, n), rng.uniform(-0.35, 0.35, n), rng.uniform(-0.01, 0.01, n); H0 = rng.uniform(0.6, 1.8, n); J = np.where(rng.random(n) < 0.5, 0.0, 0.0596)
hs0 = rng.uniform(0.7, 1.5, n); K0 = 0.361 * hs0 ** 0.2; kk = np.full(n, C.NU0_353 / C.TEE_353)
T = lambda a: torch.tensor(np.asarray(a, float))
for form in ("density", "pressure", "both_end"):
    e = C.Ends(n, R=R if form != "both_end" else None, form=[form] * n); e.Z = T(R / C.ZU); mK, Z = e.contact(T(hs0), T(K0))       # both_end: the module refuses a contact; here it is forced, to show why
    hb, qb, Pb = (x.numpy() for x in e.solve(T(hi), T(qi), T(Pi), T(K0), mK, Z, T(H0), T(J), T(kk)))
    mK, Z = mK.numpy(), Z.numpy(); law = mK * (hb - H0) + Z * (qb - J); inn = (qi > 0) | (form == "both_end")
    size = mK * H0 + Z * (np.abs(qb) + J)
    H = H0 - Z * (qb - J) / mK; pr = 0.5 * K0 * hb ** 2 - Pb - 0.5 * K0 * H ** 2
    print("2 %-8s contact law, fluid flows in %.1e%s; stress at the end while it flows in %.1e; density there between %.3f and %.3f" % (
        form, np.abs(law / size)[inn].max(), "" if inn.all() else ", out: law %.1e, pressure %.1e" % (np.abs(law / size)[~inn].max(), np.abs(pr)[~inn].max()), np.abs(Pb[inn]).max(), hb.min(), hb.max()))
print("  (form density: 'law' must vanish in both directions; form pressure: 'law' for flow in, 'pressure' for flow out)")

import importlib.util
sp = importlib.util.spec_from_file_location("source_forms", os.path.join(C.PKG, "control", "source_forms.py")); SF = importlib.util.module_from_spec(sp); sp.loader.exec_module(SF)
cases = [(0.0, 0.140, -0.20), (0.0, 0.140, 0.40), (0.5, 0.060, -0.20), (0.5, 0.060, 0.40)]
used = C.VH.step_RMp; TE = 14.0
for form in ("density", "pressure"):
    SF.second(C.VH, form)
    a = C.R3.R3Engine([C.row(s, c, f) for f, c, s in cases], dev="cpu"); ra = a.run(TE); C.VH.step_RMp = used
    b = C.Engine([C.row(s, c, f, form=form, drain="published", face="start") for f, c, s in cases], dev="cpu"); rb = b.run(TE)
    print("3 %-8s as control/source_forms.py: %d steps, largest difference of the drain wave %.1e (its size %.2f), of the fluid speed %.1e" % (
        form, ra["nsteps"], np.abs(ra["y"] - rb["y"]).max(), np.abs(ra["y"]).max(), np.abs(ra["um"] - rb["um"]).max()), flush=True)

for R0 in (0.0, 57.2, 1000.0):
    e = C.Engine([C.row(s, 0.0, 0.5, R=R0) for s in (-0.2, 0.4)], dev="cpu"); h0, q0 = e.h.clone(), e.q.clone(); r = e.run(2.0)
    print("4 steady state, %6.1f ohm um: after %d steps the density moved by %.1e, the current by %.1e; Newton residual %.1e" % (
        R0, r["nsteps"], (e.h - h0).abs().max(), (e.q - q0).abs().max(), max(e.newton_res)), flush=True)
