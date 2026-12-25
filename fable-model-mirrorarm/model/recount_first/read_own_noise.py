# My own noisy rows (own_noise.py) beside the stored rows of the first code: margin, spread, F at the read end of the tuning, wrong outputs, lost rows.
import json, math, os
import numpy as np
import my_reader as R
HERE = os.path.dirname(os.path.abspath(__file__)) + '\\'
ME = {s['name']: s for s in json.load(open(HERE + 'recount_first.json', encoding='utf-8'))['sets']}
A, B = R.A_BITS[1:], R.B_BITS[1:]
for f, n, sc in (('M220_n1', 'M220', 1), ('M220_n2', 'M220', 2), ('M50_n1', 'M50', 1), ('MC1_n1', 'MC1', 1), ('MC1_n2', 'MC1', 2), ('MC2_n1', 'MC2', 1)):
    p = HERE + 'own_noise_%s.npz' % f
    if not os.path.exists(p):
        print(f, 'not there yet'); continue
    d = np.load(p); Z = d['Z'][:, :, 1:]; s = ME[n]; q = next(x for x in s['clocks'] if x['clock'] == s['chosen_clock']); j = R.READ_ENDS.index(q['read_end'])
    cal = R.calibrate(Z[0, j], Z[1, j], A, B); v0 = R.project(Z[0, j], Z[1, j], cal); za, zb = Z[2::2, j], Z[3::2, j]; miss = ~np.isfinite(za.real) | ~np.isfinite(zb.real)
    c = R.count(R.project(za, zb, cal), v0, cal, A, B, missing=miss); t = next(x for x in s['test'] if x['noise_scale'] == sc)
    ok = ~miss; N = ok.sum(); g = lambda x, k='%.2f': ' / '.join('-' if x[o] is None else k % x[o] for o in R.OUT)
    print('%-8s n = %d: my rows %d pairs, %d slots with a read, lost rows %d of %d%s' % (n, sc, len(za), N, d['dead'][2:].sum(), len(d['dead']) - 2, '' if not d['dead'].any() else ' (first at slot %s)' % ', '.join('%.1f' % x for x in np.sort((d['dead_t'][d['dead']] - 150) / 58.58)[:8])))
    print('     margin %s | rows of the first code %s' % (g({o: cal[o][2] for o in R.OUT}, '%.4f'), g(q['margin'], '%.4f')))
    if N:
        print('     spread %s | %s;  ratio %s;  chance of mine %.1f %%' % (g({o: c[o]['spread'] for o in R.OUT}, '%.5f'), g(t['spread'], '%.5f'), g({o: c[o]['spread'] / t['spread'][o] for o in R.OUT}, '%.3f'), 100 / math.sqrt(2 * N)))
        print('     F %s | %s;  wrong %s of %d | %s of %d' % (g({o: c[o]['F'] for o in R.OUT}), g(t['F']), '/'.join(str(c[o]['wrong']) for o in R.OUT), N, '/'.join(str(t['wrong'][o]) for o in R.OUT), t['slots']))
    print('     lowest density %.3f (rows that did not fail), largest speed %.3f (without noise %.4f) | rows of the first code: lowest density %s, speed %s, failed %d of 128' % (
        d['hmin'][2:][~d['dead'][2:]].min() if (~d['dead'][2:]).any() else float('nan'), d['umax'][2:][~d['dead'][2:]].max() if (~d['dead'][2:]).any() else float('nan'), d['umax'][:2].max(),
        '-' if t['lowest_density_of_rows_that_did_not_fail'] is None else '%.3f' % t['lowest_density_of_rows_that_did_not_fail'], '-' if t['speed'] is None else '%.3f' % t['speed'], t['rows_failed']))
