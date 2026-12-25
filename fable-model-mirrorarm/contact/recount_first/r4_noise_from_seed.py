# Does every noisy row carry the noise of its own seed, with the size of its label?  Taken from the stored phasors, not from labels.
#
# The row program adds to the density at the source end n(t) = (A_n / 16) Im sum_m exp(i 2 pi f_m t + i p_m), 256 tones f_m from 0.75 F0
# to 1.25 F0, phases p_m = numpy default_rng(seed).uniform(0, 2 pi, 256)  (package, gain\code\ha\g2_row.py lines 23 to 34 and
# g3_row.py lines 68 to 72).  Written as n(t) = Im x(t) exp(i w0 t) this gives a slow complex size x(t) for every seed.
# The equations are nearly linear in small noise.  So the deviation of a drain phasor from the noise-free row must be a sum
#     dZ(T) = sum over a few delays d of [ a_d x(T - d) + b_d conj(x(T - d)) ],     T the read time,
# with coefficients a, b that depend on the set, the clock and the bit in the slot, but not on the seed.  They are fitted here with x made from the
# labelled seeds, always leaving out the pair that is then predicted.  If a row had another seed, its deviation would not be
# predicted; if it had another size, the slope of its deviation on the prediction would not be 1.
import json, os, math
import numpy as np
from m1_recount import load_rows, group, key_of, HERE

F0 = 0.247350
SLOT = 58.58
TSET = 150.0
TONES = F0 * (1 + 0.25 * np.linspace(-1, 1, 256))
ORD = np.arange(1, 17)
DELAY = np.arange(0.0, 45.0, 4.0) - 2.0          # -2, 2, 6 ... 42 units of time

rows, tr = load_rows()
G = group(rows)
mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
END = {}
for s in mine['sets']:
    for c in s['clocks']:
        END[(key_of(s['design'], s['R'], s['law'], s['noise_rule']), round(c['clock'], 6))] = tr.index(c['read_end'])
log = []


def say(s):
    log.append(s)
    print(s)


def slow(seeds, sizes, end):
    """x(T - d) for every row, slot 1 to 16 and delay: array [row][slot][delay]"""
    T = TSET + ORD * SLOT + tr[end]
    t = (T[:, None] - DELAY[None, :]).ravel()
    E = np.exp(1j * 2 * np.pi * np.outer(t, TONES - F0))
    P = np.array([np.exp(1j * np.random.default_rng(int(q)).uniform(0, 2 * np.pi, 256)) for q in seeds]).T
    X = (E @ P) * (np.asarray(sizes)[None, :] / 16.0)
    return X.T.reshape(len(seeds), len(ORD), len(DELAY))


def fit(A, y):
    return np.linalg.lstsq(A, y, rcond=None)[0]


allr = []
tab = []
off = []
wrong_seed = []
for g, D in sorted(G.items(), key=str):
    if g[3] == 0:
        continue
    t = END[(g[0], g[1])]
    N0 = G[(g[0], g[1], 'tune', 0.0)][0]
    ps = sorted(D)
    R_ = [D[p][a] for p in ps for a in 'AB']
    pair = np.array([p for p in ps for a in 'AB'])
    dev = np.array([(r['Z'][t] - N0[r['arm']]['Z'][t])[1:] for r in R_])
    bits = np.array([r['bits'][1:] for r in R_])
    X = slow([r['seed'] for r in R_], [r['noiseA'] for r in R_], t)
    A = np.concatenate([X, np.conj(X)], axis=2)
    pred = np.zeros_like(dev)
    folds = 8
    for f in range(folds):
        out = np.isin(pair, [p for i, p in enumerate(ps) if i % folds == f])
        for b in (0, 1):
            tr_ = (~out)[:, None] & (bits == b)
            te = out[:, None] & (bits == b)
            pred[te] = A[te] @ fit(A[tr_], dev[tr_])
    left = np.sum(np.abs(dev - pred) ** 2, axis=1) / np.sum(np.abs(dev) ** 2, axis=1)
    slope = np.sum((np.conj(pred) * dev).real, axis=1) / np.sum(np.abs(pred) ** 2, axis=1)
    # the counter-test: the same prediction given to another row of the group (the next pair)
    other = np.roll(pred, 2, axis=0)
    left_o = np.sum(np.abs(dev - other) ** 2, axis=1) / np.sum(np.abs(dev) ** 2, axis=1)
    wrong_seed.append(float(left_o.min()))
    for r, l, s in zip(R_, left, slope):
        allr.append((float(l), float(s), r['tag']))
    # third part (printed at the end): what is left of every single row when its predicted noise is taken off, mean over the slots of each bit,
    # against the size of the noise-free phasor of that bit.  A row that ran with another contact, law, clock, bias or level would stand off.
    rest = dev - pred
    for i, r in enumerate(R_):
        z0 = N0[r['arm']]['Z'][t][1:]
        o = max(abs(rest[i][bits[i] == b].mean()) / abs(z0[bits[i] == b].mean()) for b in (0, 1))
        off.append((100 * float(o), g, r['tag']))
    tab.append((g, len(R_), float(np.median(left)), float(left.max()), float(slope.min()), float(slope.max()), float(np.median(slope))))
say('noisy rows tested: %d in %d groups' % (len(allr), len(tab)))
L = np.array([a[0] for a in allr])
S = np.array([a[1] for a in allr])
say('part of the deviation (sum of squares) of a row that its own seed and size do not explain: median %.4f, 99 %% of the rows below %.4f, largest %.4f (%s)' % (
    np.median(L), np.quantile(L, 0.99), L.max(), max(allr)[2]))
say('slope of the deviation on the prediction (1 = the size of the label): median %.4f, smallest %.4f, largest %.4f' % (np.median(S), S.min(), S.max()))
say('counter-test, the prediction of another row of the group: smallest unexplained part of any row %.2f' % min(wrong_seed))
say('')
say('groups with the largest unexplained parts')
for g, n, m, w, a, b, c in sorted(tab, key=lambda z: -z[3])[:14]:
    say('   %-26s clock %.3f %-7s x%-4g rows %3d: unexplained median %.4f, largest %.4f; slope %.3f to %.3f' % ('%s R=%g law=%g %s' % g[0], g[1], g[2], g[3], n, m, w, a, b))
say('per noise scale: ')
for sc in (0.25, 0.5, 1.0, 2.0, 3.0, 4.0):
    q = [z for z in tab if z[0][3] == sc]
    say('   x%-4g %3d groups: median of the unexplained parts %.4f, largest %.4f; slopes %.3f to %.3f' % (sc, len(q), np.median([z[2] for z in q]), max(z[3] for z in q), min(z[4] for z in q), max(z[5] for z in q)))

# Second part: a wrong size of a whole group would not be seen above, because the fit of that group would take it up.  So the
# coefficients are now fitted on ONE group (thermal test rows; for the sets of rule A and for N at 57.2 and 100 ohm um the tuning
# rows of rule B) and used for every other group of the same contact, design and clock.
def data(g):
    t = END[(g[0], g[1])]
    N0 = G[(g[0], g[1], 'tune', 0.0)][0]
    D = G[g]
    R_ = [D[p][a] for p in sorted(D) for a in 'AB']
    return R_, N0


def matrices(g, t):
    R_, N0 = data(g)
    dev = np.array([(r['Z'][t] - N0[r['arm']]['Z'][t])[1:] for r in R_])
    bits = np.array([r['bits'][1:] for r in R_])
    X = slow([r['seed'] for r in R_], [r['noiseA'] for r in R_], t)
    return dev, bits, np.concatenate([X, np.conj(X)], axis=2)


def carry(g_from, g_to, t):
    d1, b1, A1 = matrices(g_from, t)
    d2, b2, A2 = matrices(g_to, t)
    p = np.zeros_like(d2)
    for b in (0, 1):
        p[b2 == b] = A2[b2 == b] @ fit(A1[b1 == b], d1[b1 == b])
    return float(np.sum((np.conj(p) * d2).real) / np.sum(np.abs(p) ** 2)), float(np.sum(np.abs(d2 - p) ** 2) / np.sum(np.abs(d2) ** 2))


say('')
say('coefficients of the thermal test rows used for the other groups of the same set and clock: slope of all rows together (1 = the size of the label), unexplained part')
allslope = []
for g in sorted(G, key=str):
    if g[2] == 'test' and g[3] == 1.0:
        txt = []
        for h in sorted((h for h in G if h[0] == g[0] and h[1] == g[1] and h[3] > 0 and h != g), key=lambda h: (h[2], h[3])):
            s, l = carry(g, h, END[(g[0], g[1])])
            allslope.append((s, h))
            txt.append('%s x%g: %.3f, %.3f' % (h[2], h[3], s, l))
        say('   %-24s clock %.3f  %s' % ('%s R=%g law=%g %s' % g[0], g[1], '; '.join(txt)))
say('sets of rule A against rule B, tuning rows at the same clock (fit on rule B, used for rule A; 8 pairs each)')
for R_c in (57.2, 100.0):
    for c in (0.14, 0.2, 0.26, 0.32, 0.4):
        kb, ka = key_of('N', R_c, 0, 'B'), key_of('N', R_c, 0, 'A')
        s, l = carry((kb, c, 'tune', 1.0), (ka, c, 'tune', 1.0), END[(kb, c)])
        allslope.append((s, (ka, c, 'tune', 1.0)))
        say('   N R=%g clock %.3f: %.3f, %.3f' % (R_c, c, s, l))
say('slopes between groups: smallest %.3f %s, largest %.3f %s' % (*min(allslope, key=lambda z: z[0]), *max(allslope, key=lambda z: z[0])))

# Third part: contact and law of every single noisy row.  The nearest other contact or law of the first code's held states is taken from
# r2_contact_used.log (list "nearest OTHER contact", percent of the phasor, same design and clock).
import re
near = {}
for l in open(os.path.join(HERE, 'r2_contact_used.log'), encoding='utf-8'):
    m = re.match(r'  ([ND]) ([\d.]+) law ([\d.]+) ([AB])\s+(0\.\d+: .*)$', l.rstrip('\n'))
    if m:
        for c, p in re.findall(r'(0\.\d+): ([\d.]+) %', m.group(5)):
            near[(key_of(m.group(1), float(m.group(2)), float(m.group(3)), m.group(4)), round(float(c), 6))] = float(p)
say('')
off.sort(reverse=True, key=lambda z: z[0])
say('offset of a single noisy row from the noise-free row after its predicted noise is taken off, in percent of the phasor (larger of the two bits):')
O_ = np.array([z[0] for z in off])
say('   %d rows: median %.3f %%, 99 %% of the rows below %.3f %%, largest: %s' % (len(off), np.median(O_), np.quantile(O_, 0.99), '; '.join('%.2f %% (%s)' % (z[0], z[2]) for z in off[:4])))
for sc in (0.25, 0.5, 1.0, 2.0, 3.0, 4.0):
    q = [z[0] for z in off if z[1][3] == sc]
    say('   x%-4g %4d rows: median %.3f %%, largest %.3f %%' % (sc, len(q), np.median(q), max(q)))
ratio = sorted(((z[0] / near[(z[1][0], z[1][1])], z[0], near[(z[1][0], z[1][1])], z[2]) for z in off if (z[1][0], z[1][1]) in near), reverse=True)
say('   against the distance to the nearest other contact or law of the table at the same clock (%d rows can be compared, no held state for the others): largest offset as a part of that distance: %s' % (
    len(ratio), '; '.join('%.2f (%.2f %% of %.1f %%, %s)' % x for x in ratio[:4])))
say('   rows whose offset is more than half of that distance: %d' % sum(1 for x in ratio if x[0] > 0.5))
no = [z for z in off if (z[1][0], z[1][1]) not in near]
say('   rows without a held state to compare: %d %s, largest offset %.3f %%' % (len(no), sorted({(z[1][0][0], z[1][0][1], z[1][1]) for z in no}), max(z[0] for z in no) if no else 0))
open(os.path.join(HERE, 'r4_noise_from_seed.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
