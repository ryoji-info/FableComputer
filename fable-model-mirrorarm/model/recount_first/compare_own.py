# The stored rows against my own program (own_cell.py): noise-free pairs of the mirrored sets, and the thermal noise at rest.
import json, math, os
import numpy as np
import my_reader as R
import recount_main as M
HERE = os.path.dirname(os.path.abspath(__file__)) + '\\'
ME = json.load(open(HERE + 'recount_first.json', encoding='utf-8'))
A, B = np.array(R.A_BITS), np.array(R.B_BITS)
sets = {s['name']: s for s in ME['sets']}


def stored(name):
    F = M.Rows('tune_' + name); c = sets[name]['chosen_clock']; ia, ib = F.pick('tune', c, 0.0)
    return F.z[ia[0]], F.z[ib[0]], max(F.umax[ia[0]], F.umax[ib[0]]), c


def line(za, zb, j):
    s = R.sizes(za[j], zb[j], A[1:], B[1:]); cal = R.calibrate(za[j], zb[j], A[1:], B[1:])
    return s['size0'], s['size1'], s['angle_deg'], s['wave_unequal'], cal['SUM'][2], cal['CARRY'][2]


print('A. noise-free pairs at the chosen clock, read of part A at the read end of the tuning: size0, size1, angle, wave, margin SUM, margin CARRY, largest speed')
print('   distance: largest and mean |Z(own) - Z(rows)| over the 32 slots of both arms at the read ends 38.864 and 42.864, over the mean size')
for f, names in (('own_M_198.npz', {'M50': 'M0 c50', 'M220': 'M0 c220'}), ('own_MC_230.npz', {'MC1': 'MC1', 'MC2': 'MC2'}), ('own_MC_460.npz', {'MC1': 'MC1', 'MC2': 'MC2'})):
    if not os.path.exists(HERE + f):
        print(f, 'is not there yet'); continue
    d = np.load(HERE + f); lab = [str(x) for x in d['label']]
    for n, pre in names.items():
        za, zb, u, c = stored(n); j = R.READ_ENDS.index(next(q for q in sets[n]['clocks'] if q['clock'] == c)['read_end'])
        print('%-15s %-5s rows                 : %s  speed %.4f' % (f, n, '%.4f %.4f %6.2f %.4f %.4f %.4f' % line(za, zb, j), u))
        for k in range(0, len(lab), 2):
            if lab[k].startswith(pre):
                a, b = d['Z'][k][:, 1:], d['Z'][k + 1][:, 1:]; e = np.concatenate([a[:2] - za[:2], b[:2] - zb[:2]], 1); s = np.mean(np.abs(np.concatenate([za[:2], zb[:2]], 1)))
                print('%-15s %-5s own %-17s: %s  speed %.4f | distance %.1f %%, mean %.1f %%' % (f, n, lab[k][:-2], '%.4f %.4f %6.2f %.4f %.4f %.4f' % line(a, b, j), max(d['umax'][k], d['umax'][k + 1]), 100 * np.abs(e).max() / s, 100 * np.abs(e).mean() / s))

p = HERE + 'own_rest_noise.json'
if os.path.exists(p):
    rn = json.load(open(p))
    print('\nB. thermal noise at rest: rows 8 time units after the end of the clock (read end 54.864, next bit the same, W = 0.686 um), over my own linear values; output of the arm | even part of the two ends')
    con = {'M50': ('M0', 'c50', 198), 'M220': ('M0', 'c220', 198), 'MC1': ('MC1', 'c250', 230), 'MC2': ('MC2', 'c250', 230)}
    for n, (de, co, N) in con.items():
        c = sets[n]['chosen_clock']
        for scale in (1.0, 2.0):
            res = {0: [], 1: []}; ev = {0: [], 1: []}
            T = json.load(open(os.path.join(M.ROWS, 'tune_%s.json' % n), encoding='utf-8')); X = json.load(open(os.path.join(M.ROWS, 'test_%s.json' % n), encoding='utf-8'))
            g = lambda D, k: np.array(D[k + '_re'], float)[:, 4] + 1j * np.array(D[k + '_im'], float)[:, 4]
            for arm, bits in (('A', A), ('B', B)):
                z = [i for i, r in enumerate(T['job']['rows']) if r['clock'] == c and r['noise_scale'] == 0 and r['arm'] == arm][0]
                al = [i for i, r in enumerate(X['job']['rows']) if r['noise_scale'] == scale and r['arm'] == arm and not X['dead'][i]]
                if len(al) < 8:
                    continue
                dr, dl = g(X, 'Zright')[al] - g(T, 'Zright')[z], g(X, 'Zleft')[al] - g(T, 'Zleft')[z]
                for s in range(1, 17):
                    if s == 16 or bits[s + 1] == bits[s]:
                        o, e = (dr - dl)[:, s] / 2, (dr + dl)[:, s] / 2
                        res[bits[s]].append(o - o.mean()); ev[bits[s]].append(e - e.mean())
            out = []
            for b in (0, 1):
                if not res[b]:
                    out.append('no rows'); continue
                f = lambda q: math.sqrt(np.mean(np.abs(np.concatenate(q)) ** 2) / 2 * (len(q[0]) / (len(q[0]) - 1))) * math.sqrt(0.686) / scale
                r = rn['%s %s bit%d %d' % (de, co, b, N)]; k = 1 / (2 * math.sqrt(sum(len(q) for q in res[b])))
                out.append('bit %d: %.6f / %.6f = %.3f | %.6f / %.6f = %.3f (chance %.3f)' % (b, f(res[b]), r[0], f(res[b]) / r[0], f(ev[b]), r[2], f(ev[b]) / r[2], k))
            print('   %-5s n = %g  %s' % (n, scale, ';  '.join(out)))
    print('\n   my linear values over lane C\'s (fdt_mirror.json, design_choice.json) and over the driver\'s (lin_designs.json), W = 1 um')
    fd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mirror', 'fdt_mirror.json'), encoding='utf-8'))['sigma']; dc = {d['name']: d['expected'] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mirror', 'design_choice.json'), encoding='utf-8'))['designs']}
    ld = {(x['design'], x['bit']): x['model'] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'lin_designs.json'), encoding='utf-8'))}
    for k, v in rn.items():
        de, co, b, N = k.split(); b = int(b[3]); lc = fd[co]['bit%d' % b] if de == 'M0' else dc[de]['noise_read_1um_bit%d' % b]
        print('   %-24s %.6f  over lane C %.4f%s' % (k, v[0], v[0] / lc, '' if de == 'M0' else '  over the driver\'s %.4f' % (v[0] / ld[(de, b)])))
