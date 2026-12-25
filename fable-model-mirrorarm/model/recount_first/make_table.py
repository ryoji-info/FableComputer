# Builds the main table of REPORT.md from the two result files, so that no number of it is typed by hand,
# and says which cells of the table now standing in REPORT.md differ from it.
import os; import json, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)) + '\\'
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first') + '\\'
OUT = ('SUM', 'CARRY', 'OR')
me = json.load(open(HERE + 'recount_first.json', encoding='utf-8'))
dr = json.load(open(FIRST + 'result2_first.json', encoding='utf-8'))
sets = lambda x: {s['name']: s for s in x['sets'] + x['extra_sets_pressure_kept']}
M, D = sets(me), sets(dr)
w3 = lambda d: ' / '.join(str(d[o]) for o in OUT)
f2 = lambda d: ' / '.join('%.2f' % d[o] for o in OUT[:2])
rows = []
for n, s in M.items():
    t = D[n]
    assert s['chosen_clock'] == t['chosen_clock']
    q = next(x for x in s['clocks'] if x['clock'] == s['chosen_clock']); r = next(x for x in t['clocks'] if x['clock'] == t['chosen_clock'])
    T = {x['noise_scale']: x for x in s['test']}; U = {x['noise_scale']: x for x in t['test']}
    assert set(T) == set(U)
    for a, b in ((q['F'], r['F']), (T[1]['F'], U[1]['F'])):
        assert max(abs(a[o] - b[o]) for o in OUT) < 1e-9
    assert T[1]['wrong'] == U[1]['wrong'] and T[1]['slots'] == U[1]['slots'] == 1024 and q['read_end'] == r['read_end']
    if 0.5 in T:
        assert T[0.5]['wrong'] == U[0.5]['wrong'] and T[0.5]['slots'] == U[0.5]['slots'] == 1024
    same2 = T[2]['wrong'] == U[2]['wrong'] and T[2]['slots'] == U[2]['slots']
    rows.append([n, '%.3f, %.3f' % (s['chosen_clock'], q['read_end']), f2(q['F']), w3(T[1]['wrong']), f2(T[1]['F']),
                 '%s, %d of 128 rows failed' % (w3(U[2]['wrong']), U[2]['rows_failed']),
                 'the same' if same2 else '%s of %s' % (w3(T[2]['wrong']), format(T[2]['slots'], ',')),
                 w3(T[0.5]['wrong']) if 0.5 in T else 'not run'])
head = ['set', 'chosen clock, read end', 'F SUM / CARRY, tuning rows', 'thermal noise, wrong of 1,024', 'F SUM / CARRY, test rows', 'twice thermal, driver, of 1,024',
        'twice thermal, mine, only slots with a valid read', 'half thermal, wrong of 1,024']
print('| ' + ' | '.join(head) + ' |'); print('|' + '---|' * len(head))
for r in rows:
    print('| ' + ' | '.join(r) + ' |')
# the table that stands in REPORT.md: compare the numbers cell by cell
if len(sys.argv) > 1:
    num = lambda x: re.findall(r'\d+(?:\.\d+)?', x.replace(',', '').replace('of 1024', ''))
    txt = open(HERE + sys.argv[1], encoding='utf-8').read().split('## 2.')[0]; bad = 0
    for l in txt.splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        k = c[0].split(' ')[0]
        if k in M and len(c) >= 8:
            r = next(x for x in rows if x[0] == k)
            for j in (1, 2, 3, 4, 6, 7):
                if num(c[j]) != num(r[j]):
                    bad += 1; print('DIFFERS in %s, set %s, column "%s": the report has "%s", the files give "%s"' % (sys.argv[1], k, head[j], c[j], r[j]))
            a, b = num(c[5]), num(r[5])
            if a[:3] != b[:3]:
                bad += 1; print('DIFFERS in %s, set %s, column "%s": the report has "%s", the files give "%s"' % (sys.argv[1], k, head[5], c[5], r[5]))
    print('cells of %s that differ from the files: %d' % (sys.argv[1], bad))
