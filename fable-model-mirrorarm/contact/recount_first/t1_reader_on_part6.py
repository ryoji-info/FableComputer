# Test of my reader on Part VI's own stored rows of the first code (package, read only), against the numbers that are
# PRINTED in Part VI (Section 6.4, Tables 4, 5, B4, B5, B8, B10). The printed numbers are typed in below from part6.md.
import json, os, re
import numpy as np
import reader as R

P = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))


def load(rel):
    d = json.load(open(os.path.join(P, rel), encoding='utf-8'))
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
    rows = d['job']['rows']
    return {r['tag']: (Z[i], r, d['umax'][i], min(d['slow0'][i], d['slow1'][i]), d['dead'][i]) for i, r in enumerate(rows)}


def pair(T, pre, suf):
    A, B = T[pre + '_A_' + suf], T[pre + '_B_' + suf]
    return (A[0], B[0], A[1]['bits'], B[1]['bits'])


def speed(T, pre, sufs):
    return max(max(T[pre + '_A_' + s][2], T[pre + '_B_' + s][2]) for s in sufs)


bad = 0
def check(name, got, want, dig):
    """want is the printed value, dig its number of digits after the point."""
    global bad
    ok = abs(round(got, dig) - want) < 0.5 * 10 ** (-dig) * 1.0001 and abs(got - want) <= 0.5 * 10 ** (-dig) + 1e-9
    if not ok:
        bad += 1
    print('  %-46s got %.5f printed %.*f %s' % (name, got, dig, want, 'ok' if ok else 'DIFFERS'))


def tuned(T, pre, nfs, ths):
    nf = pair(T, pre, nfs)
    th = [pair(T, pre, s) for s in ths]
    ends, i = R.tune_clock(nf, th)
    return nf, th, ends, i


T = load(r'control\first\tune.json')
print('Table 5, the control without drift, first code')
tab5 = {'C1': (0.279, 0.262, 37, 0.173, 0.086, 6.8, 6.5, 0.215), 'C2': (0.352, 0.346, 37, 0.219, 0.109, 9.1, 9.9, 0.266),
        'C3': (0.414, 0.426, 35, 0.254, 0.127, 10.9, 12.5, 0.305), 'C4': (0.468, 0.497, 33, 0.278, 0.139, 14.0, 13.9, 0.346),
        'C5': (0.514, 0.559, 31, 0.293, 0.146, 16.7, 14.6, 0.385)}
keep = {}
for pre, w in tab5.items():
    nf, th, ends, i = tuned(T, pre, 'nf', ['n1_%d' % k for k in range(8)])
    e = ends[i]
    keep[pre] = (nf, e, i)
    print(' ', pre, 'read end index', i, 'wrong', e['level']['wrong'])
    check('size bit 0', e['waves']['size0'], w[0], 3)
    check('size bit 1', e['waves']['size1'], w[1], 3)
    check('phase', e['waves']['angle_deg'], w[2], 0)
    check('wave unequal', e['waves']['wave_unequal'], w[3], 3)
    check('margin SUM', e['frozen']['SUM']['m'], w[4], 3)
    check('F SUM', e['level']['F']['SUM'], w[5], 1)
    check('F CARRY', e['level']['F']['CARRY'], w[6], 1)
    check('speed', speed(T, pre, ['n1_%d' % k for k in range(8)]), w[7], 3)

print('Table B8, the test rows of the control at 0.140, first code')
T2 = load(r'control\first\test.json')
nf, e, i = keep['C5']
tabB8 = {1: (20, (0.81, 0.82, 0.83), (15.33, 15.68, 15.68), 0.390), 2: (10, (0.64, 0.66, 0.60), (7.31, 7.32, 7.32), 0.404),
         3: (32, (0.40, 0.49, 0.40), (5.27, 5.22, 5.22), 0.418), 4: (32, (0.01, 0.34, 0.14), (3.75, 3.83, 3.83), 0.439)}
for n, (np_, low, F, sp) in tabB8.items():
    pr = [pair(T2, 'T', 'n%d_%d' % (n, k)) for k in range(np_)]
    lv = R.read_level(pr, nf, e['frozen'], i)
    print('  noise', n, 'slots', lv['slots'], 'wrong', lv['wrong'], '(printed: none)')
    bad += sum(lv['wrong'].values())
    for j, k in enumerate(('SUM', 'CARRY', 'OR')):
        check('lowest right ' + k, lv['lowest_right'][k], low[j], 2)
        check('F ' + k, lv['F'][k], F[j], 2)
    check('speed', speed(T2, 'T', ['n%d_%d' % (n, k) for k in range(np_)]), sp, 3)

print('Section 6.4 and Table 2, the final design (grid point 9), first code: rows of round 2 and round 3')
gA = {}
for rel in (r'gain\r2\runs\grid\gridA.json', r'gain\r2\runs\grid\gridB.json', r'gain\r2\runs\grid\gridC.json'):
    gA.update(load(rel))
tags = [t for t in gA if t.startswith('G09')]
sufs = sorted({t.split('_A_')[1] for t in tags if '_A_' in t and not t.endswith('nf')})
nf, th, ends, i = tuned(gA, 'G09', 'nf', sufs)
e = ends[i]
print('  tuning rows', len(sufs), 'read end index', i, 'wrong', e['level']['wrong'])
f = e['frozen']
check('SUM axis', f['SUM']['theta'], -2.63, 2)
check('SUM threshold', f['SUM']['c'], 0.1981, 4)
check('SUM margin', f['SUM']['m'], 0.1980, 4)
check('CARRY axis', f['CARRY']['theta'], 357.5, 1)
check('OR axis (own scan)', f['OR']['theta'], 357.5, 1)
check('CARRY threshold', f['CARRY']['c'], 0.0523, 4)
check('OR threshold', f['OR']['c'], -0.3439, 4)
check('CARRY margin', f['CARRY']['m'], 0.1980, 4)
check('OR margin', f['OR']['m'], 0.1979, 4)
check('F SUM', e['level']['F']['SUM'], 11.96, 2)
check('F CARRY', e['level']['F']['CARRY'], 11.53, 2)
check('F OR', e['level']['F']['OR'], 11.52, 2)
check('F SUM if the spread were taken of |v|', e['level']['F_SUM_with_sizes'], 11.96, 2)

print('Table B4, B5: the final design in round 3 (gain/r3/runs/p1, p2, p3)')
for rel in (r'gain\r3\runs\p1\p1.json', r'gain\r3\runs\p2\p2.json', r'gain\r3\runs\p3\p3.json'):
    d = json.load(open(os.path.join(P, rel), encoding='utf-8'))
    print('  ', rel, {k: (v if not isinstance(v, list) else 'list %d' % len(v)) for k, v in d['job'].items()})
    pre = {}
    for r in d['job'].get('rows', []):
        q = re.sub(r'\d+$', '#', r.get('tag', ''))
        pre[(q, r.get('noiseA'))] = pre.get((q, r.get('noiseA')), 0) + 1
    print('     ', pre)
print('values that differ from the printed ones:', bad)
