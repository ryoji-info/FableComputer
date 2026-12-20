# Round 2: K1 check of BRIEF4 5.4 (top-gate clock as a small CW on unshifted G1, both drain reads) and Q9 (BRIEF4 5.5). New file.
# usage: g2_cw.py out.json
import os, sys, json, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
os.environ.setdefault('T2_CASE', '1thz')
import numpy as np, torch, g_lib as L, ha_engine as E, g_engine as G

JTH = 0.11950; J = 0.7 * JTH; N, npp = 99, 400
Tset, Tdrv = 150.0, 250.0
cases = [('q8_top', 0.002, 'top'), ('q8_clamp', 0.002, 'clamp'), ('q9_0', 0.0, 'top'), ('q9_0197', 0.0197, 'top'), ('q9_040', 0.040, 'top')]
B = len(cases)
A = np.array([c[1] for c in cases]); top = np.array([c[2] == 'top' for c in cases])


def env(t):
    r = np.clip((t - Tset) / 4.0, 0, 1); return 0.5 * (1 - np.cos(np.pi * r))


def wave(t):
    return A[None] * (env(t) * np.sin(E.W0 * t))[:, None]          # (nt,B)


def inp(t):
    return (wave(t) * (~top)[None])[:, :, None]


def gsw(t):
    g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = wave(t) * top[None]; return g


m = L.mat([True] * B, B)
out = {}
for yref in (False, True):
    sim = G.GSim(N, npp, ['G1'] * B, J=[J] * B, C=1, visc=True, dec=max(1, npp // 150), inp=inp, gsw=gsw, yref=yref, **m)
    sim.run(int(math.ceil((Tset + Tdrv) / sim.dt)))
    t, y = sim.series(); y = y[:, :, 0]
    tend = t[-1] + sim.dt * sim.dec
    Z = L.ph(t, y, E.W0, tend, 2); Zm = L.ph(t, y, E.W0, tend - 20 * E.TC, 2)
    key = 'yref' if yref else 'yhs'
    out[key] = dict(Z=Z, Zm=Zm, absZ_per_A=np.abs(Z) / np.where(A > 0, A, 1), phase_deg=np.degrees(np.angle(Z)), umax=sim.umax_np()[:, 0])
    if yref:   # Q9: averages over 8 carrier periods after settling, step by step
        nst = int(round(8 * E.TC / sim.dt))
        acc = np.zeros((3, B)); N1 = N + 1
        K0L = sim.K0[..., N1].cpu().numpy().reshape(B) if sim.K0.dim() == 3 else None
        for i in range(nst):
            sim.run(1, record=False)
            tt = np.array([sim.n * sim.dt])
            h = sim.h.cpu().numpy()[:, 0, :]
            href = 1.0 + gsw(tt)[0, :, 0, 2]
            acc[0] += h[:, N1] - 1.0
            acc[1] += h[:, 1:N + 2].mean(axis=1) - 1.0
            acc[2] += K0L * (h[:, N1] - href)
        acc /= nst
        out['q9'] = dict(drain_minus_rest=acc[0], cellmean_minus_rest=acc[1], K_h_minus_href_drain=acc[2], nsteps=nst,
                         note='h_s = 1 everywhere (unshifted); cell mean over nodes 1..N+1 (uniform grid, trapezoid ends ignored)')
out['cases'] = cases; out['J'] = J
json.dump(L.jsonable(out), open(sys.argv[1], 'w'))
print(json.dumps(L.jsonable({k: out[k] for k in ('cases',)})))
for k in ('yhs', 'yref'):
    print(k, np.round(out[k]['absZ_per_A'], 4), np.round(out[k]['phase_deg'], 2), 'settle', np.round(np.abs(out[k]['Z'] - out[k]['Zm']) / np.maximum(np.abs(out[k]['Z']), 1e-12), 5))
print('q9', out['q9'])
