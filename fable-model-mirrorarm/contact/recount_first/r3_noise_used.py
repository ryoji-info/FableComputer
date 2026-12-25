# What the stored phasors themselves say about the noise of every row (not the labels):
# (a) no two noisy rows carry the same noise (correlation of the deviations from the noise-free row, all pairs of rows);
# (b) the rows without a contact that repeat a row of the package carry the noise of that row;
# (c) the size of the deviations grows with the noise size of the label;
# (d) the mean of the noisy rows lies on the noise-free row of the same set and clock (so the noisy rows ran with the same
#     contact, law, clock, bias and levels as the noise-free pair).
import json, os
import numpy as np
from m1_recount import load_rows, group, key_of, ADD, PLAN

PKG = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))
rows, tr = load_rows()
G = group(rows)
nf = {}
for g, D in G.items():
    if g[2] == 'tune' and g[3] == 0.0:
        nf[(g[0], g[1])] = {a: D[0][a]['Z'] for a in 'AB'}

noisy = [r for r in rows if r['scale'] > 0]
dev = np.array([(r['Z'] - nf[(key_of(r['design'], r['R'], r['law'], r['rule']), round(r['clock'], 6))][r['arm']])[:, 1:] for r in noisy])
print('noisy rows', dev.shape)

# (a)
X = np.concatenate([dev[:, :2].real, dev[:, :2].imag], axis=1).reshape(len(noisy), -1)      # read ends 1 and 2, 16 slots, re and im
X = X / np.linalg.norm(X, axis=1, keepdims=True)
top = []
n = len(X)
for i0 in range(0, n, 1000):
    M = np.abs(X[i0:i0 + 1000] @ X.T)
    for i in range(M.shape[0]):
        M[i, :i0 + i + 1] = 0.0
    j = np.argsort(M, axis=None)[-3:]
    for q in j:
        a, b = np.unravel_index(q, M.shape)
        top.append((float(M[a, b]), i0 + int(a), int(b)))
top.sort(reverse=True)
print('(a) largest correlations between two noisy rows (1 = the same noise):')
for c, a, b in top[:6]:
    print('    %.3f  %s  %s' % (c, noisy[a]['tag'], noisy[b]['tag']))

# (b)
O = {}
for rel in (r'control\first\tune.json', r'control\first\test.json', r'gain\r2\runs\grid\gridC.json', r'gain\r3\runs\p1\p1.json', r'gain\r3\runs\p2\p2.json'):
    d = json.load(open(os.path.join(PKG, rel), encoding='utf-8'))
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
    for i, r in enumerate(d['job']['rows']):
        O[(r['tag'], r['seed'])] = (Z[i], r)
base = {'C4_': 'C4_%s_nf', 'C5_': 'C5_%s_nf', 'T_A': 'C5_%s_nf', 'T_B': 'C5_%s_nf', 'G09': 'G09_%s_nf', 'R2D': 'G09_%s_nf'}
cc = []
for q, r in enumerate(noisy):
    if 'src' in r:
        Z, s = O[(r['src'], r['seed'])]
        Z0 = O[(base[r['src'][:3]] % r['arm'], 0)][0]
        y = (Z - Z0)[:2, 1:]
        y = np.concatenate([y.real, y.imag], axis=0).ravel()
        cc.append((float(X[q] @ y / np.linalg.norm(y)), r['tag'], r['src']))
cc.sort()
print('(b) %d rows that repeat a package row: correlation of their noise with that row, smallest %s, median %.4f' % (len(cc), cc[0], cc[len(cc) // 2][0]))

# (b2) the 44 and 54 pairs with new seeds without a contact do not repeat a package row
YY = []
yy = []
for (t, sd), (Z, s) in O.items():
    if s['noiseA'] > 0:
        k = base.get(t[:3])
        if k:
            arm = 'A' if '_A_' in t else 'B'
            y = (Z - O[(k % arm, 0)][0])[:2, 1:]
            y = np.concatenate([y.real, y.imag], axis=0).ravel()
            YY.append(y / np.linalg.norm(y))
            yy.append(t)
YY = np.array(YY)
new0 = [q for q, r in enumerate(noisy) if 'src' not in r]
M = np.abs(X[new0] @ YY.T)
a, b = np.unravel_index(np.argmax(M), M.shape)
print('    new rows (all sets) against the %d package rows: largest correlation %.3f (%s, %s)' % (len(yy), M[a, b], noisy[new0[a]]['tag'], yy[b]))

# (c), (d)
print('(c), (d) per group: rms of the deviation per quadrature / noise size of the label (read end chosen), and mean deviation in units of its own scatter')
mine = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
END = {}
for s in mine['sets']:
    for c in s['clocks']:
        END[(key_of(s['design'], s['R'], s['law'], s['noise_rule']), round(c['clock'], 6))] = tr.index(c['read_end'])
place = {id(r): q for q, r in enumerate(noisy)}
worst = []
tab = {}
for g, D in G.items():
    if g[3] == 0:
        continue
    t = END[(g[0], g[1])]
    q = {a: np.array([dev[place[id(D[p][a])], t] for p in sorted(D)]) for a in 'AB'}          # [pair][slot]
    al = np.concatenate([q['A'].ravel(), q['B'].ravel()])
    rms = float(np.sqrt(np.mean(np.abs(al) ** 2) / 2))
    size = list(D.values())[0]['A']['noiseA']
    npair = len(D)
    dm = max(float(np.abs(q[a].mean(axis=0)).max()) for a in 'AB')          # largest mean deviation of a slot
    allm = float(np.sqrt(np.mean([np.abs(q[a].mean(axis=0)) ** 2 for a in 'AB']) / 2)) / (rms / np.sqrt(npair))
    tab.setdefault((g[0], g[1]), []).append((g[2], g[3], rms / size, dm, allm, npair))
for k, v in tab.items():
    print('  %-22s %.3f  ' % ('%s %g law %g %s' % k[0], k[1]) + '; '.join('%s x%g: %.4f, mean dev. %.5f (%.2f)' % (a, b, c, d, e) for a, b, c, d, e, f in v))
