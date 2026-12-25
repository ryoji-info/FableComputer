# Step 4: the rows themselves against the plan. Reads the row files only (and plan_values.json, design_choice.json); own expectations, typed from the plan.
import json, os, glob, math, hashlib, re
import numpy as np
import my_reader as R

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first')
ROWS = os.path.join(F, 'rows2')
PV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common', 'plan_values.json'), encoding='utf-8'))
DC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mirror', 'design_choice.json'), encoding='utf-8'))
ME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
bad = []


def need(ok, what):
    if not ok:
        bad.append(what)
    return ok


# what each set must be, from the plan
S, GAP = PV['model']['lengths_nm']['S'], PV['model']['lengths_nm']['gap']
b0, b1 = PV['bit_levels']['bit0'], PV['bit_levels']['bit1']
want = {}
for s in PV['sets_with_noise']:
    q = s['geometry'] == 'quarter'
    c = None if q else PV['contact_mirror']['variants'][s['contact']]
    want[s['name']] = dict(geometry=s['geometry'], lengths=[S, GAP, S], clocks=s['clocks'], form=s['form'], R=float(s['R_ohm_um']) if q else 0.0, end='density',
                           gc=0.0 if q else c['g_c'], lc=0.0 if q else c['l_c_nm'], fast={'T': 1.0} if q else {'TL': -1.0, 'TR': 1.0},
                           lv0={'S1': b0} if q else {'Si': b0}, lv1={'S1': b1} if q else {'Si': b1})
for n in ('QB0', 'QB150', 'QV150'):
    want[n + 'p'] = dict(want[n], end='pressure')
for d in DC['designs']:
    want[d['name']] = dict(geometry='mirror', lengths=[d['lengths_nm'][k] for k in ('inner_S', 'gap', 'outer_S')], clocks=d['clocks'], form=d['clock']['form'], R=0.0, end='density',
                           gc=d['contact']['g_c'], lc=d['contact']['l_c_nm'], fast=d['clock']['electrodes'], lv0=d['levels']['bit0'], lv1=d['levels']['bit1'])
chosen = {s['name']: s['chosen_clock'] for s in ME['sets'] + ME['extra_sets_pressure_kept']}
wrong1 = {s['name']: max(s['test'][0]['wrong'].values()) for s in ME['sets'] + ME['extra_sets_pressure_kept']}


def same_levels(x, y):
    """equal levels, a gate that is not named stands at 0"""
    ks = set(x) | set(y)
    return all(abs(x.get(k, 0.0) - y.get(k, 0.0)) < 1e-12 for k in ks)


files = sorted(glob.glob(os.path.join(ROWS, '*.json')))
info, seeds, table = {}, {}, []
for p in files:
    name = os.path.basename(p)[:-5]; kind, st = name.split('_', 1)
    d = json.load(open(p, encoding='utf-8')); J = d['job']; rows = J['rows']; w = want[st]
    main = kind in ('tune', 'test', 'half', 'more')
    lab = name + ': '
    # job
    need(J['geometry'] == w['geometry'], lab + 'geometry'); need(np.allclose(J['lengths_nm'], w['lengths'], atol=1e-9), lab + 'lengths %s' % J['lengths_nm'])
    need(J['slots'] == PV['rows']['slots'] and abs(J['slot'] - PV['model']['slot']) < 1e-12, lab + 'slots'); need(J['read_ends'] == PV['model']['read_ends'], lab + 'read ends')
    length = sum(w['lengths']) / PV['model']['length_unit_nm'] * (2 if w['geometry'] == 'mirror' else 1)
    need(abs(J['cells'] * J['dx'] / length - 1) < 1e-9, lab + 'dx x cells is not the length: %.6f against %.6f' % (J['cells'] * J['dx'], length))
    need(abs(J['dt'] * J['steps_per_half_period'] * 2 * PV['model']['f0'] - 1) < 1e-9, lab + 'dt')
    need(d.get('Zre') is not None and len(d['Zre']) == len(rows) == len(d['umax']) == len(d['dead']), lab + 'number of phasor rows')
    # rows
    cnt = {}
    for r in rows:
        k = (r['kind'], r['clock'], r['noise_scale'], r['arm']); cnt.setdefault(k, []).append(r['pair'])
        c = r['clock']
        need(r['set'] == st, lab + 'set name in a row'); need(r['form'] == w['form'], lab + 'form'); need(r['R'] == w['R'], lab + 'R'); need(r['end'] == w['end'], lab + 'source end')
        need(abs(r['gc'] - w['gc']) < 1e-12 and abs(r['lc'] - w['lc']) < 1e-12, lab + 'contact')
        need(set(r['fast']) == set(w['fast']) and all(abs(r['fast'][e] - c * w['fast'][e]) < 1e-12 for e in w['fast']), lab + 'clock electrodes %s' % r['fast'])
        need(same_levels(r['lv0'], w['lv0']) and same_levels(r['lv1'], w['lv1']), lab + 'levels %s %s' % (r['lv0'], r['lv1']))
        need(r['bits'] == list(R.A_BITS if r['arm'] == 'A' else R.B_BITS), lab + 'bits')
        need(r['W_um'] == 0.686 and r['noise'] == r['noise_scale'], lab + 'W or noise')
        need(r['noise_scale'] == 0 or abs(r['W_um_equivalent'] - 0.686 / r['noise_scale'] ** 2) < 1e-12, lab + 'equivalent W')
        if r['noise_scale'] > 0:
            seeds.setdefault(r['seed'], []).append((name, r['kind'], c, r['noise_scale'], r['arm'], r['pair']))
    # numbers of rows
    if kind == 'tune':
        exp = {('tune', c, n, a): list(range(1 if n == 0 else PV['rows']['tuning_pairs_with_noise'])) for c in w['clocks'] for n in (0, 1) for a in 'AB'}
    elif kind == 'test':
        exp = {('test', chosen[st], n, a): list(range(PV['rows']['test_pairs'][str(n)])) for n in (1, 2) for a in 'AB'}
    elif kind == 'half':
        exp = {('half', chosen[st], 0.5, a): list(range(PV['rows']['step_4b_pairs']['0.5'])) for a in 'AB'}
    elif kind == 'more':
        adm = [q['clock'] for s in ME['sets'] if s['name'] == st for q in s['clocks'] if q['admissible'] and q['clock'] != chosen[st]]
        kk = rows[0]['kind']; exp = {(kk, c, n, a): list(range(64)) for c in adm for n in (1, 2) for a in 'AB'}
    else:
        exp = {('tune', chosen[st], 0, a): [0] for a in 'AB'}; exp.update({('tune', chosen[st], 1, a): list(range(8)) for a in 'AB'}); exp.update({('test', chosen[st], 1, a): list(range(64)) for a in 'AB'})
    got = {k: sorted(v) for k, v in cnt.items()}
    need(got == exp, lab + 'rows differ from the plan: %s' % sorted(set(got) ^ set(exp)))
    info[name] = dict(time=d.get('time'), seconds=d.get('seconds'), cells=J['cells'], npp=J['steps_per_half_period'], hold=J['hold_steps'], nth=J['random_numbers_every_nth_node'],
                      clear=J['no_random_stress_nm_from_source'], dead=int(np.sum(d['dead'])), rows=len(rows), dx=J['dx'], Tset=J['Tset'])
    table.append((name, J['geometry'], J['cells'], J['dx'] * 576.62, J['steps_per_half_period'], J['hold_steps'], J['random_numbers_every_nth_node'], len(rows), int(np.sum(d['dead'])), d.get('time')))

print('files %d; things that are not as the plan says: %d' % (len(files), len(bad)))
for b in sorted(set(bad)):
    print('   ', b)
print('\nfile            geometry cells dx/nm   steps hold nth rows failed written')
for t in table:
    print('%-15s %-8s %4d  %.4f  %5d %3d  %d  %4d  %3d  %s' % t)

# which sets must have a half file
print('\nstep 4b: a wrong output at thermal noise -> 64 pairs with half the noise')
for n in chosen:
    h = os.path.exists(os.path.join(ROWS, 'half_%s.json' % n)); ok = h == (wrong1[n] > 0)
    print('   %-7s largest number of wrong outputs at n = 1: %3d, half file: %s  %s' % (n, wrong1[n], h, 'ok' if ok else 'NOT AS PLANNED'))

# seeds
print('\nseeds: %d different ones in rows with noise' % len(seeds))
base = {}
for s, u in seeds.items():
    main = [x for x in u if x[0].split('_')[0] in ('tune', 'test', 'half', 'more', 'own')]
    base.setdefault(len(main), []).append(s)
    if len(main) != 1:
        print('   seed %d in %d first-hand rows: %s' % (s, len(main), main[:3]))
print('   used in exactly one row of tune, test, half, more, own: %d' % len(base.get(1, [])))
# a repeated seed must repeat the same row
rep = {}
for s, u in seeds.items():
    m = [x for x in u if x[0].split('_')[0] in ('tune', 'test', 'half', 'more', 'own')][0]
    for x in u:
        if x is m:
            continue
        k, st = x[0].split('_', 1); mk, mst = m[0].split('_', 1)
        ok = st == mst and x[2:] == m[2:] and x[1] == m[1] and ((k in ('step', 'same') and mk in ('tune', 'test')) or (k == 'fine' and mk == 'own'))
        rep.setdefault((k, ok), []).append(s)
print('   repeats, by file kind, and whether the row repeated is the same row (set, kind, clock, noise, arm, pair):', {'%s %s' % k: len(v) for k, v in rep.items()})
# the seeds of tuning and test
a = {s for s, u in seeds.items() if any(x[0].startswith('tune_') for x in u)}; b = {s for s, u in seeds.items() if any(x[0].startswith(('test_', 'half_', 'more_')) for x in u)}
print('   seeds of tuning rows %d, of test, half and more rows %d, in both: %d' % (len(a), len(b), len(a & b)))
# formula of ROWS.md
num = dict(QB0=0, QB150=1, QV150=2, M50=3, M220=4, MC1=5, MC2=6)
off = 0
for s, u in seeds.items():
    for name, k, c, n, arm, pair in u:
        f, st = name.split('_', 1); p = st.endswith('p'); b_ = st[:-1] if p else st
        kd = {'tune': 0, 'test': 1, 'half': 2, 'more': 1}.get(f)
        if kd is None:
            kd = 0 if k == 'tune' else 1
            if f in ('own', 'fine'):
                kd = (8 if p else 6) + kd
            elif p:
                kd += 3
        elif p:
            kd += 3
        x = 800000000 + 10000000 * num[b_] + 1000000 * kd + 10000 * want[st]['clocks'].index(c) + 1000 * {1: 0, 2: 1, 0.5: 2}[n] + 500 * (arm == 'B') + pair
        off += x != s
print('   rows whose seed is not the one of the formula in ROWS.md: %d' % off)

# time order and frozen numbers
C2 = json.load(open(os.path.join(F, 'choice2.json'), encoding='utf-8'))
print('\nchoice2.json (time inside %s) against my own tuning result' % C2['time'])
mine = {s['name']: s for s in ME['sets'] + ME['extra_sets_pressure_kept']}
big = 0.0
for s in C2['sets']:
    m = mine[s['name']]; ch = s.get('chosen_clock')
    q = next(q for q in s['clocks'] if q['clock'] == ch); mq = next(q for q in m['clocks'] if q['clock'] == ch); ax = q['more']['axes']
    dif = [abs(ax['c_S'] - mq['threshold']['SUM']), abs(ax['c_C'] - mq['threshold']['CARRY']), abs(ax['c_O'] - mq['threshold']['OR']),
           abs((ax['th_S'] - mq['axis_deg']['SUM'] + 180) % 360 - 180), abs((ax['th_C'] - mq['axis_deg']['CARRY'] + 180) % 360 - 180), abs((ax['th_O'] - mq['axis_deg']['OR'] + 180) % 360 - 180),
           abs(ax['m_S'] - mq['margin']['SUM']), abs(ax['m_C'] - mq['margin']['CARRY']), abs(ax['m_O'] - mq['margin']['OR'])]
    big = max(big, max(dif))
    t0, t1 = info['tune_' + s['name']]['time'], info['test_' + s['name']]['time']
    print('   %-7s chosen %.3f (mine %.3f), read end %.3f (mine %.3f), largest difference of axes, thresholds, margins %.1e; tuning rows written %s, test rows %s: %s' % (
        s['name'], ch, m['chosen_clock'], q['read_end'], mq['read_end'], max(dif), t0, t1, 'test after tuning' if t1 > t0 else 'ORDER?'))
print('   largest difference %.2e' % big)

# hashes
old = {}
for l in open(os.path.join(F, 'hashes2.log'), encoding='utf-8-sig'):
    m = re.match(r'^([0-9a-f]{64})\s+(\d+)\s+(\S+ \S+)\s+(.+?)\s*$', l)
    if m:
        old[m.group(4).replace('/', '\\')] = m.group(1)
n = miss = 0
for p in files + [os.path.join(F, x) for x in ('result2_first.json', 'choice2.json', 'rows2.py', 'card2.py', 'cell2.py', 'cellmodel.py')]:
    rel = os.path.relpath(p, F); h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if rel not in old:
        print('   not in hashes2.log:', rel); miss += 1
    elif old[rel] != h:
        print('   CHANGED since hashes2.log:', rel); miss += 1
    else:
        n += 1
print('\nhashes2.log: %d files equal, %d not' % (n, miss))
json.dump(info, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_rows.json'), 'w', encoding='utf-8'), indent=1)
