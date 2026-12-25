# Was the contact value of the label really the one that the row used? The noise-free pairs of the tuning rows are
# compared with held bit states (one bit for three slots, no noise) of the third program and of the second code, which
# were run by other subagents, and with the first code's own held states. A row with a wrong contact, law, clock or bias
# would differ by far more than the few tenths of a percent between the programs.
import json, os, cmath, math
import numpy as np
from m1_recount import load_rows, group, key_of, ADD

C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
H = {}
def put(prog, design, Rr, law, clock, bit, Z, umax, cells):
    H.setdefault((design, round(float(Rr), 3), round(float(law), 3), round(clock, 4), bit), {}).setdefault(prog, {})[cells] = ([complex(*z) for z in Z], umax)

d = json.load(open(os.path.join(C, r'first\held_first.json'), encoding='utf-8'))
for r in d['rows']:
    if r['variant'] == 'density':
        put('first', r['design'], r['contact'], 0, r['clock'], r['bit'], r['Z'], r['umax'], r['cells'])
d = json.load(open(os.path.join(C, r'first2\held2_first.json'), encoding='utf-8'))
for r in d['rows']:
    put('first', r['design'], r['R'], r['law'], r['clock'], r['bit'], r['Z'], r['umax'], r['cells'])
d = json.load(open(os.path.join(C, r'second\held_second.json'), encoding='utf-8'))
for r in d['rows']:
    if r['variant'] == 'main':
        put('second', r['design'], r['contact'], 0, r['clock'], r['bit'], r['Z'], r['umax'], r['cells'])
d = json.load(open(os.path.join(C, r'second2\held2_second.json'), encoding='utf-8'))
for r in d['rows']:
    put('second', r['design'], r['R'], r['law'], r['clock'], r['bit'], r['Z'], r['umax'], r['cells'])
d = json.load(open(os.path.join(C, r'ref2\held2_ref.json'), encoding='utf-8'))
for r in d['rows']:
    put('third', r['design'], r['R'], r['law'], r['clock'], r['bit'], r['Z'], r['umax'], r['cells'])
d = json.load(open(os.path.join(C, r'ref\held_ref.json'), encoding='utf-8'))
forms = sorted({s['form'] for s in d['states']})
print('forms of the third program', forms)
for s in d['states']:
    if s['form'] != 'density':
        continue
    for bit in (0, 1):
        if any(x is None for x in s['size%d' % bit] + s['phase%d_deg' % bit]):      # the third program has no solution there
            continue
        Z = [(lambda z: (z.real, z.imag))(cmath.rect(s['size%d' % bit][t], math.radians(s['phase%d_deg' % bit][t]))) for t in range(5)]
        put('third', s['design'], s['R'], 0, s['clock'], bit, Z, (s.get('umax%d' % bit) if 'umax%d' % bit in s else None), s['cells'])

rows, tr = load_rows()
G = group(rows)
worst = {}
print('%-26s %-5s | wave for unequal bits at the first two read ends: rows, first held, second held, third held' % ('set', 'clock'))
for s in ADD['sets_with_noise']:
    k = key_of(s['design'], s['R'], s['law'], s['rule'])
    for c in s['clocks']:
        P = G[(k, round(c, 6), 'tune', 0.0)][0]
        A, B = P['A'], P['B']
        ab = np.array(A['bits'])[1:], np.array(B['bits'])[1:]
        z = {}
        for bit in (0, 1):
            z[bit] = [np.concatenate([A['Z'][t][1:][ab[0] == bit], B['Z'][t][1:][ab[1] == bit]]).mean() for t in range(5)]
        line = []
        for prog in ('first', 'second', 'third'):
            h0 = H.get((s['design'], round(float(s['R']), 3), round(float(s['law']), 3), round(c, 4), 0), {}).get(prog)
            h1 = H.get((s['design'], round(float(s['R']), 3), round(float(s['law']), 3), round(c, 4), 1), {}).get(prog)
            if not h0 or not h1:
                line.append((prog, None))
                continue
            cells = {'first': 99, 'second': 240, 'third': max(h0)}[prog]
            q0, q1 = h0[cells][0], h1[cells][0]
            diff = max(abs(z[0][t] - q0[t]) for t in (0, 1)), max(abs(z[1][t] - q1[t]) for t in (0, 1))
            rel = max(diff[0] / abs(q0[1]), diff[1] / abs(q1[1]))
            line.append((prog, abs(q1[1] - q0[1]), rel, cells))
            worst.setdefault(prog, []).append((rel, s['design'], s['R'], s['law'], s['rule'], c))
        print('%-26s %.3f | rows %.4f |' % ('%s %g law %g %s' % (s['design'], s['R'], s['law'], s['rule']), c, abs(z[1][1] - z[0][1])),
              ' | '.join('%s %.4f (largest phasor difference %.2f %%)' % (q[0], q[1], 100 * q[2]) if q[1] is not None else q[0] + ' none' for q in line))
for p, v in worst.items():
    v.sort(reverse=True)
    print(p, 'compared', len(v), 'largest differences', [('%.2f %%' % (100 * x[0]),) + x[1:] for x in v[:4]])
# would another contact value of the table fit as well?  distance to the best other one
print('nearest OTHER contact of the first code\'s held states (same design and clock): smallest phasor difference in percent')
for s in ADD['sets_with_noise']:
    k = key_of(s['design'], s['R'], s['law'], s['rule'])
    out = []
    for c in s['clocks']:
        P = G[(k, round(c, 6), 'tune', 0.0)][0]
        A, B = P['A'], P['B']
        ab = np.array(A['bits'])[1:], np.array(B['bits'])[1:]
        z = {bit: np.concatenate([A['Z'][1][1:][ab[0] == bit], B['Z'][1][1:][ab[1] == bit]]).mean() for bit in (0, 1)}
        best = []
        for (ds, Rr, law, cl, bit), v in H.items():
            if bit == 0 and ds == s['design'] and cl == round(c, 4) and 'first' in v and (Rr, law) != (round(float(s['R']), 3), round(float(s['law']), 3)):
                q0 = v['first'][99][0][1]
                w = H.get((ds, Rr, law, cl, 1), {}).get('first')
                if w:
                    q1 = w[99][0][1]
                    best.append((max(abs(z[0] - q0) / abs(q0), abs(z[1] - q1) / abs(q1)), Rr, law))
        best.sort()
        out.append('%.3f: %.1f %% (%g law %g)' % (c, 100 * best[0][0], best[0][1], best[0][2]) if best else '%.3f: none' % c)
    print('  %-22s' % ('%s %g law %g %s' % (s['design'], s['R'], s['law'], s['rule'])), '; '.join(out))
