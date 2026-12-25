# The two sizes, the angle and the wave for unequal bits without noise, taken in two ways:
#   mine:   means over the counted slots of both arms (reader.py, noise_free_waves);
#   driver: size of the mean phasor over the counted slots of arm B only (rows2_first.py line 224, package control\source_rows.py line 131).
# (1) Do both ways give the printed digits of Part VI's Table 5 (first code)?   (2) How much does a slot remember the slot before, in the new rows?
import json, os
import numpy as np
import reader as R
from m1_recount import load_rows, group, key_of, as_pairs, HERE

P = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))
log = []


def say(s):
    log.append(s)
    print(s)


def arm_B(ZB, b, t):
    z = ZB[t][1:]
    b = np.array(b)[1:]
    z0, z1 = z[b == 0].mean(), z[b == 1].mean()
    return abs(z0), abs(z1), float(np.degrees(np.angle(z1 / z0))), abs(z1 - z0)


d = json.load(open(os.path.join(P, r'control\first\tune.json'), encoding='utf-8'))
Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
T = {r['tag']: (Z[i], r['bits']) for i, r in enumerate(d['job']['rows'])}
tab5 = {'C1': (0.279, 0.262, 37, 0.173), 'C2': (0.352, 0.346, 37, 0.219), 'C3': (0.414, 0.426, 35, 0.254), 'C4': (0.468, 0.497, 33, 0.278), 'C5': (0.514, 0.559, 31, 0.293)}
n = bad = 0
for pre, want in tab5.items():
    A, B = T[pre + '_A_nf'], T[pre + '_B_nf']
    th = [(T['%s_A_n1_%d' % (pre, k)][0], T['%s_B_n1_%d' % (pre, k)][0], A[1], B[1]) for k in range(8)]
    ends, i = R.tune_clock((A[0], B[0], A[1], B[1]), th)
    m = ends[i]['waves']
    two = {'mine': (m['size0'], m['size1'], m['angle_deg'], m['wave_unequal']), 'driver\'s way': arm_B(B[0], B[1], i)}
    for name, v in two.items():
        ok = [abs(x - y) <= 0.5 * 10 ** (-q) + 1e-9 for x, y, q in zip(v, want, (3, 3, 0, 3))]
        n += 4
        bad += ok.count(False)
        say('Table 5 %s %-12s %.5f %.5f %.3f %.5f  printed %s  %s' % (pre, name, *v, want, 'ok' if all(ok) else 'DIFFERS'))
say('(1) compared %d, differ %d' % (n, bad))

say('')
say('(2) noise-free rows of the new files, read end chosen: largest distance of a slot from the mean of the slots with the same bit, as a part of the wave for unequal bits')
rows, tr = load_rows()
G = group(rows)
mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
for s in mine['sets']:
    if s['noise_rule'] != 'B':
        continue
    txt = []
    for c in s['clocks']:
        za, zb, a, b = as_pairs(G[(key_of(s['design'], s['R'], s['law'], 'B'), round(c['clock'], 6), 'tune', 0.0)])[0]
        t = tr.index(c['read_end'])
        z = np.concatenate([za[t][1:], zb[t][1:]])
        q = np.concatenate([np.array(a)[1:], np.array(b)[1:]])
        far = max(np.abs(z[q == v] - z[q == v].mean()).max() for v in (0, 1))
        txt.append('%.3f: %.1e' % (c['clock'], far / c['wave_unequal']))
    say('    %s %-14s %s' % (s['design'], '%g law %g' % (s['R'], s['law']), '; '.join(txt)))
open(os.path.join(HERE, 't3_two_ways.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
