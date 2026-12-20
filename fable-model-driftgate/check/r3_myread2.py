"""Orchestrator's own read of the first code's one-code items of round 3 (A1 edge forms, A2 tolerances, R5 slot, grid check)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3_myread import lf, axes, count, choose, show_ax, show_c, TR, MEQ, BASE

G = os.path.join(BASE, 'gain')
d, Z, rows = lf(os.path.join(G, r'r2\runs\grid\gridC.json'))
tag = {r['tag']: i for i, r in enumerate(rows)}
nfA = Z[tag['G09_A_nf']]; nfB = Z[tag['G09_B_nf']]
tune = [(Z[tag[f'G09_A_n0.0038_{k}']], Z[tag[f'G09_B_n0.0038_{k}']]) for k in range(8)]
(best, res) = choose(nfA, nfB, tune); _, j, ax, c = best
nf = (nfA[j] - nfB[j], nfA[j] + nfB[j])
show_ax('D1 frozen', TR[j], ax)

da, Za, ra = lf(os.path.join(G, r'r3\runs\a12\a12.json'))
ta = {r['tag']: i for i, r in enumerate(ra)}
for pre in ['A1E3', 'A1EH', 'A2i', 'A2ii', 'A2iii', 'A2iv', 'A2v']:
    A0 = Za[ta[f'{pre}_A_nf']]; B0 = Za[ta[f'{pre}_B_nf']]
    tn = [(Za[ta[f'{pre}_A_n0.0038_{k}']], Za[ta[f'{pre}_B_n0.0038_{k}']]) for k in range(8)]
    um = max(da['umax'][ta[f'{pre}_{arm}_n0.0038_{k}']] for arm in 'AB' for k in range(8))
    um0 = max(da['umax'][ta[f'{pre}_A_nf']], da['umax'][ta[f'{pre}_B_nf']])
    # frozen D1 axes: noise-free row, then thermal rows
    c0 = count(ax, nf, [(A0[j] - B0[j], A0[j] + B0[j])])
    c1 = count(ax, nf, [(p[0][j] - p[1][j], p[0][j] + p[1][j]) for p in tn])
    resid = np.abs((A0[j] - B0[j])[1:][MEQ]).max()
    axn = axes(A0[j] - B0[j], A0[j] + B0[j])
    (b2, r2) = choose(A0, B0, tn)
    print(f"{pre}: frozen noise-free wrong {c0['w']} lowest right {[round(float(x), 3) for x in c0['lr']]} resid {resid:.4f} | anew m {axn['mS']:.4f}/{axn['mC']:.4f}/{axn['mO']:.4f} | own rule t_r {TR[b2[1]]} F {b2[3]['F'][0]:.2f}/{b2[3]['F'][1]:.2f}/{b2[3]['F'][2]:.2f} | umax nf {um0:.3f} th {um:.3f}")
    show_c('  frozen axes, 8 thermal', c1)

for f, x in [('R5s050', 0.5), ('R5s075', 0.75), ('R5s150', 1.5)]:
    d5, Z5, r5 = lf(os.path.join(G, 'r3', 'runs', 'r5', f + '.json'))
    t5 = {r['tag']: i for i, r in enumerate(r5)}
    A0 = Z5[t5[f'{f}_A_nf']]; B0 = Z5[t5[f'{f}_B_nf']]
    tn = [(Z5[t5[f'{f}_A_n0.0038_{k}']], Z5[t5[f'{f}_B_n0.0038_{k}']]) for k in range(8)]
    (b2, r2) = choose(A0, B0, tn)
    um = max(d5['umax'][t5[f'{f}_{arm}_n0.0038_{k}']] for arm in 'AB' for k in range(8))
    show_ax(f'R5 x {x} (read ends {d5["tr"]})', d5['tr'][b2[1]], b2[2]); show_c('  8 thermal', b2[3], um)

for f in ['grd_n99_p800', 'grd_n199_p800']:
    dg, Zg, rg = lf(os.path.join(G, 'r3', 'runs', 'grd', f + '.json'))
    A0 = Zg[0]; B0 = Zg[1]
    axn = axes(A0[j] - B0[j], A0[j] + B0[j])
    c0 = count(ax, nf, [(A0[j] - B0[j], A0[j] + B0[j])])
    print(f"{f}: m anew {axn['mS']:.4f}/{axn['mC']:.4f}/{axn['mO']:.4f}; frozen axes wrong {c0['w']} lowest right {[round(float(v), 3) for v in c0['lr']]}; umax {dg['umax']}; max |dZ| against N=99 design row {float(max(np.abs(A0[j] - nfA[j]).max(), np.abs(B0[j] - nfB[j]).max())):.4f} of |Z| {float(np.abs(nfA[j]).max()):.3f}")

dx, Zx, rx = lf(os.path.join(G, r'r3\runs\xtol\xtol.json'))
tx = {r['tag']: i for i, r in enumerate(rx)}
for pre in ['XBclk110', 'XBclk120', 'XBJ105', 'XBJ110', 'XBlv005', 'XBlv010', 'XABclk080', 'XABclk120', 'XABJ095', 'XABJ105']:
    A0 = Zx[tx[f'{pre}_A_nf']]; B0 = Zx[tx[f'{pre}_B_nf']]
    c0 = count(ax, nf, [(A0[j] - B0[j], A0[j] + B0[j])])
    print(f"{pre}: frozen noise-free wrong {c0['w']} lowest right {[round(float(v), 3) for v in c0['lr']]} umax {max(dx['umax'][tx[f'{pre}_A_nf']], dx['umax'][tx[f'{pre}_B_nf']]):.3f}")
