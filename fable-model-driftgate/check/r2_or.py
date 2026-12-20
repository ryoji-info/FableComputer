"""Post-hoc look (guide only): OR on the sum port, level structure of the two ports, memory across slots."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_myread as M

a, b = M.a, M.b
M00 = (a == 0) & (b == 0)

def or_axes(ZA, ZB):
    ZP = (ZA + ZB)[1:]
    best = (-1e9, 0, 0)
    for thd in np.arange(0.0, 360.0, 0.5):
        v = (ZP * np.exp(-1j * np.deg2rad(thd))).real
        gap = v[~M00].min() - v[M00].max()
        if gap > best[0]: best = (gap, thd, (v[~M00].min() + v[M00].max()) / 2)
    return dict(th=np.deg2rad(best[1]), thd=best[1], c=best[2], m=best[0] / 2)

def or_count(ax, nfA, nfB, pairs):
    v0 = ((nfA + nfB)[1:] * np.exp(-1j * ax['th'])).real
    w = 0; d = []; n = 0; lr = 1e9
    for ZA, ZB in pairs:
        v = ((ZA + ZB)[1:] * np.exp(-1j * ax['th'])).real
        ok = (v > ax['c']) == (~M00)
        w += int((~ok).sum()); n += 16; d.append(v - v0)
        lr = min(lr, np.abs(v - ax['c'])[ok].min() / ax['m'])
    sp = float(np.sqrt(np.mean(np.concatenate(d) ** 2)))
    return w, n, sp, lr

def levels(nfA, nfB, j):
    ZA = nfA[j][1:]; ZB = nfB[j][1:]
    # arm states by own bit
    for nm, Z, bits in (('A', ZA, a), ('B', ZB, b)):
        z0 = Z[bits == 0]; z1 = Z[bits == 1]
        print(f"     arm {nm}: '0' |Z| {abs(z0.mean()):.4f} at {np.degrees(np.angle(z0.mean())):7.2f} deg (range over slots {np.abs(z0 - z0.mean()).max():.4f}) ; '1' |Z| {abs(z1.mean()):.4f} at {np.degrees(np.angle(z1.mean())):7.2f} deg (range {np.abs(z1 - z1.mean()).max():.4f}) ; |Z1 - Z0| {abs(z1.mean() - z0.mean()):.4f}")

BASE = M.BASE
print('==== first code ====')
for nm, tf, tests in [('G09', r'grid\gridC.json', [(r'grid\test_G09.json', 'G09', '0.0038', 20), (r'grid\test_G09.json', 'G09', '0.0076', 10), (r'post\x1.json', 'X9', '0.0038', 64), (r'post\x2.json', 'X9', '0.0076', 64)]),
                      ('C6', r'e1\e1b.json', [(r'e1\test_C6.json', 'C6', '0.0038', 20), (r'e1\test_C6.json', 'C6', '0.0076', 10), (r'post\j1.json', 'E2', '0.0038', 64), (r'post\j2.json', 'E2', '0.0076', 64)]),
                      ('G01', r'grid\gridA.json', [(r'grid\test_G01.json', 'G01', '0.0038', 20), (r'grid\test_G01.json', 'G01', '0.0076', 10)])]:
    T = M.load_first(os.path.join(BASE, 'gain', 'r2', 'runs', tf))
    nfA = T[f'{nm}_A_nf']['Z']; nfB = T[f'{nm}_B_nf']['Z']
    for j in (1,):   # t_r = 42.864
        ax = or_axes(nfA[j], nfB[j])
        pairs = [(T[f'{nm}_A_n0.0038_{k}']['Z'][j], T[f'{nm}_B_n0.0038_{k}']['Z'][j]) for k in range(8)]
        w, n, sp, lr = or_count(ax, nfA[j], nfB[j], pairs)
        print(f"[first ] {nm} t_r {M.TR[j]}: OR axis {ax['thd']:.1f} deg c {ax['c']:.4f} m_O {ax['m']:.4f} | tune spread {sp:.4f} F_O {ax['m']/sp:.2f} wrong {w} of {n}")
        levels(nfA, nfB, j)
        for (tfile, prefix, noise, nrows) in tests:
            X = M.load_first(os.path.join(BASE, 'gain', 'r2', 'runs', tfile))
            pr = [(X[f'{prefix}_A_n{noise}_{k}']['Z'][j], X[f'{prefix}_B_n{noise}_{k}']['Z'][j]) for k in range(nrows)]
            w, n, sp, lr = or_count(ax, nfA[j], nfB[j], pr)
            print(f"           {tfile:22s} noise {noise}: wrong OR {w} of {n}, lowest right {lr:.3f}, spread {sp:.4f}")
print('==== second code ====')
T, _ = M.load_second(os.path.join(BASE, 'phase', 'r2', 'runs', 'arm_tune.json'))
X, _ = M.load_second(os.path.join(BASE, 'phase', 'r2', 'runs', 'arm_test.json'))
for nm in ['G09', 'G01']:
    nfA = T[(nm, 'nf', 0, 'A')]['Z'] if (nm, 'nf', 0, 'A') in T else [T[k] for k in T if k[0] == nm and k[1] == 'nf' and k[3] == 'A'][0]['Z']
    nfB = [T[k] for k in T if k[0] == nm and k[1] == 'nf' and k[3] == 'B'][0]['Z']
    j = 1
    ax = or_axes(nfA[j], nfB[j])
    rws = sorted(set(k[2] for k in T if k[0] == nm and k[1] == 'th'))
    pairs = [(T[(nm, 'th', r, 'A')]['Z'][j], T[(nm, 'th', r, 'B')]['Z'][j]) for r in rws]
    w, n, sp, lr = or_count(ax, nfA[j], nfB[j], pairs)
    print(f"[second] {nm} t_r {M.TR[j]}: OR axis {ax['thd']:.1f} deg c {ax['c']:.4f} m_O {ax['m']:.4f} | tune spread {sp:.4f} F_O {ax['m']/sp:.2f} wrong {w} of {n}")
    levels(nfA, nfB, j)
    for kind in ('th', 'th2'):
        rr = sorted(set(k[2] for k in X if k[0] == nm and k[1] == kind))
        pr = [(X[(nm, kind, r, 'A')]['Z'][j], X[(nm, kind, r, 'B')]['Z'][j]) for r in rr]
        w, n, sp, lr = or_count(ax, nfA[j], nfB[j], pr)
        print(f"           test {kind}: wrong OR {w} of {n}, lowest right {lr:.3f}, spread {sp:.4f}")
