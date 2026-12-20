# Round 3, R1 (first code): OR axis for D1 (= G09) and D2 (= C6) from the stored round-2 noise-free tuning rows; SUM/CARRY axes and
# read ends stay frozen as in round 2. Also OR (and SUM/CARRY again) on the stored round-2 batches (OR rule fixed after those rows ran).
# Writes r3\design3.json and r3\r1.json. New file.
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g3_an as A
G = os.path.dirname(os.path.dirname(D)); R2 = os.path.join(G, 'r2'); R3 = os.path.join(G, 'r3')
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
DES = {'D1': dict(f=0.5, s0=-0.20, s1=0.40, A=0.060, tfile=os.path.join(R2, 'runs', 'grid', 'gridC.json'), tpre='G09',
                  batches=[('x1', 'X9'), ('x2', 'X9')]),
       'D2': dict(f=0.6, s0=-0.05, s1=0.40, A=0.075, tfile=os.path.join(R2, 'runs', 'e1', 'e1b.json'), tpre='C6',
                  batches=[('j1', 'E2'), ('j2', 'E2')])}
frozen = {'D1': json.load(open(os.path.join(R2, 'grid.json'))), 'D2': json.load(open(os.path.join(R2, 'runs', 'post', 'design.json')))}
out, design = {}, {}
for nm, d in DES.items():
    rows = A.load([d['tfile']]); t = A.tune(rows, d['tpre']); b = t['best']; i = b['i_tr']
    nf, _ = A.split(rows, d['tpre'])
    ax = {k: b[k] for k in ('th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O')}
    design[nm] = dict(d, i_tr=i, t_r=TR[i], axes=ax, J=d['f'] * 0.11950)
    rec = dict(t_r=TR[i], **ax, tune={k: b[k] for k in b if k not in ax}, umax=t['umax'], slowest_s0=t['slowest_s0'], slowest_s1=t['slowest_s1'],
               per_tr=[dict(t_r=TR[p['i_tr']], m_S=p['m_S'], m_C=p['m_C'], m_O=p['m_O'], F_S=p.get('F_S'), F_C=p.get('F_C'), F_O=p.get('F_O'))
                       for p in t['per_tr']])
    bat = {}
    for f, pre in d['batches']:
        rr = A.load([os.path.join(R2, 'runs', 'post', f + '.json')])
        res = A.test(rr, pre, ax, i, nf_rows=nf)
        for k, v in res.items():
            v['note'] = 'OR read with a rule fixed after these rows were run (round-2 batch)'
            bat[f + ':' + k] = v
    rec['stored_batches'] = bat
    out[nm] = rec
    print(nm, 't_r', TR[i], 'm_S %.4f m_C %.4f m_O %.4f th_O %.1f c_O %.4f' % (ax['m_S'], ax['m_C'], ax['m_O'], ax['th_O'], ax['c_O']),
          'F_S %.2f F_C %.2f F_O %.2f' % (b['F_S'], b['F_C'], b['F_O']), 'wrong', b['wrong_S'], b['wrong_C'], b['wrong_O'])
    for k, v in bat.items():
        print('  ', k, 'n', v['n'], 'wrong S/C/O', v['wrong_S'], v['wrong_C'], v['wrong_O'], 'F_O %.2f low_O %.3f' % (v['F_O'], v['lowest_right_O']),
              'umax %.4f' % v['umax'])
json.dump(design, open(os.path.join(R3, 'design3.json'), 'w'), indent=1)
json.dump(out, open(os.path.join(R3, 'r1.json'), 'w'), indent=1)
