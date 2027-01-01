# extract_data.py - reads the stored results of the study behind Part VIII and writes fc8_data.json (next to this script), the only data
# file that the figure scripts F2, F9, F10, F11, F12 and F15 read.  Needs Python 3 with numpy and scipy:
#     python extract_data.py [<folder that holds "model">] [-list] [-check]
# Without an argument the script looks for the folder above its own folder.  -list prints every file that was read, its size and the
# figures that need it (DATA_FILES.md); -check compares the stored fc8_data.json with the results once more and writes nothing.
#
# The file has one block for each figure.  Inside a block "src" says for every part of it where it comes from: the file, then the key in it, or
# the rule by which it was worked out.  "first" and "second" are the two codes; "design" is the design program (one program); "hot" is the
# kinetic program (one program).  Friction times are written as the study writes them, "0.85" and "0.40" (ps).
import hashlib
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

ARGS = [a for a in sys.argv[1:] if not a.startswith('-')]
FLAGS = [a for a in sys.argv[1:] if a.startswith('-')]


def find():
    d = HERE
    for _ in range(6):
        if os.path.isdir(os.path.join(d, 'model', 'first')) and os.path.isdir(os.path.join(d, 'model', 'design')):
            return d
        d = os.path.dirname(d)
    sys.exit('extract_data.py: the folder that holds "model" was not found; name it as an argument')


ROOT = ARGS[0] if ARGS else find()
FILES, CACHE, FIG = {}, {}, ['']


def note(rel):
    FILES.setdefault(rel, set()).add(FIG[0])


def path(rel):
    return os.path.join(ROOT, *rel.split('/'))


def load(rel):
    note(rel)
    if rel not in CACHE:
        CACHE[rel] = json.load(open(path(rel), encoding='utf-8'))
    return CACHE[rel]


def lines(rel):
    """a stored file of one JSON object a line"""
    note(rel)
    if rel not in CACHE:
        CACHE[rel] = [json.loads(q) for q in open(path(rel), encoding='utf-8') if q.strip()]
    return CACHE[rel]


def words(rel):
    note(rel)
    if rel not in CACHE:
        CACHE[rel] = open(path(rel), encoding='utf-8').read()
    return CACHE[rel]


def one(seq, **kw):
    """the one entry of a list whose keys have these values"""
    q = [e for e in seq if all(e.get(k) == v for k, v in kw.items())]
    if len(q) != 1:
        raise SystemExit('extract_data.py: %d entries for %r' % (len(q), kw))
    return q[0]


def near(a, b, rel=1e-9, abs_=0.0):
    if not abs(a - b) <= max(rel * max(abs(a), abs(b)), abs_):
        raise SystemExit('extract_data.py: %r is not %r' % (a, b))
    return a


CODES = ('first', 'second')
FR = (('0.85', 0.85, '85'), ('0.40', 0.40, '40'))
RES = {c: 'model/%s/result8_%s.json' % (c, c) for c in CODES}
REC = {'first': 'model/recount_first/recount8_first.json', 'second': 'model/recount_second/recount8_second.json'}
CMP = 'model/merge/compare8_codes.json'

D = {'what': 'data of the figures F2, F9, F10, F11, F12 and F15 of The Fable Computer, Part VIII, copied or worked out from the stored results of the study by extract_data.py'}

# ====================================================================================================== F9: the analogue versions
FIG[0] = 'F9'
EM2, G6, G2 = 'model/arch2/error_model2.json', 'model/design/card/g_g6.json', 'model/design/card/g_g2.json'
HOT = {'0.85': 'model/physics/p2_cell8_A_85.json', '0.40': 'model/physics/p2_cell8_A_40.json'}
f9 = {'src': {
    'table': 'result8_<code>.json: T0 / clock_sizes / g, u (read of a held cell of weight +1 along the axis, in steps, no noise); tables / clock_sizes / g_1, g_2 (sizes for one third and two thirds of a step)',
    'hot': 'physics/p2_cell8_A_85.json, p2_cell8_A_40.json (kinetic program, arms as to be built): rows, S at the read of 10.60 ps: u(g) = Re[(S(H, g) - S(L, g)) / (S(H, 1) - S(L, 1))] (the rule of that lane\'s report, P2); g_1, g_2 by the same monotone interpolation as there',
    'two_bits': 'result8_<code>.json: sets B2-SG-85, B2-SG-40 (signed sizes), B2-OO-85, B2-OO-40 (sizes from zero) / per_K / tests: reads, wrong_plain, wrong_parity, rms_v_minus_c (thirds of a step); every count and spread compared with the blind recount and with compare8_codes.json; chance = spread / root(2 x reads)',
    'one_slot': 'recount8_<code>.json: sets A8-85, A8-40 / per_K / ratio_dB_with_noise, ratio_dB_noise_free, rms_e_with_noise, rms_sum (rows of 1 to 64 cells); at 16 and 64 cells compared with result8_<code>.json; design program: design/card/g_g2.json, sets A8-85, A8-40 / per_K / ratio_dB_own_signal',
    'long': 'design/card/g_g6.json: cases / ratio_dB_from_single_cells, its chance, ratio_dB_fixed_error_alone, against periods, scatter_of_the_lengths, trim (design program)',
    'line': 'design/card/g_g6.json: line_of_part_III_dB (external: Part III, Section 5.1; the same number in arch2/error_model2.json: yardstick / Part_III)',
    'dot': 'arch2/error_model2.json: versions / D4, D16, A2-K4, A2, A8 / cases / error_dB_at_yardstick_42_5 (equal arms: the two codes at 353 K; hot arms with a read of one and of three carrier periods), whole_budget / rows (tolerances "middle", no trim and trimmed) / versions / one period, three periods / error_dB'},
    'table': {}, 'hot': {}, 'two_bits': {}, 'one_slot': {}, 'long': {}, 'dot': {}}


def recounted(code, name, K, t):
    """the counts and the spread of a result file against the blind recount of that code and against the comparison of the two codes"""
    r = one([p for p in one(load(REC[code])['sets'], name=name)['per_K'] if p['K'] == K][0]['tests'], noise_scale=1)
    m = one([p for p in one(load(CMP)['sets'], name=name)['per_K'] if p['K'] == K][0]['tests'], noise_scale=1)[code]
    for k in ('reads', 'wrong_plain', 'wrong_parity'):
        if not (t.get(k) == r.get(k) == m.get(k)):
            raise SystemExit('extract_data.py: %s, %s, K = %d, %s: result %r, recount %r, comparison %r' % (code, name, K, k, t.get(k), r.get(k), m.get(k)))
    near(t['rms_v_minus_c'], r['rms_v_minus_c'], abs_=1e-12)


for fr, frv, tag in FR:
    f9['table'][fr] = {}
    for c in CODES:
        t = one(load(RES[c])['T0'], friction_ps=frv)
        cs = t['clock_sizes']
        tb = load(RES[c])['tables']['clock_sizes']
        tb = tb.get('tables', tb)[fr]
        f9['table'][fr][c] = dict(g=cs['g'], u=cs['u'], g_1=tb['g_1'], g_2=tb['g_2'])
        for k, v in zip(cs['u'], tb['u']):
            near(k, v, abs_=1e-12)
        for s in ('B2-SG-', 'B2-OO-'):
            near(one(load(RES[c])['sets'], name=s + tag)['g_1'], tb['g_1'])
            near(one(load(RES[c])['sets'], name=s + tag)['g_2'], tb['g_2'])
    A = load(HOT[fr])
    ix = {r['name']: i for i, r in enumerate(A['rows'])}
    assert A['reads'][0] == 10.6 and abs(A['clock'] - {'0.85': 0.26, '0.40': 0.375}[fr]) < 1e-12
    S = lambda n: complex(*A['S'][ix[n]][0])
    st = S('H g 1.000') - S('L g 1.000')
    G = [0.0, 0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8, 1.0]
    U = [0.0] + [((S('H g %.3f' % g) - S('L g %.3f' % g)) / st).real for g in G[1:]]
    from scipy.interpolate import PchipInterpolator
    inv = PchipInterpolator(U, G)
    f9['hot'][fr] = dict(g=G, u=U, g_1=float(inv(1 / 3)), g_2=float(inv(2 / 3)))
    want = {'0.85': (0.348, 0.616), '0.40': (0.290, 0.517)}[fr]                                    # the lane's report, P2
    assert abs(f9['hot'][fr]['g_1'] - want[0]) < 6e-4 and abs(f9['hot'][fr]['g_2'] - want[1]) < 6e-4
    for base in ('B2-SG', 'B2-OO'):
        name = '%s-%s' % (base, tag)
        f9['two_bits'][name] = {}
        for c in CODES:
            f9['two_bits'][name][c] = []
            for pk in one(load(RES[c])['sets'], name=name)['per_K']:
                t = one(pk['tests'], noise_scale=1)
                recounted(c, name, pk['K'], t)
                assert pk['noise_free']['wrong_plain'] == 0
                f9['two_bits'][name][c].append(dict(K=pk['K'], reads=t['reads'], plain=t['wrong_plain'], parity=t.get('wrong_parity'), spread=t['rms_v_minus_c'], chance=t['rms_v_minus_c'] / math.sqrt(2 * t['reads'])))
    name = 'A8-' + tag
    f9['one_slot'][fr] = {}
    for c in CODES:
        r = one(load(REC[c])['sets'], name=name)['per_K']
        for pk in one(load(RES[c])['sets'], name=name)['per_K']:
            q = one(r, K=pk['K'])
            near(q['ratio_dB_with_noise'], pk['ratio_dB_with_noise'], abs_=1e-9)
            near(q['ratio_dB_noise_free'], pk['ratio_dB_noise_free'], abs_=1e-6)
            assert q['reads'] == pk['reads']
        f9['one_slot'][fr][c] = [dict(K=q['K'], reads=q['reads'], dB=q['ratio_dB_with_noise'], free=q['ratio_dB_noise_free'], error=q['rms_e_with_noise'], signal=q['rms_sum'],
                                      chance=20 * math.log10(1 + 1 / math.sqrt(2 * q['reads'])),
                                      dB_expected_signal=10 * math.log10(q['K'] * 0.2239651416122 / q['rms_e_with_noise'] ** 2)) for q in r]
    g = one(load(G2)['sets'], name=name)
    f9['one_slot'][fr]['design'] = [dict(K=q['K'], reads=q['reads'], dB=q['ratio_dB_own_signal'], chance=q['chance_dB'], dB_expected_signal=q['ratio_dB_expected_signal']) for q in g['per_K'] if q['K'] <= 64]
    L = {}
    for key, sc, tr in (('equal', 0.0, '-'), ('half_trimmed', 0.005, 'longer arm trimmed'), ('one_trimmed', 0.01, 'longer arm trimmed'), ('one_plain', 0.01, 'no trim')):
        q = sorted([e for e in load(G6)['cases'] if e['friction_ps'] == frv and e['scatter_of_the_lengths'] == sc and e['trim'] == tr], key=lambda e: e['periods'])
        assert [e['periods'] for e in q] == [1, 3, 8, 16, 29, 32, 52, 64] and all(e['lost'] == 0 for e in q)
        L[key] = dict(periods=[e['periods'] for e in q], dB=[e['ratio_dB_from_single_cells'] for e in q], chance=[e['ratio_dB_from_single_cells_chance'] for e in q], fixed=q[-1]['ratio_dB_fixed_error_alone'])
    f9['long'][fr] = L
f9['line'] = load(G6)['line_of_part_III_dB']
assert f9['line'] == 42.5 and load(EM2)['yardstick']['Part_III'].startswith('42.5 dB')
for v in ('D4', 'D16', 'A2-K4', 'A2', 'A8'):
    f9['dot'][v] = {}
    for fr, frv, tag in FR:
        cs = [q for q in load(EM2)['versions'][v]['cases'] if q['friction_ps'] == frv]
        pick = lambda w: [q for q in cs if q['case'].endswith(w)]
        cold = {c: pick("arms' own thermal noise at 353 K, equal arms, ideal reader; %s code" % c)[0]['error_dB_at_yardstick_42_5'] for c in CODES}
        hot = [pick('own noise of hot arms, equal arms, ideal reader, a read of %s' % w)[0]['error_dB_at_yardstick_42_5'] for w in ('one period', 'three periods')]
        q = dict(cold=cold, equal=hot)
        for key, tr in (('trimmed', 'trimmed'), ('plain', 'no trim')):
            r = one(load(EM2)['whole_budget']['rows'], friction_ps=frv, tolerances='middle', trim=tr)['versions'][v]
            q[key] = [r[w]['error_dB'] for w in ('one period', 'three periods')]
            q[key + '_wrong_per_token'] = [r[w].get('wrong_reads_per_token') for w in ('one period', 'three periods')]
        f9['dot'][v][fr] = q
D['F9'] = f9

# ====================================================================================================== F11: what errors do in a small ternary network
FIG[0] = 'F11'
ERR, G1B = 'model/err/result_err.json', 'model/err/card/g1b_cases.jsonl'
NETS = (('4 x 256', None), ('6 x 384', 't6x384'), ('8 x 512', 't8x512'))
f11 = {'src': {
    'sweep': 'err/result_err.json: D1 / rates, keys "rate D16 p=..." (rows of 16 cells, parity rule): kl / mean, sd (20 draws), same_top / mean; reads per byte = reads / (20 draws x 16 windows x 256 positions)',
    'floor': 'err/result_err.json: network / base / 8-bit blocks (odd form) against no 8-bit blocks / kl; 32-bit against 64-bit numbers: err/card/g4_table.json, row "the same pass in 64-bit against 32-bit floats"',
    'whitepaper': 'err/result_err.json: yardsticks / whitepaper / range_named_in_the_plan (published work: the whitepaper, p. 6; per token, not per byte)',
    'cases': 'err/result_err.json: D1 / cases and err/card/g1b_cases.jsonl (second sitting): wrong_reads, reads, kl, same_top. Taps of 4 cells read four times as often as rows of 16, so their share of wrong reads stands at 4 times its value on the axis for rows of 16',
    'dense': 'err/result_err.json: D1 / analogue (one slot per activation, normal noise): kl, same_top; dB on the scale of the machine arithmetic',
    'dense_cases': 'cold arms: err/card/g1b_cases.jsonl (first code, full size) and err/result_err.json (second code), sets A8, K = 16; hot arms: err/card/g1b_cases.jsonl, "hot arms, kinetic noise"; their dB: arch2/error_model2.json, versions / A8 / cases',
    'seeds': 'err/result_err.json: D2 / last (T = 1.00) / equal_noise, unit_noise / kl_ref_to_got; second program: check/out/c2_seeds_last.json: last / equal, unit / kl_ref_to_got; D2 / seeds: runs, identical_runs',
    'codes': 'err/result_err.json: D3 / code_closed_forms / rows (wrong_results, reads_per_result), arithmetic of one read; the same from a second program: check/out/c3_codes.json; waiting of rows on the same clock lines: check/out/c3b_repeat.json / slots',
    'sizes': 'first network: err/result_err.json (D1 / rates, analogue, single_read; network / base); the two larger ones: err/card/eval_t6x384.jsonl, eval_t8x512.jsonl (the same keys), single_t6x384.json, single_t8x512.json'}}
E = load(ERR)
rate = [q for q in E['D1']['rates'] if q['key'].startswith('rate D16')]
RPB = rate[0]['reads'] / (20 * 16 * 256)
assert RPB == E['D1']['single_read']['reads_per_token_D16'] == 1343488                                # 2,686,976 ternary weights x 8 bits / 16 cells
f11['reads_per_byte'] = RPB
f11['sweep'] = [dict(p=float(q['key'].split('p=')[1]), kl=q['kl']['mean'], sd=q['kl']['sd'], top=1 - q['same_top']['mean'], wrong=q['wrong_reads']) for q in rate]
G4 = load('model/err/card/g4_table.json')
f64 = [r for r in G4['rows'] if r['what'].startswith('the same pass in 64-bit')][0]['cells'][0]
f11['floor'] = [float(re.match(r'([0-9.e+-]+)', f64).group(1)), E['network']['base']['8-bit blocks (odd form) against no 8-bit blocks']['kl']]
f11['whitepaper'] = E['yardsticks']['whitepaper']['range_named_in_the_plan']
C1 = {q['key']: q for q in E['D1']['cases']}
C2 = {q['key']: q for q in lines(G1B)}


def case(q, times=1.0):
    return dict(key=q['key'], p=times * q['wrong_reads'] / q['reads'], share=q['wrong_reads'] / q['reads'], wrong=q['wrong_reads'], reads=q['reads'], kl=q['kl']['mean'], sd=q['kl']['sd'], top=1 - q['same_top']['mean'])


f11['cases'] = {
    'hot': {'0.40': case(C2['D16 0.40 ps hot arms, kinetic noise, read of one period'])},
    'one_percent': {fr: {c: case(C1['D16 %s ps code %s, set U' % (fr, c)]) for c in CODES} for fr, _, _ in FR},
    'two_percent': {fr: case(C2['D16 %s ps arms 2.0 %% unequal, no trim, kinetic hot noise' % fr]) for fr, _, _ in FR},
    'published': {fr: case(C1['D4 %s ps physics reader A, 1 slot per read' % fr], 4.0) for fr, _, _ in FR}}
f11['not_expected'] = {fr: C1.get('D16 %s ps code first, set R-SG-%s' % (fr, tag), {}).get('rate_normal_estimate') for fr, _, tag in FR}
f11['not_expected_hot_85'] = C2['D16 0.85 ps hot arms, kinetic noise, read of one period'].get('rate_normal_estimate')
f11['dense'] = [dict(dB=float(q['key'].split()[1]), kl=q['kl']['mean'], sd=q['kl']['sd'], top=1 - q['same_top']['mean']) for q in E['D1']['analogue']]
A8 = load(EM2)['versions']['A8']['cases']
f11['dense_cases'] = {}
for fr, frv, tag in FR:
    dB = lambda w: [q for q in A8 if q['friction_ps'] == frv and w in q['case']][0]['error_dB_at_yardstick_42_5']
    f11['dense_cases'][fr] = {}
    for nm, q, w in (('first', C2['A8 %s ps code first, set A8-%s, K = 16 | files of 17:00' % (fr, tag)], 'ideal reader; first code'), ('second', C1['A8 %s ps code second, set A8-%s, K = 16' % (fr, tag)], 'ideal reader; second code'),
                     ('hot', C2['A8 %s ps hot arms, kinetic noise' % fr], 'hot arms, equal arms, ideal reader, a read of one period')):
        f11['dense_cases'][fr][nm] = dict(dB=dB(w), kl=q['kl']['mean'], sd=q['kl']['sd'], top=1 - q['same_top']['mean'])
CK = load('model/check/out/c2_seeds_last.json')
f11['seeds'] = {'kl': [], 'again': []}
for key, w in (('last T=1.00 no filter', 'no filter'), ('last T=1.00 top-k 20, top-p 0.95', 'filter')):
    q, k = one(E['D2']['last'], key=key), one(CK['last'], key=key)
    f11['seeds']['kl'].append(dict(what=w, equal=q['equal_noise']['kl_ref_to_got'], unit=q['unit_noise']['kl_ref_to_got'], equal_check=k['equal']['kl_ref_to_got'], unit_check=k['unit']['kl_ref_to_got'],
                                   size=q['equal_noise']['sigma'], sigma_cell=q['unit_noise']['sigma_cell']))
for k in ('seed: same again', 'noise again 30 dB', 'noise again 20 dB'):
    q = E['D2']['seeds'][k]
    f11['seeds']['again'].append(dict(what=k, runs=q['runs'], identical=q['identical_runs']))
rows = E['D3']['code_closed_forms']['rows']
f11['codes'] = {w: [[q['sigma_row_steps'], q['wrong_results'], q['reads_per_result']] for q in rows if q['way'] == w and q['sigma_row_steps'] <= 0.5] for w in ('plain', 'parity', 'detect, repeat')}
for q in load('model/check/out/c3_codes.json')['closed_forms']:
    if q['way'] in f11['codes'] and q['sigma'] <= 0.5:
        near([v for v in f11['codes'][q['way']] if v[0] == q['sigma']][0][1], q['mine'], rel=1e-9)
f11['waiting'] = {str(q['sigma']): dict(unit=q['slots']['a unit, 16 rows on the lines'], matrix=q['slots']['FFN gate and up, rows of 16 (2 x 17,408 x 320)'], row=q['slots']['one row']) for q in load('model/check/out/c3b_repeat.json')['rows']}
WB = {(q['friction_ps'], q['tolerances'], q['trim']): q['versions']['D16'] for q in load(EM2)['whole_budget']['rows']}
HOTF = {fr: [q for q in load(EM2)['versions']['D16']['cases'] if q['friction_ps'] == frv and q['case'].endswith('hot arms, equal arms, ideal reader, a read of one period')][0]['F'] for fr, frv, _ in FR}
f11['row16_noise'] = {fr: dict(hot=1 / HOTF[fr], hot_no_trim=1 / WB[(frv, 'middle', 'no trim')]['one period']['F']) for fr, frv, _ in FR}
f11['sizes'] = {'nets': [], 'series': {}}
PAR = [r for r in G4['rows'] if r['what'].startswith('parameters')][0]['cells']
for (nm, tag), par in zip(NETS, PAR):
    f11['sizes']['nets'].append(dict(name=nm, parameters=int(par.split(';')[0].replace(',', ''))))
get = {}
get['4 x 256'] = {q['key']: q for q in E['D1']['rates'] + E['D1']['analogue'] + [E['network']['base']]}
sing = {'4 x 256': E['D1']['single_read']}
for nm, tag in NETS[1:]:
    get[nm] = {q['key']: q for q in lines('model/err/card/eval_%s.jsonl' % tag) if q.get('key')}
    sing[nm] = load('model/err/card/single_%s.json' % tag)
for key, w in (('rate D16 p=1e-01', 'p1'), ('rate D16 p=1e-02', 'p2'), ('rate D16 p=1e-03', 'p3'), ('analogue 42.5 dB', 'line'), ('analogue 20.0 dB', 'dB20')):
    f11['sizes']['series'][w] = [[get[nm][key]['kl']['mean'], get[nm][key]['kl']['sd'], 1 - get[nm][key]['same_top']['mean']] for nm, _ in NETS]
f11['sizes']['series']['blocks'] = [[get[nm]['base']['8-bit blocks (odd form) against no 8-bit blocks']['kl'], 0.0, 1 - get[nm]['base']['8-bit blocks (odd form) against no 8-bit blocks']['same_top']] for nm, _ in NETS]
f11['sizes']['series']['one_wrong'] = [[sing[nm]['any_read']['mean_total_kl'], sing[nm]['any_read']['standard_error'], sing[nm]['any_read']['share_that_changes_a_top_token']] for nm, _ in NETS]
D['F11'] = f11

# ====================================================================================================== F15: the row as a line, the reader, the hot cell, power at 1 THz
FIG[0] = 'F15'
AR2, LIN, RDR, NSE = 'model/arch2/result_arch2.json', 'model/physics/p3_line8.json', 'model/physics/p3_reader8.json', 'model/physics/p2_noise_summary.json'
f15 = {'src': {
    'line': 'physics/p3_line8.json: rows (tap "middle") / K, length_um, rms_error_as_it_is_steps; r, c, l (resistance, capacitance and inductance per um): quarter wave = (pi / 2) / Im root((r + i w l) i w c) at 1 THz, the formula of p3_line8.py (field calculation and arithmetic)',
    'noise': 'physics/p2_noise_summary.json: cell_spread_1_period (kinetic program with noise), times the root of the number of cells',
    'slots': 'physics/p3_reader8.json: wanted (reader A): K, taps, slots for one wrong read in 10^9, with the middle budget of fixed errors and a trim; arch2/result_arch2.json: M3_versions, D4, "less than one wrong read per token" / slots (each tap of 4 cells decoded by itself)',
    'ideal': 'physics/p3_reader8.json: table (reader A, K = 1, one slot) / F_arms_only (three carrier periods): cells = (F of one cell / 6.11)^2, whole cells (rounded down, so that the limit is kept), arithmetic of this script; 6.11 is one wrong read in 10^9 for a normal law',
    'strip': 'physics/p3_line8.json: largest_K (tap "middle", as it is)',
    'cell': 'codes: result8_<code>.json: T0 / step; sets R-SG, K = 1, test reads at thermal noise: F = 0.5 / rms_v_minus_c; hot cell: physics/p2_cell8_A_*.json: S and T at the read of 10.60 ps, full clock; F: p2_noise_summary.json / F_plain_cell_1_period, F_plain_cell_3_periods',
    'power': 'arch2/result_arch2.json: M3_energy_by_part (D4, trimmed, less than one wrong read per token, held, 32k) / at_1_THz, from_the_supply; M4_perfect_reader / at_the_gates_J, from_the_supply_J; inputs / efficiency_of_the_1_THz_source, graphics_card'},
    'line': {}, 'slots': {}, 'ideal': {}, 'cell': {}, 'power': {}, 'noise': {}}
import cmath
L8 = load(LIN)
for nm, key in (('plain, 46 x 20 nm', 'plain'), ('head A, 200 x 100 nm', 'A'), ('head B, 300 x 150 nm', 'B')):
    q = [r for r in L8['rows'] if r['strip'] == nm and r['tap'] == 'middle']
    w = 2 * math.pi * 1e12
    g = cmath.sqrt((q[0]['r'] + 1j * w * q[0]['l'] * 1e-12) * 1j * w * q[0]['c'] * 1e-15)
    lk = one(L8['largest_K'], strip=nm, tap='middle')
    f15['line'][key] = dict(K=[r['K'] for r in q], length=[r['length_um'] for r in q], error=[r['rms_error_as_it_is_steps'] for r in q], quarter_um=math.pi / 2 / g.imag, largest_K=[lk['as_it_is_0.057'], lk['as_it_is_0.080']])
for key, want in (('plain', 7), ('A', 21), ('B', 22)):
    assert round(f15['line'][key]['quarter_um']) == want                                       # as printed in p3_line8.out
f15['pitch_um'] = L8['pitch_um']
F9 = lambda x: math.erfc(x / math.sqrt(2))
lo, hi = 1.0, 20.0
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if F9(mid) > 1e-9 else (lo, mid)
f15['F_1e9'] = lo
NS, R8 = load(NSE), load(RDR)
AR = load(AR2)
for fr, frv, tag in FR:
    f15['noise'][fr] = NS[fr]['cell_spread_1_period']
    q = [r for r in R8['wanted'] if r['reader'] == 'A' and r['friction_ps'] == fr]
    v = one(AR['M3_versions']['rows'], version='D4', friction_ps=fr, trimmed=True)['targets']['less than one wrong read per token']
    f15['slots'][fr] = dict(one_tap=[[r['slots'], r['K']] for r in q if r['taps'] == 1], four_taps=[r['slots'] for r in q if r['K'] == 16 and r['taps'] == 4][0], each_tap=v['slots'])
    fa = one(R8['table'], reader='A', friction_ps=fr, K=1, slots=1)['F_arms_only']
    f15['ideal'][fr] = dict(F_one_cell=fa, cells_not_rounded=(fa / f15['F_1e9']) ** 2, cells=math.floor((fa / f15['F_1e9']) ** 2))
    A = load(HOT[fr])
    ix = {r['name']: i for i, r in enumerate(A['rows'])}
    S = lambda n: complex(*A['S'][ix[n]][0])
    c = {}
    for code in CODES:
        t = [t for t in [p for p in one(load(RES[code])['sets'], name='R-SG-' + tag)['per_K'] if p['K'] == 1][0]['tests'] if t['noise_scale'] == 1][0]
        c[code] = dict(step=one(load(RES[code])['T0'], friction_ps=frv)['step'], F=0.5 / t['rms_v_minus_c'], reads=t['reads'], T=353.0)
    c['hot'] = dict(step=abs(S('H g 1.000') - S('L g 1.000')), T=[A['T'][ix['L g 1.000']][0], A['T'][ix['H g 1.000']][0]], F=NS[fr]['F_plain_cell_1_period'], F3=NS[fr]['F_plain_cell_3_periods'])
    f15['cell'][fr] = c
    e = one(AR['M3_energy_by_part']['rows'], version='D4', trimmed=True, target='less than one wrong read per token', weights='held', context='32k')['friction'][fr]
    pr = AR['M4_perfect_reader']['value'][fr]
    f15['power'][fr] = dict(clock=[e['at_1_THz']["arms' clock"], e['from_the_supply']["arms' clock"]], oscillators=[e['at_1_THz']['oscillators'], e['from_the_supply']['oscillators of the mixers']], ideal=[pr['at_the_gates_J'], pr['from_the_supply_J']], slots=e['slots'])
f15['efficiency'] = AR['inputs']['efficiency_of_the_1_THz_source']['value']
f15['card_J'] = AR['inputs']['graphics_card']['value']
# three readers for one tap of 4 cells (the machine arithmetic, Part IV's pumped pair, light), per read
PHO = load('model/photon/result_photon.json')['V3']['three_readers']
PP15 = load('model/pump/result_pump.json')['tables']['U4_table']
f15['src']['readers'] = 'photon/result_photon.json: V3 / three_readers / <friction time> (electronic, pumped_pair, light: slots, reader_at_the_devices_pJ, reader_from_the_supply_pJ); light as the range from "flashes on the crest (k 1)" to "two lasers 1 THz apart and a slow detector (k 2)"; compared here with arch2/result_arch2.json (oscillators, amplifiers and converters of D4 over the reads of a token) and with pump/result_pump.json (U4_table: reader pairs, latches and pump of the readers over the reads of a token; source of 0.8e-6)'
f15['readers'] = {}
v15 = one(PP15['versions'], version='held, taps of 4, trimmed')
for fr, _, _ in FR:
    q = PHO[fr]
    n_ = one(AR['M3_versions']['rows'], version='D4', friction_ps=fr, trimmed=True)['reads_per_token']
    e = one(AR['M3_energy_by_part']['rows'], version='D4', trimmed=True, target='less than one wrong read per token', weights='held', context='32k')['friction'][fr]
    rest = e['from_the_supply']['amplifiers'] + e['from_the_supply']['converters']
    near(q['electronic']['reader_at_the_devices_pJ'], (e['at_1_THz']['oscillators'] + rest) / n_ * 1e12, rel=1e-6)
    near(q['electronic']['reader_from_the_supply_pJ'], (e['from_the_supply']['oscillators of the mixers'] + rest) / n_ * 1e12, rel=1e-6)
    j, w = v15[fr]['J'], v15[fr]['pump_J_at_2THz']['readers']
    pub = [k for k in q['pumped_pair'] if k.startswith('published kind of pump source')][0]
    near(q['pumped_pair']['reader_at_the_devices_pJ'], (j['reader_pairs'] + j['latches'] + w) / n_ * 1e12, rel=1e-6)
    near(q['pumped_pair'][pub]['reader_from_the_supply_pJ'], (j['reader_pairs'] + j['latches'] + w / 0.8e-6) / n_ * 1e12, rel=1e-6)
    assert q['electronic']['slots'] == e['slots'] and q['pumped_pair']['slots'] == v15[fr]['slots_per_read']
    row = {'electronic': dict(slots=[q['electronic']['slots']], device=[q['electronic']['reader_at_the_devices_pJ']], supply=[q['electronic']['reader_from_the_supply_pJ']]),
           'pair': dict(slots=[q['pumped_pair']['slots']], device=[q['pumped_pair']['reader_at_the_devices_pJ']], supply=[q['pumped_pair'][pub]['reader_from_the_supply_pJ']])}
    for nm, vl in (('light_130', '130 V um'), ('light_40', '40 V um')):
        k1 = [k for k in q['light'] if k.startswith(vl + ' |') and k.endswith('(k 1)')]
        k2 = [k for k in q['light'] if k.startswith(vl + ' |') and k.endswith('(k 2)')]
        assert len(k1) == len(k2) == 1
        a_, b_ = q['light'][k1[0]], q['light'][k2[0]]
        row[nm] = dict(slots=[a_['slots'], b_['slots']], device=[a_['reader_at_the_devices_pJ'], b_['reader_at_the_devices_pJ']], supply=[a_['reader_from_the_supply_pJ'], b_['reader_from_the_supply_pJ']])
    f15['readers'][fr] = row
D['F15'] = f15

# ====================================================================================================== F10: weights held in the gates, swapped, or in between
FIG[0] = 'F10'
P5, P8, SRC2 = 'model/physics/p5_hold8.json', 'model/physics/outer_components8.json', 'model/arch2/sources.md'
f10 = {'src': {
    'forms': 'arch2/result_arch2.json: M3_three_forms / rows (version D4 = digital, taps of 4 cells; trimmed; less than one wrong read per token; 32 k of context, 3 TB/s): units, cells, taps, cells_mm2 (200 nm of space on all sides), chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2, chip_mm2_with_the_sources_on_it (both at the rate that the memory allows), weights_Gbit_s_per_unit, a_weight_stays_ns; "back": reads back to back, "ns": one sign per nanosecond',
    'marks': 'arch2/result_arch2.json: M5 / capacity / cm2 (a whole wafer used as one chip, published work, search excerpts); arch2/sources.md no. 8: 815 mm2 (a chip that holds an 8-billion model, published work)',
    'traffic': 'arch2/result_arch2.json: M6 / rows (weights_GB_per_token, KV_GB, traffic_swapped_GB, traffic_held_GB, tok_s_swapped_3TBs, tok_s_held_3TBs); state = held traffic less KV cache; shared by 16 requests: memory / value / in_between divided by 8 x 4 pJ per byte; its bound = 3 TB/s over that traffic, compared with M6 / sixteen_requests',
    'one_prompt': 'arch2/result_arch2.json: M6 / one_prompt / share_of_held (16 tokens of one prompt)',
    'gates': 'physics/p5_hold8.json: inner (step_mV, charge_fC, electrons), trim_bits; physics/outer_components8.json: parts "holder of a weight", "trim of the longer arm", "drivers for swapped weights" (their texts); arch2/result_arch2.json: single_numbers / M1_numbers / A12 (settings_GB_saved, slots, J_per_token_supply: trimmed, no trim)'},
    'forms': {}, 'traffic': []}
AR = load(AR2)
for nm, form in (('held', 'held'), ('shared', 'in between (16 requests)'), ('swapped', 'swapped')):
    f10['forms'][nm] = {}
    for fr, frv, tag in FR:
        f10['forms'][nm][fr] = {}
        for key, w in (('back', 'back to back'), ('ns', 'one sign per ns')):
            r = one(AR['M3_three_forms']['rows'], form=form, version='D4', trimmed=True, friction_ps=fr, input=w)
            assert abs(r['cells'] / r['units'] - 256) < 1e-6
            f10['forms'][nm][fr][key] = dict(cells=r['cells'], units=r['units'], taps=r['taps'], cells_mm2=r['cells_mm2'], heat_mm2=r['chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2'], sources_mm2=r['chip_mm2_with_the_sources_on_it'],
                                             Gbit_s=r.get('weights_Gbit_s_per_unit'), stays_ns=r.get('a_weight_stays_ns'), slots=r['slots_per_read'], bound=r['tokens_per_s_memory_bound'], per_stream=r['tokens_per_s_per_stream'])
f10['wafer_mm2'] = 100.0 * AR['M5']['capacity']['cm2']
m = re.search(r'22 February 2026: (\d+) mm2 in 6 nm', words(SRC2))
f10['chip_mm2'] = float(m.group(1))
W_ = AR['M6']['weights_GB_per_token']
for q in AR['M6']['rows']:
    near(q['traffic_swapped_GB'] - q['traffic_held_GB'], W_, rel=1e-9)
    sh = AR['memory']['value'][q['context']]['in_between'] / (8 * 4e-12) / 1e9
    near(AR['memory']['value'][q['context']]['held'] / (8 * 4e-12) / 1e9, q['traffic_held_GB'], rel=1e-9)
    near(sh, q['traffic_held_GB'] + W_ / 16, rel=1e-6)
    f10['traffic'].append(dict(context=q['context'], weights=W_, state=q['traffic_held_GB'] - q['KV_GB'], KV=q['KV_GB'], swapped=q['traffic_swapped_GB'], held=q['traffic_held_GB'], shared=sh, share_removed=q['share_removed'],
                               bound=dict(swapped=q['tok_s_swapped_3TBs'], held=q['tok_s_held_3TBs'], shared=3000.0 / sh)))
near(f10['traffic'][1]['bound']['shared'], AR['M6']['sixteen_requests']['tok_s'], rel=1e-6)
f10['one_prompt'] = AR['M6']['one_prompt']['share_of_held']
H5 = load(P5)
parts = {q['part']: q for q in load(P8)['parts']}
a12 = AR['single_numbers']['M1_numbers']['A12']
t = parts['holder of a weight, one per arm']
lv = re.match(r'two levels, (\d+) and (\d+) mV, right within (\d+) to (\d+) mV', t['must_do'])
dr = parts['drivers for swapped weights']
tr = parts['trim of the longer arm of each cell']
f10['gates'] = dict(low_mV=int(lv.group(1)), high_mV=int(lv.group(2)), within_mV=[int(lv.group(3)), int(lv.group(4))], step_mV=H5['inner']['step_mV'], charge_fC=H5['inner']['charge_fC'], electrons=H5['inner']['electrons'],
                    latch_um2=float(re.search(r'latch of six transistors, ([0-9.]+) um2', t['published']).group(1)), arm_um2=float(re.search(r'under an arm of ([0-9.]+) um2', t['remark']).group(1)),
                    trim_bits=H5['trim_bits'], trim_mV=[int(x) for x in re.search(r'(\d+) to (\d+) mV rms', tr['must_do']).groups()], settings_GB=a12['settings_GB_saved'],
                    no_trim_J={fr: a12['J_per_token_supply'][fr][1] - a12['J_per_token_supply'][fr][0] for fr, _, _ in FR}, slots={fr: a12['slots'][fr] for fr, _, _ in FR},
                    nodes_per_unit=int(re.search(r'on (\d+) inner gates', dr['must_do']).group(1)), driver_ps=[int(x) for x in re.search(r'yes with (\d+) to (\d+) ps', dr['will_do']).groups()], edge_ps=float(re.search(r'within ([0-9.]+) ps', dr['must_do']).group(1)))
D['F10'] = f10

# ====================================================================================================== F2: what one token asks
FIG[0] = 'F2'
WK, CW, ARP = 'model/arch/out/work8.json', 'model/check/out/c1_workload.json', 'model/arch/REPORT.md'
f2 = {'src': {
    'matrices': 'arch/out/work8.json: matrices (outputs, inputs, per_token, macs; external: Part III, Table T4, for the version of September 2026; the whitepaper of 2.5 confirms the sums of these shapes), cells_per_block, totals; the same products from the independent check: check/out/c1_workload.json: workload',
    'whitepaper': 'check/out/c1_workload.json: whitepaper (billions of parameters, p. 3); arch/REPORT.md, "What the whitepaper of 2.5 states and does not state" (blocks, shares of attention, groups of 128 with 16-bit scales, bits per weight, size, length of context; p. 3)',
    'traffic': 'arch2/result_arch2.json: M6 / rows, weights_GB_per_token (KV cache in 16-bit numbers: assumed by Part III)',
    'unit': 'arch2/result_arch2.json: M3_three_forms (held: cells, units, taps), M3_versions (D4: reads_per_token)',
    'assumed': 'arch/REPORT.md (Words, Section "What the whitepaper of 2.5 states and does not state"): blocks of 32 activations of 8 bits with one scale are Part III\'s assumption (its Section 3.1); the odd form 2a - 255 is a proposal of the machine arithmetic (its Method)'}}
WJ, CJ = load(WK), load(CW)
AR = load(AR2)
f2['matrices'] = WJ['matrices']
tot = WJ['totals']
for a, b in (('ternary_macs_per_token', 'products'), ('activation_blocks_times_rows', 'block_sums_of_32'), ('weight_groups_of_128', 'group_scales_of_128'), ('output_values', 'outputs'), ('input_values_distinct', 'input_values_different'), ('matrix_steps_one_after_another', 'matrix_steps')):
    assert tot[a] == CJ['workload'][b]
f2['totals'] = tot
f2['cells_per_block'] = {k: WJ['cells_per_block'][k] for k in ('GDN_block', 'attention_block', 'LM_head', 'LM_head_in_blocks')}
f2['whitepaper'] = CJ['whitepaper']
t = words(ARP)
m = re.search(r'mix of about (\d+) % linear and\s+(\d+) % full attention, (\d+) K tokens of context, ternary weights in groups of (\d+) with (\d+)-bit scales in a Hadamard basis, ([0-9.]+)\s+bits per weight, ([0-9.]+) GB \(p\. (\d+)\)', t)
f2['format'] = dict(zip(('linear_percent', 'full_percent', 'context_K', 'group', 'scale_bits', 'bits_per_weight', 'file_GB', 'page'), [float(x) for x in m.groups()]))
f2['traffic'] = [dict(context=q['context'], weights=AR['M6']['weights_GB_per_token'], KV=q['KV_GB'], state=q['traffic_held_GB'] - q['KV_GB'], all=q['traffic_swapped_GB'], held=q['traffic_held_GB'], share_removed=q['share_removed']) for q in AR['M6']['rows']]
h = one(AR['M3_three_forms']['rows'], form='held', version='D4', trimmed=True, friction_ps='0.85', input='back to back')
f2['unit'] = dict(cells=h['cells'], units=h['units'], taps=h['taps'], reads=one(AR['M3_versions']['rows'], version='D4', friction_ps='0.85', trimmed=True)['reads_per_token'])
f2['activations_MB'] = WJ['input_data']['rows'][1]['activations_distinct_MB']
D['F2'] = f2

# ====================================================================================================== F12: the energy account, what would have to be true, tokens per second
FIG[0] = 'F12'
PUMP = 'model/pump/result_pump.json'
f12 = {'src': {
    'common, chain': 'arch2/result_arch2.json: M3_energy_by_part / rows (D4 = digital, taps of 4 cells; trimmed; less than one wrong read per token; held; 32 k): from_the_supply (memory traffic, host, adders; oscillators, arms\' clock, converters, amplifiers)',
    'pumped': 'pump/result_pump.json: U4_table / versions "held, taps of 4, trimmed": J (reader_pairs, line_pairs, latches), pump_J_at_2THz / all, J_without_pump, J_ideal_pump, J_laser_source (a source that turns 0.8e-6 of its supply into the wave), J_if_0p2_percent, efficiency_for_the_card, tokens_per_s_at_253_W; the parts of the pump at each source: pump_J_at_2THz divided by the efficiency (arithmetic here, compared with the sums)',
    'totals': 'arch2/result_arch2.json: M3_energy_by_part / sum_supply (held; swapped; no trim; A2 = two bits per slot), M3_A8 (42.5 dB by noise alone, J_per_token_supply, plus memory traffic and host), M8_numbers / ideal_reader (arms\' clock, memory, host)',
    'exists': 'arch2/result_arch2.json: M5 / rows (graphics card: external, Part III 3.1, and two inferred values; NorthPole, 16 cards; NorthPole, 84 cards in 6 servers; Taalas HC1; J_per_token = scaled to 25.6e9 products)',
    'need': 'arch2/result_arch2.json: M4_against_the_card (1.95 J; trimmed; less than one wrong read): published, alone, factor_alone; M4_against_chips (Taalas HC1; every other outer part costs nothing): factor_at_best; the pump\'s source: efficiency_for_the_card / 0.8e-6; limits: 100 % of the supply; one period of the wave (1 ps) per read',
    'speed': 'arch2/result_arch2.json: M8_numbers / published_parts / tokens_per_s_at_253_W; M3_three_forms / tokens_per_s_memory_bound (3 TB/s); pump: tokens_per_s_at_253_W; where the files give none: 253 W over the energy (arithmetic here); graphics card: check/out/c1_workload.json has none, so arch2 M5: 1.95 J at 253 W = 129.9 tokens/s (external), whitepaper p. 5 and p. 7 (rates 163 and 312)'}}
AR, PU = load(AR2), load(PUMP)
LESS = 'less than one wrong read per token'
ER = AR['M3_energy_by_part']['rows']
main = one(ER, version='D4', trimmed=True, target=LESS, weights='held', context='32k')['friction']
key = {'memory': 'memory traffic', 'host': 'host (arithmetic alone)', 'adders': 'adders', 'oscillators': 'oscillators of the mixers', 'clock': "arms' clock", 'converters': 'converters', 'amplifiers': 'amplifiers'}
f12['chain'] = {fr: {k: main[fr]['from_the_supply'][v] for k, v in key.items()} for fr, _, _ in FR}
for fr, _, _ in FR:
    near(sum(f12['chain'][fr].values()), main[fr]['sum_supply'], rel=1e-6)
    for w, wave in (('clock', "arms' clock"), ('oscillators', 'oscillators')):
        near(main[fr]['at_1_THz'][wave] / 0.002, f12['chain'][fr][w], rel=1e-9)
U4 = PU['tables']['U4_table']
assert U4['arch2_sha256'] == hashlib.sha256(open(path(AR2), 'rb').read()).hexdigest()
pv = one(U4['versions'], version='held, taps of 4, trimmed')
f12['pumped'], LAS = {}, 0.8e-6
for fr, _, _ in FR:
    q = pv[fr]
    w = q['pump_J_at_2THz']['all']
    near(sum(q['J'].values()), q['J_without_pump'], rel=2e-3)
    near(q['J_without_pump'] + w, q['J_ideal_pump'], rel=1e-9)
    near(q['J_without_pump'] + w / 0.002, q['J_if_0p2_percent'], rel=1e-9)
    near(q['J_without_pump'] + w / LAS, q['J_laser_source'], rel=1e-9)
    near(q['J_without_pump'] + w / q['efficiency_for_the_card'], 1.95, rel=1e-6)
    near(q['electronic']['from_the_supply'], main[fr]['sum_supply'], rel=1e-3)
    f12['pumped'][fr] = dict(line_pairs=q['J']['line_pairs'], reader_pairs=q['J']['reader_pairs'], latches=q['J']['latches'], wave=w, pump_laser=w / LAS, pump_02=w / 0.002, sum_ideal=q['J_ideal_pump'], sum_02=q['J_if_0p2_percent'], sum_laser=q['J_laser_source'],
                             need=q['efficiency_for_the_card'], factor=q['efficiency_for_the_card'] / LAS, slots=q['slots_per_read'], tps_ideal=q['tokens_per_s_at_253_W']['ideal'], tps_laser=q['tokens_per_s_at_253_W']['laser'], tps_02=253.0 / q['J_if_0p2_percent'])
    near(253.0 / q['J_ideal_pump'], q['tokens_per_s_at_253_W']['ideal'], rel=2e-3)
pv2 = one(U4['versions'], cells_per_tap=2, trimmed=True, form='held') if sum(1 for v in U4['versions'] if v['cells_per_tap'] == 2 and v['trimmed'] and v['form'] == 'held') == 1 else None
pl = PU['tables']['U4_places']['rows']
f12['pumped_taps_of_2'] = {fr: dict(electronic=pl['taps of 2'][fr]['electronic'], without=pl['taps of 2'][fr]['both'][0], wave=pl['taps of 2'][fr]['both'][1], laser=pl['taps of 2'][fr]['both'][2], need=pl['taps of 2'][fr]['both'][3]) for fr, _, _ in FR}
f12['pumped_readers_only'] = {fr: dict(without=pl['taps of 4'][fr]['readers_only'][0], laser=pl['taps of 4'][fr]['readers_only'][2]) for fr, _, _ in FR}
get = lambda **kw: one(ER, context='32k', **kw)['friction']
ideal = AR['M8_numbers']['ideal_reader']['D4, held']
f12['totals'] = {'ideal': {fr: ideal[fr]['sum_J'] for fr, _, _ in FR}, 'held': {fr: main[fr]['sum_supply'] for fr, _, _ in FR}}
for nm, kw in (('swapped', dict(version='D4', trimmed=True, target=LESS, weights='swapped')), ('no_trim', dict(version='D4', trimmed=False, target=LESS, weights='held')), ('two_bits', dict(version='A2', trimmed=True, target=LESS, weights='held'))):
    f12['totals'][nm] = {fr: get(**kw)[fr]['sum_supply'] for fr, _, _ in FR}
f12['totals']['one_slot'] = {fr: AR['M3_A8']['value']['%s ps, 42.5 dB' % fr]['J_per_token_supply'] + f12['chain'][fr]['memory'] + f12['chain'][fr]['host'] for fr, _, _ in FR}
C5 = AR['M5']['rows']
chip = lambda start: [r for r in C5 if r['name'].startswith(start)][0]
f12['exists'] = {'card': chip('graphics card RTX 5090')['J_per_token'][0], 'card_new': chip('the same card with Ternary Bonsai 2.5')['J_per_token'][0], 'card_head': chip('the same with the multi-token head')['J_per_token'][0], 'northpole': chip('NorthPole, 16 cards')['J_per_token'][0], 'northpole_84': chip('NorthPole, 84 cards in 6 servers')['J_per_token'][0], 'taalas': chip('Taalas HC1')['J_per_token'][0]}
assert f12['exists']['card'] == 1.95
f12['need'] = {}
for fr, _, _ in FR:
    c = one(AR['M4_against_the_card']['rows'], against='graphics card, 1.95 J (Part III)', friction_ps=fr, trimmed=True, target=LESS)
    b = [r for r in AR['M4_against_chips']['rows'] if r['against'].startswith('Taalas') and r['friction_ps'] == fr and r['trimmed'] and r['target'] == LESS]
    assert len(b) == 1
    near(c['total_as_published_J'], main[fr]['sum_supply'], rel=1e-9)
    near(b[0]['budget_J'], f12['exists']['taalas'], rel=1e-9)
    cp, bp = c['parts'], b[0]['parts']
    f12['need'][fr] = {'source': dict(published=cp['efficiency of the 1-THz source']['published'], card=cp['efficiency of the 1-THz source']['alone'], card_x=cp['efficiency of the 1-THz source']['factor_alone'], chip=bp['efficiency of the 1-THz source']['at_best'], chip_x=bp['efficiency of the 1-THz source']['factor_at_best']),
                       'oscillator': dict(published=cp['oscillator power per mixer']['published'], card=cp['oscillator power per mixer']['alone'], card_x=cp['oscillator power per mixer']['factor_alone'], chip_x=bp['oscillator power per mixer'].get('factor_at_best')),
                       'read': dict(published=cp['time per read']['published'], card=cp['time per read']['alone'], card_x=cp['time per read']['factor_alone'], chip=bp['time per read']['at_best'], chip_x=bp['time per read']['factor_at_best']),
                       'all': dict(card_x=cp['all outer parts of a read together']['factor_alone'], chip_x=bp['all outer parts of a read together']['factor_alone']),
                       'amplifier_x': 1.0 / cp['power per amplifier']['factor_at_best'], 'converter_x': 1.0 / cp['converter energy per read']['factor_at_best']}
    near(f12['need'][fr]['source']['card'] / 0.002, f12['need'][fr]['source']['card_x'], rel=1e-9)
P8n = AR['M8_numbers']['published_parts']
tw = lambda w: {fr: P8n[w % fr]['tokens_per_s_at_253_W'] for fr, _, _ in FR}
bnd = {q['context']: q for q in AR['M6']['rows']}['32k']
f12['speed'] = {'held': tw('D4, held, trimmed, less than one wrong read per token, %s ps'), 'swapped': tw('D4, swapped, trimmed, less than one wrong read per token, %s ps'), 'no_trim': tw('D4, held, no trim, less than one wrong read per token, %s ps'),
                'two_bits': tw('A2, held, trimmed, less than one wrong read per token, %s ps'), 'one_slot': {fr: 253.0 / f12['totals']['one_slot'][fr] for fr, _, _ in FR}, 'ideal': {fr: 253.0 / f12['totals']['ideal'][fr] for fr, _, _ in FR},
                'memory_held': bnd['tok_s_held_3TBs'], 'memory_swapped': bnd['tok_s_swapped_3TBs']}
for fr, _, _ in FR:
    for nm in ('held', 'swapped', 'no_trim', 'two_bits'):
        near(f12['speed'][nm][fr], 253.3 / f12['totals'][nm][fr], rel=2e-3)
# the rates of the graphics card: Part III (external) and the whitepaper, as the machine arithmetic quotes them
t = words(ARP) + ' ' + words('model/arch2/REPORT.md')
m = re.search(r'the card gives (\d+) \(external\) and (\d+) for the new model \(whitepaper, p\. (\d+)\)', t)
f12['speed'].update(card=float(m.group(1)), card_new=float(m.group(2)))
near(f12['exists']['card'] * 129.9 / f12['speed']['card_new'], f12['exists']['card_new'], rel=1e-3)
f12['speed']['card_head'] = round(f12['exists']['card'] * 129.9 / f12['exists']['card_head'], 1)
D['F12'] = f12

# >>> next figure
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
        print('| `%s` | %d | %s |' % (f, os.path.getsize(path(f)), ', '.join(sorted(FILES[f]))))
    sys.exit(0)
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(D, f, ensure_ascii=False, separators=(',', ':'))
print('written fc8_data.json: %d bytes; %d files read' % (os.path.getsize(OUT), len(FILES)))
