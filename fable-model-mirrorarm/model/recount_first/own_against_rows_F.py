# My program's F, margin and spread over those of the stored rows, thermal noise, all four mirrored sets together; and what my spread would mean for the counts.
import os; import json, math
import numpy as np
import my_reader as R
import recount_main as M0
H = os.path.dirname(os.path.abspath(__file__)) + '\\'
me = json.load(open(H + 'recount_first.json', encoding='utf-8')); S = {s['name']: s for s in me['sets']}; A, B = R.A_BITS[1:], R.B_BITS[1:]; t = R.truth(A, B)
Phi = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))


def expected(v0, cal, spread):
    e = {}
    for o in R.OUT:
        c, s = cal[o][1], spread[o]; p = 0.0
        for k in range(16):
            v = v0[o][k]; above = Phi((v - c) / s) + (Phi((-v - c) / s) if o == 'SUM' else 0.0)      # chance that the level lies above the threshold
            p += (1 - above) if t[o][k] else above
        e[o] = 64 * p
    return e


rows = {'F': [], 'margin': [], 'spread': []}; w = []
for n, f in (('M50', 'M50_n1'), ('M220', 'M220_n1'), ('MC1', 'MC1_n1'), ('MC2', 'MC2_n1')):
    s = S[n]; q = next(x for x in s['clocks'] if x['clock'] == s['chosen_clock']); j = R.READ_ENDS.index(q['read_end']); T = next(x for x in s['test'] if x['noise_scale'] == 1)
    Z = np.load(H + 'own_noise_%s.npz' % f)['Z'][:, :, 1:]; cal = R.calibrate(Z[0, j], Z[1, j], A, B); v0 = R.project(Z[0, j], Z[1, j], cal); c = R.count(R.project(Z[2::2, j], Z[3::2, j], cal), v0, cal, A, B); N = c['SUM']['decided']
    sd = math.sqrt(1 / (2 * N) + 1 / (2 * 1024))
    F0 = M0.Rows('tune_' + n); ia, ib = F0.pick('tune', s['chosen_clock'], 0.0); cs = R.calibrate(F0.z[ia[0], j], F0.z[ib[0], j], A, B); vs = R.project(F0.z[ia[0], j], F0.z[ib[0], j], cs)
    for o in ('SUM', 'CARRY'):
        r = c[o]['F'] / T['F'][o], cal[o][2] / q['margin'][o], c[o]['spread'] / T['spread'][o]
        for k, x in zip(rows, r): rows[k].append(x)
        w.append(1 / sd ** 2); print('%-5s %-5s F mine over stored %.3f (chance %.3f, %+.1f standard deviations), margin %.3f, spread %.3f' % (n, o, r[0], sd, (r[0] - 1) / sd, r[1], r[2]))
    e1, e0 = expected(v0, cal, {o: c[o]['spread'] for o in R.OUT}), expected(vs, cs, T['spread'])
    print('      expected wrong outputs in 1,024 slots from a normal distribution, SUM CARRY OR together: with my margins and spread %.2g, with those of the stored rows %.2g' % (sum(e1.values()), sum(e0.values())))
w = np.array(w); m = {k: float((w * np.array(x)).sum() / w.sum()) for k, x in rows.items()}; sd = 1 / math.sqrt(w.sum())
print('all eight together: F %.3f, margin %.3f, spread %.3f; chance of the mean of F %.3f, so %.1f standard deviations below 1' % (m['F'], m['margin'], m['spread'], sd, (1 - m['F']) / sd))
ch = {(x['name'], x['check']): x['test'][0] for x in me['checks_cells_and_steps']}
r = [ch[(n, 'fine')]['F'][o] / next(x for x in S[n]['test'] if x['noise_scale'] == 1)['F'][o] for n in ('M50', 'M220', 'MC1', 'MC2') for o in ('SUM', 'CARRY')]
print('for comparison, the driver\'s finest check rows over its counted rows, same eight values:', ' '.join('%.3f' % x for x in r), '| mean %.3f, chance of one value %.3f' % (np.mean(r), math.sqrt(2 / 2048)))