# check_figures.py - checks of the figures F1, F5, F6, F7 and F8 after a build.  Python 3 with numpy:
#     python check_figures.py [<folder that holds "model">] [<folder that holds Part VII's "model3">]
# 1. fc8_data.json against the stored results it was made from (extract_data.py -check).
# 2. every plotted mark (work\<figure>_marks.json, written by the build: series, value, place in the picture): its place is turned back into a
#    value with the scale of its chart, and that value is compared with the stored results, which are read here once more by keys of their own.
# 3. every pair "first ; second" that is written in a picture, against the stored results; the tables of counts cell by cell.
# 4. the layout check of the build (no text outside, overlapping, crossed by a line or too small) and the lengths in the scene of F1.
# 5. no path of a computer and no name of this computer in the scripts and data.
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.path.dirname(HERE), 'work')
FIGS = ('F1', 'F5', 'F6', 'F7', 'F8')
bad = []


def say(ok, words):
    print(('  ok    ' if ok else '  WRONG ') + words)
    if not ok:
        bad.append(words)


r = subprocess.run([sys.executable, '-B', '-X', 'utf8', os.path.join(HERE, 'extract_data.py')] + sys.argv[1:] + ['-check'], capture_output=True, text=True, encoding='utf-8')
say(r.returncode == 0, (r.stdout.strip() or r.stderr.strip()[-300:]))

root = sys.argv[1] if len(sys.argv) > 1 else None
d = HERE
while root is None:
    if os.path.isdir(os.path.join(d, 'model', 'first')):
        root = d
    if os.path.dirname(d) == d:
        sys.exit('the folder that holds "model" was not found')
    d = os.path.dirname(d)
J = lambda rel: json.load(open(os.path.join(root, *rel.split('/')), encoding='utf-8'))
RES = {c: J('model/%s/result8_%s.json' % (c, c)) for c in ('first', 'second')}
G2, G3, QE = J('model/design/card/g_g2.json'), J('model/design/card/g_g3.json'), J('model/design/q_d_exact.json')
pick = lambda q, **k: [x for x in q if all(x[a] == b for a, b in k.items())][0]
test = lambda c, name, K, sc: pick(pick(pick(RES[c]['sets'], name=name)['per_K'], K=K)['tests'], noise_scale=sc)
MIN = '\u2212'


def expected(fig, m):
    """the stored value of a mark, from the results themselves"""
    s, w = m['series'].split(), m['what']
    if fig == 'F5':
        if s[0] == 'arms':
            return pick(RES[s[2]]['T0'], friction_ps=float(s[1]))['a'][w]
        if s[0] == 'cell':
            return int(w.split()[0]) * pick(RES[s[2]]['T0'], friction_ps=float(s[1]))['step']
        if s[0] == 'hist':
            return None
        name = 'R-SG-' + {'0.85': '85', '0.40': '40'}[s[1]]                 # the first reads of 16 cells, by hand from the first row file
        q = pick(RES['first']['sets'], name=name)
        rows = J('model/first/rows/%s/test_n1_g01.json' % name)['rows']
        rot = np.exp(-1j * math.radians(q['theta_deg'])) / q['step']
        out = []
        for slot in (1, 2, 3):
            z = sum(complex(x['y_re'][1][slot], x['y_im'][1][slot]) for x in rows) * rot
            out.append([round(z.real, 5), round(z.imag, 5), sum(x['trit'][slot] != 0 for x in rows) // 2])
        return out
    if fig == 'F7':
        if s[0] == 'F':
            name, sc, K = s[1], int(s[3]), int(w[2:])
            k = 1.0 if name[:4] != 'R-OO' else 0.5
            if s[4] == 'design':
                return pick(pick(G2['sets'], name=name, noise_scale=float(sc))['per_K'], K=K)['F_parity' if k == 1.0 else 'F_plain']
            return k / test(s[4], name, K, sc)['rms_v_minus_c']
        name = {'held': 'R-SG-', 'swapped': 'S-SG-'}[s[2]] + {'0.85': '85', '0.40': '40'}[s[1]]
        return test(s[3], name, int(w[2:]), 1)['rms_v_minus_c'] / math.sqrt(int(w[2:]))
    if fig == 'F8':
        fr = s[1] if s[0] != 'all' else s[2]
        tag = {'0.85': '85', '0.40': '40'}[fr]
        if s[0] == 'scatter':
            case = {'none': 'no trim', 'two': 'trim, a shift of its own for each level set', 'one': 'trim, one shift (mean of the two)'}[s[2]]
            return pick(QE[fr]['unequal'], sd=float(w.split()[0]) / 100)['cases'][case]['row16_rms_along']
        if s[0] == 'codes16':
            q = pick(pick(RES[s[3]]['U']['counted'], name='U-' + tag)['per_K'], K=16)
            return (q['noise_free'] if s[2] == 'fixed' else q['tests'][0])['rms_v_minus_c']
        if s[0] == 'trim':
            return pick(RES[s[4]]['U']['trim'], friction_ps=float(fr), eps_P=int(w.split()[0]) / 100, zero=s[2])[{'d': 'd', 'w': 'w_left'}[s[3]]]
        if s[0] == 'inner':
            return pick(pick(RES[s[2]]['T0'], friction_ps=float(fr))['inner_only'], outer_level=float(w.split()[1]))['step_fraction']
        q = pick(G3['cases'], friction_ps=float(fr), tolerances=w.split(', ')[0], trim=w.split(', ')[1])
        return q[s[3]]['F_parity']
    if fig == 'F6' and s[0] == 'reads':
        q = pick(RES['first']['sets'], name='R-SG-85')
        rows = J('model/first/rows/R-SG-85/tune_%s_g04.json' % {'without': 'nf', 'noise': 'n1'}[s[1]])['rows']
        k = int(w.split()[1])
        z = sum(complex(x['y_re'][1][k], x['y_im'][1][k]) for x in rows if x['cell'] <= 4) * np.exp(-1j * math.radians(q['theta_deg'])) / q['step']
        return z.real
    if fig == 'F1' and s[0] == 'bracket':                       # from the traces, over the read period alone: the time at which the 1-THz part falls through zero
        Z = np.load(os.path.join(HERE, 'traces_F6.npz'))
        t = Z['t'] * float(Z['unit_ps']) - 9 * float(Z['slot_units']) * float(Z['unit_ps'])
        q = (t > float(Z['read_end']) * float(Z['unit_ps']) - 1.0 - 1e-6) & (t <= float(Z['read_end']) * float(Z['unit_ps']) + 1e-6)
        k = [str(x) for x in Z['names']].index({'high': 'P1_nf', 'low': 'P3_nf'}[s[1]])
        z = np.mean((Z['strip_right'][q, k] - Z['strip_left'][q, k]) * np.exp(2j * np.pi * t[q]))      # r exp(i p) for r cos(2 pi t - p)
        return 9.0 + (np.angle(z) / (2 * np.pi) + 0.25) % 1.0
    return None


for f in FIGS:
    print(f)
    M = json.load(open(os.path.join(WORK, f + '_marks.json'), encoding='utf-8'))['marks']
    n = n_src = 0
    worst_place = worst_value = 0.0
    for m in M:
        c, v = m['chart'], m['value']
        if m['axis'] == 'y' and c:
            u = (c['y0'] + c['h'] - m['y']) / c['h']
            a, b = c['yr']
            back = a * (b / a) ** u if c.get('ylog') else a + (b - a) * u
            worst_place = max(worst_place, abs(back - v) / (abs(v) if c.get('ylog') else (b - a)))
        elif m['axis'] == 'xy':
            worst_place = max(worst_place, abs((m['x'] - c['xc']) / c['sc'] - v[0]), abs((c['yc'] - m['y']) / c['sc'] - v[1]))
        elif m['axis'] == 'x' and c and f == 'F1':
            worst_place = max(worst_place, abs((m['x'] - c['x0']) / c['w'] * (c['xr'][1] - c['xr'][0]) + c['xr'][0] - v) / (c['xr'][1] - c['xr'][0]))
        elif m['axis'] == 'r':
            worst_place = max(worst_place, abs(math.hypot(m['x'] - c['xc'], m['y'] - c['yc']) / c['sc'] - abs(v)))
        n += 1
        e = expected(f, m)
        if e is not None:
            n_src += 1
            worst_value = max(worst_value, float(np.abs(np.array(e, float) - np.array(v, float)).max()))
    say(worst_place < 2e-5 and worst_value < (1.1e-5 if f != 'F1' else 1e-4), '%d marks: place in the picture against value, largest difference %.1e (of the value or of the axis); %d of them against the stored results, largest difference %.1e' % (n, worst_place, n_src, worst_value))

    L = json.load(open(os.path.join(WORK, f + '_layout.json'), encoding='utf-8'))
    say(not L['problems'] and L['min_size'] >= 50, 'layout: %d texts, smallest %g units, %d problems' % (L['n_texts'], L['min_size'], len(L['problems'])))
    T = L['boxes']
    if f == 'F1':                                               # the bracket in (a): its length in the picture against the angle between the stored outputs
        x = {m['series'].split()[1]: (m['x'] - m['chart']['x0']) / m['chart']['w'] * (m['chart']['xr'][1] - m['chart']['xr'][0]) for m in M}
        a = pick(RES['first']['T0'], friction_ps=0.85)['a']
        want = float(np.degrees(np.angle(complex(*a['PH']) / complex(*a['PL'])))) / 360
        say(abs(x['low'] - x['high'] - want) < 5e-4 and any(t[0] == '%.2f ps' % want for t in T), 'the bracket in (a) is %.4f ps long, the outputs of the two level sets are %.4f ps apart' % (x['low'] - x['high'], want))
    pairs = [t for t in T if re.search(r'\d ; ', t[0])]
    if f in ('F7', 'F8'):                                       # the tables of counts, cell by cell
        cells = [t for t in T if re.fullmatch(r'\d+ ; \d+', t[0])]
        rows = {}
        for t in cells:
            rows.setdefault(round((t[2] + t[4]) / 2 / 12), []).append(t)
        got = [[q[0] for q in sorted(rows[k], key=lambda q: q[1])] for k in sorted(rows)]
        if f == 'F7':
            cols = [(sc, K) for sc in (1, 2) for K in (1, 4, 16, 64)]
            want = [['%d ; %d' % tuple(test(c, nm, K, sc)['wrong_plain'] for c in ('first', 'second')) for sc, K in cols] for nm in ('R-SG-85', 'R-SG-40', 'R-OO-85', 'R-OO-40', 'S-SG-85', 'S-SG-40')]
            par = sum(test(c, nm, K, sc)['wrong_parity'] for c in ('first', 'second') for nm in ('R-SG-85', 'R-SG-40', 'S-SG-85', 'S-SG-40') for sc, K in cols)
            want.append(['0 ; 0'] * 8)
        else:
            u = lambda c, tag, K: pick(pick(RES[c]['U']['counted'], name='U-' + tag)['per_K'], K=K)['tests'][0]
            want = [['%d ; %d' % tuple(u(c, tag, K)['wrong_plain'] for c in ('first', 'second')) for K in (1, 2, 4, 8, 16, 32)] for tag in ('85', '40')]
            par = sum(u(c, tag, K)['wrong_parity'] for c in ('first', 'second') for tag in ('85', '40') for K in (1, 2, 4, 8, 16, 32))
            want.append(['0 ; 0'] * 6)
        say(got == want and par == 0, 'table of counts: %d rows of %d cells as in the result files; sum of the wrong reads with the parity rule %d' % (len(got), len(got[0]), par))
    if f == 'F5':
        want = []
        for fr, tag in (('0.85', '85'), ('0.40', '40')):
            a, b = (pick(RES[c]['T0'], friction_ps=float(fr)) for c in ('first', 'second'))
            want += ['one step: %.3f ; %.3f' % (a['step'], b['step']), 'its angle: %.1f ; %.1f\u00b0' % (a['theta_deg'], b['theta_deg'])]
            p, q = (test(c, 'R-SG-' + tag, 16, 1)['rms_v_minus_c'] for c in ('first', 'second'))
            want.append('spread %.3f ; %.3f steps;  F %.1f ; %.1f nearest count, %.1f ; %.1f parity rule;  wrong with either rule: 0 ; 0' % (p, q, .5 / p, .5 / q, 1 / p, 1 / q))
            for K in (1, 16, 64):
                p, q = (test(c, 'R-SG-' + tag, K, 1) for c in ('first', 'second'))
                want += ['%.3f ; %.3f' % (p['rms_v_minus_c'], q['rms_v_minus_c']), '%d ; %d of %s' % (p['wrong_plain'], q['wrong_plain'], format(p['reads'], ','))]
        got = [t[0].replace(MIN, '-') for t in pairs]
        say(sorted(got) == sorted(want), 'pairs of numbers of the two codes: %d texts written, %d expected from the result files, %d of the written ones not among them' % (len(got), len(want), sum(t not in want for t in got)))
    if f == 'F8':
        got = sorted(int(t[0]) for t in T if re.fullmatch(r'\d+', t[0]) and t[2] > 2680)      # the two lines under the charts (the axis ends above them)
        want = sorted(q['run'][k] for q in G3['cases'] for k in ('wrong_plain', 'wrong_parity'))
        say(got == want, 'numbers under (e): %d counts as in g_g3.json' % len(got))
    sc = os.path.join(WORK, f + '_scale.json')
    if os.path.isfile(sc) and f == 'F1':
        q = json.load(open(sc, encoding='utf-8'))
        say(q['largest_difference_nm'] < 0.01 and not q['overlaps'], 'lengths in the scene: %d, largest difference %s nm; overlaps inside a level: %d' % (q['lengths'], q['largest_difference_nm'], len(q['overlaps'])))

# the names to look for are asked from the computer when the check runs, so that they stand in no file, this one included
home = os.path.expanduser('~')
names = [os.path.basename(home)]
if os.path.normcase(HERE).startswith(os.path.normcase(home) + os.sep):
    names.append(os.path.relpath(HERE, home).split(os.sep)[0])
hits, files = [], [n for n in sorted(os.listdir(HERE)) if n.endswith(('.py', '.ps1', '.json', '.md'))]
for name in files:
    s = open(os.path.join(HERE, name), encoding='utf-8').read()
    for pat in [r'[A-Za-z]:[\\/]+[Uu]sers[\\/]'] + [re.escape(q) for q in names if len(q) > 2]:
        if re.search(pat, s, re.I):
            hits.append(name)
print('scripts and data')
say(not hits, 'paths and names of this computer: %d files looked at %s' % (len(files), hits or ''))
print('checks: %s' % ('all passed' if not bad else '%d WRONG' % len(bad)))
sys.exit(1 if bad else 0)
