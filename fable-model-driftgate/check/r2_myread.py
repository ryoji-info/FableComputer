"""Independent third read of the stored round-2 rows of both codes (orchestrator's own check).
Implements BRIEF4 Section 4 from the text, not from either role's read code."""
import json, os, re, sys
import numpy as np

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
A_BITS = np.array([0,0,0,0,1,0,1,0,0,1,0,1,1,1,1,1,0])
B_BITS = np.array([0,0,1,0,0,0,1,1,1,0,1,1,0,0,1,1,0])
a = A_BITS[1:]; b = B_BITS[1:]
M10 = (a == 1) & (b == 0); MNE = a != b; MEQ = a == b; M11 = (a == 1) & (b == 1)

def axes(ZA, ZB):
    ZD = (ZA - ZB)[1:]; ZP = (ZA + ZB)[1:]
    thS = np.angle(ZD[M10].mean())
    vS = (ZD * np.exp(-1j * thS)).real
    one_min = np.abs(vS[MNE]).min(); zero_max = np.abs(vS[MEQ]).max()
    cS = (one_min + zero_max) / 2; mS = (one_min - zero_max) / 2
    best = (-1e9, 0.0, 0.0)
    for thd in np.arange(0.0, 360.0, 0.5):
        vC = (ZP * np.exp(-1j * np.deg2rad(thd))).real
        gap = vC[M11].min() - vC[~M11].max()
        if gap > best[0]:
            best = (gap, thd, (vC[M11].min() + vC[~M11].max()) / 2)
    gap, thC, cC = best
    return dict(thS=thS, cS=cS, mS=mS, thC=np.deg2rad(thC), thC_deg=thC, cC=cC, mC=gap / 2)

def project(ax, ZA, ZB):
    ZD = (ZA - ZB)[1:]; ZP = (ZA + ZB)[1:]
    return (ZD * np.exp(-1j * ax['thS'])).real, (ZP * np.exp(-1j * ax['thC'])).real

def count(ax, nfA, nfB, pairs):
    """pairs: list of (ZA, ZB) complex [17] at the read end. Returns counts, spreads, lowest right levels."""
    vS0, vC0 = project(ax, nfA, nfB)
    wS = wC = 0; dS = []; dC = []; lrS = 1e9; lrC = 1e9; n = 0
    for ZA, ZB in pairs:
        vS, vC = project(ax, ZA, ZB)
        sumdec = np.abs(vS) > ax['cS']; cardec = vC > ax['cC']
        okS = sumdec == MNE; okC = cardec == M11
        wS += int((~okS).sum()); wC += int((~okC).sum()); n += 16
        dS.append(vS - vS0); dC.append(vC - vC0)
        if okS.any(): lrS = min(lrS, (np.abs(np.abs(vS) - ax['cS'])[okS]).min() / ax['mS'])
        if okC.any(): lrC = min(lrC, (np.abs(vC - ax['cC'])[okC]).min() / ax['mC'])
    spS = float(np.sqrt(np.mean(np.concatenate(dS) ** 2))); spC = float(np.sqrt(np.mean(np.concatenate(dC) ** 2)))
    return dict(n=n, wS=wS, wC=wC, spS=spS, spC=spC, lrS=lrS, lrC=lrC)

# ---------------- first code -----------------
def load_first(path):
    d = json.load(open(path, encoding='utf-8'))
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])      # [row][read end][slot]
    out = {}
    for i, r in enumerate(d['job']['rows']):
        out[r['tag']] = dict(Z=Z[i], umax=d['umax'][i], bits=r['bits'], noise=r.get('noiseA'), seed=r.get('seed'))
    return out

def first_point(name, tune_file, tune_prefix, tests):
    T = load_first(os.path.join(BASE, 'gain', 'r2', 'runs', tune_file))
    nfA = T[f'{tune_prefix}_A_nf']['Z']; nfB = T[f'{tune_prefix}_B_nf']['Z']
    assert list(T[f'{tune_prefix}_A_nf']['bits']) == list(A_BITS) and list(T[f'{tune_prefix}_B_nf']['bits']) == list(B_BITS)
    tune_pairs = [(T[f'{tune_prefix}_A_n0.0038_{k}']['Z'], T[f'{tune_prefix}_B_n0.0038_{k}']['Z']) for k in range(8)]
    umax_t = max(max(T[f'{tune_prefix}_{arm}_n0.0038_{k}']['umax'] for k in range(8)) for arm in 'AB')
    res = []
    for j, tr in enumerate(TR):
        ax = axes(nfA[j], nfB[j])
        c = count(ax, nfA[j], nfB[j], [(p[0][j], p[1][j]) for p in tune_pairs])
        res.append((min(ax['mS'] / c['spS'], ax['mC'] / c['spC']), j, ax, c))
    best = max(res, key=lambda x: x[0]); j = best[1]; ax = best[2]; c = best[3]
    print(f"[first ] {name}: t_r {TR[j]}  thS {np.rad2deg(ax['thS']):7.2f} cS {ax['cS']:.4f} mS {ax['mS']:.4f} | thC {ax['thC_deg']:6.1f} cC {ax['cC']:.4f} mC {ax['mC']:.4f} | tune spread {c['spS']:.4f}/{c['spC']:.4f} F {ax['mS']/c['spS']:.2f}/{ax['mC']/c['spC']:.2f} wrong {c['wS']}/{c['wC']} of {c['n']} umax {umax_t:.3f}")
    for (tfile, prefix, noise, nrows) in tests:
        X = load_first(os.path.join(BASE, 'gain', 'r2', 'runs', tfile))
        pairs = [(X[f'{prefix}_A_n{noise}_{k}']['Z'][j], X[f'{prefix}_B_n{noise}_{k}']['Z'][j]) for k in range(nrows)]
        seeds = [X[f'{prefix}_{arm}_n{noise}_{k}']['seed'] for arm in 'AB' for k in range(nrows)]
        um = max(X[f'{prefix}_{arm}_n{noise}_{k}']['umax'] for arm in 'AB' for k in range(nrows))
        c2 = count(ax, nfA[j], nfB[j], pairs)
        print(f"           test {tfile:22s} noise {noise}: wrong SUM {c2['wS']} CARRY {c2['wC']} of {c2['n']} | lowest right {c2['lrS']:.3f}/{c2['lrC']:.3f} | spread {c2['spS']:.4f}/{c2['spC']:.4f} F {ax['mS']/c2['spS']:.2f}/{ax['mC']/c2['spC']:.2f} | umax {um:.3f} | seeds unique {len(set(seeds)) == len(seeds)} ({min(seeds)}..{max(seeds)})")
    return TR[j], ax

# ---------------- second code -----------------
def load_second(path):
    d = json.load(open(path, encoding='utf-8'))
    rows = {}
    for r in d['rows']:
        Z = np.array(r['Z']); Zc = (Z[..., 0] + 1j * Z[..., 1]).T      # [read end][slot]
        rows[(r['point'], r['kind'], r['row'], r['arm'])] = dict(Z=Zc, umax=r['umax'], bits=r['bits'], seed=r['seed'], noise=r['noise'], bad=r['bad'])
    return rows, d

def second_point(name, T, tests):
    nfk = [k for k in T if k[0] == name and k[1] not in ('th', 'th2')]
    kinds = sorted(set(k[1] for k in T if k[0] == name))
    nfkind = [k for k in kinds if k not in ('th', 'th2')][0]
    nfA = [T[k] for k in T if k[0] == name and k[1] == nfkind and k[3] == 'A'][0]
    nfB = [T[k] for k in T if k[0] == name and k[1] == nfkind and k[3] == 'B'][0]
    assert list(nfA['bits']) == list(A_BITS) and list(nfB['bits']) == list(B_BITS)
    rws = sorted(set(k[2] for k in T if k[0] == name and k[1] == 'th'))
    tune_pairs = [(T[(name, 'th', r, 'A')]['Z'], T[(name, 'th', r, 'B')]['Z']) for r in rws]
    umax_t = max(T[(name, 'th', r, arm)]['umax'] for r in rws for arm in 'AB')
    res = []
    for j, tr in enumerate(TR):
        ax = axes(nfA['Z'][j], nfB['Z'][j])
        c = count(ax, nfA['Z'][j], nfB['Z'][j], [(p[0][j], p[1][j]) for p in tune_pairs])
        res.append((min(ax['mS'] / c['spS'], ax['mC'] / c['spC']), j, ax, c))
    best = max(res, key=lambda x: x[0]); j = best[1]; ax = best[2]; c = best[3]
    print(f"[second] {name}: t_r {TR[j]}  thS {np.rad2deg(ax['thS']):7.2f} cS {ax['cS']:.4f} mS {ax['mS']:.4f} | thC {ax['thC_deg']:6.1f} cC {ax['cC']:.4f} mC {ax['mC']:.4f} | tune spread {c['spS']:.4f}/{c['spC']:.4f} F {ax['mS']/c['spS']:.2f}/{ax['mC']/c['spC']:.2f} wrong {c['wS']}/{c['wC']} of {c['n']} umax {umax_t:.3f} rows {len(rws)}")
    for X, kind in tests:
        rr = sorted(set(k[2] for k in X if k[0] == name and k[1] == kind))
        if not rr: continue
        pairs = [(X[(name, kind, r, 'A')]['Z'][j], X[(name, kind, r, 'B')]['Z'][j]) for r in rr]
        seeds = [X[(name, kind, r, arm)]['seed'] for r in rr for arm in 'AB']
        um = max(X[(name, kind, r, arm)]['umax'] for r in rr for arm in 'AB')
        nz = X[(name, kind, rr[0], 'A')]['noise']
        c2 = count(ax, nfA['Z'][j], nfB['Z'][j], pairs)
        print(f"           test kind {kind:4s} noise {nz}: wrong SUM {c2['wS']} CARRY {c2['wC']} of {c2['n']} | lowest right {c2['lrS']:.3f}/{c2['lrC']:.3f} | spread {c2['spS']:.4f}/{c2['spC']:.4f} F {ax['mS']/c2['spS']:.2f}/{ax['mC']/c2['spC']:.2f} | umax {um:.3f} | seeds unique {len(set(seeds)) == len(seeds)} ({min(seeds)}..{max(seeds)})")
    return TR[j], ax

if __name__ == '__main__':
    print('==== first code (gain folder) ====')
    for nm, tf in [('G01', r'grid\gridA.json'), ('G02', r'grid\gridA.json'), ('G03', r'grid\gridA.json'), ('G04', r'grid\gridA.json'),
                   ('G05', r'grid\gridB.json'), ('G06', r'grid\gridB.json'), ('G07', r'grid\gridB.json'),
                   ('G08', r'grid\gridC.json'), ('G09', r'grid\gridC.json'), ('G10', r'grid\gridC.json')]:
        tests = []
        if nm in ('G01', 'G09'):
            tests = [(rf'grid\test_{nm}.json', nm, '0.0038', 20), (rf'grid\test_{nm}.json', nm, '0.0076', 10)]
        if nm == 'G09':
            tests += [(r'post\x1.json', 'X9', '0.0038', 64), (r'post\x2.json', 'X9', '0.0076', 64)]
        first_point(nm, tf, nm, tests)
    for nm, tf in [('C1', r'e1\e1a.json'), ('C2', r'e1\e1a.json'), ('C3', r'e1\e1a.json'), ('C4', r'e1\e1b.json'), ('C5', r'e1\e1b.json'), ('C6', r'e1\e1b.json')]:
        tests = []
        if nm == 'C6':
            tests = [(r'e1\test_C6.json', 'C6', '0.0038', 20), (r'e1\test_C6.json', 'C6', '0.0076', 10),
                     (r'post\j1.json', 'E2', '0.0038', 64), (r'post\j2.json', 'E2', '0.0076', 64)]
        first_point(nm, tf, nm, tests)
    print('==== second code (phase folder) ====')
    T, dT = load_second(os.path.join(BASE, 'phase', 'r2', 'runs', 'arm_tune.json'))
    X, dX = load_second(os.path.join(BASE, 'phase', 'r2', 'runs', 'arm_test.json'))
    print('kinds tune', sorted(set(k[1] for k in T)), 'kinds test', sorted(set(k[1] for k in X)), 'bad rows', sum(v['bad'] for v in T.values()), sum(v['bad'] for v in X.values()))
    allseeds = [v['seed'] for v in T.values() if v['noise']] + [v['seed'] for v in X.values() if v['noise']]
    print('second code: noisy rows', len(allseeds), 'unique seeds', len(set(allseeds)))
    for nm in ['G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07', 'G08', 'G09', 'G10']:
        second_point(nm, T, [(X, 'th'), (X, 'th2')])
