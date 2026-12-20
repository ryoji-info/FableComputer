"""Recount of the half adder of "The Fable Computer, Part VI" from the stored phasors of both codes (Python and numpy only).

Where it comes from: this is a cleaned copy of the orchestrating session's own read, check/r3_myread.py and
check/r3_myread2.py, which implement the read rules from the text of the briefs (Part VI, Appendix C), not from either
code's reader. The rules, the files read and the numbers are the same; the output uses the paper's names. It runs no
model. Written for the package on 20 December 2026 by an AI agent (Claude Opus 5.5).

Read rules (Appendix C): ports Z_D = Z_A - Z_B (difference port, SUM) and Z_P = Z_A + Z_B (sum port, CARRY and OR) at
one read end; slot 0 is a warm-up and is not counted. SUM: axis = angle of the mean Z_D of the (1,0) slots, threshold
in the middle between the smallest |v_S| of the slots with a != b and the largest |v_S| of the slots with a = b.
CARRY and OR: axis scanned in steps of 0.5 degrees for the largest gap ((1,1) against the rest; at least one 1 against
(0,0)). Margin = half the gap. With noise the frozen axes and thresholds decide; spread = rms(noisy v - noise-free v)
over all counted slots of one noise level; F = margin / spread; lowest right level = smallest distance of a right
decision from its threshold in units of the margin. Read end: the one of five with the largest min(F_S, F_C) on the
eight thermal tuning rows.

usage:  python recount/recount.py              # from the package's top folder (any folder works)
        python recount/recount.py --json out.json   # also write every number as JSON (used by compare_recount.py)
"""
import json, os, sys
import numpy as np

TOP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TR = [38.864, 42.864, 46.864, 50.864, 54.864]          # the five read ends, units after the slot start
TRO = [38.907, 42.907, 46.907, 50.907, 54.907]         # the five read ends of the output cells (Appendix C, rule 10):
                                                       # 42.864 + one carrier period (4.0429) + {-8, -4, 0, +4, +8}
A_BITS = np.array([0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0])    # slot 0 = warm-up
B_BITS = np.array([0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
a, b = A_BITS[1:], B_BITS[1:]
M10 = (a == 1) & (b == 0); MNE = a != b; MEQ = a == b; M11 = (a == 1) & (b == 1); MANY = ~((a == 0) & (b == 0))
OUT = []                                               # every number, for --json


def P(*parts):
    return os.path.join(TOP, *parts)


def scan(ZP, hi):
    best = (-1e9, 0.0, 0.0)
    for thd in np.arange(0.0, 360.0, 0.5):
        v = (ZP * np.exp(-1j * np.deg2rad(thd))).real
        gap = v[hi].min() - v[~hi].max()
        if gap > best[0]:
            best = (gap, thd, (v[hi].min() + v[~hi].max()) / 2)
    return best


def axes(ZD, ZP):
    ZD, ZP = ZD[1:], ZP[1:]
    thS = np.angle(ZD[M10].mean())
    vS = (ZD * np.exp(-1j * thS)).real
    one, zero = np.abs(vS[MNE]).min(), np.abs(vS[MEQ]).max()
    gC, thC, cC = scan(ZP, M11)
    gO, thO, cO = scan(ZP, MANY)
    return dict(th_S=float(np.rad2deg(thS)), c_S=(one + zero) / 2, m_S=(one - zero) / 2, th_C=thC, c_C=cC, m_C=gC / 2,
                th_O=thO, c_O=cO, m_O=gO / 2)


def proj(ax, ZD, ZP):
    ZD, ZP = ZD[1:], ZP[1:]
    return ((ZD * np.exp(-1j * np.deg2rad(ax['th_S']))).real, (ZP * np.exp(-1j * np.deg2rad(ax['th_C']))).real,
            (ZP * np.exp(-1j * np.deg2rad(ax['th_O']))).real)


def count(ax, nf, rows, names=None):
    v0 = proj(ax, *nf)
    w = [0, 0, 0]; d = [[], [], []]; lr = [np.inf] * 3; wrong = []; n = 0
    for i, (ZD, ZP) in enumerate(rows):
        v = proj(ax, ZD, ZP)
        dec = [np.abs(v[0]) > ax['c_S'], v[1] > ax['c_C'], v[2] > ax['c_O']]
        lev = [np.abs(np.abs(v[0]) - ax['c_S']) / ax['m_S'], np.abs(v[1] - ax['c_C']) / ax['m_C'], np.abs(v[2] - ax['c_O']) / ax['m_O']]
        n += 16
        for q, tru in enumerate((MNE, M11, MANY)):
            ok = dec[q] == tru
            w[q] += int((~ok).sum()); d[q].append(v[q] - v0[q])
            if ok.any():
                lr[q] = min(lr[q], float(lev[q][ok].min()))
            for s in np.where(~ok)[0]:
                wrong.append([names[i] if names else i, int(s) + 1, [int(a[s]), int(b[s])], ['SUM', 'CARRY', 'OR'][q], round(float(-lev[q][s]), 3)])
    sp = [float(np.sqrt(np.mean(np.concatenate(x) ** 2))) for x in d]
    m = [ax['m_S'], ax['m_C'], ax['m_O']]
    return dict(n=n, wrong=w, spread=sp, lowest=lr, F=[m[q] / sp[q] for q in range(3)], wrong_slots=wrong)


def choose(nfA, nfB, tune):
    res = []
    for j in range(len(nfA)):
        ax = axes(nfA[j] - nfB[j], nfA[j] + nfB[j])
        c = count(ax, (nfA[j] - nfB[j], nfA[j] + nfB[j]), [(p[0][j] - p[1][j], p[0][j] + p[1][j]) for p in tune])
        res.append((min(c['F'][0], c['F'][1]), j, ax, c))
    return max(res, key=lambda x: x[0]), res


def ports(ZA, ZB, j):
    return ZA[j] - ZB[j], ZA[j] + ZB[j]


def rec(code, design, case, **kw):
    r = dict(code=code, design=design, case=case); r.update(kw); OUT.append(r); return r


def show_axes(code, design, case, tr, ax, c=None, umax=None):
    r = rec(code, design, case, t_r=tr, **ax)
    print(f"  {case}: read end {tr:.3f} | SUM axis {ax['th_S']:7.2f} deg, threshold {ax['c_S']:.4f}, margin {ax['m_S']:.4f}"
          f" | CARRY {ax['th_C']:5.1f} deg, {ax['c_C']:+.4f}, {ax['m_C']:.4f} | OR {ax['th_O']:5.1f} deg, {ax['c_O']:+.4f}, {ax['m_O']:.4f}")
    if c is not None:
        show_count(code, design, case + ' (8 thermal tuning rows)', c, umax, r)


def show_count(code, design, case, c, umax=None, r=None):
    if r is None:
        r = rec(code, design, case)
    r.update(n=c['n'], wrong=c['wrong'], spread=c['spread'], lowest=c['lowest'], F=c['F'], wrong_slots=c['wrong_slots'])
    if umax is not None:
        r['umax'] = float(umax)
    print(f"    {case:46s} wrong SUM/CARRY/OR {c['wrong'][0]}/{c['wrong'][1]}/{c['wrong'][2]} of {c['n']:4d} | lowest right "
          f"{c['lowest'][0]:.3f}/{c['lowest'][1]:.3f}/{c['lowest'][2]:.3f} | spread {c['spread'][0]:.4f}/{c['spread'][1]:.4f}/{c['spread'][2]:.4f}"
          f" | F {c['F'][0]:.2f}/{c['F'][1]:.2f}/{c['F'][2]:.2f}" + (f" | largest fluid speed {umax:.4f}" if umax is not None else ''))
    for wsl in c['wrong_slots']:
        print(f"        wrong: row {wsl[0]}, slot {wsl[1]}, input {tuple(wsl[2])}, {wsl[3]}, level {wsl[4]:+.3f}")


# ============================================================================ first code (folder gain)
def lf(*rel):
    d = json.load(open(P('gain', *rel), encoding='utf-8'))
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
    return d, Z, {r['tag']: i for i, r in enumerate(d['job']['rows'])}


def first():
    C = 'first code'
    print('================ first code (folder gain), 99 grid cells ================')
    tuned = {}
    for name, f, pre in [('final design', ('r2', 'runs', 'grid', 'gridC.json'), 'G09'), ('alternative design', ('r2', 'runs', 'e1', 'e1b.json'), 'C6')]:
        d, Z, t = lf(*f)
        nfA, nfB = Z[t[f'{pre}_A_nf']], Z[t[f'{pre}_B_nf']]
        tune = [(Z[t[f'{pre}_A_n0.0038_{k}']], Z[t[f'{pre}_B_n0.0038_{k}']]) for k in range(8)]
        (best, _) = choose(nfA, nfB, tune); _, j, ax, c = best
        print(f'{name}:')
        show_axes(C, name, 'tuning', TR[j], ax, c)
        tuned[name] = (j, ax, nfA, nfB)

    def test(name, f, pre, levels, label):
        j, ax, nfA, nfB = tuned[name]
        d, Z, t = lf(*f)
        for nz, nrow, lab in levels:
            rows = [ports(Z[t[f'{pre}_A_n{nz}_{k}']], Z[t[f'{pre}_B_n{nz}_{k}']], j) for k in range(nrow)]
            um = max(d['umax'][t[f'{pre}_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(nrow))
            show_count(C, name, f'{label}, {lab}', count(ax, ports(nfA, nfB, j), rows), um)
        return d, Z, t

    print('final design, test rows with fresh seeds (round 3):')
    d1, Z1, t1 = test('final design', ('r3', 'runs', 'p1', 'p1.json'), 'R2D1', [('0.0038', 20, 'thermal'), ('0.0076', 10, 'twice thermal')], 'test')
    j, ax, nfA, nfB = tuned['final design']
    dz = float(max(np.abs(Z1[t1['R2D1_A_nf']] - nfA).max(), np.abs(Z1[t1['R2D1_B_nf']] - nfB).max()))
    print(f'    (noise-free pair run again in round 3 against the stored round-2 pair: largest |dZ| = {dz:.1e})')
    rec(C, 'final design', 'noise-free pair, round 3 against round 2', max_dZ=dz)
    test('final design', ('r3', 'runs', 'p2', 'p2.json'), 'R2D1', [('0.0114', 32, '3 x thermal'), ('0.0152', 32, '4 x thermal')], 'test')
    print('alternative design, test rows with fresh seeds (round 3):')
    test('alternative design', ('r3', 'runs', 'p3', 'p3.json'), 'R2D2', [('0.0114', 32, '3 x thermal'), ('0.0152', 32, '4 x thermal')], 'test')
    print("stored round-2 batches of 64 rows per level (OR read with the round-3 rule, after the rows were run):")
    test('final design', ('r2', 'runs', 'post', 'x1.json'), 'X9', [('0.0038', 64, 'thermal')], 'round-2 batch')
    test('final design', ('r2', 'runs', 'post', 'x2.json'), 'X9', [('0.0076', 64, 'twice thermal')], 'round-2 batch')
    test('alternative design', ('r2', 'runs', 'post', 'j1.json'), 'E2', [('0.0038', 64, 'thermal')], 'round-2 batch')
    test('alternative design', ('r2', 'runs', 'post', 'j2.json'), 'E2', [('0.0076', 64, 'twice thermal')], 'round-2 batch')

    # cells behind the ports
    print('final design, one output cell behind each port (round 3):')
    d5 = json.load(open(P('gain', 'r3', 'runs', 'r3', 'r3.json'), encoding='utf-8'))
    Z5 = np.array(d5['Zre']) + 1j * np.array(d5['Zim'])          # [row][cell: arm A, arm B, SUM cell, CARRY/OR cell][read end][slot]
    rows5 = d5['job']['rows']; um5 = np.array(d5['umax']); tr5 = d5['job']['tr']
    nfr = [i for i, r in enumerate(rows5) if r['tag'] == 'R3_nf'][0]
    tun = [i for i, r in enumerate(rows5) if r['tag'].startswith('R3_tune')]
    te = {'thermal': [i for i, r in enumerate(rows5) if r['tag'].startswith('R3_n0.0038')],
          'twice thermal': [i for i, r in enumerate(rows5) if r['tag'].startswith('R3_n0.0076')]}
    print(f"    link gains: difference port {d5['job']['gD']:.4f}, sum port {d5['job']['gP']:.4f}")
    rec(C, 'final design', 'output cells, link gains', g_D=d5['job']['gD'], g_P=d5['job']['gP'])
    nfp = (Z5[nfr, 0, 0] - Z5[nfr, 1, 0], Z5[nfr, 0, 0] + Z5[nfr, 1, 0])
    best = {}
    for e in range(1, 6):
        axo = axes(Z5[nfr, 2, e], Z5[nfr, 3, e])
        c = count(axo, (Z5[nfr, 2, e], Z5[nfr, 3, e]), [(Z5[i, 2, e], Z5[i, 3, e]) for i in tun])
        for q in range(3):
            if q not in best or c['F'][q] > best[q][0]:
                best[q] = (c['F'][q], e, axo)
    for lab, idx in te.items():
        show_count(C, 'final design', f'ports in the same rows, {lab}', count(ax, nfp, [(Z5[i, 0, 0] - Z5[i, 1, 0], Z5[i, 0, 0] + Z5[i, 1, 0]) for i in idx]),
                   um5[idx][:, :2].max())
        r = rec(C, 'final design', f'output cells, {lab}', umax_cells=float(um5[idx][:, 2:].max()))
        parts = []
        for q, nm in enumerate(['SUM', 'CARRY', 'OR']):
            Fq, e, axo = best[q]
            c = count(axo, (Z5[nfr, 2, e], Z5[nfr, 3, e]), [(Z5[i, 2, e], Z5[i, 3, e]) for i in idx])
            r[nm] = dict(read_end=tr5[e], wrong=c['wrong'][q], n=c['n'], lowest=c['lowest'][q], spread=c['spread'][q], F=c['F'][q], margin=[axo['m_S'], axo['m_C'], axo['m_O']][q])
            parts.append(f"{nm}: read end {tr5[e]:.3f}, wrong {c['wrong'][q]} of {c['n']}, F {c['F'][q]:.2f}")
        print(f'    output cells, {lab}: ' + ' | '.join(parts) + f" | largest fluid speed in the output cells {r['umax_cells']:.4f}")

    # unequal arms and the trim
    print('final design, arm B 1 % longer (round 3):')
    for tg in ['R4c+0.000_B_nf', 'R4c+0.050_B_nf', 'R4c+0.100_B_nf']:
        ZB, ZA = Z1[t1[tg]], Z1[t1['R2D1_A_nf']]
        axn = axes(ZA[j] - ZB[j], ZA[j] + ZB[j])
        res = float(np.abs((ZA[j] - ZB[j])[1:][MEQ]).max())
        c = count(ax, ports(nfA, nfB, j), [ports(ZA, ZB, j)])
        dlev = float(tg[3:9])
        rec(C, 'final design', f'arm B 1 % longer, offset {dlev:+.3f}, noise-free', residue=res, m_S=axn['m_S'], m_C=axn['m_C'], m_O=axn['m_O'],
            wrong_frozen=c['wrong'], lowest_frozen=c['lowest'])
        print(f"    offset {dlev:+.3f}: equal-bit residue {res:.4f}; margins with axes derived anew {axn['m_S']:.4f}/{axn['m_C']:.4f}/{axn['m_O']:.4f};"
              f" with the final design's frozen axes wrong {c['wrong']}, lowest right {c['lowest'][0]:.3f}/{c['lowest'][1]:.3f}/{c['lowest'][2]:.3f}")
    d4, Z4, t4 = lf('r3', 'runs', 'r4', 'r4t.json')
    nfA4, nfB4 = Z4[t4['R4T_A_nf']], Z4[t4['R4T_B_nf']]
    tune4 = [(Z4[t4[f'R4T_A_n0.0038_{k}']], Z4[t4[f'R4T_B_n0.0038_{k}']]) for k in range(8)]
    (best4, res4) = choose(nfA4, nfB4, tune4); _, j4, ax4, c4 = best4
    show_axes(C, 'final design', 'arm B 1 % longer, trimmed +0.105, tuning', TR[j4], ax4, c4)
    for nz, nrow, lab in [('0.0038', 20, 'thermal'), ('0.0076', 10, 'twice thermal')]:
        rows = [ports(Z4[t4[f'R4X_A_n{nz}_{k}']], Z4[t4[f'R4X_B_n{nz}_{k}']], j4) for k in range(nrow)]
        um = max(d4['umax'][t4[f'R4X_{arm}_n{nz}_{k}']] for arm in 'AB' for k in range(nrow))
        show_count(C, 'final design', f'arm B 1 % longer, trimmed +0.105, test, {lab}', count(ax4, ports(nfA4, nfB4, j4), rows), um)

    # slot length
    print('final design, slot length 0.5, 0.75 and 1.5 times (round 3; 8 thermal rows each):')
    for f, x in [('R5s050', 0.5), ('R5s075', 0.75), ('R5s150', 1.5)]:
        d5_, Z5_, t5_ = lf('r3', 'runs', 'r5', f + '.json')
        A0, B0 = Z5_[t5_[f'{f}_A_nf']], Z5_[t5_[f'{f}_B_nf']]
        tn = [(Z5_[t5_[f'{f}_A_n0.0038_{k}']], Z5_[t5_[f'{f}_B_n0.0038_{k}']]) for k in range(8)]
        (b2, _) = choose(A0, B0, tn)
        um = max(d5_['umax'][t5_[f'{f}_{arm}_n0.0038_{k}']] for arm in 'AB' for k in range(8))
        show_axes(C, 'final design', f'slot x {x}', d5_['tr'][b2[1]], b2[2], b2[3], um)


# ============================================================================ second code (folder phase)
def ls(*rel):
    d = json.load(open(P('phase', *rel), encoding='utf-8'))
    rows = {}
    for r in d['rows']:
        Z = np.array(r['Z']); Zc = (Z[..., 0] + 1j * Z[..., 1]).T      # [read end][slot]
        rows[(r['group'], r['kind'], r['row'], r['arm'])] = dict(Z=Zc, umax=r['umax'], noise=r['noise'], seed=r.get('seed'), r=r)
    return rows, d


def second():
    C = 'second code'
    print('================ second code (folder phase), 240 grid cells ================')
    A, _ = ls('r3', 'runs', 'arm_A.json')
    B, dB = ls('r3', 'runs', 'arm_B.json')
    LEV = {'th': 'thermal', 'th2': 'twice thermal', 'th3': '3 x thermal', 'th4': '4 x thermal'}

    def point(S, g, test=None, name=None, case='tuning'):
        nfA, nfB = S[(g, 'nf', 0, 'A')]['Z'], S[(g, 'nf', 0, 'B')]['Z']
        tune = [(S[(g, 'th', r, 'A')]['Z'], S[(g, 'th', r, 'B')]['Z']) for r in range(1, 9)]
        umt = max(S[(g, 'th', r, arm)]['umax'] for r in range(1, 9) for arm in 'AB')
        (best, _) = choose(nfA, nfB, tune); _, j, ax, c = best
        show_axes(C, name or g, case, (S[(g, 'nf', 0, 'A')]['r'].get('read_ends_x') or TR)[j], ax, c, umt)   # read ends scale with the slot
        if test:
            for kind in ('th', 'th2', 'th3', 'th4'):
                rr = sorted(set(k[2] for k in S if k[0] == test and k[1] == kind and (test != g or k[2] > 100)))
                if not rr:
                    continue
                rows = [ports(S[(test, kind, r, 'A')]['Z'], S[(test, kind, r, 'B')]['Z'], j) for r in rr]
                um = max(S[(test, kind, r, arm)]['umax'] for r in rr for arm in 'AB')
                lab = 'test' if test != g or case == 'tuning' else case
                show_count(C, name or g, f"{lab.replace('tuning', 'test')}, {LEV[kind]}", count(ax, ports(nfA, nfB, j), rows, names=['r%d' % r for r in rr]), um)
        return j, ax, nfA, nfB

    print('final design:')
    D1 = point(A, 'G09', 'D1_test', 'final design')
    print('alternative design:')
    point(A, 'D2', 'D2_test', 'alternative design')

    print('final design, one output cell behind each port (round 3):')
    j, ax, nfA, nfB = D1
    nfa, nfb = A[('D1_R3', 'nf', 0, 'A')]['Z'], A[('D1_R3', 'nf', 0, 'B')]['Z']
    lk = json.load(open(P('phase', 'r3', 'runs', 'links_R3.json'), encoding='utf-8'))
    print(f"    link gains: difference port {lk['g_D']:.4f}, sum port {lk['g_P']:.4f}")
    rec(C, 'final design', 'output cells, link gains', g_D=lk['g_D'], g_P=lk['g_P'])
    xs0, xc0 = B[('R3_out', 'nf', 0, 'XS')]['Z'], B[('R3_out', 'nf', 0, 'XC')]['Z']
    tun = sorted(set(k[2] for k in B if k[0] == 'R3_out' and k[1] == 'th' and k[2] < 100))
    te = {'thermal': ('th', sorted(set(k[2] for k in B if k[0] == 'R3_out' and k[1] == 'th' and k[2] > 100))),
          'twice thermal': ('th2', sorted(set(k[2] for k in B if k[0] == 'R3_out' and k[1] == 'th2')))}
    best = {}
    for e in range(5):
        axo = axes(xs0[e], xc0[e])
        c = count(axo, (xs0[e], xc0[e]), [(B[('R3_out', 'th', r, 'XS')]['Z'][e], B[('R3_out', 'th', r, 'XC')]['Z'][e]) for r in tun])
        for q in range(3):
            if q not in best or c['F'][q] > best[q][0]:
                best[q] = (c['F'][q], e, axo)
    for lab, (kind, rr) in te.items():
        rows = [ports(A[('D1_R3', kind, r, 'A')]['Z'], A[('D1_R3', kind, r, 'B')]['Z'], j) for r in rr]
        show_count(C, 'final design', f'ports in the same rows, {lab}', count(ax, ports(nfa, nfb, j), rows))
        r = rec(C, 'final design', f'output cells, {lab}', umax_cells=float(max(B[('R3_out', kind, x, y)]['umax'] for x in rr for y in ('XS', 'XC'))))
        parts = []
        for q, nm in enumerate(['SUM', 'CARRY', 'OR']):
            Fq, e, axo = best[q]
            c = count(axo, (xs0[e], xc0[e]), [(B[('R3_out', kind, x, 'XS')]['Z'][e], B[('R3_out', kind, x, 'XC')]['Z'][e]) for x in rr])
            r[nm] = dict(read_end=TRO[e], wrong=c['wrong'][q], n=c['n'], lowest=c['lowest'][q], spread=c['spread'][q], F=c['F'][q], margin=[axo['m_S'], axo['m_C'], axo['m_O']][q])
            parts.append(f"{nm}: read end {TRO[e]:.3f}, wrong {c['wrong'][q]} of {c['n']}, F {c['F'][q]:.2f}")
        print(f'    output cells, {lab}: ' + ' | '.join(parts) + f" | largest fluid speed in the output cells {r['umax_cells']:.4f}")

    print('final design, arm B 1 % longer (round 3; arm A is the final design\'s noise-free arm A):')
    ZA = A[('G09', 'nf', 0, 'A')]['Z']
    for dl in ['+0.000', '+0.050', '+0.100']:
        ZB = A[('R4_scan', 'nf', 0, 'B' + dl)]['Z']
        axn = axes(ZA[j] - ZB[j], ZA[j] + ZB[j])
        res = float(np.abs((ZA[j] - ZB[j])[1:][MEQ]).max())
        c = count(ax, ports(nfA, nfB, j), [ports(ZA, ZB, j)])
        rec(C, 'final design', f'arm B 1 % longer, offset {float(dl):+.3f}, noise-free', residue=res, m_S=axn['m_S'], m_C=axn['m_C'], m_O=axn['m_O'],
            wrong_frozen=c['wrong'], lowest_frozen=c['lowest'])
        print(f"    offset {float(dl):+.3f}: equal-bit residue {res:.4f}; margins with axes derived anew {axn['m_S']:.4f}/{axn['m_C']:.4f}/{axn['m_O']:.4f};"
              f" with the final design's frozen axes wrong {c['wrong']}, lowest right {c['lowest'][0]:.3f}/{c['lowest'][1]:.3f}/{c['lowest'][2]:.3f}")
    print('final design, arm B 1 % longer, trimmed (round 3; the three candidates of the fine scan):')
    for g in ['R4c_0', 'R4c_1', 'R4c_2']:
        print(f"  candidate {g}: offset {B[(g, 'nf', 0, 'B')]['r'].get('doff')}")
        point(B, g, g, 'final design', case=f"arm B 1 % longer, offset {B[(g, 'nf', 0, 'B')]['r'].get('doff'):+.3f}, tuning")

    print('final design, slot length 0.5, 0.75 and 1.5 times (round 3; 8 thermal rows each):')
    for g, x in [('R5_x0.5', 0.5), ('R5_x0.75', 0.75), ('R5_x1.5', 1.5)]:
        point(B, g, None, 'final design', case=f'slot x {x}')
    print('stack 10/2/2 with the final design\'s settings (round 3):')
    point(B, 'B3', 'B3', 'final design on 10/2/2', case='tuning')

    sB = [v['seed'] for v in B.values() if v['noise']]
    nshared = sum(1 for s in set(sB) if sB.count(s) > 1)
    print(f"    seeds of the second code's last job (job B): {len(sB)} noisy rows, {len(set(sB))} different seeds;"
          f" {nshared} seeds are each used by more than one row (check/r3_myread.log lists the cases that share them)")
    rec(C, None, 'seeds of job B', noisy_rows=len(sB), unique=len(set(sB)), shared_seeds=nshared)


if __name__ == '__main__':
    first(); second()
    if '--json' in sys.argv:
        json.dump(OUT, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, default=float)
