# The driver's REPORT.md, section 6, "Is the noise of the read levels normally distributed?": the same count with my reader.
# For every group of test rows (steps 4 and 4b): x = (noisy v - noise-free v) / spread of the group, on the axis of SUM (signed) and on
# the axis of CARRY.  Printed there: beyond 2 spreads 1768 and 1783, beyond 3 97 and 132, beyond 3.5 21 and 26, beyond 4 2 and 6, of 38912;
# excess kurtosis -0.019 and +0.093.
import json, math, os
import numpy as np
import reader as R
from m1_recount import load_rows, group, key_of, as_pairs, HERE

mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
deta = json.load(open(os.path.join(HERE, 'recount_first_details.json'), encoding='utf-8'))
rows, tr = load_rows()
G = group(rows)
X = {'SUM': [], 'CARRY': [], 'OR': []}
for s, d in zip(mine['sets'], deta['sets']):
    k = key_of(s['design'], s['R'], s['law'], s['noise_rule'])
    c = round(s['chosen_clock'], 6)
    dc = [x for x in d['clocks'] if x['clock'] == s['chosen_clock']][0]
    t, fr = dc['chosen_end'], dc['ends'][dc['chosen_end']]['frozen']
    nf = as_pairs(G[(k, c, 'tune', 0.0)])[0]
    v0 = R.project(nf[0][t], nf[1][t], fr)
    for q in s['test']:
        pr = as_pairs(G[(k, c, 'test' if q['noise_scale'] >= 1 else 'quarter', float(q['noise_scale']))])
        for o in X:
            e = np.concatenate([R.project(a[t], b[t], fr)[o] - v0[o] for a, b, _, _ in pr])
            X[o].append(e / math.sqrt(float(np.mean(e ** 2))))
log = []
for o in X:
    x = np.concatenate(X[o])
    n = len(x)
    line = '%-5s %d values; ' % (o, n)
    for m in (2, 3, 3.5, 4):
        line += 'beyond %g spreads %d (normal %.1f); ' % (m, int((np.abs(x) > m).sum()), n * math.erfc(m / math.sqrt(2)))
    line += 'excess kurtosis %+.3f (chance %.3f)' % (float(np.mean(x ** 4) / np.mean(x ** 2) ** 2 - 3), math.sqrt(24 / n))
    log.append(line)
print('\n'.join(log))
open(os.path.join(HERE, 'c7_large_values.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
