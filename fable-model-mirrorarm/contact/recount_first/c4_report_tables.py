# Step 3, last part: every number printed in the tables of the driver's REPORT.md (table 0, tuning tables of section 3, both
# tables of section 6, factor table of section 6, table of section 7) against my own numbers.
# Mine come from recount_first.json, recount_first_details.json and, for the expected counts, the factor and the stored pairs
# alone, from the row files with my own functions (reader.py).  Nothing of the driver's code is used.
import json, math, os, re
import numpy as np
import reader as R
from m1_recount import load_rows, group, key_of, as_pairs, all_rows, HERE

F2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2')
OUT = ('SUM', 'CARRY', 'OR')
mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
deta = json.load(open(os.path.join(HERE, 'recount_first_details.json'), encoding='utf-8'))
NS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common', 'noise_sizes.json'), encoding='utf-8'))['sets']
rows, tr = load_rows()
G = group(rows)
text = open(os.path.join(F2, 'REPORT.md'), encoding='utf-8').read().split('\n')
log = []


def say(s=''):
    log.append(s)
    print(s)


def head(n):
    a = [i for i, l in enumerate(text) if l.startswith('## %d. ' % n)][0]
    b = [i for i, l in enumerate(text) if l.startswith('## ') and i > a]
    return text[a:(b[0] if b else len(text))]


def cells(l):
    return [c.strip() for c in l.strip().strip('|').split('|')]


def contact_name(s):
    """the names that the report gives to a contact"""
    r = 'none' if s['R'] == 0 else '%g' % s['R']
    return r + (', law %g' % s['law'] if s['law'] else '')


num = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?')
cnt = dict(compared=0, bad=0, tie=0)


def one(what, printed, value):
    """printed: text of one number; value: my unrounded number.  Equal if my number, rounded to the printed digits, gives the text"""
    cnt['compared'] += 1
    p = printed.strip()
    if value is None:
        cnt['bad'] += 1
        say('   DIFFERS %s: printed %s, mine none' % (what, p))
        return
    if 'e' in p:                                # one significant digit
        x = float(p)
        ok = (x == 0 and value < 1e-15) or (x > 0 and '%.0e' % value == p)
        if not ok and x > 0 and abs(value - x) <= 0.51 * 10 ** math.floor(math.log10(x)):
            ok = True
            cnt['tie'] += 1
    else:
        d = len(p.split('.')[1]) if '.' in p else 0
        ok = ('%.*f' % (d, value)) == p.lstrip('+') or float('%.*f' % (d, value)) == float(p)
        if not ok and abs(value - float(p)) <= 0.5 * 10 ** (-d) * (1 + 1e-6):
            ok = True
            cnt['tie'] += 1
    if not ok:
        cnt['bad'] += 1
        say('   DIFFERS %s: printed %s, mine %r' % (what, p, value))


def many(what, printed, values):
    p = num.findall(printed)
    if len(p) != len(values):
        cnt['bad'] += 1
        say('   DIFFERS %s: printed "%s" has %d numbers, mine %d' % (what, printed, len(p), len(values)))
        return
    for a, b in zip(p, values):
        one(what, a, b)


def word(what, printed, value):
    cnt['compared'] += 1
    if printed.strip() != value:
        cnt['bad'] += 1
        say('   DIFFERS %s: printed "%s", mine "%s"' % (what, printed.strip(), value))


def section(title, f):
    a = dict(cnt)
    n = f()
    say('%s: %s lines, %d numbers or words compared, %d differ, %d equal only as a tie of the rounding' % (
        title, n, cnt['compared'] - a['compared'], cnt['bad'] - a['bad'], cnt['tie'] - a['tie']))


def chosen(s):
    return [c for c in s['clocks'] if c['clock'] == s['chosen_clock']][0]


share0 = {s['design']: [c['wave_unequal'] for c in s['clocks'] if c['clock'] == {'N': 0.14, 'D': 0.06}[s['design']]][0] for s in mine['sets'] if s['R'] == 0}


# ---------------------------------------------------------------- table 0
def table0():
    L = [cells(l) for l in head(0) if re.match(r'\| [ND] \|', l)]
    for l, s in zip(L, mine['sets']):
        c = chosen(s)
        w = 'table 0, %s %s %s' % (s['design'], contact_name(s), s['noise_rule'])
        word(w + ' design', l[0], s['design'])
        assert l[1].startswith(contact_name(s)), (l[1], contact_name(s))
        if s['law']:
            many(w + ' contact per bit', l[1].split('(')[1], [s['R_bit0'], s['R_bit1']])
        word(w + ' rule', l[2].split(',')[0], s['noise_rule'])
        one(w + ' size', l[2].split(',')[1], s['A_n'])
        one(w + ' clock', num.findall(l[3])[0], s['chosen_clock'])
        note = 'at the end of the list' if 'at the end of the list' in l[3] else ''
        word(w + ' note', note, s['chosen_note'])
        one(w + ' wave', l[4], c['wave_unequal'])
        one(w + ' share', l[5].replace(' %', ''), 100 * c['wave_unequal'] / share0[s['design']])
        one(w + ' smaller F', l[6], min(c['F']['SUM'], c['F']['CARRY']))
        one(w + ' speed', l[7], c['speed_thermal'])
        T = {t['noise_scale']: t for t in s['test']}
        for q, sc in ((8, 1), (9, 2), (10, 0.5), (11, 0.25)):
            if sc in T:
                many(w + ' counts x%g' % sc, l[q], [T[sc]['wrong'][o] for o in OUT] + [T[sc]['slots']])
            else:
                word(w + ' counts x%g' % sc, l[q], 'not run' if sc >= 1 else '')
        word(w + ' works', l[12], {True: 'yes', False: 'NO', None: 'not tested'}[s['works']])
    return len(L)


# ---------------------------------------------------------------- tuning tables of section 3
def tuning():
    H = head(3)
    at = [i for i, l in enumerate(H) if l.startswith('**Design ')]
    n = 0
    assert len(at) == len(mine['sets'])
    for i, s, d in zip(at, mine['sets'], deta['sets']):
        m = re.match(r'\*\*Design (\w), contact (.*?)(?: ohm um)?, noise rule (\w) \(A_n = ([\d.]+)\)\.\*\* Chosen: ([\d.]+)(.*)\.$', H[i])
        w = 'section 3, %s %s %s' % (s['design'], contact_name(s), s['noise_rule'])
        word(w, m.group(1), s['design'])
        assert m.group(2).startswith(contact_name(s)), H[i]
        word(w, m.group(3), s['noise_rule'])
        one(w + ' size', m.group(4), s['A_n'])
        one(w + ' chosen', m.group(5), s['chosen_clock'])
        L = []
        for l in H[i + 1:]:
            if re.match(r'\| 0\.\d', l):
                L.append(cells(l))
            elif L:
                break
        assert len(L) == len(s['clocks'])
        for l, c, dc in zip(L, s['clocks'], d['clocks']):
            n += 1
            v = w + ' clock %.3f' % c['clock']
            one(v, l[0].replace('*', ''), c['clock'])
            word(v + ' star', '*' if '*' in l[0] else '', '*' if c['clock'] == s['chosen_clock'] else '')
            one(v + ' end', l[1], c['read_end'])
            many(v + ' sizes', l[2], [c['size0'], c['size1']])
            one(v + ' angle', l[3], c['angle_deg'])
            many(v + ' wave', l[4], [c['wave_unequal'], 100 * c['wave_unequal'] / share0[s['design']]])
            many(v + ' margins', l[5], [c['margin'][o] for o in OUT])
            many(v + ' F', l[6], [c['F'][o] for o in OUT])
            many(v + ' wrong', l[7], [c['wrong_tuning'][o] for o in OUT])
            e = dc['ends'][dc['chosen_end']]
            many(v + ' lowest right', l[8], [e['level']['lowest_right'][o] for o in OUT])
            many(v + ' speeds', l[9], [c['speed_thermal'], c['speed_noise_free']])
            one(v + ' slowest wave', l[10], c['slowest_wave'])
            word(v + ' admissible', l[11].split(':')[0], 'yes' if c['admissible'] else 'no')
            if not c['admissible']:
                many(v + ' reason', l[11].split(':')[1], [c['speed_thermal'], R.SPEED_LIMIT])
    return n


# ---------------------------------------------------------------- section 6
def rms_quadrature(x, o=None):
    return math.sqrt(float(np.mean(np.abs(x) ** 2)) / 2)


def set_of(l):
    """the set of a line that begins with design | contact"""
    for s, d in zip(mine['sets'], deta['sets']):
        nm = contact_name(s) if l[1] != '0' else ('0' if s['R'] == 0 else contact_name(s))
        if s['design'] == l[0] and s['noise_rule'] == 'B' and l[1].split(' (')[0] == nm:
            return s, d
    raise KeyError(l[:3])


def parts(s, d, kind, scale):
    k = key_of(s['design'], s['R'], s['law'], s['noise_rule'])
    c = round(s['chosen_clock'], 6)
    nf = as_pairs(G[(k, c, 'tune', 0.0)])[0]
    D = G[(k, c, kind, float(scale))]
    dc = [x for x in d['clocks'] if x['clock'] == s['chosen_clock']][0]
    return nf, D, dc['chosen_end'], dc['ends'][dc['chosen_end']]['frozen']


def factor(s, d, scale):
    kind = 'test' if scale >= 1 else 'quarter'
    nf, D, t, fr = parts(s, d, kind, scale)
    dev = {0: [], 1: []}
    for p in D:
        for a, arm in enumerate('AB'):
            r = D[p][arm]
            b = np.array(r['bits'])[1:]
            z = (r['Z'][t] - nf[a][t])[1:]
            for bit in (0, 1):
                dev[bit].append(z[b == bit])
    q = {bit: rms_quadrature(np.concatenate(dev[bit])) for bit in dev}
    n = 2 * sum(len(np.concatenate(dev[b])) for b in dev)
    name = '%g' % s['R'] + (' law %.2f' % s['law'] if s['law'] else '')
    A = scale * s['A_n']
    k = NS[name]
    both = math.sqrt(0.5 * (q[0] ** 2 + q[1] ** 2))
    return both / (A * k['k_lin']), q[0] / (A * k['k_bit0']), q[1] / (A * k['k_bit1']), 1 / math.sqrt(2 * n)


def cdf(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def expected(s, d, scale, blow=1.0):
    """normally distributed noise of the spread of the test rows: expected number of wrong outputs in all counted slots"""
    kind = 'test' if scale >= 1 else 'quarter'
    nf, D, t, fr = parts(s, d, kind, scale)
    lv = R.read_level(as_pairs(D), nf, fr, t)
    v = R.project(nf[0][t], nf[1][t], fr)
    _, _, un, both, some = R.truth(nf[2], nf[3])
    res = []
    for o, want in (('SUM', un), ('CARRY', both), ('OR', some)):
        sp = lv['spread'][o] * blow
        c = fr[o]['c']
        tot = 0.0
        for x, w in zip(v[o], want):
            if o == 'SUM':                     # |v| > c is read as one
                inside = cdf((c - x) / sp) - cdf((-c - x) / sp)
                above = cdf((x - c) / sp) + cdf((-c - x) / sp)
            else:
                inside = cdf((c - x) / sp)
                above = cdf((x - c) / sp)
            tot += inside if w else above
        res.append(tot * len(D))
    return res


def section6():
    H = head(6)
    n = 0
    stage = None
    for l in H:
        if l.startswith('| design |'):
            stage = ('counts' if 'share of wrong SUM' in l and 'pairs' in l else 'expected' if 'expected from the spread' in l
                     else 'factor' if 'bit 0' in l else 'full' if 'full thermal noise' in l else None)
            assert stage, l
            continue
        if not re.match(r'\| [ND] \|', l):
            continue
        c = cells(l)
        s, d = set_of(c)
        n += 1
        w = 'section 6 (%s), %s %s' % (stage, s['design'], contact_name(s))
        T = {float(t['noise_scale']): t for t in s['test']}
        if stage == 'counts':
            sc = float(c[4].split(' x')[0])
            t = T[sc]
            w += ' x%g' % sc
            word(w, c[2], 'B')
            one(w + ' clock', c[3], s['chosen_clock'])
            many(w + ' size', c[4].split('(')[1], [t['A_n']])
            one(w + ' pairs', c[5], t['pairs'])
            one(w + ' slots', c[6], t['slots'])
            many(w + ' wrong', c[7], [t['wrong'][o] for o in OUT])
            one(w + ' share', c[8].replace(' %', ''), 100.0 * t['wrong']['SUM'] / t['slots'])
            many(w + ' lowest right', c[9], [t['lowest_right'][o] for o in OUT])
            many(w + ' F', c[10], [t['F'][o] for o in OUT])
            one(w + ' speed', c[11], t['speed'])
            one(w + ' failed', c[12], t['rows_failed'])
            one(w + ' factor', c[13], factor(s, d, sc)[0])
        elif stage == 'expected':
            sc = float(c[3].split(' x')[0])
            t = T[sc]
            w += ' x%g' % sc
            one(w + ' clock', c[2], s['chosen_clock'])
            one(w + ' slots', c[4], t['slots'])
            many(w + ' counted', c[5], [t['wrong'][o] for o in OUT])
            e = expected(s, d, sc)
            many(w + ' expected', c[6], e)
            x = float(c[7])
            cnt['compared'] += 1
            if not (abs(e[0] / t['slots'] - x) <= 0.051 * 10 ** math.floor(math.log10(x)) or (x < 1e-15 and e[0] < 1e-12)):
                cnt['bad'] += 1
                say('   DIFFERS %s share: printed %s, mine %.3e' % (w, c[7], e[0] / t['slots']))
            EX.append((t, e))
        elif stage == 'factor':
            sc = float(c[4].split(' x')[0])
            w += ' x%g' % sc
            f = factor(s, d, sc)
            many(w + ' factor', ' '.join(c[5:8]), f[:3])
            one(w + ' chance', c[8].replace(' %', ''), 100 * f[3])
            one(w + ' speed', c[9], T[sc]['speed'])
        elif stage == 'full':
            t = T[1.0]
            f = factor(s, d, 1.0)[0]
            one(w + ' factor', c[3], f)
            many(w + ' F', c[4], [t['F'][o] for o in OUT])
            many(w + ' F with the full noise', c[5], [t['F'][o] * f for o in OUT])
            many(w + ' expected as run', c[6], expected(s, d, 1.0))
            many(w + ' expected with the full noise', c[7], expected(s, d, 1.0, 1 / f))
    return n


EX = []


# ---------------------------------------------------------------- section 7: stored pairs alone
def section7():
    n = 0
    for l in head(7):
        m = re.match(r'\| ([ND]), (0\.\d+) \| (\d) x \|', l)
        if not m:
            continue
        n += 1
        c = cells(l)
        s, d = [(s, d) for s, d in zip(mine['sets'], deta['sets']) if s['design'] == m.group(1) and s['R'] == 0][0]
        sc = float(m.group(3))
        nf, D, t, fr = parts(s, d, 'test', sc)
        stored = {p: D[p] for p in D if all('src' in D[p][a] for a in 'AB')}
        w = 'section 7, %s x%g' % (m.group(1), sc)
        for col, DD in ((4, stored), (5, D)):
            lv = R.read_level(as_pairs(DD), nf, fr, t)
            sp = max(r['umax'] for r in all_rows(DD))
            many(w + (' stored pairs' if col == 4 else ' all pairs'), c[col],
                 [lv['wrong'][o] for o in OUT] + [lv['slots']] + [lv['F'][o] for o in OUT] + [sp])
        say('     %s: stored pairs %d (numbers %d to %d) of %d: my reading %s' % (w, len(stored), min(stored), max(stored), len(D), c[4]))
    return n


section('table 0', table0)
section('tuning tables of section 3', tuning)
section('four tables of section 6', section6)
section('section 7, columns "here"', section7)
x2 = [(t['wrong'][o] - y) ** 2 / y for t, e in EX for o, y in zip(OUT, e) if y >= 5]
say('expected counts of at least 5: %d numbers, mean of (counted - expected)^2 / expected %.2f (the report says 36 numbers, 0.78)' % (len(x2), sum(x2) / len(x2)))
W = {(s['design'], s['R'], s['law'], c['clock']): c['wave_unequal'] for s in mine['sets'] if s['noise_rule'] == 'B' for c in s['clocks']}
say('wave of D over wave of N at the same clock: 57.2 at 0.260 %.3f, 65 law 0.5 at 0.260 %.3f, 150 at 0.320 %.3f (the report says 1.32, 0.97, 1.06)' % (
    W[('D', 57.2, 0.0, 0.26)] / W[('N', 57.2, 0.0, 0.26)], W[('D', 65, 0.5, 0.26)] / W[('N', 65, 0.5, 0.26)], W[('D', 150, 0.0, 0.32)] / W[('N', 150, 0.0, 0.32)]))
lead = []
for s in mine['sets']:
    a = sorted((min(c['F']['SUM'], c['F']['CARRY']) for c in s['clocks'] if c['admissible']), reverse=True)
    if len(a) > 1:
        lead.append((a[0] / a[1] - 1, '%s %s %s: %.3f against %.3f' % (s['design'], contact_name(s), s['noise_rule'], a[0], a[1])))
lead.sort()
say('lead of the chosen clock over the next admissible one, smallest first: ' + '; '.join('%.1f %% (%s)' % (100 * a, b) for a, b in lead[:4]))
e2 = []
for s, d in zip(mine['sets'], deta['sets']):
    for c, dc in zip(s['clocks'], d['clocks']):
        m = sorted((e['minF'] for e in dc['ends']), reverse=True)
        e2.append((m[0] / m[1] - 1, '%s %s %s clock %.3f' % (s['design'], contact_name(s), s['noise_rule'], c['clock'])))
e2.sort()
say('lead of the read end over the second best one, smallest first: ' + '; '.join('%.2f %% (%s)' % (100 * a, b) for a, b in e2[:4]))
near = []
for s, d in zip(mine['sets'], deta['sets']):
    for t in d['test']:
        for o in OUT:
            near.append((t['nearest_to_threshold'][o], '%s %s x%g %s' % (s['design'], contact_name(s), t['noise_scale'], o)))
near.sort()
say('decisions of the test rows nearest to a threshold, in units of the margin: ' + '; '.join('%.1e (%s)' % x for x in near[:4]))
say('ALL: %d compared, %d differ' % (cnt['compared'], cnt['bad']))
open(os.path.join(HERE, 'c4_report_tables.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
