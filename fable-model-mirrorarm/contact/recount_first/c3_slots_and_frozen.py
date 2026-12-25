# (1) every wrong slot of the driver's lists against mine, one by one; (2) choice.json (written before the test rows) against
# the final result and against my axes, thresholds and read ends; (3) times of the files; (4) what the counts would be with
# axes and thresholds derived anew from the test rows' own noise-free pair or with another read end (to show that the
# frozen ones were used).
import json, os, datetime
import numpy as np
import reader as R
from m1_recount import load_rows, group, key_of, as_pairs, ADD
HERE = os.path.dirname(os.path.abspath(__file__))
F2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2')
D = json.load(open(os.path.join(F2, 'result_first.json'), encoding='utf-8'))
C = json.load(open(os.path.join(F2, 'choice.json'), encoding='utf-8'))
X = json.load(open(os.path.join(HERE, 'recount_first_details.json'), encoding='utf-8'))
M = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
T = lambda p: datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%H:%M:%S')

tot = same = 0
worst = 0.0
for d, x in zip(D['sets'], X['sets']):
    for a, b in zip(d['test'], x['test']):
        q = {(w[0], w[1], tuple(w[2]), w[3]): w[4] for w in a['more']['wrong_slots']}
        m = {(w['pair'], w['slot'], (w['a'], w['b']), w['output']): w['level'] for w in b['wrong_list']}
        assert len(q) == len(a['more']['wrong_slots']) and len(m) == len(b['wrong_list'])
        tot += len(m)
        same += len(set(q) & set(m))
        if set(q) != set(m):
            print('DIFFERENT wrong slots', d['name'], a['noise_scale'], set(q) ^ set(m))
        worst = max([worst] + [abs(q[k] - round(m[k], 3)) for k in m if k in q])
print('(1) wrong slots: mine %d, found again in the driver\'s lists with the same pair, slot, inputs and output: %d; largest difference of the level (rounded to 3 digits) %.4f' % (tot, same, worst))

ok = True
for d, c in zip(D['sets'], C['sets']):
    e = {k: v for k, v in d.items() if k not in ('test', 'works')}
    if e != c:
        ok = False
        print('choice.json and result_first.json differ in', c['name'], [k for k in c if c[k] != e.get(k)])
print('(2) choice.json holds the same clocks, axes, thresholds, read ends and choice as result_first.json:', ok)
n = bad = 0
for c, x in zip(C['sets'], X['sets']):
    for a, b in zip(c['clocks'], x['clocks']):
        fr = b['ends'][b['chosen_end']]['frozen']
        ax = a['more']['axes']
        for o, s in (('SUM', 'S'), ('CARRY', 'C'), ('OR', 'O')):
            for k, kk in (('th_', 'theta'), ('c_', 'c'), ('m_', 'm')):
                n += 1
                bad += ax[k + s] != fr[o][kk]
        n += 1
        bad += a['more']['j'] != b['chosen_end']
print('    axes, thresholds, margins and read ends of choice.json against mine: %d numbers, %d differ' % (n, bad))
print('(3) choice.json %s; test_0.job %s; test_0 result %s; quarter_0.job %s; test_4 result %s' % (
    T(os.path.join(F2, 'choice.json')), T(os.path.join(F2, 'rows', 'test_0.job.json')), T(os.path.join(F2, 'rows', 'test_0.json')),
    T(os.path.join(F2, 'rows', 'quarter_0.job.json')), T(os.path.join(F2, 'rows', 'test_4.json'))))

rows, tr = load_rows()
G = group(rows)
print('(4) wrong SUM/CARRY/OR of the test rows with the frozen read end (as counted) and, for comparison, at the other read ends with their own axes')
for s, m, x in zip(ADD['sets_with_noise'], M['sets'], X['sets']):
    if not m['test']:
        continue
    k = key_of(s['design'], s['R'], s['law'], s['rule'])
    cc = round(m['chosen_clock'], 6)
    nf = as_pairs(G[(k, cc, 'tune', 0.0)])[0]
    e = [q for q in x['clocks'] if q['clock'] == m['chosen_clock']][0]
    for sc in (1.0,):
        pr = as_pairs(G[(k, cc, 'test', sc)])
        out = []
        for t in range(3):
            lv = R.read_level(pr, nf, e['ends'][t]['frozen'], t)
            out.append('%s%.3f: %d/%d/%d' % ('*' if t == e['chosen_end'] else ' ', tr[t], lv['wrong']['SUM'], lv['wrong']['CARRY'], lv['wrong']['OR']))
        print('    %-20s x%g ' % (x['name'], sc) + ' '.join(out) + '   smaller F on the tuning rows at the five ends ' + ' '.join('%.3f' % q['minF'] for q in e['ends']))
