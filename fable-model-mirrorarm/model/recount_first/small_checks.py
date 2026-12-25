# Small checks for the report: how much the mean shift lowers F; which rows of fine_MC1 failed; averages of the noise after the clock.
import os; import json, math
import numpy as np
import my_reader as R
import recount_main as M
ME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
A, B = R.A_BITS[1:], R.B_BITS[1:]
print('F of the test rows at thermal noise (rule 7, about the noise-free value) over F about the mean of the noisy rows, SUM CARRY OR; root mean square over the slots of the mean shift over the margin')
for s in ME['sets'] + ME['extra_sets_pressure_kept']:
    n = s['name']; T = M.Rows('tune_' + n); c = s['chosen_clock']; q = next(x for x in s['clocks'] if x['clock'] == c); j = R.READ_ENDS.index(q['read_end'])
    i0, k0 = T.pick('tune', c, 0.0); cal = R.calibrate(T.z[i0[0]][j], T.z[k0[0]][j], A, B); v0 = R.project(T.z[i0[0]][j], T.z[k0[0]][j], cal)
    F = M.Rows('test_' + n); ia, ib = F.pick('test', c, 1.0); v = R.project(F.z[ia][:, j], F.z[ib][:, j], cal); a = []; b = []
    for o in R.OUT:
        about0 = math.sqrt(np.mean((v[o] - v0[o]) ** 2)); aboutm = math.sqrt(np.mean(np.var(v[o], axis=0, ddof=1))); a.append(aboutm / about0)
        # the shift itself without the part that chance gives: mean square of the shift minus variance / pairs
        m2 = np.mean((v[o].mean(0) - v0[o]) ** 2) - np.mean(np.var(v[o], axis=0, ddof=1)) / v[o].shape[0]; b.append(math.sqrt(max(m2, 0)) / cal[o][2])
    print('   %-7s %s   shift/margin %s' % (n, ' '.join('%.3f' % x for x in a), ' '.join('%.4f' % x for x in b)))
F = M.Rows('fine_MC1'); print('\nfine_MC1, failed rows:', [(r['kind'], r['arm'], r['pair'], round(float((F.dead_t[k] - 150) / 58.58), 2)) for k, r in enumerate(F.r) if F.dead[k]])
F = M.Rows('fine_MC1'); G = M.Rows('own_MC1'); S = M.Rows('same_MC1'); T = M.Rows('test_MC1')
for nm, X in (('test_MC1 (thermal rows)', T), ('same_MC1', S), ('own_MC1', G), ('fine_MC1', F)):
    al = [k for k, r in enumerate(X.r) if r['noise_scale'] == 1 and r['kind'] == 'test' and not X.dead[k]]
    print('   %-26s lowest density of the thermal test rows that did not fail: %.3f, median %.3f; rows %d' % (nm, X.hmin[al].min(), np.median(X.hmin[al]), len(al)))
for n in ('QB0', 'M50', 'M220', 'MC2'):
    for k in ('test', 'same', 'own', 'fine'):
        X = M.Rows('%s_%s' % (k, n)); al = [i for i, r in enumerate(X.r) if r['noise_scale'] == 1 and r['kind'] == 'test' and not X.dead[i]]
        print('   %-10s lowest density at thermal noise %.3f, median %.3f' % (k + '_' + n, X.hmin[al].min(), np.median(X.hmin[al])))
