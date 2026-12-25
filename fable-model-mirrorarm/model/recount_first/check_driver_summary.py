# Section 1 of the driver's REPORT.md (its summary tables) against my recount; wave and counts at twice thermal noise: against result2_first.json, whose definitions are the driver's.
import os; import json, re
HERE = os.path.dirname(os.path.abspath(__file__)) + '\\'; FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first') + '\\'
me, dr = (json.load(open(p, encoding='utf-8')) for p in (HERE + 'recount_first.json', FIRST + 'result2_first.json'))
S = lambda x: {s['name']: s for s in x['sets'] + x['extra_sets_pressure_kept']}
M, D = S(me), S(dr); CH = me['checks_cells_and_steps']; kinds = sorted({str(c.get('kind', c.get('check'))) for c in CH}); print('kinds of check rows in my file:', kinds, '| keys', [k for k in CH[0] if k not in ('clocks', 'test')])
low = lambda d: min(d['SUM'], d['CARRY']); w3 = lambda d: [d['SUM'], d['CARRY'], d['OR']]
num = lambda x: [(float(a), len(a.split('.')[1]) if '.' in a else 0) for a in re.findall(r'\d+(?:\.\d+)?', x)]
ok, bad = 0, []
def check(w, text, want):
    global ok
    p = num(text)
    if len(p) != len(want): bad.append((w, text, want)); return
    for (v, k), x in zip(p, want):
        if x is not None and abs(v - x) <= 0.5 * 10 ** -k + 1e-9: ok += 1
        else: bad.append((w, text, x))
def of_check(kind, n):
    c = [c for c in CH if str(c.get('kind', c.get('check'))) == kind and c['name'] == n]
    return c[0]['test'][0] if c else None
seen = []; sec = open(FIRST + 'REPORT.md', encoding='utf-8').read().split('## 1. All sets')[1].split('## 2.')[0]
for l in sec.splitlines():
    c = [x.strip() for x in l.strip().strip('|').split('|')]
    if c[0] not in M: continue
    n = c[0]; seen.append(n); s = M[n]; q = next(x for x in s['clocks'] if x['clock'] == s['chosen_clock']); r = next(x for x in D[n]['clocks'] if x['clock'] == s['chosen_clock']); T = {t['noise_scale']: t for t in s['test']}; U = {t['noise_scale']: t for t in D[n]['test']}
    check(n + ' clock', c[4], [s['chosen_clock']]); check(n + ' wave (driver)', c[5], [r['wave_unequal']]); check(n + ' smaller F', c[6], [low(q['F']), low(T[1]['F'])])
    a, b = of_check('same', n), of_check('fine', n); t = c[7].split('/')
    check(n + ' F same noise', t[0], [low(a['F'])])
    if b is None: ok += t[1].strip() == '-'
    else:
        f = b['rows_failed']; F = low(b['other_readings_of_failed_rows']['stored_numbers_as_they_are_null_read_as_zero']['F']) if f else low(b['F']); check(n + ' F own noise', t[1], [F, f] if f else [F])
    check(n + ' speeds', c[8], [q['speed_noise_free'], T[1]['speed'], T[1]['speed_mean_40fs']]); check(n + ' wrong scale 1', c[9], w3(T[1]['wrong']))
    f = T[2]['rows_failed']; check(n + ' scale 2', c[10], [128] if n == 'MC1' else w3(U[2]['wrong']) + ([f] if f else []))
    if 0.5 in T: check(n + ' scale 0.5', c[11], w3(T[0.5]['wrong']))
    else: ok += c[11] == '-'
    if c[12].lower().startswith('yes') != (T[1]['wrong'] == {'SUM': 0, 'CARRY': 0, 'OR': 0}): bad.append((n, 'works', c[12]))
    else: ok += 1
print('sets seen', seen); print('numbers of the summary that agree %d, that do not %d' % (ok, len(bad)))
for b in bad: print('   DIFFERS', b)