# Step 3: every number of the driver's result (result2_first.json) against mine (recount_first.json).
import os; import json, sys, math, collections
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first')
drv = json.load(open(FIRST + r'\result2_first.json', encoding='utf-8'))
me = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
O = ('SUM', 'CARRY', 'OR')
stat = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])      # name: compared, unequal, largest absolute difference, largest relative
diffs = []
used = set()                                                  # driver's fields that were compared


def cmp(where, name, d, m, kind='number'):
    s = stat[name]; s[0] += 1
    if d is None and m is None:
        return
    if (d is None) != (m is None):
        s[1] += 1; diffs.append((where, name, d, m)); return
    if kind == 'exact':
        if d != m:
            s[1] += 1; diffs.append((where, name, d, m))
        return
    a = abs(d - m); r = a / max(abs(d), abs(m)) if max(abs(d), abs(m)) > 0 else 0.0
    if name.startswith('axis'):
        a = abs((d - m + 180) % 360 - 180); r = a
    s[2] = max(s[2], a); s[3] = max(s[3], r)
    if r > 1e-9 and a > 1e-12:
        s[1] += 1; diffs.append((where, name, d, m))


def clocks(where, dq, mq):
    for k in ('clock', 'read_end', 'slots_tuning', 'rows_failed', 'admissible'):
        cmp(where, k, dq[k], mq[k], 'exact')
    for k in ('size0', 'size1', 'angle_deg', 'wave_unequal', 'speed_thermal', 'speed_noise_free', 'speed_thermal_mean_40fs', 'speed_noise_free_mean_40fs'):
        cmp(where, k, dq[k], mq[k])
    for n in O:
        cmp(where, 'margin', dq['margin'][n], mq['margin'][n]); cmp(where, 'F tuning', dq['F'][n], mq['F'][n])
        cmp(where, 'wrong tuning', dq['wrong_tuning'][n], mq['wrong_tuning'][n], 'exact')
        cmp(where, 'wrong noise free', dq['wrong_noise_free'][n], mq['wrong_noise_free'][n], 'exact')
        cmp(where, 'spread tuning', dq['more']['spread'][n], mq['spread'][n])
        cmp(where, 'lowest right tuning', dq['more']['lowest_right'][n], mq['lowest_right_tuning'][n])
    ax = dq['more']['axes']
    for a, n in zip('SCO', O):
        cmp(where, 'axis', ax['th_' + a], mq['axis_deg'][n]); cmp(where, 'threshold', ax['c_' + a], mq['threshold'][n]); cmp(where, 'margin (axes)', ax['m_' + a], mq['margin'][n])
    cmp(where, 'smaller F', dq['more']['min_F'], mq['smaller_F'])
    for d, m in zip(dq['more']['min_F_of_the_five_read_ends'], mq['smaller_F_by_read_end'].values()):
        cmp(where, 'smaller F of the five read ends', d, m)
    cmp(where, 'lowest density tuning', dq['more']['lowest_density'], mq['lowest_density'])
    cmp(where, 'admissible, largest speed with noise', dq['other_rules']['any_node_and_step']['admissible'], mq['admissible_by_largest_speed_with_noise_0.386'], 'exact')
    cmp(where, 'admissible, 40-fs mean', dq['other_rules']['mean_40fs']['admissible'], mq['admissible_by_40fs_mean_speed_0.386'], 'exact')


def tests(where, d, m):
    cmp(where, 'noise_scale', d['noise_scale'], m['noise_scale'], 'exact'); cmp(where, 'W_um of the scale', d['W_um'], m['W_um'])
    cmp(where, 'pairs', d['pairs'], m['pairs'], 'exact'); cmp(where, 'slots', d['slots'], m['slots_planned'], 'exact')
    cmp(where, 'rows failed test', d['rows_failed'], m['rows_failed'], 'exact')
    o = m.get('other_readings_of_failed_rows')
    x = o['stored_numbers_as_they_are_null_read_as_zero'] if o else m        # the driver's reading of failed rows, as ROWS.md says it
    for n in O:
        cmp(where, 'wrong test', d['wrong'][n], x['wrong'][n], 'exact')
        cmp(where, 'F test', d['F'][n], x['F'][n]); cmp(where, 'lowest right test', d['lowest_right'][n], x['lowest_right'][n])
        if not o:
            cmp(where, 'spread test', d['more']['spread'][n], m['spread'][n]); cmp(where, 'mean shift test', d['mean_shift'][n], m['mean_shift'][n])
    cmp(where, 'speed test', d['speed'], m['speed']); cmp(where, 'speed test 40-fs mean', d['speed_mean_40fs'], m['speed_mean_40fs'])
    cmp(where, 'lowest density test', d['more']['lowest_density'], m['lowest_density_of_rows_that_did_not_fail'])
    cmp(where, 'slots lost', d['more']['slots_lost'], m['slots_without_a_read'], 'exact')
    cmp(where, 'number of failed rows named', len(d['more']['failed']), len(m.get('failed_rows', [])), 'exact')
    for a, b in zip(sorted(d['more']['failed_at']), sorted(r['time'] for r in m.get('failed_rows', []))):
        cmp(where, 'time of a failure', a, b)
    g = d['more']['without_the_failed_pairs']; h = o['without_the_pairs_with_a_failed_row'] if o else None
    cmp(where, 'without failed pairs: there', g is not None and g.get('pairs', 0) > 0, h is not None, 'exact')
    if g and h:
        cmp(where, 'without failed pairs: pairs', g['pairs'], h['pairs'], 'exact'); cmp(where, 'without failed pairs: slots', g['slots'], h['slots'], 'exact')
        for n in O:
            cmp(where, 'without failed pairs: wrong', g['wrong'][n], h['wrong'][n], 'exact'); cmp(where, 'without failed pairs: F', g['F'][n], h['F'][n])
            cmp(where, 'without failed pairs: lowest right', g['lowest_right'][n], h['lowest_right'][n])


mine = {s['name']: s for s in me['sets'] + me['extra_sets_pressure_kept']}
chk = {(s['check'], s['name']): s for s in me['checks_cells_and_steps']}
oth = {(m['set'], c['clock']): c for m in me['other_admissible_clocks'] for c in m['clocks']}
seen = set()
for s in drv['sets'] + drv['extra_sets_pressure_kept']:
    n = s['name']; m = mine[n]; seen.add(n)
    for k in ('geometry', 'form'):
        cmp(n, k, s[k], m[k], 'exact')
    cmp(n, 'design', s['design'], m['design'], 'exact'); cmp(n, 'contact', s['contact'], m['contact'], 'exact')
    cmp(n, 'R_ohm_um', None if s['R_ohm_um'] is None else float(s['R_ohm_um']), m['R_ohm_um'], 'exact'); cmp(n, 'W_um', s['W_um'], m['W_um'], 'exact')
    cmp(n, 'number of clocks', len(s['clocks']), len(m['clocks']), 'exact')
    for d, q in zip(s['clocks'], m['clocks']):
        clocks('%s clock %.3f' % (n, d['clock']), d, q)
    cmp(n, 'chosen clock', s['chosen_clock'], m['chosen_clock'], 'exact'); cmp(n, 'chosen note', s['chosen_note'], m['chosen_note'], 'exact')
    for k, l in (('any_node_and_step', 'clock_by_the_first_rule_largest_speed_with_noise_0.386'), ('mean_40fs', 'clock_by_the_40fs_mean_speed_0.386')):
        r = s['clocks_other_rules'][k]
        cmp(n, 'clock by ' + k, None if 'none admissible' in r['note'] else r['clock'], m[l], 'exact')
    cmp(n, 'works', s['works'], m['works'], 'exact')
    cmp(n, 'number of test entries', len(s['test']), len(m['test']), 'exact')
    mt = {t['noise_scale']: t for t in m['test']}
    for t in s['test']:
        tests('%s test n=%g' % (n, t['noise_scale']), t, mt[t['noise_scale']])
    for k, c in s['checks_with_other_cells_and_steps'].items():
        x = chk.pop((k, n)); clocks('%s check %s' % (n, k), c['tuning'], x['clocks'][0]); tests('%s check %s test' % (n, k), c['test'], x['test'][0])
    for c in s['other_admissible_clocks']:
        x = oth.pop((n, c['clock'])); mt = {t['noise_scale']: t for t in x['test']}
        for t in c['test']:
            tests('%s other clock %.3f n=%g' % (n, c['clock'], t['noise_scale']), t, mt[t['noise_scale']])
print('driver:', drv['version'], drv['time'])
print('sets compared:', sorted(seen), '| mine not in the driver:', sorted(set(mine) - seen), '| checks of mine not in the driver:', sorted(chk), '| other clocks of mine not in the driver:', sorted(oth))
print()
print('%-44s %8s %8s %12s %12s' % ('field', 'compared', 'unequal', 'largest abs', 'largest rel'))
for k, v in stat.items():
    print('%-44s %8d %8d %12.2e %12.2e' % (k, *v))
print('all: compared %d, unequal %d' % (sum(v[0] for v in stat.values()), sum(v[1] for v in stat.values())))
print()
for d in diffs:
    print('DIFFERS', d)
