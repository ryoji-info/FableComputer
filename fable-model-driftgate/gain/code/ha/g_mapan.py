# analysis of an S-gate map (output of g_cw.py on a g_mkmap.py job). usage: g_mapan.py map.json [growmap.json] [out_summary.json] [V_per_sigma]
# G in dB against the unshifted point (0,0) of the same map; phase against it; flags: T = past own threshold (free growth rate > 0,
# from the growth map), S = not settled (|Z - Z(20 periods earlier)| / |Z| > 1e-2), C = velocity ceiling passed (umax >= 0.429),
# L = Landau ceiling passed (slowest wave against the drift < 0.429), D = dead row.
import sys, json, math
import numpy as np
d = json.load(open(sys.argv[1]))
gm = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != '-' else None
outp = sys.argv[3] if len(sys.argv) > 3 else None
VPS = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2725   # volts per unit sigma (parallel plates; 5 nm: 0.2725, 2 nm: 0.1090)
job = d['job']; sv = job['sv']; n = len(sv)
Z = np.array([complex(*z) for z in d['Z']]).reshape(n, n); Zm = np.array([complex(*z) for z in d['Zm']]).reshape(n, n)
um = np.array(d['umax']).reshape(n, n); la = np.array(d['landau']).reshape(n, n); dead = np.array(d['dead']).reshape(n, n)
i0 = sv.index(0.0)
Z0 = Z[i0, i0]; A = job['rows'][0]['A']
G = 20 * np.log10(np.abs(Z) / abs(Z0)); P = np.degrees(np.angle(Z / Z0))
sett = np.abs(Z - Zm) / np.maximum(np.abs(Z), 1e-30)
rate = np.array(gm['rate']).reshape(n, n) if gm else np.full((n, n), np.nan)
flag = np.empty((n, n), dtype=object)
for i in range(n):
    for j in range(n):
        f = ''
        if rate[i, j] > 0: f += 'T'
        if sett[i, j] > 1e-2: f += 'S'
        if um[i, j] >= 0.429: f += 'C'
        if la[i, j] < 0.429: f += 'L'
        if dead[i, j]: f += 'D'
        flag[i, j] = f
print(f"cell {job['cell']} J {job['rows'][0]['J']:.5f} A {A}  |Z0|/A = {abs(Z0)/A:.4f}  arg Z0 = {math.degrees(math.angle(Z0)) if hasattr(math,'angle') else np.degrees(np.angle(Z0)):.2f} deg")
print('rows: sigma1 (source-side S gate); columns: sigma2 (drain-side S gate). G dB vs (0,0) [flags]')
print('s1\\s2 ' + ' '.join(f'{s:+6.2f}' for s in sv))
for i in range(n):
    print(f'{sv[i]:+5.2f} ' + ' '.join(f'{G[i, j]:+6.1f}' + (flag[i, j][:1] if flag[i, j] else ' ') for j in range(n)))
print('phase deg vs (0,0)')
for i in range(n):
    print(f'{sv[i]:+5.2f} ' + ' '.join(f'{P[i, j]:+7.0f}' for j in range(n)))


def first_cross(svals, gvals, lev):
    """smallest |s| along a ray at which G <= lev (linear interpolation), or None"""
    for k in range(1, len(svals)):
        if gvals[k] <= lev:
            g0, g1 = gvals[k - 1], gvals[k]
            return svals[k - 1] + (lev - g0) * (svals[k] - svals[k - 1]) / (g1 - g0)
    return None


rays = {}
pos = [k for k in range(i0, n)]; neg = [k for k in range(i0, -1, -1)]
for name, idx in (('source +', [(k, i0) for k in pos]), ('source -', [(k, i0) for k in neg]),
                  ('drain +', [(i0, k) for k in pos]), ('drain -', [(i0, k) for k in neg]),
                  ('both +', [(k, k) for k in pos]), ('both -', [(k, k) for k in neg]),
                  ('opposite s1+ s2-', [(k, 2 * i0 - k) for k in pos]), ('opposite s1- s2+', [(k, 2 * i0 - k) for k in neg])):
    s = [abs(sv[a] if 'drain' not in name else sv[b]) for a, b in idx]
    g = [G[a, b] for a, b in idx]
    fl = [flag[a, b] for a, b in idx]
    r10 = first_cross(s, g, -10.0); r20 = first_cross(s, g, -20.0)
    rays[name] = dict(s=s, G=g, flags=fl, s10=r10, s20=r20, mV10=None if r10 is None else 1000 * VPS * r10,
                      mV20=None if r20 is None else 1000 * VPS * r20, Gmax=max(g), Gmin=min(g))
    print(f'{name:18s} -10 dB at |sigma| = {r10}  -20 dB at {r20}  (G range {min(g):+.1f} .. {max(g):+.1f} dB) flags {fl}')
summ = dict(cell=job['cell'], J=job['rows'][0]['J'], A=A, sv=sv, absZ0_over_A=abs(Z0) / A, argZ0_deg=float(np.degrees(np.angle(Z0))),
            G_dB=G.tolist(), phase_deg=P.tolist(), flags=flag.tolist(), settle=sett.tolist(), umax=um.tolist(), landau=la.tolist(),
            rate=rate.tolist(), rays=rays, VPS=VPS)
if outp:
    json.dump(summ, open(outp, 'w'))
