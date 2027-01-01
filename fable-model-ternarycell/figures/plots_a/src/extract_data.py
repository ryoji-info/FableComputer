# extract_data.py - reads the stored results of the study behind Part VIII and writes fc8_data.json (next to this script), the only data
# file that the figure scripts F1, F5, F6, F7 and F8 read.  Needs Python 3 with numpy:
#     python extract_data.py [<folder that holds "model">] [<folder that holds Part VII's "model3">] [-list] [-check]
# Without arguments the script looks for the two folders above its own folder; Part VII's may stand in a neighbour folder "part7" or
# "fable-model-mirrorarm".  -list prints every file that was read, its size and the figures that need it (DATA_FILES.md); -check compares
# the stored fc8_data.json with the results once more and writes nothing.  "part7:" in front of a file: Part VII's stored results.
#
# The file has one block for each figure.  Inside a block "src" says for every part of it where it comes from: file, then the key in it, or
# the rule by which it was worked out of the stored arm rows (stored_rows.py).  "first" and "second" are the two codes; "design" is the
# design program (one program).  Friction times are written as the study writes them, "0.85" and "0.40" (ps).
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import stored_rows as R

ARGS = [a for a in sys.argv[1:] if not a.startswith('-')]
FLAGS = [a for a in sys.argv[1:] if a.startswith('-')]


def find(tests, names=()):
    """the folder that holds all of 'tests': one above this script, or a neighbour with one of the names"""
    d = HERE
    for _ in range(6):
        for q in [d] + [os.path.join(d, n) for n in names]:
            if all(os.path.isdir(os.path.join(q, *x.split('/'))) for x in tests):
                return q
        d = os.path.dirname(d)
    sys.exit('extract_data.py: the folder with %s was not found; name it as an argument' % ' and '.join(tests))


ROOT = ARGS[0] if ARGS else find(['model/first', 'model/design'])
ROOT7 = ARGS[1] if len(ARGS) > 1 else find(['model3/physics'], ('part7', 'fable-model-mirrorarm'))
FILES, CACHE, FIG = {}, {}, ['']


def path_of(rel):
    return os.path.join(ROOT7, *rel[6:].split('/')) if rel.startswith('part7:') else os.path.join(ROOT, *rel.split('/'))


def note(rel):
    FILES.setdefault(rel, set()).add(FIG[0])


def load(rel):
    note(rel)
    if rel not in CACHE:
        CACHE[rel] = json.load(open(path_of(rel), encoding='utf-8'))
    return CACHE[rel]


CODES = ('first', 'second')
FR = (('0.85', 0.85, '85'), ('0.40', 0.40, '40'))
RES = {c: 'model/%s/result8_%s.json' % (c, c) for c in CODES}


def res(code):
    return load(RES[code])


def the_set(code, name):
    return [s for s in res(code)['sets'] if s['name'] == name][0]


def the_K(s, K, scale=1):
    pk = [p for p in s['per_K'] if p['K'] == K][0]
    return pk, [t for t in pk['tests'] if t['noise_scale'] == scale][0]


def rnd(x, n=6):
    return [round(float(v), n) for v in x]


D = {'what': 'data of the figures F1, F5, F6, F7 and F8 of The Fable Computer, Part VIII, copied or counted from the stored results of the study by extract_data.py'}

# ====================================================================================================== F5: how a cell multiplies, how a row adds
FIG[0] = 'F5'
f5 = {'src': {
    'arms': 'result8_<code>.json: T0 / friction_ps / a, step, theta_deg (outputs of held arms without noise, input +1, read end 42.864, in units of the rest density; angles against the clock on the right gate half of arm P)',
    'reads16': 'stored arm rows of the sets R-SG-85 and R-SG-40 (held weights, sign input): step and axis from the 4 tuning groups without noise, reads of 16 cells from the 64 test groups at thermal noise (stored_rows.py); steps and axis, counts and spreads compared with result8_<code>.json, the script stops if one differs',
    'hist': 'the same rows, reads of 1, 16 and 64 cells: v - c in bins; reads, wrong reads and spread (root mean square of v - c) as in result8_<code>.json: sets / per_K / tests, noise_scale 1'},
    'arms': {}, 'reads16': {}, 'hist': {}}
WIDTH = {1: 0.01, 16: 0.04, 64: 0.08}
for fr, frv, tag in FR:
    f5['arms'][fr] = {}
    for c in CODES:
        t = [q for q in res(c)['T0'] if q['friction_ps'] == frv][0]
        a = {k: t['a'][k] for k in ('PH', 'PL', 'NH', 'NL')}
        S = (complex(*a['PH']) + complex(*a['NL']) - complex(*a['PL']) - complex(*a['NH'])) / 2
        assert abs(abs(S) - t['step']) < 1e-12 and abs(math.degrees(math.atan2(S.imag, S.real)) - t['theta_deg']) < 1e-9
        f5['arms'][fr][c] = dict(a={k: rnd(v, 9) for k, v in a.items()}, step=t['step'], theta_deg=t['theta_deg'])
    name = 'R-SG-' + tag
    f5['reads16'][fr], f5['hist'][fr] = {}, {str(K): {} for K in WIDTH}
    for c in CODES:
        s = the_set(c, name)
        ax = R.axis(R.load(ROOT, c, name, 'tune0', s['groups']['tune_nf'] if c == 'first' else 4, note))
        assert abs(ax['step'] - s['step']) < 1e-12 and abs(math.degrees(ax['theta']) - s['theta_deg']) < 1e-9
        rows = R.load(ROOT, c, name, 'test1', 64, note)
        for K in WIDTH:
            q = R.reads(rows, ax, K)
            m = R.summary(q, True)
            pk, t = the_K(s, K)
            assert (m['reads'], m['wrong_plain'], m['wrong_parity']) == (t['reads'], t['wrong_plain'], t['wrong_parity'])
            assert abs(m['rms'] - t['rms_v_minus_c']) < 1e-12 and abs(m['largest'] - t['largest_abs_v_minus_c']) < 1e-12
            e = q['v'] - q['c']
            w = WIDTH[K]
            nb = int(math.ceil((np.abs(e).max() + w / 2) / w))                    # bins centred on 0
            edges = (np.arange(-nb, nb + 1) - 0.5) * w
            edges = np.append(edges, edges[-1] + w)
            h, _ = np.histogram(e, bins=edges)
            assert h.sum() == e.size
            f5['hist'][fr][str(K)][c] = dict(bin=w, first_edge=round(float(edges[0]), 6), counts=[int(x) for x in h], reads=m['reads'], wrong_plain=m['wrong_plain'], wrong_parity=m['wrong_parity'],
                                             spread=m['rms'], largest=m['largest'], F_plain=0.5 / m['rms'], F_parity=1.0 / m['rms'])
            if K == 16:
                f5['reads16'][fr][c] = dict(step=ax['step'], theta_deg=math.degrees(ax['theta']), reads=m['reads'], spread=m['rms'], spread_across=m['rms_across'], largest=m['largest'],
                                            wrong_plain=m['wrong_plain'], wrong_parity=m['wrong_parity'], F_plain=0.5 / m['rms'], F_parity=1.0 / m['rms'],
                                            n_even=int((q['n'] % 2 == 0).sum()), n_odd=int((q['n'] % 2 == 1).sum()),
                                            counts_even=sorted({int(x) for x in q['c'][q['n'] % 2 == 0]}), counts_odd=sorted({int(x) for x in q['c'][q['n'] % 2 == 1]}))
                if c == 'first':
                    f5['reads16'][fr][c].update(v=rnd(q['v'], 5), w=rnd(q['w'], 5), c=[int(x) for x in q['c']], n=[int(x) for x in q['n']])
D['F5'] = f5

# ====================================================================================================== F7: counts and room against noise
FIG[0] = 'F7'
KS = (1, 2, 4, 8, 16, 32, 64)
CMP, PRE = 'model/merge/compare8_codes.json', 'model/design/predictions8.json'
G2 = 'model/design/card/g_g2.json'
REC = {'first': 'model/recount_first/recount8_first.json', 'second': 'model/recount_second/recount8_second.json'}


def recounted(code, name, K, scale, t, unequal=False):
    """the counts of a result file against the blind recount of that code and against the comparison of the two codes"""
    s = [q for q in (load(REC[code])['U']['counted'] if unequal else load(REC[code])['sets']) if q['name'] == name][0]
    r = [q for q in [p for p in s['per_K'] if p['K'] == K][0]['tests'] if q['noise_scale'] == scale][0]
    s = [q for q in (load(CMP)['U']['counted'] if unequal else load(CMP)['sets']) if q['name'] == name][0]
    m = [q for q in [p for p in s['per_K'] if p['K'] == K][0]['tests'] if q['noise_scale'] == scale][0][code]
    for k in ('reads', 'wrong_plain', 'wrong_parity'):
        if not (t.get(k) == r.get(k) == m.get(k)):
            raise SystemExit('extract_data.py: %s, %s, K = %d, noise %d, %s: result %r, recount %r, comparison %r' % (code, name, K, scale, k, t.get(k), r.get(k), m.get(k)))
    assert abs(t['rms_v_minus_c'] - r['rms_v_minus_c']) < 1e-12


f7 = {'src': {
    'F': 'result8_<code>.json: sets / per_K / tests / rms_v_minus_c, reads: F = 1 / rms (sign input, parity rule) or 0.5 / rms (bursts on or off, nearest count); chance = F / root(2 x reads); every count compared with the blind recount and with compare8_codes.json',
    'line': 'predictions8.json: sets / programs / first / per_K / F_parity or F_plain (what the design program expected in the first code, stored 04:16:46, before either code had a count); at twice the noise half of it (the spread to first order is proportional to the noise)',
    'own': 'design/card/g_g2.json: sets / per_K / F_parity or F_plain, spread_chance, reads, wrong_plain, wrong_parity (the design program, its own rows on the graphics card)',
    'counts': 'result8_<code>.json: sets / per_K / tests: wrong_plain, wrong_parity, reads',
    'root': 'the spread of F over the root of K: rms_v_minus_c / root(K), chance = that / root(2 x reads)',
    'F_1e9': 'arithmetic: erfc(F / root 2) = 1e-9 (Gaussian estimate)'},
    'F': {}, 'line': {}, 'own': {}, 'counts': {}, 'root': {}, 'line_second_over_first': {}}
lo, hi = 1.0, 20.0
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if math.erfc(mid / math.sqrt(2)) > 1e-9 else (lo, mid)
f7['F_1e9'] = lo
for base in ('R-SG', 'R-OO', 'S-SG'):
    sign = base != 'R-OO'
    for fr, frv, tag in FR:
        name = '%s-%s' % (base, tag)
        f7['F'][name], f7['counts'][name] = {}, {}
        for sc in (1, 2):
            f7['F'][name][str(sc)], f7['counts'][name][str(sc)] = {}, {}
            for c in CODES:
                s = the_set(c, name)
                f7['F'][name][str(sc)][c], f7['counts'][name][str(sc)][c] = [], {}
                for K in KS:
                    pk, t = the_K(s, K, sc)
                    recounted(c, name, K, sc, t)
                    F = (1.0 if sign else 0.5) / t['rms_v_minus_c']
                    f7['F'][name][str(sc)][c].append(dict(K=K, F=F, chance=F / math.sqrt(2 * t['reads']), reads=t['reads']))
                    f7['counts'][name][str(sc)][c][str(K)] = dict(plain=t['wrong_plain'], parity=t['wrong_parity'], reads=t['reads'])
        p = [q for q in load(PRE)['sets'] if q['name'] == name][0]['programs']
        key = 'F_parity' if sign else 'F_plain'
        f7['line'][name] = [[q['K'], q[key]] for q in p['first']['per_K']]
        f7['line_second_over_first'][name] = p['second']['per_K'][0][key] / p['first']['per_K'][0][key]
        f7['own'][name] = {}
        for sc in (1, 2):
            g = [q for q in load(G2)['sets'] if q['name'] == name and q['noise_scale'] == sc][0]
            f7['own'][name][str(sc)] = [dict(K=q['K'], F=q[key], chance=q[key] * q['spread_chance'], reads=q['reads'], plain=q['wrong_plain'], parity=q.get('wrong_parity')) for q in g['per_K']]
for fr, frv, tag in FR:
    f7['root'][fr] = {}
    for kind, base in (('held', 'R-SG'), ('swapped', 'S-SG')):
        f7['root'][fr][kind] = {}
        for c in CODES:
            s = the_set(c, '%s-%s' % (base, tag))
            f7['root'][fr][kind][c] = []
            for K in KS:
                t = the_K(s, K, 1)[1]
                v = t['rms_v_minus_c'] / math.sqrt(K)
                f7['root'][fr][kind][c].append(dict(K=K, v=v, chance=v / math.sqrt(2 * t['reads']), reads=t['reads']))
f7['lost_rows'] = {n: {c: the_set(c, n)['rows_lost'] for c in CODES} for n in f7['F']}
D['F7'] = f7

# ====================================================================================================== F8: unequal arms, the trim, the weight on one gate
FIG[0] = 'F8'
QE, G3 = 'model/design/q_d_exact.json', 'model/design/card/g_g3.json'
f8 = {'src': {
    'scatter': 'design/q_d_exact.json: <friction> / unequal / sd, cases / row16_rms_along (fixed error of a row of 16 cells, root mean square; the design program), noise_row_16 (its thermal spread)',
    'codes16': 'result8_<code>.json: U / counted / per_K (K = 16): tests / rms_v_minus_c (with noise), noise_free / rms_v_minus_c (from the table of held arms), spread of the noise alone',
    'counts': 'result8_<code>.json: U / counted / per_K / tests: wrong_plain, wrong_parity, reads; compared with the blind recounts and with compare8_codes.json',
    'trim': 'result8_<code>.json: U / trim: d, w_left (d null: no zero within -0.25 to +0.25); the second zero of the first code: model/recount_first/REPORT.md, point 5',
    'inner': 'result8_<code>.json: T0 / inner_only: outer_level, step_fraction',
    'all': 'design/card/g_g3.json: cases: run / F_parity, total_chance_relative, wrong_plain, wrong_parity, reads; budget / F_parity, expected_wrong_plain (the design program)'},
    'scatter': {}, 'codes16': {}, 'counts': {}, 'trim': {}, 'inner': {}, 'all': {}}
CASES = (('no trim', 'none'), ('trim, a shift of its own for each level set', 'two'), ('trim, one shift (mean of the two)', 'one'))
for fr, frv, tag in FR:
    q = load(QE)[fr]
    f8['scatter'][fr] = dict(thermal=q['noise_row_16'], sd=[100 * u['sd'] for u in q['unequal']])
    for long_, short in CASES:
        f8['scatter'][fr][short] = [u['cases'][long_]['row16_rms_along'] for u in q['unequal']]
    f8['codes16'][fr], f8['counts'][fr], f8['trim'][fr], f8['inner'][fr] = {}, {}, {}, {}
    name = 'U-' + tag
    for c in CODES:
        s = [u for u in res(c)['U']['counted'] if u['name'] == name][0]
        f8['counts'][fr][c] = {}
        for pk in s['per_K']:
            t = pk['tests'][0]
            recounted(c, name, pk['K'], 1, t, unequal=True)
            f8['counts'][fr][c][str(pk['K'])] = dict(plain=t['wrong_plain'], parity=t['wrong_parity'], reads=t['reads'])
            if pk['K'] == 16:
                f8['codes16'][fr][c] = dict(with_noise=t['rms_v_minus_c'], fixed=pk['noise_free']['rms_v_minus_c'], noise=pk['spread_of_the_noise'] if c == 'first' else pk['spread_noise'], reads=t['reads'], rows=32,
                                            equal_arms=the_K(the_set(c, 'R-SG-' + tag), 16)[1]['rms_v_minus_c'])
        f8['trim'][fr][c] = [dict(eps=round(100 * u['eps_P']), zero=u['zero'], d=u['d'], w=u['w_left']) for u in res(c)['U']['trim'] if u['friction_ps'] == frv]
        f8['inner'][fr][c] = [[u['outer_level'], u['step_fraction']] for u in [q for q in res(c)['T0'] if q['friction_ps'] == frv][0]['inner_only']]
    f8['all'][fr] = [dict(tolerances=u['tolerances'], trim=u['trim'], reads=u['reads'], F=u['run']['F_parity'], chance=u['run']['F_parity'] * u['run']['total_chance_relative'], plain=u['run']['wrong_plain'], parity=u['run']['wrong_parity'],
                          budget_F=u['budget']['F_parity'], budget_plain=u['budget']['expected_wrong_plain'], budget_parity=u['budget']['expected_wrong_parity'])
                     for u in load(G3)['cases'] if u['friction_ps'] == frv]
f8['tolerance_classes'] = load(G3)['errors']
D['F8'] = f8
# ====================================================================================================== F6: the slots of a row
FIG[0] = 'F6'
Z = np.load(os.path.join(HERE, 'traces_F6.npz'))
assert float(Z['largest_difference']) < 1e-9 and list(Z['names'][:8]) == ['P1_nf', 'N1_nf', 'P2_nf', 'N2_nf', 'P3_nf', 'N3_nf', 'P4_nf', 'N4_nf']
SL, PS_, RE_, TC_ = float(Z['slot_units']), float(Z['unit_ps']), float(Z['read_end']), float(Z['period_units'])
slots = [int(k) for k in Z['slots']]
odd = (Z['strip_right'].astype(float) - Z['strip_left'].astype(float)) / 2                      # what an arm gives to the read: half the difference of the two strips
tt = Z['t'].astype(float)
f6 = {'src': {
    'traces': 'src/traces_F6.npz, made by src/record_traces_F6.py: sixteen stored arm rows of the first code (set R-SG-85, tuning group 4, cells 1 to 4, arms P and N, without noise and at thermal noise) run again; every output equal to the stored one to %.1e' % float(Z['largest_difference']),
    'reads': 'the outputs y of that run at the read end 42.864, step and axis of the set (as in F5): v = Re(sum y exp(-i theta)) / s; equal to the reads of the stored rows (stored_rows.py, read 12 of 4 cells)'},
    'unit_ps': PS_, 'slot': SL, 'read_end': RE_, 'period': TC_, 'slots': slots, 'group': int(Z['group']), 'cells': [int(c) for c in Z['cells']], 'trit': [int(x) for x in Z['trit']], 'zero': [str(x) for x in Z['zero']],
    'g': [[int(Z['g'][j, k]) for k in slots] for j in range(4)], 'levels': [str(x) for x in Z['levels']], 'clock_amplitude': float(Z['clock_amplitude']), 'largest_difference': float(Z['largest_difference'])}
one = slots[-1]                                                                            # the slot that is drawn stretched
m = (tt >= one * SL - 0.35 / PS_) & (tt <= (one + 1) * SL + 0.02 / PS_)
f6['a'] = {'slot': one, 't': rnd((tt[m] - one * SL) * PS_, 4), 'clock': rnd(Z['clock_TR'][m, 0], 4), 'arms': {str(Z['names'][k])[:2]: rnd(odd[m, k], 4) for k in range(6)}}
assert all(int(Z['g'][j, one]) == 1 for j in range(4))
m = (tt >= slots[0] * SL) & (tt <= (slots[-1] + 1) * SL)
i = np.nonzero(m)[0][::2]
f6['b'] = {'t': rnd((tt[i] - slots[0] * SL) * PS_, 3), 'cells': [rnd(odd[i, 2 * j] + odd[i, 2 * j + 1], 3) for j in range(4)]}
ax = R.axis(R.load(ROOT, 'first', 'R-SG-85', 'tune0', 4, note))
rot = np.exp(-1j * ax['theta']) / ax['step']
y = Z['y']                                                                                 # [arm row][slot]
f6['reads'] = {}
for what, part, off in (('without', 'tune0', 0), ('noise', 'tune1', 8)):
    v = (y[off:off + 8].sum(0) * rot).real[slots]
    q = R.reads(R.load(ROOT, 'first', 'R-SG-85', part, 4, note), ax, 4)
    sel = [np.nonzero((q['read'] == 12) & (q['slot'] == k))[0][0] for k in slots]
    assert np.abs(q['v'][sel] - v).max() < 1e-9
    f6['reads'][what] = rnd(v, 5)
    f6['reads']['count'], f6['reads']['n'] = [int(c) for c in q['c'][sel]], int(q['n'][sel][0])
f6['cell_reads'] = [round(float(((y[2 * j, one] + y[2 * j + 1, one]) * rot).real), 5) for j in range(4)]
D['F6'] = f6
# ====================================================================================================== F1: from one arm to a unit
FIG[0] = 'F1'
OC3, PL8, DCH, AR2 = 'part7:model3/physics/outer_components3.json', 'model/common/plan8_values.json', 'model/design/design_choice8.json', 'model/arch2/result_arch2.json'
sz = load(OC3)['arm_A85S_with_strips']['sizes_nm']
keys = dict(sheet='sheet', inner='inner_S_gate', gap='gap_between_S_gates', outer='outer_S_gate_each', strip='strip_each', slit='slit_between_strip_and_clock_gate', half='clock_gate_half_each', contact='side_contact_along_the_arm')
f1 = {'src': {
    'nm': 'part7:model3/physics/outer_components3.json: arm_A85S_with_strips / sizes_nm / as_modelled, as_to_be_built, width_of_the_sheet (the arm of the two codes; Part VII, Table 3)',
    'space': 'part7:model3/physics/outer_components3.json: strip_over_several_arms / space_between_two_arms_for_a_drawing_nm / value (a reading for a drawing, not modelled)',
    'signs, levels, trits': 'common/plan8_values.json: arm / kinds, arm / level_sets, cell / trits',
    'waves': 'src/traces_F6.npz (see F6), slot 9: clock line, arm P1 (high set) and arm P3 (low set), all with the input +1, without noise',
    'shift': 'result8_first.json, result8_second.json: T0 (0.85 ps) / a: angle of PH less angle of PL; in ps of the period of 1 ps',
    'unit': 'design/design_choice8.json: unit / cells; taps: arch2/result_arch2.json: M3_what_taps_do / per_unit_of_256_cells / "four taps, each decoded" / taps',
    'example': 'weights: the trits of the 16 cells of the test groups 1 to 16 of the first code, set R-SG-85 (one group = one row); inputs: the bits of group 1 in the slot named; counts of the first tap of the first four rows: arithmetic'},
    'nm': {k: sz['as_modelled'][v] for k, v in keys.items()}, 'nm_built': {k: sz['as_to_be_built'][v] for k, v in keys.items()}, 'width': sz['width_of_the_sheet'],
    'space': load(OC3)['strip_over_several_arms']['space_between_two_arms_for_a_drawing_nm']['value'],
    'signs': load(PL8)['arm']['kinds'], 'levels': {k: {e: v[e] for e in ('Si', 'SoL', 'SoR')} for k, v in load(PL8)['arm']['level_sets'].items()}, 'trits': load(PL8)['cell']['trits']}
nm = f1['nm']
assert nm['inner'] + 2 * nm['gap'] + 2 * nm['outer'] == nm['sheet'] == 2 * (nm['half'] + nm['slit'] + nm['strip'])
f1['shift_deg'] = {c: float(np.degrees(np.angle(complex(*D['F5']['arms']['0.85'][c]['a']['PH']) / complex(*D['F5']['arms']['0.85'][c]['a']['PL'])))) for c in CODES}
A9 = D['F6']['a']
assert D['F6']['levels'][0] == 'H' and D['F6']['levels'][4] == 'L' and D['F6']['trit'][:3] == [1, 0, -1]
i = [k for k, x in enumerate(A9['t']) if 7.90 <= x <= 10.62]
f1['waves'] = {'t': [A9['t'][k] for k in i], 'clock': [A9['clock'][k] for k in i], 'high': [A9['arms']['P1'][k] for k in i], 'low': [A9['arms']['P3'][k] for k in i]}
w = load(DCH)['unit']['cells'].split()
assert w[1:3] == ['clock', 'lines'] and w[5].startswith('rows') and w[7].startswith('cells') and w[9] == 'arms', w
f1['unit'] = dict(lines=int(w[0]), rows=int(w[4]), cells=int(w[6]), arms=int(w[8]), taps=load(AR2)['M3_what_taps_do']['per_unit_of_256_cells']['four taps, each decoded']['taps'])
rows = R.load(ROOT, 'first', 'R-SG-85', 'test1', 16, note)
T16 = [[int(rows.trit[16 * r + c, 0]) for c in range(16)] for r in range(16)]
best = None
for k in range(16):                                              # the first slot in which the four counts of the corner are all different
    b = [int(rows.g[c, k]) for c in range(16)]
    c4 = [sum(T16[r][c] * b[c] for c in range(4)) for r in range(4)]
    if best is None and len(set(c4)) == 4:
        best = dict(slot=k + 1, inputs=b, counts=c4)
f1['example'] = dict(best, trits=T16)
D['F1'] = f1
# ====================================================================================================== the end: write, compare, list
FIG[0] = ''
OUT = os.path.join(HERE, 'fc8_data.json')


def differ(a, b, path=''):
    """places where two data trees differ (numbers: by more than 1e-12 of their size)"""
    if isinstance(a, dict) and isinstance(b, dict):
        return [x for k in sorted(set(a) | set(b)) for x in (differ(a[k], b[k], path + ' / ' + str(k)) if k in a and k in b else [path + ' / ' + str(k) + ': in one only'])]
    if isinstance(a, list) and isinstance(b, list):
        return [path + ': lengths'] if len(a) != len(b) else [x for i, (p, q) in enumerate(zip(a, b)) for x in differ(p, q, path + ' / %d' % i)]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return [] if abs(a - b) <= 1e-12 * max(1.0, abs(a)) else [path + ': %r, %r' % (a, b)]
    return [] if a == b else [path + ': %r, %r' % (a, b)]


D = json.loads(json.dumps(D))
if '-check' in FLAGS:
    bad = differ(D, json.load(open(OUT, encoding='utf-8')))
    print('fc8_data.json against the stored results: %d differences' % len(bad), bad[:10])
    sys.exit(1 if bad else 0)
if '-list' in FLAGS:
    print('| file | bytes | figures |\n|---|---|---|')
    for f in sorted(FILES):
        print('| `%s` | %d | %s |' % (f, os.path.getsize(path_of(f)), ', '.join(sorted(FILES[f]))))
    sys.exit(0)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(D, f, ensure_ascii=False, separators=(',', ':'))
print('written fc8_data.json: %d bytes; %d files read' % (os.path.getsize(OUT), len(FILES)))
