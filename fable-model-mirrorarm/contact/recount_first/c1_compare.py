# Step 3: every number of result_first.json (driver) against recount_first.json (my reading) and my details.
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2', 'result_first.json'), encoding='utf-8'))
M = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
X = json.load(open(os.path.join(HERE, 'recount_first_details.json'), encoding='utf-8'))
OUT = ('SUM', 'CARRY', 'OR')
n_exact = n_float = 0
diffs = []                                   # everything that is not equal (exact kind) or beyond 1e-9 relative (float kind)
big = collections.defaultdict(lambda: (0.0, 0.0, ''))      # field -> largest relative difference, absolute, place
per_set = collections.defaultdict(list)


def exact(where, field, a, b, setname):
    global n_exact
    n_exact += 1
    if a != b:
        diffs.append((setname, where, field, a, b))
        per_set[setname].append((where, field, a, b))


def flt(where, field, a, b, setname, unit=None):
    """a driver, b mine. unit: scale for the relative difference when the number can be near zero."""
    global n_float
    n_float += 1
    if a is None or b is None:
        if a is not b:
            diffs.append((setname, where, field, a, b))
            per_set[setname].append((where, field, a, b))
        return
    ab = abs(a - b)
    rel = ab / (unit if unit else max(abs(a), abs(b), 1e-300))
    if rel > big[field][0]:
        big[field] = (rel, ab, setname + ' ' + where)
    if rel > 1e-9:
        diffs.append((setname, where, field, a, b))
        per_set[setname].append((where, field, a, b))


key = lambda s: (s['design'], float(s['R']), float(s['law']), s['noise_rule'])
dset = {key(s): s for s in D['sets']}
mset = {key(s): s for s in M['sets']}
print('sets: driver %d, mine %d, same names %s' % (len(dset), len(mset), set(dset) == set(mset)))
same_order = [key(s) for s in D['sets']] == [key(s) for s in M['sets']]
print('same order', same_order)
for (k, m), x in zip(mset.items(), X['sets']):
    d = dset[k]
    nm = '%s %g law %g %s' % k
    flt('set', 'A_n', d['A_n'], m['A_n'], nm)
    flt('set', 'R_bit0', round(d['R_bit0'], 2), m['R_bit0'], nm)
    flt('set', 'R_bit1', round(d['R_bit1'], 2), m['R_bit1'], nm)
    exact('set', 'number of clocks', len(d['clocks']), len(m['clocks']), nm)
    exact('set', 'chosen_clock', d['chosen_clock'], m['chosen_clock'], nm)
    exact('set', 'chosen_note', d['chosen_note'], m['chosen_note'], nm)
    exact('set', 'works', d['works'], m['works'], nm)
    exact('set', 'noise scales of the test rows', [t['noise_scale'] for t in d['test']], [t['noise_scale'] for t in m['test']], nm)
    for a, b, dt in zip(d['clocks'], m['clocks'], x['clocks']):
        w = 'clock %.3f' % b['clock']
        exact(w, 'clock', a['clock'], b['clock'], nm)
        exact(w, 'read_end', a['read_end'], b['read_end'], nm)
        for f in ('size0', 'size1', 'wave_unequal', 'speed_thermal', 'speed_noise_free', 'slowest_wave'):
            flt(w, f, a[f], b[f], nm)
        flt(w, 'angle_deg', a['angle_deg'], b['angle_deg'], nm, unit=1.0)
        for o in OUT:
            flt(w, 'margin', a['margin'][o], b['margin'][o], nm)
            flt(w, 'F', a['F'][o], b['F'][o], nm)
            exact(w, 'wrong_tuning ' + o, a['wrong_tuning'][o], b['wrong_tuning'][o], nm)
            exact(w, 'wrong_noise_free ' + o, a['wrong_noise_free'][o], b['wrong_noise_free'][o], nm)
        for f in ('slots_tuning', 'rows_failed', 'admissible'):
            exact(w, f, a[f], b[f], nm)
        exact(w, 'why_not (given or not)', bool(a['why_not']), bool(b['why_not']), nm)
        # what the driver stores beside the common layout
        q = a['more']
        e = dt['ends'][dt['chosen_end']]
        fr = e['frozen']
        exact(w, 'index of the read end', q['j'], dt['chosen_end'], nm)
        unit = fr['SUM']['m']
        # an axis is a direction: compare modulo 360
        for o, s in (('SUM', 'S'), ('CARRY', 'C'), ('OR', 'O')):
            dd = (q['axes']['th_' + s] - fr[o]['theta'] + 180) % 360 - 180
            flt(w, 'axis (degrees)', dd, 0.0, nm, unit=1.0)
            flt(w, 'threshold (in units of the margin)', q['axes']['c_' + s], fr[o]['c'], nm, unit=fr[o]['m'])
            flt(w, 'margin again', q['axes']['m_' + s], fr[o]['m'], nm)
            flt(w, 'spread', q['spread'][o], e['level']['spread'][o], nm)
            flt(w, 'lowest right, tuning rows', q['lowest_right'][o], e['level']['lowest_right'][o], nm, unit=1.0)
        for t in range(5):
            flt(w, 'smaller F at each of the five read ends', q['min_F_of_the_five_read_ends'][t], dt['ends'][t]['minF'], nm, unit=1.0)
    for a, b, dt in zip(d['test'], m['test'], x['test']):
        w = 'test rows x%g' % b['noise_scale']
        flt(w, 'A_n of the test rows', a['A_n'], b['A_n'], nm)
        for f in ('pairs', 'slots', 'rows_failed'):
            exact(w, f, a[f], b[f], nm)
        for o in OUT:
            exact(w, 'wrong ' + o, a['wrong'][o], b['wrong'][o], nm)
            flt(w, 'lowest_right', a['lowest_right'][o], b['lowest_right'][o], nm, unit=1.0)
            flt(w, 'F of the test rows', a['F'][o], b['F'][o], nm)
            flt(w, 'spread of the test rows', a['more']['spread'][o], dt['spread'][o], nm)
        flt(w, 'speed of the test rows', a['speed'], b['speed'], nm)
print('numbers compared: %d that must be equal, %d others' % (n_exact, n_float))
print('differences: %d' % len(diffs))
for q in diffs:
    print('   ', q)
print('largest relative difference per kind of number (relative, absolute, where):')
for f, v in sorted(big.items(), key=lambda t: -t[1][0]):
    print('   %-45s %.1e  %.1e  %s' % ((f,) + v))
# the list of wrong slots
nw = nd = 0
for (k, m), x in zip(mset.items(), X['sets']):
    d = dset[k]
    for a, b in zip(d['test'], x['test']):
        L = a['more']['wrong_slots']
        nw += len(b['wrong_list'])
        if L:
            ex = L[0]
        if len(L) != len(b['wrong_list']):
            nd += 1
            print('list of wrong slots has another length', k, a['noise_scale'], len(L), len(b['wrong_list']))
print('wrong slots in my lists', nw, '; sets of test rows whose list has another length:', nd)
print('example of a wrong slot of the driver', ex)
json.dump(dict(n_exact=n_exact, n_float=n_float, differences=diffs, largest={k: v for k, v in big.items()}), open(os.path.join(HERE, 'c1_compare.json'), 'w', encoding='utf-8'), indent=1)
