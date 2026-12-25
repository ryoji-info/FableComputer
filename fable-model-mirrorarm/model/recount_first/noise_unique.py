# Step 5, continued: different seeds must give different noise. For every row at thermal noise the vector d = Z - mean over the pairs (16 slots x 5 read ends)
# is made; the largest correlation between two different rows is compared with what chance gives. Control: rows of "same" and "step" must repeat the noise of tune/test.
import os, math
import numpy as np
import recount_main as M


def vec(F, kind, clock, scale):
    out, lab = [], []
    for arm, i in zip('AB', F.pick(kind, clock, scale)):
        z = F.z[i].reshape(len(i), -1); ok = np.isfinite(z.real).all(1); m = np.nanmean(z, 0); d = z - m
        d = d / np.sqrt(np.nanmean(np.abs(d) ** 2, 0))
        for k in range(len(i)):
            if ok[k]:
                out.append(d[k] / np.linalg.norm(d[k])); lab.append((F.name, F.r[i[k]]['kind'], clock, scale, arm, F.r[i[k]]['pair'], F.r[i[k]]['seed']))
    return out, lab


import json
ME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
ch = {s['name']: s['chosen_clock'] for s in ME['sets'] + ME['extra_sets_pressure_kept']}
V, L = [], []
for n, c in ch.items():
    for kind, sc in (('test', 1.0), ('test', 2.0), ('half', 0.5)):
        p = os.path.join(M.ROWS, '%s_%s.json' % (kind, n))
        if os.path.exists(p):
            v, l = vec(M.Rows('%s_%s' % (kind, n)), kind, c, sc); V += v; L += l
    F = M.Rows('tune_' + n)
    for cl in F.clocks('tune'):
        v, l = vec(F, 'tune', cl, 1.0); V += v; L += l
V = np.array(V); G = np.abs(V.conj() @ V.T); np.fill_diagonal(G, 0)
k = np.unravel_index(np.argmax(G), G.shape); N = len(V); npair = N * (N - 1) / 2
print('rows %d, pairs of rows %.0f; largest correlation between two different rows %.3f: %s and %s' % (N, npair, G[k], L[k[0]], L[k[1]]))
test = [i for i, l in enumerate(L) if l[1] != 'tune']; H = G[np.ix_(test, test)]
print('among the %d test and half rows (mean taken over 64 pairs): largest %.3f; root mean square %.4f' % (len(test), H.max(), math.sqrt((H ** 2).sum() / (len(test) * (len(test) - 1)))))
# effective number of independent numbers from the root mean square, and the largest value that chance gives for so many pairs
x = 1 / ((H ** 2).sum() / (len(test) * (len(test) - 1))); print('   that is the correlation of vectors of %.0f independent complex numbers; the largest of %.0f such values by chance is about %.3f' % (x, len(test) * (len(test) - 1) / 2, math.sqrt(math.log(len(test) * (len(test) - 1) / 2) / x)))
for kind in ('same', 'step'):
    r = []
    for n, c in ch.items():
        if os.path.exists(os.path.join(M.ROWS, '%s_%s.json' % (kind, n))):
            a, la = vec(M.Rows('%s_%s' % (kind, n)), 'test', c, 1.0); b, lb = vec(M.Rows('test_' + n), 'test', c, 1.0); assert [x[4:] for x in la] == [x[4:] for x in lb]
            r.append((n, min(abs(np.vdot(x, y)) for x, y in zip(a, b)), np.median([abs(np.vdot(x, y)) for x, y in zip(a, b)])))
    print('control, %s against test, same seed: smallest and median correlation' % kind, ', '.join('%s %.3f %.3f' % q for q in r))
r = []
for n, c in ch.items():
    if os.path.exists(os.path.join(M.ROWS, 'own_%s.json' % n)) and os.path.exists(os.path.join(M.ROWS, 'fine_%s.json' % n)):
        a, la = vec(M.Rows('own_' + n), 'test', c, 1.0); b, lb = vec(M.Rows('fine_' + n), 'test', c, 1.0); q = {x[4:]: v for x, v in zip(lb, b)}
        s = [abs(np.vdot(v, q[x[4:]])) for x, v in zip(la, a) if x[4:] in q]; r.append((n, min(s), np.median(s)))
print('control, fine against own, same seed', ', '.join('%s %.3f %.3f' % q for q in r))
