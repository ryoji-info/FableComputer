# Are the same slots wrong in the driver's list and in my reading of the rows? Driver: [pair, slot 1 ... 16, bits, output, level]. Mine: recomputed here from the rows with my reader.
import os; import json
import numpy as np
import my_reader as R
import recount_main as M0
me = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8')); dr = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'result2_first.json'), encoding='utf-8'))
S = lambda x: {s['name']: s for s in x['sets'] + x['extra_sets_pressure_kept']}
M, D = S(me), S(dr); A, B = R.A_BITS[1:], R.B_BITS[1:]; both = extra = 0; level = 0.0; allok = True
for n, s in M.items():
    c = s['chosen_clock']; q = next(x for x in s['clocks'] if x['clock'] == c); j = R.READ_ENDS.index(q['read_end']); T = M0.Rows('tune_' + n); ia, ib = T.pick('tune', c, 0.0)
    cal = R.calibrate(T.z[ia[0], j], T.z[ib[0], j], A, B)
    for t in s['test']:
        half = t['noise_scale'] == 0.5; F = M0.Rows(('half_' if half else 'test_') + n); kind = sorted({r['kind'] for r in F.r}); assert len(kind) == 1
        ia, ib = F.pick(kind[0], c, t['noise_scale']); za, zb = F.z[ia][:, j], F.z[ib][:, j]; miss = ~np.isfinite(za.real) | ~np.isfinite(zb.real)
        v0 = R.project(T.z[T.pick('tune', c, 0.0)[0][0], j], T.z[T.pick('tune', c, 0.0)[1][0], j], cal); r = R.count(R.project(za, zb, cal), v0, cal, A, B, missing=miss)
        assert {o: r[o]['wrong'] for o in R.OUT} == t['wrong'], (n, t['noise_scale'])
        a = {(p, k + 1, o) for o in R.OUT for p, k in r[o]['wrong_list']}
        u = next(x for x in D[n]['test'] if x['noise_scale'] == t['noise_scale']); L = u['more']['wrong_slots']; b = {(x[0], x[1], x[3]) for x in L}
        full = len(L) == len(b) == sum(u['wrong'].values()); lost = {(int(p), int(k) + 1) for p, k in np.argwhere(miss)}
        od, om = b - a, a - b; ok = full and not om and all((p, k) in lost for p, k, o in od); allok &= ok; both += len(a & b); extra += len(od)
        print('%-7s n %-4g driver %4d (list complete: %s), mine %4d, in both %4d, only driver %4d%s, only mine %d  %s' % (n, t['noise_scale'], len(b), full, len(a), len(a & b), len(od), ' (all in slots that I count as without a read)' if od and ok else '', len(om), 'ok' if ok else 'NOT OK'))
print('wrong outputs in both lists %d; only in the driver\'s %d, all in slots of failed rows without a valid read; result: %s' % (both, extra, 'the same slots' if allok else 'DIFFERENT'))