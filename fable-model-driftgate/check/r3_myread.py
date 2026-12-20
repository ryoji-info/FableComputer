"""Independent third read of the stored round-3 rows of both codes (orchestrator's own check).
Implements BRIEF4 Section 4 and BRIEF5 Section 3 (OR) from the text, not from either role's read code."""
import json, os, sys
import numpy as np

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
A_BITS = np.array([0,0,0,0,1,0,1,0,0,1,0,1,1,1,1,1,0])
B_BITS = np.array([0,0,1,0,0,0,1,1,1,0,1,1,0,0,1,1,0])
a = A_BITS[1:]; b = B_BITS[1:]
M10 = (a == 1) & (b == 0); MNE = a != b; MEQ = a == b; M11 = (a == 1) & (b == 1); M00 = (a == 0) & (b == 0); MANY = ~M00

def scan(ZP, mask_hi):
    best = (-1e9, 0.0, 0.0)
    for thd in np.arange(0.0, 360.0, 0.5):
        v = (ZP * np.exp(-1j * np.deg2rad(thd))).real
        gap = v[mask_hi].min() - v[~mask_hi].max()
        if gap > best[0]:
            best = (gap, thd, (v[mask_hi].min() + v[~mask_hi].max()) / 2)
    return best

def axes(ZD, ZP):
    """ZD, ZP complex [17] (slot 0 = warm-up) at one read end. S from ZD; C and O from ZP."""
    ZD = ZD[1:]; ZP = ZP[1:]
    thS = np.angle(ZD[M10].mean())
    vS = (ZD * np.exp(-1j * thS)).real
    one_min = np.abs(vS[MNE]).min(); zero_max = np.abs(vS[MEQ]).max()
    gC, thC, cC = scan(ZP, M11)
    gO, thO, cO = scan(ZP, MANY)
    return dict(thS=thS, cS=(one_min + zero_max) / 2, mS=(one_min - zero_max) / 2, thC=thC, cC=cC, mC=gC / 2, thO=thO, cO=cO, mO=gO / 2)

def proj(ax, ZD, ZP):
    ZD = ZD[1:]; ZP = ZP[1:]
    return ((ZD * np.exp(-1j * ax['thS'])).real, (ZP * np.exp(-1j * np.deg2rad(ax['thC']))).real, (ZP * np.exp(-1j * np.deg2rad(ax['thO']))).real)

def count(ax, nf, rows, names=None):
    """nf = (ZD, ZP) noise-free; rows = list of (ZD, ZP). -> counts, spreads, lowest right levels, wrong list."""
    v0 = proj(ax, *nf)
    w = [0, 0, 0]; d = [[], [], []]; lr = [1e9, 1e9, 1e9]; wrong = []; n = 0
    for i, (ZD, ZP) in enumerate(rows):
        v = proj(ax, ZD, ZP)
        dec = [np.abs(v[0]) > ax['cS'], v[1] > ax['cC'], v[2] > ax['cO']]
        lev = [np.abs(np.abs(v[0]) - ax['cS']) / ax['mS'], np.abs(v[1] - ax['cC']) / ax['mC'], np.abs(v[2] - ax['cO']) / ax['mO']]
        tru = [MNE, M11, MANY]
        n += 16
        for q in range(3):
            ok = dec[q] == tru[q]
            w[q] += int((~ok).sum())
            d[q].append(v[q] - v0[q])
            if ok.any(): lr[q] = min(lr[q], lev[q][ok].min())
            for s in np.where(~ok)[0]:
                wrong.append((names[i] if names else i, int(s) + 1, (int(a[s]), int(b[s])), 'SCO'[q], round(float(-lev[q][s]), 3)))
    sp = [float(np.sqrt(np.mean(np.concatenate(x) ** 2))) for x in d]
    return dict(n=n, w=w, sp=sp, lr=lr, wrong=wrong, F=[ax['mS'] / sp[0], ax['mC'] / sp[1], ax['mO'] / sp[2]])

def show_ax(tag, tr, ax):
    print(f"{tag}: t_r {tr}  thS {np.rad2deg(ax['thS']):7.2f} cS {ax['cS']:.4f} mS {ax['mS']:.4f} | thC {ax['thC']:6.1f} cC {ax['cC']:+.4f} mC {ax['mC']:.4f} | thO {ax['thO']:6.1f} cO {ax['cO']:+.4f} mO {ax['mO']:.4f}")

def show_c(tag, c, um=None, extra=''):
    print(f"    {tag:34s} wrong S/C/O {c['w'][0]}/{c['w'][1]}/{c['w'][2]} of {c['n']} | lowest right {c['lr'][0]:.3f}/{c['lr'][1]:.3f}/{c['lr'][2]:.3f} | spread {c['sp'][0]:.4f}/{c['sp'][1]:.4f}/{c['sp'][2]:.4f} | F {c['F'][0]:.2f}/{c['F'][1]:.2f}/{c['F'][2]:.2f}" + (f" | umax {um:.4f}" if um is not None else '') + extra)
    if c['wrong']: print('        wrong slots (row, slot, pair, output, level):', c['wrong'])

def choose(nfA, nfB, tune, ends=range(5), rule='SC'):
    """nfA, nfB complex [read end][17]; tune list of (ZA, ZB) [read end][17]. Read end with the largest min(F_S, F_C)."""
    res = []
    for j in ends:
        ax = axes(nfA[j] - nfB[j], nfA[j] + nfB[j])
        c = count(ax, (nfA[j] - nfB[j], nfA[j] + nfB[j]), [(p[0][j] - p[1][j], p[0][j] + p[1][j]) for p in tune])
        res.append((min(c['F'][0], c['F'][1]), j, ax, c))
    return max(res, key=lambda x: x[0]), res

# ======================================================================== first code
def lf(path):
    d = json.load(open(path, encoding='utf-8'))
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
    rows = d['job']['rows']
    return d, Z, rows

def grp(rows, Z, umax, prefix):
    idx = [i for i, r in enumerate(rows) if r['tag'].rsplit('_', 1)[0] == prefix or r['tag'] == prefix]
    return [Z[i] for i in idx], [umax[i] for i in idx], [rows[i].get('seed') for i in idx]

def first():
    print('================ first code (gain folder) ================')
    G = os.path.join(BASE, 'gain')
    out = {}
    for name, tfile, pre in [('D1', r'r2\runs\grid\gridC.json', 'G09'), ('D2', r'r2\runs\e1\e1b.json', 'C6')]:
        d, Z, rows = lf(os.path.join(G, tfile))
        tag = {r['tag']: i for i, r in enumerate(rows)}
        nfA = Z[tag[f'{pre}_A_nf']]; nfB = Z[tag[f'{pre}_B_nf']]
        tune = [(Z[tag[f'{pre}_A_n0.0038_{k}']], Z[tag[f'{pre}_B_n0.0038_{k}']]) for k in range(8)]
        (best, res) = choose(nfA, nfB, tune)
        _, j, ax, c = best
        show_ax(f'[first] {name} tuning', TR[j], ax); show_c('tuning 8 thermal', c)
        out[name] = (j, ax, nfA, nfB)
    seeds_all = []
    # ---- R2 counts
    j, ax, nfA, nfB = out['D1']
    nf = (nfA[j] - nfB[j], nfA[j] + nfB[j])
    d1, Z1, r1 = lf(os.path.join(G, r'r3\runs\p1\p1.json'))
    t1 = {r['tag']: i for i, r in enumerate(r1)}
    print('    check: p1 noise-free rows against the stored round-2 rows, max |dZ| =', float(max(np.abs(Z1[t1['R2D1_A_nf']] - nfA).max(), np.abs(Z1[t1['R2D1_B_nf']] - nfB).max())))
    for nz, n in [('0.0038', 20), ('0.0076', 10)]:
        rws = [(Z1[t1[f'R2D1_A_n{nz}_{k}']][j] - Z1[t1[f'R2D1_B_n{nz}_{k}']][j], Z1[t1[f'R2D1_A_n{nz}_{k}']][j] + Z1[t1[f'R2D1_B_n{nz}_{k}']][j]) for k in range(n)]
        um = max(d1['umax'][t1[f'R2D1_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(n))
        seeds_all += [r1[t1[f'R2D1_{arm}_n{nz}_{k}']]['seed'] for arm in 'AB' for k in range(n)]
        show_c(f'D1 test noise {nz}', count(ax, nf, rws), um)
    d2, Z2, r2 = lf(os.path.join(G, r'r3\runs\p2\p2.json'))
    t2 = {r['tag']: i for i, r in enumerate(r2)}
    for nz, n in [('0.0114', 32), ('0.0152', 32)]:
        rws = [(Z2[t2[f'R2D1_A_n{nz}_{k}']][j] - Z2[t2[f'R2D1_B_n{nz}_{k}']][j], Z2[t2[f'R2D1_A_n{nz}_{k}']][j] + Z2[t2[f'R2D1_B_n{nz}_{k}']][j]) for k in range(n)]
        um = max(d2['umax'][t2[f'R2D1_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(n))
        seeds_all += [r2[t2[f'R2D1_{arm}_n{nz}_{k}']]['seed'] for arm in 'AB' for k in range(n)]
        show_c(f'D1 test noise {nz}', count(ax, nf, rws), um)
    j, ax, nfA, nfB = out['D2']
    nf = (nfA[j] - nfB[j], nfA[j] + nfB[j])
    d3, Z3, r3 = lf(os.path.join(G, r'r3\runs\p3\p3.json'))
    t3 = {r['tag']: i for i, r in enumerate(r3)}
    print('    check: p3 noise-free rows against the stored round-2 rows, max |dZ| =', float(max(np.abs(Z3[t3['R2D2_A_nf']] - nfA).max(), np.abs(Z3[t3['R2D2_B_nf']] - nfB).max())))
    for nz, n in [('0.0114', 32), ('0.0152', 32)]:
        rws = [(Z3[t3[f'R2D2_A_n{nz}_{k}']][j] - Z3[t3[f'R2D2_B_n{nz}_{k}']][j], Z3[t3[f'R2D2_A_n{nz}_{k}']][j] + Z3[t3[f'R2D2_B_n{nz}_{k}']][j]) for k in range(n)]
        um = max(d3['umax'][t3[f'R2D2_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(n))
        seeds_all += [r3[t3[f'R2D2_{arm}_n{nz}_{k}']]['seed'] for arm in 'AB' for k in range(n)]
        show_c(f'D2 test noise {nz}', count(ax, nf, rws), um)
    # ---- stored round-2 batches with OR
    for name, files in [('D1', [(r'r2\runs\post\x1.json', 'X9', '0.0038'), (r'r2\runs\post\x2.json', 'X9', '0.0076')]), ('D2', [(r'r2\runs\post\j1.json', 'E2', '0.0038'), (r'r2\runs\post\j2.json', 'E2', '0.0076')])]:
        j, ax, nfA, nfB = out[name]
        nf = (nfA[j] - nfB[j], nfA[j] + nfB[j])
        for f, pre, nz in files:
            dd, ZZ, rr = lf(os.path.join(G, f)); tt = {r['tag']: i for i, r in enumerate(rr)}
            rws = [(ZZ[tt[f'{pre}_A_n{nz}_{k}']][j] - ZZ[tt[f'{pre}_B_n{nz}_{k}']][j], ZZ[tt[f'{pre}_A_n{nz}_{k}']][j] + ZZ[tt[f'{pre}_B_n{nz}_{k}']][j]) for k in range(64)]
            um = max(dd['umax'][tt[f'{pre}_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(64))
            show_c(f'{name} round-2 batch noise {nz} (OR post hoc)', count(ax, nf, rws), um)
    # ---- R4 trimmed
    d4, Z4, r4 = lf(os.path.join(G, r'r3\runs\r4\r4t.json'))
    t4 = {r['tag']: i for i, r in enumerate(r4)}
    nfA = Z4[t4['R4T_A_nf']]; nfB = Z4[t4['R4T_B_nf']]
    tune = [(Z4[t4[f'R4T_A_n0.0038_{k}']], Z4[t4[f'R4T_B_n0.0038_{k}']]) for k in range(8)]
    (best, res) = choose(nfA, nfB, tune)
    _, j, ax, c = best
    show_ax('[first] R4 trimmed +0.105 tuning', TR[j], ax); show_c('tuning 8 thermal', c)
    print('      min(F_S,F_C) at the five ends:', [round(r[0], 2) for r in res])
    nf = (nfA[j] - nfB[j], nfA[j] + nfB[j])
    for nz, n in [('0.0038', 20), ('0.0076', 10)]:
        rws = [(Z4[t4[f'R4X_A_n{nz}_{k}']][j] - Z4[t4[f'R4X_B_n{nz}_{k}']][j], Z4[t4[f'R4X_A_n{nz}_{k}']][j] + Z4[t4[f'R4X_B_n{nz}_{k}']][j]) for k in range(n)]
        um = max(d4['umax'][t4[f'R4X_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(n))
        seeds_all += [r4[t4[f'R4X_{arm}_n{nz}_{k}']]['seed'] for arm in 'AB' for k in range(n)]
        show_c(f'R4 trimmed test noise {nz}', count(ax, nf, rws), um)
    # ---- R4 untrimmed and scan (noise-free), D1 arm A from p1
    j1, ax1, nfA1, nfB1 = out['D1']
    for tg in ['R4c+0.000_B_nf', 'R4c+0.050_B_nf', 'R4c+0.100_B_nf']:
        ZB = Z1[t1[tg]]; ZA = Z1[t1['R2D1_A_nf']]
        axn = axes(ZA[j1] - ZB[j1], ZA[j1] + ZB[j1])
        resid = np.abs((ZA[j1] - ZB[j1])[1:][MEQ]).max()
        c = count(ax1, (nfA1[j1] - nfB1[j1], nfA1[j1] + nfB1[j1]), [(ZA[j1] - ZB[j1], ZA[j1] + ZB[j1])])
        print(f"    {tg}: equal-bit residual {resid:.4f}; axes anew mS {axn['mS']:.4f} mC {axn['mC']:.4f} mO {axn['mO']:.4f}; frozen axes wrong {c['w']} lowest right {[round(x, 3) for x in c['lr']]}")
    # ---- R3 output cells
    p = os.path.join(G, r'r3\runs\r3\r3.json')
    d5 = json.load(open(p, encoding='utf-8'))
    Z5 = np.array(d5['Zre']) + 1j * np.array(d5['Zim'])       # [row][cell][read end][slot]
    job = d5['job']; rows5 = job['rows']
    print('    R3 job:', {k: job[k] for k in job if k != 'rows'})
    t5 = {}
    for i, r in enumerate(rows5): t5.setdefault(r['tag'].rsplit('_', 1)[0] if r['tag'][-1].isdigit() and '_n' in r['tag'] or r['tag'].startswith('R3_tune') else r['tag'], []).append(i)
    print('    R3 groups:', {k: len(v) for k, v in t5.items()}, 'umax shape', np.array(d5['umax']).shape)
    um5 = np.array(d5['umax'])
    # cells: 0 arm A, 1 arm B, 2 X_S, 3 X_C (check: ports from 0,1 at read end index 0)
    nfrow = [i for i, r in enumerate(rows5) if r['tag'] == 'R3_nf'][0]
    tun = [i for i, r in enumerate(rows5) if r['tag'].startswith('R3_tune')]
    te1 = [i for i, r in enumerate(rows5) if r['tag'].startswith('R3_n0.0038')]
    te2 = [i for i, r in enumerate(rows5) if r['tag'].startswith('R3_n0.0076')]
    seeds_all += [rows5[i]['seed'] for i in te1 + te2]
    j, ax, nfA, nfB = out['D1']
    print('    check: R3 noise-free arm rows at the arm read end against D1 tuning rows: max |dZ| =', float(max(np.abs(Z5[nfrow, 0, 0] - nfA[j]).max(), np.abs(Z5[nfrow, 1, 0] - nfB[j]).max())))
    # ports in the same rows
    nfp = (Z5[nfrow, 0, 0] - Z5[nfrow, 1, 0], Z5[nfrow, 0, 0] + Z5[nfrow, 1, 0])
    for lab, idx in [('thermal', te1), ('twice thermal', te2)]:
        c = count(ax, nfp, [(Z5[i, 0, 0] - Z5[i, 1, 0], Z5[i, 0, 0] + Z5[i, 1, 0]) for i in idx])
        show_c(f'R3 ports, same rows, {lab}', c, float(um5[idx][:, :2].max()))
    # output cells: each output its own read end by its own largest F on the 4 tuning rows
    bestq = {}
    for e in range(1, 6):
        axo = axes(Z5[nfrow, 2, e], Z5[nfrow, 3, e])
        c = count(axo, (Z5[nfrow, 2, e], Z5[nfrow, 3, e]), [(Z5[i, 2, e], Z5[i, 3, e]) for i in tun])
        print(f"      output cells, read end {job['tr'][e]:.3f}: m {axo['mS']:.4f}/{axo['mC']:.4f}/{axo['mO']:.4f} F tune {c['F'][0]:.2f}/{c['F'][1]:.2f}/{c['F'][2]:.2f} wrong {c['w']}")
        for q in range(3):
            if q not in bestq or c['F'][q] > bestq[q][0]: bestq[q] = (c['F'][q], e, axo)
    for lab, idx in [('thermal', te1), ('twice thermal', te2)]:
        outw = []; outs = []
        for q in range(3):
            Fq, e, axo = bestq[q]
            c = count(axo, (Z5[nfrow, 2, e], Z5[nfrow, 3, e]), [(Z5[i, 2, e], Z5[i, 3, e]) for i in idx])
            outs.append(f"{'SCO'[q]}: end {job['tr'][e]:.3f} wrong {c['w'][q]} of {c['n']} lowest right {c['lr'][q]:.3f} spread {c['sp'][q]:.4f} F {c['F'][q]:.2f}")
        print(f'    R3 output cells, {lab}: ' + ' | '.join(outs) + f' | umax cells {float(um5[idx][:, 2:].max()):.4f}')
    print('    first code: fresh noisy test seeds', len(seeds_all), 'unique', len(set(seeds_all)), 'range', min(seeds_all), max(seeds_all))

# ======================================================================== second code
def ls(path):
    d = json.load(open(path, encoding='utf-8'))
    rows = {}
    for r in d['rows']:
        Z = np.array(r['Z']); Zc = (Z[..., 0] + 1j * Z[..., 1]).T      # [read end][slot]
        rows[(r['group'], r['kind'], r['row'], r['arm'])] = dict(Z=Zc, umax=r['umax'], bits=r['bits'], seed=r.get('seed'), noise=r['noise'], bad=r['bad'], r=r)
    return rows, d

def second():
    print('================ second code (phase folder) ================')
    PH = os.path.join(BASE, 'phase', 'r3', 'runs')
    A, dA = ls(os.path.join(PH, 'arm_A.json'))
    B, dB = ls(os.path.join(PH, 'arm_B.json'))
    print('rows A', len(A), 'bad', sum(bool(v['bad']) for v in A.values()), '| rows B', len(B), 'bad', sum(bool(v['bad']) for v in B.values()))
    sA = [v['seed'] for v in A.values() if v['noise']]; sB = [v['seed'] for v in B.values() if v['noise']]
    print('seeds: job A noisy rows', len(sA), 'unique', len(set(sA)), '| job B noisy rows', len(sB), 'unique', len(set(sB)), '| shared between A and B', len(set(sA) & set(sB)))
    # which job-B seeds repeat
    from collections import Counter, defaultdict
    cnt = Counter(sB); rep = defaultdict(list)
    for k, v in B.items():
        if v['noise'] and cnt[v['seed']] > 1: rep[v['seed']].append((k[0], k[1], k[2], k[3]))
    groups_rep = Counter(tuple(sorted(set((x[0], x[1]) for x in v))) for v in rep.values())
    print('  job B: seeds used by more than one row, by the groups that share them:', dict(groups_rep))
    def point(S, grp_t, grp_x=None, kinds=('th', 'th2', 'th3', 'th4'), tune_rows=range(1, 9), label=None):
        nfA = S[(grp_t, 'nf', 0, 'A')]['Z']; nfB = S[(grp_t, 'nf', 0, 'B')]['Z']
        assert list(S[(grp_t, 'nf', 0, 'A')]['bits']) == list(A_BITS) and list(S[(grp_t, 'nf', 0, 'B')]['bits']) == list(B_BITS)
        tune = [(S[(grp_t, 'th', r, 'A')]['Z'], S[(grp_t, 'th', r, 'B')]['Z']) for r in tune_rows]
        umt = max(S[(grp_t, 'th', r, arm)]['umax'] for r in tune_rows for arm in 'AB')
        (best, res) = choose(nfA, nfB, tune)
        _, j, ax, c = best
        show_ax(f'[second] {label or grp_t} tuning', TR[j], ax); show_c('tuning 8 thermal', c, umt)
        nf = (nfA[j] - nfB[j], nfA[j] + nfB[j])
        if grp_x:
            for kind in kinds:
                rr = sorted(set(k[2] for k in S if k[0] == grp_x and k[1] == kind and (grp_x != grp_t or k[2] > 100)))
                if not rr: continue
                rws = [(S[(grp_x, kind, r, 'A')]['Z'][j] - S[(grp_x, kind, r, 'B')]['Z'][j], S[(grp_x, kind, r, 'A')]['Z'][j] + S[(grp_x, kind, r, 'B')]['Z'][j]) for r in rr]
                um = max(S[(grp_x, kind, r, arm)]['umax'] for r in rr for arm in 'AB')
                show_c(f'{grp_x} {kind} noise {S[(grp_x, kind, rr[0], "A")]["noise"]}', count(ax, nf, rws, names=['r%d' % r for r in rr]), um)
        return j, ax, nfA, nfB, best[0]
    sel = []
    for g in ['G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07', 'G08', 'G09', 'G10']:
        r = point(A, g, 'G01_test' if g == 'G01' else None)
        sel.append((r[4], g))
    print('  rule (largest min(F_S,F_C)):', sorted(sel, reverse=True)[:4])
    D1 = point(A, 'G09', 'D1_test', label='D1 = G09')
    D2 = point(A, 'D2', 'D2_test')
    # EH against round 2
    T2, _ = None, None
    d2r = json.load(open(os.path.join(BASE, 'phase', 'r2', 'runs', 'arm_tune.json'), encoding='utf-8'))
    for g, p in [('G06_EH', 'G06'), ('G09_EH', 'G09')]:
        for arm in 'AB':
            old = [r for r in d2r['rows'] if r['point'] == p and r['kind'] not in ('th', 'th2') and r['arm'] == arm][0]
            Zo = np.array(old['Z']); Zo = (Zo[..., 0] + 1j * Zo[..., 1]).T
            print(f'  {g} arm {arm}: EH row against the stored round-2 row, max |dZ| = {float(np.abs(A[(g, "nf", 0, arm)]["Z"] - Zo).max()):.2e}; umax {A[(g, "nf", 0, arm)]["umax"]:.4f} (round 2 {old["umax"]:.4f}); E6 umax {A[(p, "nf", 0, arm)]["umax"]:.4f}')
    # R4 trimmed (job B, R4c_2), R5, B3
    for g in ['R4c_0', 'R4c_1', 'R4c_2']:
        r0 = B[(g, 'nf', 0, 'B')]['r']
        print('  ', g, 'arm B: doff', r0.get('doff'), 'cell', str(r0.get('cell'))[:60])
        point(B, g, g)
    for g in ['R5_x0.5', 'R5_x0.75', 'R5_x1.5']:
        point(B, g)
    point(B, 'B3', 'B3')
    # R3: arms in job A (D1_R3), output cells in job B (R3_out)
    j, ax, nfA, nfB, _ = D1
    nfa = A[('D1_R3', 'nf', 0, 'A')]['Z']; nfb = A[('D1_R3', 'nf', 0, 'B')]['Z']
    print('  R3: D1_R3 noise-free arm rows against G09 E6 rows, max |dZ| =', float(max(np.abs(nfa - nfA).max(), np.abs(nfb - nfB).max())))
    nfp = (nfa[j] - nfb[j], nfa[j] + nfb[j])
    xs0 = B[('R3_out', 'nf', 0, 'XS')]['Z']; xc0 = B[('R3_out', 'nf', 0, 'XC')]['Z']
    tun = sorted(set(k[2] for k in B if k[0] == 'R3_out' and k[1] == 'th' and k[2] < 100))
    te1 = sorted(set(k[2] for k in B if k[0] == 'R3_out' and k[1] == 'th' and k[2] > 100))
    te2 = sorted(set(k[2] for k in B if k[0] == 'R3_out' and k[1] == 'th2'))
    print('  R3 rows: tuning', tun, 'test', len(te1), len(te2), '| output-cell read ends', B[('R3_out', 'nf', 0, 'XS')]['r'].get('read_ends_row') or dB.get('read_ends'))
    bestq = {}
    for e in range(5):
        axo = axes(xs0[e], xc0[e])
        c = count(axo, (xs0[e], xc0[e]), [(B[('R3_out', 'th', r, 'XS')]['Z'][e], B[('R3_out', 'th', r, 'XC')]['Z'][e]) for r in tun])
        print(f"      output cells, read end index {e}: m {axo['mS']:.4f}/{axo['mC']:.4f}/{axo['mO']:.4f} F tune {c['F'][0]:.2f}/{c['F'][1]:.2f}/{c['F'][2]:.2f} wrong {c['w']}")
        for q in range(3):
            if q not in bestq or c['F'][q] > bestq[q][0]: bestq[q] = (c['F'][q], e, axo)
    for lab, kind, rr in [('thermal', 'th', te1), ('twice thermal', 'th2', te2)]:
        c = count(ax, nfp, [(A[('D1_R3', kind, r, 'A')]['Z'][j] - A[('D1_R3', kind, r, 'B')]['Z'][j], A[('D1_R3', kind, r, 'A')]['Z'][j] + A[('D1_R3', kind, r, 'B')]['Z'][j]) for r in rr])
        show_c(f'R3 ports, same rows, {lab}', c)
        outs = []
        for q in range(3):
            Fq, e, axo = bestq[q]
            c = count(axo, (xs0[e], xc0[e]), [(B[('R3_out', kind, r, 'XS')]['Z'][e], B[('R3_out', kind, r, 'XC')]['Z'][e]) for r in rr])
            outs.append(f"{'SCO'[q]}: end index {e} wrong {c['w'][q]} of {c['n']} lowest right {c['lr'][q]:.3f} spread {c['sp'][q]:.4f} F {c['F'][q]:.2f}")
        um = max(B[('R3_out', kind, r, x)]['umax'] for r in rr for x in ('XS', 'XC'))
        print(f'    R3 output cells, {lab}: ' + ' | '.join(outs) + f' | umax cells {um:.4f}')

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'both'
    if w in ('first', 'both'): first()
    if w in ('second', 'both'): second()
