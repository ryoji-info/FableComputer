# The tables printed in the driver's REPORT.md (sections 7 and 8) against the numbers: against my recount where the definition is the same,
# against result2_first.json where the driver uses a definition of its own (sizes, angle, wave; counts of sets with failed rows).
# A printed number passes if it equals the number rounded to the printed digits (one unit of the last digit is allowed for a tie in rounding: half a unit + 1e-9).
import os; import json, re
HERE = os.path.dirname(os.path.abspath(__file__)) + '\\'
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first') + '\\'
OUT = ('SUM', 'CARRY', 'OR')
me, dr = (json.load(open(p, encoding='utf-8')) for p in (HERE + 'recount_first.json', FIRST + 'result2_first.json'))
S = lambda x: {s['name']: s for s in x['sets'] + x['extra_sets_pressure_kept']}
M, D = S(me), S(dr)
L = open(FIRST + 'REPORT.md', encoding='utf-8').read().splitlines()
n_ok, bad, skipped = 0, [], []


def num(x):
    return [(float(a.replace(',', '')), len(a.split('.')[1]) if '.' in a else 0) for a in re.findall(r'-?\d+(?:,\d{3})*(?:\.\d+)?', x)]


def check(where, printed, want):
    global n_ok
    p = num(printed); want = [w for w in want]
    if len(p) != len(want):
        bad.append((where, printed, 'expected %d numbers: %s' % (len(want), want))); return
    for (v, k), w in zip(p, want):
        if w is not None and abs(v - w) <= 0.5 * 10 ** -k + 1e-9:
            n_ok += 1
        else:
            bad.append((where, printed, w))


def cells(l):
    return [c.strip() for c in l.strip().strip('|').split('|')]


o3 = lambda d: [d[o] for o in OUT]
name, table = None, None
tuning_seen, test_seen, more_seen = [], [], []
for l in L:
    if l.startswith('## '):
        name, table = None, None
    m = re.match(r'^(\w+) \((quarter|mirror).*tuning rows', l)
    if m:
        name, table = m.group(1), 'tune'; continue
    if l.startswith('test rows; axes'):
        table = 'test'; continue
    if l.startswith('extra: test rows at the other admissible clocks'):
        table = 'more'; continue
    if not l.startswith('|') or set(l) <= set('|- '):
        continue
    c = cells(l)
    if c[0] in ('clock', 'set'):
        continue
    if table == 'tune' and re.match(r'^0\.\d+', c[0]):
        ck = float(c[0].split()[0]); a = next(x for x in M[name]['clocks'] if abs(x['clock'] - ck) < 1e-9); b = next(x for x in D[name]['clocks'] if abs(x['clock'] - ck) < 1e-9)
        w = 'tuning %s %.3f ' % (name, ck); tuning_seen.append((name, ck))
        check(w + 'read end', c[1], [a['read_end']]); check(w + 'sizes (driver)', c[2], [b['size0'], b['size1']]); check(w + 'angle (driver)', c[3], [abs(b['angle_deg'])])
        check(w + 'wave (driver)', c[4], [b['wave_unequal']]); check(w + 'margins', c[5], o3(a['margin'])); check(w + 'F', c[6], o3(a['F'])); check(w + 'wrong', c[7], o3(a['wrong_tuning']))
        check(w + 'speed nf', c[8], [a['speed_noise_free']]); check(w + 'speed thermal', c[9], [a['speed_thermal']]); check(w + '40-fs mean', c[10], [a['speed_thermal_mean_40fs']])
        check(w + 'lowest density', c[11], [a['lowest_density']])
        if c[12].startswith('yes') != a['admissible'] or ('*' in c[0]) != (a['clock'] == M[name]['chosen_clock']):
            bad.append((w + 'admissible or chosen', c[12], a['admissible']))
        else:
            n_ok += 2
    if table == 'test' and c[0] in M:
        ns = float(c[2]); a = next(x for x in M[c[0]]['test'] if x['noise_scale'] == ns); b = next(x for x in D[c[0]]['test'] if x['noise_scale'] == ns); w = 'test %s n=%g ' % (c[0], ns); f = a['rows_failed']; test_seen.append((c[0], ns))
        q = b if f else a          # sets with failed rows: the driver's reading of them, which my reader reproduces (explain_differences.log)
        check(w + 'clock', c[1], [M[c[0]]['chosen_clock']]); check(w + 'slots', c[3], [q['slots']]); check(w + 'wrong', c[4], o3(q['wrong'])); check(w + 'lowest right', c[5], o3(q['lowest_right'])); check(w + 'F', c[6], o3(q['F']))
        check(w + 'F about the mean (driver)', c[7], o3(b['F_about_the_mean_of_the_noisy_rows'])); check(w + 'mean shift (driver)', c[8], o3(b['mean_shift']))
        if c[9] != '-':
            check(w + 'speed', c[9], [a['speed']]); check(w + '40-fs mean', c[10], [a['speed_mean_40fs']]); check(w + 'lowest density', c[11], [a['lowest_density_of_rows_that_did_not_fail']])
        check(w + 'failed rows, slots lost', c[12], [f, a['slots_without_a_read']] if f else [0])
        if c[13]:
            g = a['other_readings_of_failed_rows']['without_the_pairs_with_a_failed_row']; check(w + 'without failed pairs', c[13], [g['slots']] + o3(g['wrong']) + o3(g['F']))
    if table == 'more' and c[0] in M:
        ck, ns = float(c[1]), float(c[2])
        a = next((t for x in me['other_admissible_clocks'] if x['set'] == c[0] for q in x['clocks'] if abs(q['clock'] - ck) < 1e-9 for t in q['test'] if t['noise_scale'] == ns), None)
        more_seen.append((c[0], ck, ns))
        if a is None:
            skipped.append((c[0], ck, ns)); continue
        w = 'more %s %.3f n=%g ' % (c[0], ck, ns); f = a['rows_failed']
        if not f:
            check(w + 'slots', c[3], [a['slots']]); check(w + 'wrong', c[4], o3(a['wrong'])); check(w + 'F', c[5], o3(a['F']))
        else:
            r = a['other_readings_of_failed_rows']; k = r['stored_numbers_as_they_are_null_read_as_zero']
            check(w + 'slots', c[3], [k['slots']]); check(w + 'wrong, null read as 0', c[4], o3(k['wrong'])); check(w + 'F, null read as 0', c[5], o3(k['F']))
        check(w + 'failed rows, slots lost', c[8], [f, a['slots_without_a_read']]); check(w + 'speed', c[6], [a['speed']]); check(w + 'lowest density', c[7], [a['lowest_density_of_rows_that_did_not_fail']])
print('tuning lines %d (planned %d), test lines %d (planned %d), lines of the extra table %d' % (len(tuning_seen), sum(len(s['clocks']) for s in M.values()), len(test_seen), sum(len(s['test']) for s in M.values()), len(more_seen)))
print('printed numbers that agree: %d; that do not: %d; not compared: %d' % (n_ok, len(bad), len(skipped)))
for b in bad:
    print('   DIFFERS', b)
for s in skipped:
    print('   not compared', s)
