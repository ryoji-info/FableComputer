# extract_data.py - reads the stored results of the study behind Part VII and writes fc7_data.json (next to this script), the only
# data file that the figure scripts F2, F8, F9, F10, F11 and F13 read. Any Python 3 will do (no other package is needed):
#     python extract_data.py <folder that holds contact, model, model2 and model3> [-list]
# Without an argument the script looks for that folder above its own folder. -list prints every file that was read, its size and its figures.
# Every number is copied from a stored file that stands beside it ("src": file, then the key). What is computed here is said at the
# place: differences of two phasors, the smaller of two numbers, a mean. The script stops if two sources of the same number differ.
# A few numbers of the author's earlier study (unpublished; no file of it is read) are typed in by hand in section F11.
import cmath
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_base():
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        return sys.argv[1]
    d = HERE
    for _ in range(6):
        if all(os.path.isdir(os.path.join(d, q)) for q in ('contact', 'model', 'model2', 'model3')):
            return d
        d = os.path.dirname(d)
    sys.exit('extract_data.py: give the folder that holds contact, model, model2 and model3 as the first argument')


BASE = find_base()
USED = {}          # file -> list of figures
CACHE = {}
FIG = ['']


def load(rel):
    """read a stored json file (path relative to the study's folder, with /)"""
    USED.setdefault(rel, [])
    if FIG[0] not in USED[rel]:
        USED[rel].append(FIG[0])
    if rel not in CACHE:
        with open(os.path.join(BASE, *rel.split('/')), encoding='utf-8') as f:
            CACHE[rel] = json.load(f)
    return CACHE[rel]


CHECKS = []


def same(a, b, what, tol=1e-9):
    """two sources of one number must agree (relative or absolute tolerance)"""
    ok = (a == b) or (isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= tol * max(1.0, abs(a), abs(b)))
    CHECKS.append((what, ok))
    if not ok:
        sys.exit('extract_data.py: two sources differ for %s: %r and %r' % (what, a, b))


def wrong3(w):
    return [w['SUM'], w['CARRY'], w['OR']]


out = {}

# ====================================================================================================== F2
FIG[0] = 'F2'
F2 = out['F2'] = {}

# ---- (a) Part VI's cell with a contact resistance in the path of the wave: the sets with noise at the clock that the rule chose
rf = load('contact/first2/result_first.json')
rs = load('contact/second2/result_second.json')
mg = load('contact/merge/merge.json')
r1 = load('contact/recount_first/recount_first.json')
r2 = load('contact/recount_second/recount_second.json')
same(len(mg['problems']), 0, "contact/merge/merge.json: problems found")


def pick(sets, design, R, rule='noise_rule'):
    q = [s for s in sets if s['design'] == design and float(s['R']) == R and float(s['law']) == 0.0 and s[rule] == 'B']
    assert len(q) == 1, (design, R, len(q))
    return q[0]


sets = []
for design, Rs in (('N', (0.0, 20.0, 57.2, 100.0, 150.0, 200.0)), ('D', (0.0, 57.2, 150.0))):
    for R in Rs:
        row = dict(design=design, R=R)
        for code, res, rec, mkey in (('first', rf, r1, 'first'), ('second', rs, r2, 'second')):
            s = pick(res['sets'], design, R)
            c = [k for k in s['clocks'] if k['clock'] == s['chosen_clock']][0]
            t = [k for k in s['test'] if k['noise_scale'] == 1][0]
            row[code] = dict(clock=s['chosen_clock'], wave=c['wave_unequal'], wrong=wrong3(t['wrong']), slots=t['slots'],
                             F_test=min(t['F']['SUM'], t['F']['CARRY']))
            # the same from the orchestrating session's comparison and from the blind recount
            m = pick(mg['sets'], design, R, 'rule')[mkey]
            same(m['chosen_clock'], s['chosen_clock'], 'F2a clock %s %g %s' % (design, R, code))
            same(m['wave_unequal'], c['wave_unequal'], 'F2a wave %s %g %s (merge)' % (design, R, code))
            same(list(m['tests']['1']['wrong']), row[code]['wrong'], 'F2a wrong %s %g %s (merge)' % (design, R, code))
            q = pick(rec['sets'], design, R)
            qc = [k for k in q['clocks'] if k['clock'] == s['chosen_clock']][0]
            qt = [k for k in q['test'] if k['noise_scale'] == 1][0]
            same(qc['wave_unequal'], c['wave_unequal'], 'F2a wave %s %g %s (recount)' % (design, R, code), 2e-4)   # one reader takes one arm, the other the mean of two
            same(wrong3(qt['wrong']), row[code]['wrong'], 'F2a wrong %s %g %s (recount)' % (design, R, code))
        same(row['first']['clock'], row['second']['clock'], 'F2a clocks of the two codes %s %g' % (design, R))
        sets.append(row)
F2['a_sets'] = dict(rows=sets,
                    src='contact/first2/result_first.json and contact/second2/result_second.json: sets with noise_rule B and law 0; '
                        'clocks[chosen_clock].wave_unequal, test[noise_scale 1].wrong; equal to contact/merge/merge.json and to '
                        'contact/recount_first/recount_first.json, contact/recount_second/recount_second.json')

# ---- the same cell at Part VI's own clocks, held bits without noise, nine resistances (wave = |Z(bit 1) - Z(bit 0)|, computed here)
hf = load('contact/first/held_first.json')
hs = load('contact/second/held_second.json')
held = {}
for design, clock in (('N', 0.14), ('D', 0.06)):
    held[design] = dict(clock=clock, R=[], first=[], second=[])
    for R in (0, 10, 20, 30, 45, 57.2, 100, 150, 200):
        held[design]['R'].append(R)
        for code, rows, cells, var in (('first', hf['rows'], 99, 'density'), ('second', hs['rows'], 240, 'main')):
            z = {}
            for r in rows:
                if r['design'] == design and r['contact'] == R and r['clock'] == clock and r['cells'] == cells and r['variant'] == var:
                    z[r['bit']] = complex(*r['Z'][1])            # read end 42.864
            assert len(z) == 2, (design, R, code, len(z))
            held[design][code].append(abs(z[1] - z[0]))
F2['a_held'] = dict(N=held['N'], D=held['D'],
                    src='contact/first/held_first.json (99 cells, variant density) and contact/second/held_second.json (240 cells, main): '
                        'rows at the clocks 0.14 (no drift) and 0.06 (with drift), read end 42.864; the difference of the two phasors is taken here')

# ---- (b) Part V's pumped cell: onsets
bf = load('model2/first/stageB_first.json')
bs = load('model2/second/stageB_second.json')
q1 = load('model2/recount_first/stageB_recount.json')
q2 = load('model2/recount_second/recount_stageB.json')
rows = []
for law, tau, R in [(l, 0.85, R) for l in 'MG' for R in (0.0, 20.0, 57.2, 150.0)] + [('M', 0.40, 0.0), ('G', 0.40, 0.0)]:
    a = [r for r in bf['B2'] if r['law'] == law and abs(r['friction_ps'] - tau) < 1e-9 and r['R_ohm_um'] == R][0]
    b = [r for r in bs['B2'] if r['law'] == law and abs(r['friction_ps'] - tau) < 1e-9 and r['R_ohm_um'] == R][0]
    last = None
    if a['onset_p'] is None:
        # the pumped state is followed upward from 0.32 in steps of 0.01 until it can no longer be found (80 cells, as the table)
        last = [q for q in a['above_0_36'] if q['cells'] == 80][0]['followed_to_p']
        # and every pump of the table is a run of its own from rest: the cross stands at the largest pump at which either way found a
        # pumped state (model's law, 150 ohm um: followed to 0.33 only, but the run from rest at 0.36 has one)
        last = max([last] + [q['p'] for q in a['rows'] if not q['lost'] and q['umax'] > 0])
    rows.append(dict(law=law, tau=tau, R=R,
                     first=dict(onset=a['onset_p'], speed=a['umax_at_onset'], last_pumped_state=last),
                     second=dict(onset=b['onset_p'], speed=b['umax_at_onset'], last_pumped_state=b['largest_p_with_a_pumped_state'])))
    # the blind recounts: the first one reads the onset from the nine pumps of the table only (differences up to 0.0006), the second one all pumps
    w = [r for r in q1['B2'] if r['law'] == law and abs(r['friction_ps'] - tau) < 1e-9 and r['R_ohm_um'] == R and r['source_end'] == 'density'][0]
    if w['onset_p'] is not None:
        same(w['onset_p'], a['onset_p'], 'F2b onset %s %.2f %g first code (recount)' % (law, tau, R), 1e-3)
    else:
        same(a['onset_p'] is None or a['onset_p'] > 0.36, True, 'F2b no onset up to 0.36, %s %.2f %g first code (recount)' % (law, tau, R))
    w = [r for r in q2['B2'] if r['law'] == law and r['tau'] == ('85' if tau > 0.5 else '40') and r['R'] == R and r['end'] == 'density' and r['width'] == 0.0
         and r['k_edge'] == 10.0 and r['cells'] == 240 and r['a0'] == 0.005]
    assert len(w) == 1, (law, tau, R, len(w))
    wo = w[0]['onset']['p'] if w[0]['onset'] else None
    same(wo, b['onset_p'], 'F2b onset %s %.2f %g second code (recount)' % (law, tau, R), 1e-6)
F2['b'] = dict(rows=rows,
               src='model2/first/stageB_first.json, B2 (source end "density": the density is kept, through the contact resistance): onset_p, '
                   'umax_at_onset, above_0_36 and rows (last pumped state); model2/second/stageB_second.json, B2 (ideal end, sharp change, 240 cells): '
                   'onset_p, umax_at_onset, largest_p_with_a_pumped_state')

# ---- (c) Part VI's published half adder under the two laws, ideal source end, thermal noise of round 2
rows = []
c1 = load('model2/recount_first/recount_first.json')
c2 = load('model2/recount_second/recount_second.json')
for name, design, law in (('P6N-M', 'N', 'M'), ('P6N-G', 'N', 'G'), ('P6D-M', 'D', 'M'), ('P6D-G', 'D', 'G')):
    row = dict(design=design, law=law)
    for code, res in (('first', bf), ('second', bs)):
        s = [q for q in res['B1'] if q.get('name') == name][0]
        c = [k for k in s['clocks'] if k['clock'] == s['nominal_clock']][0]
        t = [k for k in s['tests'] if k['noise_scale'] == 1 and not k.get('variant')][0]
        row[code] = dict(clock=s['nominal_clock'], wave=c['wave_unequal'], F=min(t['F']['SUM'], t['F']['CARRY']), wrong=wrong3(t['wrong']),
                         slots_read=t['slots_read'], slots_planned=t['slots_planned'], rows_lost=t['rows_lost'], pairs=t['pairs'])
    rows.append(row)
h1 = [q for q in bf['B1'] if 'held_150_ohm_um' in q][0]['held_150_ohm_um']
h2 = bs['held_150_ohm_um']
F2['c'] = dict(rows=rows, held_150={d: dict(first=h1[d]['wave_unequal'], second=h2[d]['wave_unequal']) for d in 'ND'},
               src='model2/first/stageB_first.json and model2/second/stageB_second.json: B1 sets P6N-M, P6N-G, P6D-M, P6D-G at the published '
                   'clocks, clocks.wave_unequal, tests[noise_scale 1]: F (smaller of SUM and CARRY), wrong, rows_lost; held_150_ohm_um')
# the drift gain of a small 1-THz wave at Part VI's bias (0.05975), level 0
t3 = load('model2/first/t3.json')
t4 = load('model2/second/t3_drift_240_10.json')
sf = load('contact/first/small_first.json')
ss = load('contact/second/small_second.json')
dl = load('model/mirror/drift_law.json')
gain = {}
for law in 'MG':
    g_ = [r for r in t3['gain'] if r['law'] == law and r['k_edge_nm'] == 10 and r['form'] == 'P' and r['level'] == 0.0][0]
    gain['ideal ' + law] = dict(first=g_['gain_dB']['0.05975'], second=t4['gain_dB_%s_+0.00' % law])
z_ = {}
for r in sf['rows']:
    if r['contact'] == 150 and r['level'] == 0.0 and r['cells'] == 99 and r['bias'] in (0.0, 0.5):
        z_[r['bias']] = abs(complex(*r['Z']))
g2_ = [g for g in ss['gain_dB'] if g['contact'] == 150 and g['level'] == 0.0 and g['bias_of_threshold'] == 0.5 and g['drive'] == 'steady'][0]
gain['150 M'] = dict(first=20 * math.log10(z_[0.5] / z_[0.0]), second=g2_['gain_dB'][1])        # read end 42.864
one = [r for r in dl['linear'] if r['R_ohm_um'] == 150.0 and r['level'] == 0.0 and r['law'] == 'dirac']
gain['150 G, one program'] = [r['bias 0.05975']['gain_dB'] for r in one]
F2['c_gain'] = dict(gain=gain, src='model2/first/t3.json (gain, 10-nm edge, form P, level 0, drift 0.05975); model2/second/t3_drift_240_10.json (linear '
                                   'answer of the code\'s own step); with 150 ohm um: contact/first/small_first.json (ratio of the two waves, taken here), '
                                   'contact/second/small_second.json, gain_dB; graphene\'s law with 150 ohm um: model/mirror/drift_law.json, linear (one program)')

# ====================================================================================================== F10
FIG[0] = 'F10'
F10 = out['F10'] = {}

# ---- (a) closed pumped cells in the two codes
cells = []
fr = load('model2/first/b_free.json')
free = {}
for c in ('run_B', 'cell_W'):
    e = [r for r in fr['rows'] if r['cell'] == c and r['edge_nm'] == 10.0][0]
    free[c] = [w['rate_per_ps'] for w in e['waves'] if w['density'] == 'odd'][0]          # the lowest odd wave, no pump (linear equations)
for cell in ('run_B', 'cell_W', 'law_G_cell'):
    for law in 'MG':
        row = dict(cell=cell, law=law)
        for code, res in (('first', bf), ('second', bs)):
            USED['model2/%s/stageB_%s.json' % (code, code)] = sorted(set(USED['model2/%s/stageB_%s.json' % (code, code)] + ['F10']))
            # the main grid of each code (in the second file the runs on twice the cells are entries of their own)
            q = [r for r in res['B3'] if r['cell'] == cell and r['law'] == law and r.get('twice_the_cells') is not True]
            if not q:
                row[code] = None
                continue
            assert len(q) == 1
            q = q[0]
            row[code] = dict(rates={('%g' % r['scale']): [r['rate_per_ps'], r['umax']] for r in q['rates']},
                             gains={('%g' % r['scale']): [r['gain_largest'], r['gain_smallest'], r['umax']] for r in q['one_slot']})
        cells.append(row)
free['law_G_cell'] = [r for r in cells if r['cell'] == 'law_G_cell' and r['law'] == 'G'][0]['first']['rates']['0'][0]
F10['a_codes'] = dict(rows=cells, free=free,
                      src='model2/first/stageB_first.json and model2/second/stageB_second.json, B3: rates.rate_per_ps and umax; one_slot.gain_largest '
                          '(input 0.01); without a pump: model2/first/b_free.json (lowest odd wave) and, for the third cell, B3 at scale 0')

# ---- the gain study's best closed cell and the checker's three cells
gc = 'model2/gaincheck/'
be = load('model2/gain/check_best_E85.json')
best = {}
for r in be['cases'][0]['runs']:
    best['%s %d cells' % (r['program'], r['cells'])] = {'%g' % s: [o['rate'], o.get('speed', o.get('u'))] for s, o in zip(r['scales'], r['result'])}
F10['a_gain_study_best'] = dict(cell=be['cases'][0]['cell'], runs=best, src='model2/gain/check_best_E85.json, cases[0].runs (rate, speed)')
chk = {}
for c in ('B80', 'D5', 'F84'):
    g = load(gc + 's2_verify_grids_%s.json' % c)
    d = {}
    for r in g['runs']:
        n = int(r['tag'].split()[0])
        d.setdefault(n, {})[r['name'][1:]] = [r['rate'], r['speed']]
    e = {}
    for f in {'B80': ['s2_verify_elem_B80_a.json'], 'D5': ['s2_verify_elem_D5_a.json'], 'F84': ['s2_verify_elem_F84_a.json', 's2_verify_elem_F84_b.json']}[c]:
        w = load(gc + f)
        for r in w['runs']:
            e.setdefault(r['tag'], {})[r['name'][1:]] = [r['rate'], r['speed']]
    chk[c] = dict(finite_differences={str(k): v for k, v in sorted(d.items())}, elements=e)
# with the next gate attached: five voltages (0, 0.9, 1.0, 1.1, 1.3) for each of the three cells, in the order of s2_three_loaded.py
tl = load(gc + 's2_three_loaded.json')
for i, c in enumerate(('B80', 'D5', 'F84')):
    chk[c]['next_gate_attached'] = tl['rate'][5 * i:5 * i + 5]
    chk[c]['next_gate_attached_speed'] = tl['speed'][5 * i:5 * i + 5]
for c in ('D5', 'F84'):
    t = load(gc + 's2_verify_tau_%s.json' % c)
    chk[c]['friction'] = {r['name'].split()[0]: r['rate'] for r in t['runs'] if r['tag'].startswith('x 1,')}
b9 = load(gc + 'c1_best_p5_9-12-2.json')
F10['a_checker'] = dict(cells=chk, gain_study_best_by_the_checker={n: [o['rate'], o['speed']] for n, o in zip(b9['rows'], b9['out']) if o['rate'] == o['rate']},
                        src=gc + 's2_verify_grids_*.json, s2_verify_elem_*.json (rate, speed), s2_three_loaded.json, s2_verify_tau_*.json, '
                                 'c1_best_p5_9-12-2.json')

bt = load('model2/gain/check_best_tau_E85.json')
F10['a_gain_study_best']['friction'] = {'%.2f' % r['tau_ps']: r['rate'][r['scales'].index(1.0)] for r in bt['runs']}
F10['a_gain_study_best']['src'] += '; friction: model2/gain/check_best_tau_E85.json, runs.rate at scale 1.0'

# ---- (b) the row of eight arms
cases = []
for f, prog, tau in (('model2/gain/e2_row_A85_key.json', 'gain study', 0.85), ('model2/gain/e2_row_A85_more2.json', 'gain study', 0.85),
                     ('model2/gain/e2_row_A85_third.json', 'gain study', 0.85), ('model2/gain/e2_row_A85_40_key.json', 'gain study', 0.40),
                     (gc + 's2_row_key1.json', 'checker', 0.85), (gc + 's2_row_key2.json', 'checker', 0.85),
                     (gc + 's2_row_t40.json', 'checker', 0.40), (gc + 's2_row_spread2.json', 'checker, unequal arms', 0.85)):
    d = load(f)
    assert len(d['arms']) == 8, f
    last = d['arms'][-1]
    for c in (last['cases'] if isinstance(last, dict) else last):
        cases.append(dict(program=prog, tau=tau, stage=(c.get('stage') or c.get('kind')).lower(), g=c['g'], noise=c['s_stage'],
                          wrong=c['wrong'], slots=c['slots'], lost=c['lost'], mean=c['mean'], lowest=c['lowest'], src=f + ', arms[8]'))
F10['b_cases'] = cases
# the chain of measured numbers of the gain study: expected wrong bits in 1,024 slots
chain = {}
for tau, f in ((0.85, 'model2/gain/e2_chain_A85_85_c0.185_r1.json'), (0.40, 'model2/gain/e2_chain_A85_40_c0.255_r1.json')):
    d = load(f)
    for c in d['cases']:
        chain['%.2f %s %g' % (tau, c['stage'].lower(), c['s_stage'])] = dict(g=c['g'], wrong_share=c['wrong_share_at_the_end'], src=f, slots=d['slots'])
F10['b_chain'] = chain

# ---- (c) the stage
oc = load('model2/physics/outer_components.json')
o3 = load('model3/physics/outer_components3.json')
F10['c'] = dict(
    time_free_ps=o3['stage_that_writes_back']['times']['time_between_read_and_edge_ps'],
    slot_ps=o3['stage_that_writes_back']['times']['slot_ps'],
    stage_power_W=o3['energy_per_operation']['stage_power_W'],
    slot_with_stage_ps=o3['energy_per_operation']['slot_with_such_a_stage_ps'],
    arms_fJ=o3['energy_per_operation']['arms_fJ'], stage_pJ=o3['energy_per_operation']['stage_pJ_per_decision'],
    src='model3/physics/outer_components3.json: stage_that_writes_back.times, energy_per_operation')
F10['c_typed'] = dict(
    published_time_ps=[9, 26], gates='7 or 8 gates in a row; 1.34 ps each with the fastest published ones, 3.2 ps with more usual ones',
    voltage_gain={'0.85': [14, 27], '0.40': [21, 39]},
    clock_power_uW={'0.85': [17, 24], '0.40': [22, 39]},
    stage_power='about 1 W',
    src='typed in from model2/physics/REPORT.md: Q6 (table "What the stage has to do": voltage gain with an ideal detector and with a Schottky '
        'mixer that loses 9.25 dB; "Time": 9 to 11 ps and 22 to 26 ps; last paragraph: about 1 W) and Q5 (first table: power from the clock)')

# ====================================================================================================== F13
FIG[0] = 'F13'
F13 = out['F13'] = {}
k3 = load('model2/physics/q3_ft.json')


def kin(key, tc, A):
    e = k3[key]
    r = [q for q in e['rows'] if abs(q['tc'] - tc) < 1e-9 and abs(q['A'] - A) < 1e-9]
    assert len(r) == 1, (key, tc, A)
    r = r[0]
    return dict(scale=e['scale'], tau=e['tau'], D=r['D'][-1], T=[r['T'][0][-1], r['T'][1][-1]], Tmax=[r['Tmax'][0][-1], r['Tmax'][1][-1]], key=key)


scan = {}
for tau, A in ((0.85, 0.185), (0.40, 0.255)):
    for law, pre in (('held', ''), ('measured', 'p1.0 ')):
        pts = {}
        for key, e in k3.items():
            if key == 'test_lin' or 'teeT' in key or 'dp=' in key or e.get('iso'):
                continue
            if key.startswith('p1.0 ') != (law == 'measured') or abs(e['tau'] - tau) > 1e-9:
                continue
            for r in e['rows']:
                if abs(r['tc'] - 2.5) < 1e-9 and abs(r['A'] - A) < 1e-9:
                    pts['%.2f' % e['scale']] = r['D'][-1]
        scan['%.2f %s' % (tau, law)] = [[float(s), pts[s]] for s in sorted(pts)]
F13['a_scan'] = dict(curves=scan, src='model2/physics/q3_ft.json: runs with the arm\'s own heat, cooling time 2.5 ps, nominal clocks (0.185, 0.255): '
                                      'D of the last period (the read). "held": collision time 0.083 ps at every temperature; "measured": 0.083 ps x 353 K / T')
# the three descriptions
fl = load('model2/physics/q1_fluid.json')
fluid = lambda law, tau, A: [r['D'] for r in fl['A85 plan ' + law]['rows'] if abs(r['tau'] - tau) < 1e-9 and abs(r['A'] - A) < 1e-9][0]
k0 = load('model2/physics/q1_kin.json')
zero = lambda tau, A: [r['D'] for r in k0['A85@0.914@%.2f@0.083009' % tau]['rows'] if abs(r['A'] - A) < 1e-9][0]
F13['b'] = {}
for tau, A, iso_key, sc in ((0.85, 0.185, 'A85:0.86:0.85:0:0.01,0.1,n', 0.86), (0.40, 0.255, 'A85:0.82:0.40:0:0.01,0.1,n', 0.82)):
    hot = 'p1.0 A85:0.76:%.2f:1,2.5,5:n' % tau
    hot0 = 'A85:0.76:%.2f:1,2.5,5:n' % tau
    F13['b']['%.2f' % tau] = dict(model_law=fluid('M', tau, A), graphene_law=fluid('G', tau, A), zero_temperature=zero(tau, A), cold=kin(iso_key, 0.0, A), hot={str(t): kin(hot, t, A) for t in (1.0, 2.5, 5.0)},
                                  hot_collision_time_held={str(t): kin(hot0, t, A) for t in (1.0, 2.5, 5.0)})
F13['b_src'] = ('model2/physics/q1_fluid.json, "A85 plan M" and "A85 plan G" (200 cells, lengths as modelled, nominal clocks): D; '
               'model2/physics/q1_kin.json, "A85@0.914@..." (zero temperature, lengths x 0.914): D; '
               'model2/physics/q3_ft.json: electrons held at 353 K, arm cut for them (lengths x 0.86 and x 0.82); hot electrons, lengths x 0.76')

# the same four pairs as the check's report states them (model2/physics/REPORT.md, tables of Q1 and Q3), typed by hand: a check of the reading above
for tau, v in (('0.85', (0.398, 0.613, 0.645, 0.619, 0.579)), ('0.40', (0.314, 0.420, 0.451, 0.481, 0.391))):
    q = F13['b'][tau]
    for name, a, b in zip(('model_law', 'graphene_law', 'zero_temperature', '353 K', 'hot'), v,
                          (q['model_law'], q['graphene_law'], q['zero_temperature'], q['cold']['D'], q['hot']['2.5']['D'])):
        same(a, round(b, 3), 'F13b %s %s (report)' % (tau, name))
arm = [a for a in load('model2/design/design_choice2.json')['arms'] if a['name'] == 'A85'][0]
F13['arm'] = dict(factor=0.76, lengths_nm=arm['lengths_nm'], src='model2/design/design_choice2.json: arms, A85, lengths_nm (per half, as modelled); factor: model2/physics/REPORT.md, Q2')

# ---- temperature along the arm (round 3's physics check, the same arm and settings, profiles stored)
F13['c'] = {}
for tau, f in ((0.85, 'model3/physics/runs_a85_076_85_p1.json'), (0.40, 'model3/physics/runs_a85_076_40_p1.json')):
    d = load(f)
    prof = {}
    for r, tx in zip(d['rows'], d['Tx']):
        prof['bit%d cooling %g' % (int(r['lam']), r['tc'])] = dict(T=tx, mean=r['T'][-1], hottest=r['Tmax'][-1])
        # equal to round 2's run of the same case
        k = kin('p1.0 A85:0.76:%.2f:1,2.5,5:n' % tau, r['tc'], r['A'])
        same(round(k['T'][int(r['lam'])], 0), round(r['T'][-1], 0), 'F13c mean temperature %.2f bit %d cooling %g' % (tau, int(r['lam']), r['tc']))
    F13['c']['%.2f' % tau] = dict(x_nm=d['x'], profiles=prof, src=f + ': x, Tx (mean over the last two carrier periods), rows.T (mean over the arm), rows.Tmax (hottest place and moment), last period')

# ====================================================================================================== F8
FIG[0] = 'F8'
F8 = out['F8'] = {}
g1 = load('model2/first/result_first.json')
g2 = load('model2/second/result_second.json')
m2 = load('model2/merge/merge2.json')
same(len(m2['problems']), 0, 'model2/merge/merge2.json: problems found')
rows = []
for name in ('M220-M-85', 'MC2-M-85', 'M220-G-85', 'MC2-G-85', 'A85-G-85', 'MC2-G-40', 'A40-G-40'):
    row = dict(name=name)
    for code, res, i in (('first', g1, 0), ('second', g2, 1)):
        s = [q for q in res['sets'] if q['name'] == name][0]
        row['nominal_clock'] = s['nominal_clock']
        row[code] = {}
        for sc in (1, 2):
            t = [k for k in s['tests'] if k['noise_scale'] == sc and k['clock'] == s['nominal_clock'] and not k.get('variant')][0]
            row[code][str(sc)] = dict(F=min(t['F']['SUM'], t['F']['CARRY']), wrong=wrong3(t['wrong']), slots=t['slots_read'], lost=t['rows_lost'])
            q = m2['summary'][name]['test_scale_%d' % sc][code]
            same(min(q['F']['SUM'], q['F']['CARRY']) if isinstance(q['F'], dict) else min(q['F'][0], q['F'][1]), row[code][str(sc)]['F'],
                 'F8a F %s %s scale %d (merge)' % (name, code, sc))
        row[code]['wave'] = [k for k in s['clocks'] if k['clock'] == s['nominal_clock']][0]['wave_unequal']
    rows.append(row)
F8['a'] = dict(rows=rows, src='model2/first/result_first.json, model2/second/result_second.json: tests at the nominal clock; F = the smaller of SUM and '
                              'CARRY; equal to model2/merge/merge2.json')

p1 = load('model3/first/result3_first.json')
p2 = load('model3/second/result3_second.json')
c21 = load('model3/first/c2_result3_first.json')
c22 = load('model3/second/c2_result3_second.json')
rows = []
for tag, n1, n2, n in (('two arms, wall read', 'C0, A85-G-85 at 0.185', 'C0: A85-G-85', 2), ('two arms, wall read', 'C0, A40-G-40 at 0.255', 'C0: A40-G-40', 2),
                       ('two arms, strip read', 'HS-85', 'HS-85', 2), ('two arms, strip read', 'HS-40', 'HS-40', 2),
                       ('three arms', 'G3-85', 'G3-85', 3), ('three arms', 'G3-40', 'G3-40', 3), ('seven arms', 'G7-85', 'G7-85', 7), ('seven arms', 'G7-40', 'G7-40', 7)):
    row = dict(what=tag, n=n)
    for code, res, res2, nm in (('first', p1, c21, n1), ('second', p2, c22, n2)):
        s = [q for q in res['sets'] if q['name'] == nm][0]
        s2 = [q for q in res2['sets'] if q['name'] == nm][0]
        row['tau'] = s['friction_ps']
        assert len(s['arms']) == n
        row[code] = {}
        for sc in (1, 2):
            # two and seven arms: one test (random bits); three arms: random bits and the two modes of the program bit
            t = [k for k in s['tests'] if k['noise_scale'] == sc]
            t2 = [k for k in s2['tests'] if k['noise_scale'] == sc]
            assert [k['kind'] for k in t] == [k['kind'] for k in t2] == (['random', 'program_mode_1', 'program_mode_2'] if n == 3 else ['random']), [k['kind'] for k in t]
            f_ = [min(k['F']) for k in t]
            same(f_, [min(k['F']) for k in t2], 'F8b F %s %s scale %d (part 1 against part 2 file)' % (nm, code, sc))
            row[code][str(sc)] = dict(F=min(f_), F_random=f_[0], F_of_the_tests=f_, wrong={k: sum(z['wrong'][k] for z in t) for k in t[0]['wrong']},
                                      wrong_level=sum(z['wrong_level'] for z in t), slots=sum(z['slots_read'] for z in t), lost=sum(z['rows_lost'] for z in t))
    rows.append(row)
F8['b'] = dict(rows=rows, src='model3/first/result3_first.json, model3/second/result3_second.json: tests; F = the smallest F of the thresholds; '
                              'three arms: the smallest of the three tests (random bits, program bit in two modes); the same numbers in the c2_result3 files')
lim = load('model3/design/one_read_limits.json')
F8['c'] = {}
for t in ('0.85', '0.40'):
    q = lim['friction'][t]['n']
    F8['c'][t] = dict(n=[int(k) for k in q], F1=[q[k]['scale_1']['F_min'] for k in q], F2=[q[k]['scale_2']['F_min'] for k in q],
                      line1=[q[k]['F_from_one_arm']['scale_1'] for k in q], line2=[q[k]['F_from_one_arm']['scale_2'] for k in q])
for t in ('0.85', '0.40'):
    big = lim['friction'][t]['largest_n']
    F8['c'][t]['largest_n_F7'] = [big['F at least 7, exact settings, noise scale 1'], big['F at least 7, exact settings, noise scale 2']]
F8['c_src'] = 'model3/design/one_read_limits.json: friction.n.scale_1/2.F_min (rows of n arms) and F_from_one_arm (from the noise of one arm); largest_n'


# ====================================================================================================== F9
FIG[0] = 'F9'
F9 = out['F9'] = {}
c21 = load('model3/first/c2_result3_first.json')
c22 = load('model3/second/c2_result3_second.json')
o3 = load('model3/physics/outer_components3.json')
la = load('model3/first/c2_rows/c2_loop_ACC-85.json')
lb = load('model3/second/rows/c2_ACC-85_02.json')
cb_ = load('model3/second/rows/c2_choice_ACC-85.json')


def thr(o):
    """thresholds in a choice file of the second code, wherever they stand"""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'thresholds':
                return v
        for v in o.values():
            r = thr(v)
            if r:
                return r
    if isinstance(o, list):
        for v in o:
            r = thr(v)
            if r:
                return r
    return None


# the accumulator: toggle row number 0 (register starts with 1), 0.85 ps, thermal noise, noise of the stage 1; the same inputs in both codes
i1 = [i for i, q in enumerate(la['groups']) if q['kind'] == 'toggle' and q['noise_scale'] == 1 and q['s_stage'] == 1 and q['number'] == 0][0]
q = la['groups'][i1]
a1, b1 = la['rows'][2 * i1], la['rows'][2 * i1 + 1]
assert (a1['arm'], b1['arm']) == ('a', 'b') and a1['group'] == i1
r2 = {r['arm']: r for r in lb['rows'] if r['kind'] == 'toggle' and r['noise_scale'] == 1 and r['s_stage'] == 1 and r['group'] == 0}
same([int(x) for x in a1['levels']], r2['a']['bits'], 'F9 accumulator, register, both codes')
same([int(x) for x in b1['levels']], r2['b']['bits'], 'F9 accumulator, input, both codes')
same(q['decoded_level'], r2['a']['stage_level'], 'F9 accumulator, decided levels, both codes')
A_, B_ = [int(x) for x in a1['levels']], [int(x) for x in b1['levels']]
for k in range(24):                       # the loop: the stage writes SUM into the register of the next slot
    assert q['written_for_next_slot'][k] == A_[k] ^ B_[k] == A_[k + 1] == r2['a']['stage_written'][k]
F9['acc'] = dict(a=A_, b=B_, v_first=q['v'], v_second=r2['a']['stage_v'], level=q['decoded_level'],
                 stage_noise_first=q['stage_number'], stage_noise_second=r2['a']['stage_random'],
                 thresholds_first=la['job']['stage']['thresholds'], thresholds_second=thr(cb_),
                 src='model3/first/c2_rows/c2_loop_ACC-85.json, groups (toggle, noise_scale 1, s_stage 1, number 0) with their rows; '
                     'model3/second/rows/c2_ACC-85_02.json, group 0; thresholds: job.stage and model3/second/rows/c2_choice_ACC-85.json')
# the serial adder: one word of each code, lowest bit first
ls = load('model3/first/c2_rows/c2_loop_SER-85.json')
lt = load('model3/second/rows/c2_SER-85_02.json')
ct = load('model3/second/rows/c2_choice_SER-85.json')
i1 = [i for i, q in enumerate(ls['groups']) if q['noise_scale'] == 1 and q['s_stage'] == 1 and q['number'] == 4][0]
q = ls['groups'][i1]
r3 = {r['arm']: r for r in ls['rows'][3 * i1:3 * i1 + 3]}
k0 = 9                                    # second word: slots 9 to 16
w1 = dict(a=[int(x) for x in r3['a']['levels'][k0:k0 + 8]], b=[int(x) for x in r3['b']['levels'][k0:k0 + 8]], c=[int(x) for x in r3['c']['levels'][k0:k0 + 8]],
          v=q['v'][k0:k0 + 8], level=q['decoded_level'][k0:k0 + 8], thresholds=ls['job']['stage']['thresholds'])
r4 = {r['arm']: r for r in lt['rows'] if r['noise_scale'] == 1 and r['s_stage'] == 1 and r['group'] == 8}
k0 = 1                                    # first word: slots 1 to 8
w2 = dict(a=r4['a']['bits'][k0:k0 + 8], b=r4['b']['bits'][k0:k0 + 8], c=r4['c']['bits'][k0:k0 + 8],
          v=r4['c']['stage_v'][k0:k0 + 8], level=r4['c']['stage_level'][k0:k0 + 8], thresholds=thr(ct))
for w in (w1, w2):
    tot = lambda bits: sum(b << i for i, b in enumerate(bits))
    w['sum'] = [l % 2 for l in w['level']]
    w['carry'] = [int(l >= 2) for l in w['level']]
    assert w['level'] == [a + b + c for a, b, c in zip(w['a'], w['b'], w['c'])] and w['c'][0] == 0 and w['c'][1:] == w['carry'][:-1]
    w['numbers'] = [tot(w['a']), tot(w['b']), tot(w['sum']) + 256 * w['carry'][-1]]
    assert w['numbers'][0] + w['numbers'][1] == w['numbers'][2]
F9['ser'] = dict(first=w1, second=w2, src='model3/first/c2_rows/c2_loop_SER-85.json, group number 4 (noise_scale 1, s_stage 1), slots 9 to 16; '
                                          'model3/second/rows/c2_SER-85_02.json, group 8, slots 1 to 8; thresholds as for the accumulator')
# the counts of the whole sets (all noise scales, both friction times, noise of the stage 0 and 1)
cnt = {}
for code, res in (('first', c21), ('second', c22)):
    upd = wrong_upd = words = wrong_w = 0
    for s in res['sets']:
        if s['name'].startswith('ACC'):
            for t_ in s['tests']:
                if t_['noise_scale'] > 0:
                    upd += t_['slots_read']; wrong_upd += sum(t_['wrong'].values()); assert t_['rows_lost'] == 0
        if s['name'].startswith('SER'):
            for t_ in s['tests']:
                if t_['noise_scale'] > 0:
                    words += t_['slots_read'] // 8; wrong_w += sum(t_['wrong'].values()); assert t_['rows_lost'] == 0
    cnt[code] = dict(updates=upd, wrong_updates=wrong_upd, words=words, wrong_bits_of_words=wrong_w)
F9['counts'] = dict(**cnt, src='model3/first/c2_result3_first.json and model3/second/c2_result3_second.json: tests of ACC and SER with noise_scale 1 and 2')
F9['times'] = o3['stage_that_writes_back']['times']

# ====================================================================================================== F11
FIG[0] = 'F11'
F11 = out['F11'] = {}
AN = dict(first=load('model3/first/c2_result3_first.json')['analogue'], second=load('model3/second/c2_result3_second.json')['analogue'])
SRC2 = 'model3/first/c2_result3_first.json and model3/second/c2_result3_second.json, analogue.'
one = lambda rows, **k: [r for r in rows if all((abs(r[a] - b) < 1e-9) if isinstance(b, float) else r[a] == b for a, b in k.items())]
F11['a'] = dict(src=SRC2 + 'tables, arm W1.0000 of A85 (width W0): lambda, u (held level, no noise, third slot)')
F11['b'] = dict(src=SRC2 + 'Q1, noise_scale 1: per_x (x, reads), thresholds (r, share_above), width_std_u_minus_x, shift_mean_u_minus_x')
F11['c'] = dict(src=SRC2 + 'Q3, w 0.7, 5x5, arm A85: misses, wrong, reads, T')
for tau in (0.85, 0.40):
    k = '%.2f' % tau
    F11['a'][k], F11['b'][k], F11['c'][k] = {}, {}, {}
    for code in ('first', 'second'):
        t_ = one(AN[code]['tables'], arm='W1.0000', friction_ps=tau)
        assert len(t_) == 1 and len(t_[0]['lambda']) == 41
        F11['a'][k][code] = dict(lam=t_[0]['lambda'], u=t_[0]['u'], theta_deg=t_[0]['theta_deg'], M=t_[0]['M'])
        q = one(AN[code]['Q1'], friction_ps=tau, noise_scale=1)
        assert len(q) == 1 and q[0]['rows_lost'] == 0 and q[0]['reads'] == 2048
        q = q[0]
        F11['b'][k][code] = dict(x=[z['x'] for z in q['per_x']], reads=[z['reads'] for z in q['per_x']], width=q['width_std_u_minus_x'], shift=q['shift_mean_u_minus_x'],
                                 share={('%.3f' % z['r']): z['share_above'] for z in q['thresholds']})
        for var in ('corrected', 'uncorrected'):
            d_ = {}
            for ns in (0, 1, 2):
                z = one(AN[code]['Q3'], friction_ps=tau, w=0.7, grid='5x5', arm='A85', variant=var, noise_scale=ns)
                assert len(z) == 1 and z[0]['rows_lost'] == 0
                z = z[0]
                m = [[u['x_A'], u['x_B'], u['times']] for u in z['misses']]
                assert sum(u[2] for u in m) == z['wrong']
                d_[str(ns)] = dict(wrong=z['wrong'], reads=z['reads'], misses=m)
                F11['c']['T'] = z['T']
            F11['c'][k].setdefault(var, {})[code] = d_
# the counts as the two reports state them (REPORT_C2.md of each code), typed by hand: a check of the reading above
REP = {('0.85', 'corrected'): ((0, 1, 2), (0, 3, 3)), ('0.85', 'uncorrected'): ((4, 156, 28), (4, 153, 33)),
       ('0.40', 'corrected'): ((0, 5, 3), (0, 4, 5)), ('0.40', 'uncorrected'): ((2, 67, 15), (2, 64, 16))}
for (k, var), v in REP.items():
    for code, w_ in zip(('first', 'second'), v):
        same([F11['c'][k][var][code][str(n)]['wrong'] for n in (0, 1, 2)], list(w_), 'F11 ladder counts, %s %s %s' % (k, var, code))
        assert [F11['c'][k][var][code][str(n)]['reads'] for n in (0, 1, 2)] == [25, 1000, 200]
# numbers of the author's earlier study (unpublished), typed by hand; the corrected row was run in one code only; '3 or 4' (by the grid) as
# the paper's table of the analogue unit gives it
F11['earlier'] = dict(uncorrected=dict(first=[['3 or 4', 25], [29, 200], [39, 200]], second=[[4, 25], [34, 200], [34, 200]]),
                      corrected=dict(first=[[2, 25], [15, 200], [35, 200]], second=None),
                      src="the author's earlier study (unpublished); the row with corrected inputs: one code only; '3 or 4': by the grid")

# ------------------------------------------------------------------------------------------------------ write
def clean(o):
    if isinstance(o, float):
        return float('%.7g' % o)
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o


if __name__ == '__main__':
    p = os.path.join(HERE, 'fc7_data.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(clean(out), f, indent=1)
    print('fc7_data.json written, %d bytes; %d numbers found equal in two sources' % (os.path.getsize(p), len(CHECKS)))
    lst = [dict(file=k, bytes=os.path.getsize(os.path.join(BASE, *k.split('/'))), figures=v) for k, v in sorted(USED.items())]
    if '-list' in sys.argv:
        for q in lst:
            print('%-60s %9d  %s' % (q['file'], q['bytes'], ', '.join(q['figures'])))
