# Second test of my reader on Part VI's stored rows: rows WITH wrong outputs (Tables B4, B5) and the rows of Table B10
# (source end "density", 0.060 with drift, 0.140 and 0.120 without). Printed numbers typed in from part6.md.
import numpy as np
import reader as R
from t1_common import load, pair, speed, Checker

ck = Checker()
print('Tables B4 and B5: the final design in round 3, first code; axes from the noise-free pair and 8 thermal pairs of round 2')
gA = {}
for rel in (r'gain\r2\runs\grid\gridA.json', r'gain\r2\runs\grid\gridB.json', r'gain\r2\runs\grid\gridC.json'):
    gA.update(load(rel))
sufs = sorted({t.split('_A_')[1] for t in gA if t.startswith('G09_A_') and not t.endswith('nf')})
nf = pair(gA, 'G09', 'nf')
ends, i = R.tune_clock(nf, [pair(gA, 'G09', s) for s in sufs])
fr = ends[i]['frozen']
T = load(r'gain\r3\runs\p1\p1.json')
T.update(load(r'gain\r3\runs\p2\p2.json'))
B4 = {'0.0038': (20, (0.74, 0.76, 0.76), (11.72, 11.83, 11.82), 0.377, (0, 0, 0)),
      '0.0076': (10, (0.61, 0.70, 0.42), (6.47, 6.28, 6.27), 0.388, (0, 0, 0)),
      '0.0114': (32, (0.10, 0.12, 0.19), (4.05, 3.95, 3.94), 0.411, (0, 0, 0)),
      '0.0152': (32, (0.003, 0.12, 0.11), (3.07, 3.05, 3.05), 0.434, (1, 3, 0))}
for nz, (n, low, F, sp, w) in B4.items():
    sf = ['n%s_%d' % (nz, k) for k in range(n)]
    lv = R.read_level([pair(T, 'R2D1', s) for s in sf], nf, fr, i)
    got = tuple(lv['wrong'][k] for k in ('SUM', 'CARRY', 'OR'))
    ck.same('noise %s wrong' % nz, got, w)
    for j, k in enumerate(('SUM', 'CARRY', 'OR')):
        ck.value('lowest right ' + k, lv['lowest_right'][k], low[j], 3 if low[j] == 0.003 else 2)
        ck.value('F ' + k, lv['F'][k], F[j], 2)
    ck.value('speed', speed(T, 'R2D1', sf), sp, 3)
    if lv['wrong_list']:
        want = [(23, 12, (1, 0), 'CARRY', -0.108), (25, 8, (0, 1), 'SUM', -0.064), (28, 7, (0, 1), 'CARRY', -0.013),
                (31, 10, (0, 1), 'CARRY', -0.035)]
        got = [(x['pair'], x['slot'], (x['a'], x['b']), x['output'], round(x['level'], 3)) for x in lv['wrong_list']]
        ck.same('list of wrong slots', got, want)

print('Table B10, first code, source end "density"')
T = load(r'control\source_rows\first.json')
T.update(load(r'control\source_rows\first_next.json'))
B10 = {'D': (0.199, 11.4, (0, 0, 0, 5), 0.372, 0.381), 'C': (0.147, 14.6, (0, 0, 0, 1), 0.404, 0.409),
       'N': (0.140, 13.8, (0, 0, 0, 1), 0.362, 0.365)}
over = {'D': 4, 'C': 3, 'N': None}
for pre, (m, F, w, s1, s2) in B10.items():
    nf = pair(T, pre, 'nf')
    ts = ['t%d' % k for k in range(8)]
    ends, i = R.tune_clock(nf, [pair(T, pre, s) for s in ts])
    e = ends[i]
    print(' ', pre, 'read end index', i, 'tuning wrong', e['level']['wrong'])
    ck.value('margin of SUM', e['frozen']['SUM']['m'], m, 3)
    ck.value('smaller F', e['minF'], F, 1)
    ck.value('speed, tuning rows', speed(T, pre, ts), s1, 3)
    got, first_over = [], None
    for n, np_ in ((1, 20), (2, 10), (3, 32), (4, 32)):
        sf = ['n%d_%d' % (n, k) for k in range(np_)]
        lv = R.read_level([pair(T, pre, s) for s in sf], nf, e['frozen'], i)
        got.append(sum(lv['wrong'].values()))
        v = speed(T, pre, sf)
        if n == 1:
            ck.value('speed, thermal test rows', v, s2, 3)
        if v > 0.429 and first_over is None:
            first_over = n
    ck.same('wrong at 1, 2, 3, 4 times thermal', tuple(got), w)
    ck.same('over the ceiling from', first_over, over[pre])
print('compared', ck.n, 'differ', ck.bad)
