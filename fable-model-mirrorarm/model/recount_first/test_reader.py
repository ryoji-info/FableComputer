# Test of my reader on rows whose numbers are printed: Part VI's control without drift, first code (Table 5 and Table B8).
# The rows are read from Part VI's package (read only); the printed numbers are typed from the text of part6.md.
import os; import json, sys
import numpy as np
import my_reader as R
P = os.path.join((os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate')), 'control', 'first')
tu = json.load(open(P + r'\tune.json', encoding='utf-8')); te = json.load(open(P + r'\test.json', encoding='utf-8'))


def load(d):
    z = np.array(d['Zre'], float) + 1j * np.array(d['Zim'], float)
    return z, d['job']['rows'], np.array(d['umax'], float)


a, b = R.A_BITS[1:], R.B_BITS[1:]
z, rows, um = load(tu)
for r in rows:
    want = R.A_BITS if '_A_' in r['tag'] else R.B_BITS
    assert list(want) == r['bits'], r['tag']
printed5 = {0.06: (0.279, 0.262, 37, 0.173, 0.086, 6.8, 6.5, 0.215), 0.08: (0.352, 0.346, 37, 0.219, 0.109, 9.1, 9.9, 0.266),
            0.10: (0.414, 0.426, 35, 0.254, 0.127, 10.9, 12.5, 0.305), 0.12: (0.468, 0.497, 33, 0.278, 0.139, 14.0, 13.9, 0.346),
            0.14: (0.514, 0.559, 31, 0.293, 0.146, 16.7, 14.6, 0.385)}
frozen = {}
worst = 0
for clock, pr in printed5.items():
    def idx(arm, noisy):
        return [i for i, r in enumerate(rows) if r['J'] == 0 and abs(r['A'] - clock) < 1e-9 and ('_%s_' % arm) in r['tag'] and (r['noiseA'] > 0) == noisy]
    ia0, ib0, ia, ib = idx('A', False), idx('B', False), idx('A', True), idx('B', True)
    assert len(ia0) == len(ib0) == 1 and len(ia) == len(ib) == 8
    ends, j, f = R.tune(z[ia0[0]][:, 1:], z[ib0[0]][:, 1:], z[ia][:, :, 1:], z[ib][:, :, 1:], a, b)
    e = ends[j]; s = e['sizes']; c = e['count']
    got = (s['size0'], s['size1'], s['angle_deg'], s['wave_unequal'], e['cal']['SUM'][2], c['SUM']['F'], c['CARRY']['F'], um[ia + ib].max())
    dec = (3, 3, 0, 3, 3, 1, 1, 3)
    same = [round(g, d) == p for g, p, d in zip(got, pr, dec)]
    print('Table 5, clock %.3f, read end %.3f:' % (clock, e['read_end']), ' '.join('%.4f' % g for g in got), '| printed', pr, '| equal after rounding:', all(same),
          '| wrong', [c[n]['wrong'] for n in R.OUT])
    frozen[clock] = (e, j)
e, j = frozen[0.14]
z2, rows2, um2 = load(te)
printedB8 = {1: (320, (0.81, 0.82, 0.83), (15.33, 15.68, 15.68), 0.390), 2: (160, (0.64, 0.66, 0.60), (7.31, 7.32, 7.32), 0.404),
             3: (512, (0.40, 0.49, 0.40), (5.27, 5.22, 5.22), 0.418), 4: (512, (0.01, 0.34, 0.14), (3.75, 3.83, 3.83), 0.439)}
for n, (slots, low, F, sp) in printedB8.items():
    ia = [i for i, r in enumerate(rows2) if '_A_' in r['tag'] and round(r['noiseA'] / 0.0038) == n]
    ib = [i for i, r in enumerate(rows2) if '_B_' in r['tag'] and round(r['noiseA'] / 0.0038) == n]
    v = R.project(z2[ia][:, j, 1:], z2[ib][:, j, 1:], e['cal'])
    c = R.count(v, e['v0'], e['cal'], a, b)
    lo = tuple(round(c[k]['lowest_right'], 2) for k in R.OUT); ff = tuple(round(c[k]['F'], 2) for k in R.OUT)
    print('Table B8, noise %d: slots %d, wrong %s, lowest right %s, F %s, speed %.3f | printed %s %s %s %.3f | equal: %s'
          % (n, c['SUM']['decided'], [c[k]['wrong'] for k in R.OUT], lo, ff, um2[ia + ib].max(), slots, low, F, sp,
             c['SUM']['decided'] == slots and lo == low and ff == F and round(um2[ia + ib].max(), 3) == sp))
