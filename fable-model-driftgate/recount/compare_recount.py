"""Compare the recount (recount/recount.py) number by number with
  (1) the stored records of both codes' own readers: gain/r3/r3.json (first code) and phase/r3/r3.json (second code);
  (2) the values printed in the paper (Part VI, Tables 4, B4 and B5 and Sections 6.4 to 6.8 and 7.1), as rounded there.
Python and numpy only. Written for the package on 20 December 2026 by an AI agent (Claude Opus 5.5).

usage:  python recount/compare_recount.py            # runs the recount itself (about 2 s)
Prints every difference and the counts: values compared, differences.
"""
import json, os, sys, subprocess, tempfile, math

TOP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
tmp = os.path.join(tempfile.mkdtemp(), 'recount.json')
subprocess.run([sys.executable, os.path.join(TOP, 'recount', 'recount.py'), '--json', tmp], check=True, stdout=subprocess.DEVNULL)
R = json.load(open(tmp))
G = json.load(open(os.path.join(TOP, 'gain', 'r3', 'r3.json'), encoding='utf-8'))
H = json.load(open(os.path.join(TOP, 'phase', 'r3', 'r3.json'), encoding='utf-8'))
stats = dict(compared=0, differences=0)
diffs = []


def find(recs, item, design, case):
    m = [r for r in recs if r.get('item') == item and r.get('design') == design and r.get('case') == case]
    if len(m) != 1:
        raise KeyError((item, design, case, len(m)))
    return m[0]


def mine(code, design, case):
    m = [r for r in R if r['code'] == code and r['design'] == design and r['case'] == case]
    if len(m) != 1:
        raise KeyError((code, design, case, len(m)))
    return m[0]


def eq(label, a, b, tol=1e-9):
    """a: recount, b: stored or printed. Integers exactly; floats to a relative tolerance."""
    stats['compared'] += 1
    if isinstance(b, (list, tuple)):
        stats['compared'] -= 1
        for i, (x, y) in enumerate(zip(a, b)):
            eq(f'{label}[{i}]', x, y, tol)
        return
    ok = (a == b) if isinstance(b, int) and not isinstance(b, bool) else (abs(a - b) <= tol * max(1.0, abs(b)))
    if not ok:
        stats['differences'] += 1; diffs.append(f'{label}: recount {a!r}, other {b!r}')


def rnd(label, a, printed, nd):
    """a: recount value; printed: the paper's value rounded to nd decimals."""
    stats['compared'] += 1
    if round(a + 0.0, nd) != printed and abs(a - printed) > 0.5 * 10 ** -nd + 1e-12:
        stats['differences'] += 1; diffs.append(f'{label}: recount {a:.6g}, paper {printed}')


SCO = 'SCO'
# ---------------------------------------------------------------- (1) first code against gain/r3/r3.json
for des, D in [('final design', 'D1'), ('alternative design', 'D2')]:
    m = mine('first code', des, 'tuning'); s = find(G, 'R1', D, 'tuning (round-2 rows, OR added)')
    for k in ['t_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O']:
        eq(f'first {des} tuning {k}', m[k], s[k])
    for q in range(3):
        eq(f'first {des} tuning F_{SCO[q]}', m['F'][q], s['F_' + SCO[q]]); eq(f'first {des} tuning wrong_{SCO[q]}', m['wrong'][q], s['wrong_' + SCO[q]])
    eq(f'first {des} tuning n', m['n'], s['n'])


def cmp_test(code_label, m, s, keymap):
    for q in range(3):
        for mk, sk in keymap:
            eq(f'{code_label} {sk}{SCO[q]}', m[mk][q], s[sk + SCO[q]])


km1 = [('wrong', 'wrong_'), ('spread', 'spread_'), ('F', 'F_'), ('lowest', 'lowest_right_')]
for des, D, case, sc in [('final design', 'D1', 'test, thermal', 'fresh seeds, noise n0.0038'), ('final design', 'D1', 'test, twice thermal', 'fresh seeds, noise n0.0076'),
                         ('final design', 'D1', 'test, 3 x thermal', 'fresh seeds, noise n0.0114'), ('final design', 'D1', 'test, 4 x thermal', 'fresh seeds, noise n0.0152'),
                         ('alternative design', 'D2', 'test, 3 x thermal', 'fresh seeds, noise n0.0114'), ('alternative design', 'D2', 'test, 4 x thermal', 'fresh seeds, noise n0.0152'),
                         ('final design', 'D1', 'round-2 batch, thermal', 'stored round-2 batch x1:n0.0038'), ('final design', 'D1', 'round-2 batch, twice thermal', 'stored round-2 batch x2:n0.0076'),
                         ('alternative design', 'D2', 'round-2 batch, thermal', 'stored round-2 batch j1:n0.0038'), ('alternative design', 'D2', 'round-2 batch, twice thermal', 'stored round-2 batch j2:n0.0076')]:
    m = mine('first code', des, case); s = find(G, 'R2', D, sc)
    cmp_test(f'first {des} {case}', m, s, km1)
    eq(f'first {des} {case} n', m['n'], s['n']); eq(f'first {des} {case} umax', m['umax'], s['umax'])
    eq(f'first {des} {case} number of wrong slots', len(m['wrong_slots']), len(s['wrong_slots']))
# output cells and ports
m = mine('first code', 'final design', 'output cells, link gains'); s = find(G, 'R3', 'D1', 'output cells, tuning')
eq('first link gain g_D', m['g_D'], s['gD']); eq('first link gain g_P', m['g_P'], s['gP'])
for lab, nz in [('thermal', 'n0.0038'), ('twice thermal', 'n0.0076')]:
    m = mine('first code', 'final design', f'output cells, {lab}'); s = find(G, 'R3', 'D1', f'output cells, test {nz}')
    for q, nm in enumerate(['SUM', 'CARRY', 'OR']):
        eq(f'first output cells {lab} {nm} F', m[nm]['F'], s['F_' + SCO[q]]); eq(f'first output cells {lab} {nm} wrong', m[nm]['wrong'], s['wrong_' + SCO[q]])
        eq(f'first output cells {lab} {nm} spread', m[nm]['spread'], s['spread_' + SCO[q]]); eq(f'first output cells {lab} {nm} lowest', m[nm]['lowest'], s['lowest_right_' + SCO[q]])
    eq(f'first output cells {lab} umax cells', m['umax_cells'], s['umax_out_cells'])
    m = mine('first code', 'final design', f'ports in the same rows, {lab}'); s = find(G, 'R3', 'D1', f'ports in the same rows, {nz}')
    cmp_test(f'first ports same rows {lab}', m, s, km1)
# unequal arm and trim
for dl, sc in [('+0.000', 'noise-free, arm B x1.01, offset d = 0.0'), ('+0.050', 'noise-free, arm B x1.01, offset d = 0.05'), ('+0.100', 'noise-free, arm B x1.01, offset d = 0.1')]:
    m = mine('first code', 'final design', f'arm B 1 % longer, offset {dl}, noise-free'); s = find(G, 'R4', 'D1', sc)
    eq(f'first arm B {dl} residue', m['residue'], s['resid_eq_max'])
    for k in ['m_S', 'm_C', 'm_O']:
        eq(f'first arm B {dl} {k}', m[k], s[k])
    for q in range(3):
        eq(f'first arm B {dl} lowest frozen {SCO[q]}', m['lowest_frozen'][q], s['low_' + SCO[q]])
m = mine('first code', 'final design', 'arm B 1 % longer, trimmed +0.105, tuning'); s = find(G, 'R4', 'D1', 'trimmed, tuning')
for k in ['t_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O']:
    eq(f'first trimmed tuning {k}', m[k], s[k])
cmp_test('first trimmed tuning', m, s, km1)
for lab, nz in [('thermal', 'n0.0038'), ('twice thermal', 'n0.0076')]:
    m = mine('first code', 'final design', f'arm B 1 % longer, trimmed +0.105, test, {lab}'); s = find(G, 'R4', 'D1', f'trimmed, test {nz}')
    cmp_test(f'first trimmed test {lab}', m, s, km1); eq(f'first trimmed test {lab} umax', m['umax'], s['umax'])
for x, sc in [(0.5, 'R5s050'), (0.75, 'R5s075'), (1.5, 'R5s150')]:
    m = mine('first code', 'final design', f'slot x {x}'); s = find(G, 'R5', 'D1', sc)
    for k in ['t_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O']:
        eq(f'first slot x {x} {k}', m[k], s[k])
    cmp_test(f'first slot x {x}', m, s, km1); eq(f'first slot x {x} umax', m['umax'], s['umax'])

# ---------------------------------------------------------------- (1) second code against phase/r3/r3.json
for des, D in [('final design', 'D1'), ('alternative design', 'D2')]:
    m = mine('second code', des, 'tuning'); s = find(H, 'R1', D, 'tuning_axes')
    for k in ['t_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O', 'umax']:
        eq(f'second {des} tuning {k}', m[k], s[k])
    cmp_test(f'second {des} tuning', m, s, [('spread', 'spread_'), ('F', 'F_')])
    for lab, sc in [('thermal', '1x_thermal'), ('twice thermal', '2x_thermal'), ('3 x thermal', '3x_thermal'), ('4 x thermal', '4x_thermal')]:
        m = mine('second code', des, f'test, {lab}'); s = find(H, 'R2', D, sc)
        cmp_test(f'second {des} test {lab}', m, s, [('wrong', 'wrong_'), ('spread', 'spread_'), ('lowest', 'lowest_')])
        eq(f'second {des} test {lab} n', m['n'], s['slots']); eq(f'second {des} test {lab} umax', m['umax'], s['umax'])
        eq(f'second {des} test {lab} number of wrong slots', len(m['wrong_slots']), len(s['wrong_slots']))
m = mine('second code', 'final design', 'output cells, link gains')
lk = json.load(open(os.path.join(TOP, 'phase', 'r3', 'runs', 'links_R3.json')))
eq('second link gain g_D', m['g_D'], lk['g_D']); eq('second link gain g_P', m['g_P'], lk['g_P'])
for lab, x in [('thermal', '1x'), ('twice thermal', '2x')]:
    m = mine('second code', 'final design', f'output cells, {lab}'); mp = mine('second code', 'final design', f'ports in the same rows, {lab}')
    for q, nm in enumerate(['SUM', 'CARRY', 'OR']):
        s = find(H, 'R3', 'D1', f'{nm}_{x}')
        eq(f'second output cells {lab} {nm} F', m[nm]['F'], s['F_cell']); eq(f'second output cells {lab} {nm} wrong', m[nm]['wrong'], s['wrong_cell'])
        eq(f'second output cells {lab} {nm} spread', m[nm]['spread'], s['spread_cell']); eq(f'second output cells {lab} {nm} lowest', m[nm]['lowest'], s['lowest_cell'])
        eq(f'second output cells {lab} {nm} margin', m[nm]['margin'], s['margin_cell'])
        eq(f'second ports same rows {lab} {nm} F', mp['F'][q], s['F_port']); eq(f'second ports same rows {lab} {nm} spread', mp['spread'][q], s['spread_port'])
        eq(f'second ports same rows {lab} {nm} lowest', mp['lowest'][q], s['lowest_port']); eq(f'second ports same rows {lab} {nm} wrong', mp['wrong'][q], s['wrong_port'])
        eq(f'second output cells {lab} umax cells ({nm} record)', m['umax_cells'], s['umax_cells'])
for dl, sc in [('+0.000', 'scan_d+0.000'), ('+0.050', 'scan_d+0.050'), ('+0.100', 'scan_d+0.100')]:
    m = mine('second code', 'final design', f'arm B 1 % longer, offset {dl}, noise-free'); s = find(H, 'R4', 'D1', sc)
    eq(f'second arm B {dl} residue', m['residue'], s['maxZD_eq'])
    for k in ['m_S', 'm_C', 'm_O']:
        eq(f'second arm B {dl} {k}', m[k], s[k])
    eq(f'second arm B {dl} wrong frozen', m['wrong_frozen'], s['wrong_D1axes']); eq(f'second arm B {dl} lowest frozen', m['lowest_frozen'], s['lowest_D1axes'])
m = mine('second code', 'final design', 'arm B 1 % longer, offset +0.105, tuning'); s = find(H, 'R4', 'D1', 'trimmed_tuning')
for k in ['t_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O']:
    eq(f'second trimmed tuning {k}', m[k], s[k])
cmp_test('second trimmed tuning', m, s, [('spread', 'spread_'), ('F', 'F_')])
for lab, sc in [('thermal', 'test_1x'), ('twice thermal', 'test_2x')]:
    m = mine('second code', 'final design', f'arm B 1 % longer, offset +0.105, test, {lab}'); s = find(H, 'R4', 'D1', sc)
    cmp_test(f'second trimmed test {lab}', m, s, [('wrong', 'wrong_'), ('spread', 'spread_'), ('lowest', 'lowest_')]); eq(f'second trimmed test {lab} umax', m['umax'], s['umax'])
for x, sc in [(0.5, 'x0.5'), (0.75, 'x0.75'), (1.5, 'x1.5')]:
    m = mine('second code', 'final design', f'slot x {x}'); s = find(H, 'R5', 'D1', sc)
    for k in ['t_r', 'm_S', 'm_C', 'm_O', 'umax']:
        eq(f'second slot x {x} {k}', m[k], s[k])
    cmp_test(f'second slot x {x}', m, s, [('spread', 'spread_'), ('F', 'F_')])
m = mine('second code', 'final design on 10/2/2', 'tuning'); s = find(H, 'B3', 'D1_10/2/2', 'tuning')
for k in ['t_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O', 'umax']:
    eq(f'second 10/2/2 tuning {k}', m[k], s[k])
for lab, sc in [('thermal', 'test_1x'), ('twice thermal', 'test_2x')]:
    m = mine('second code', 'final design on 10/2/2', f'test, {lab}'); s = find(H, 'B3', 'D1_10/2/2', sc)
    cmp_test(f'second 10/2/2 test {lab}', m, s, [('wrong', 'wrong_'), ('spread', 'spread_'), ('lowest', 'lowest_')]); eq(f'second 10/2/2 test {lab} umax', m['umax'], s['umax'])
n_stored = dict(stats)

# ---------------------------------------------------------------- (2) against the values printed in the paper
W = lambda code, des, case: mine(code, des, case)
# Table 4 / Abstract / Section 6.5: wrong SUM/CARRY/OR and slots
for code, des, case, w, n in [('first code', 'final design', 'test, thermal', [0, 0, 0], 320), ('first code', 'final design', 'test, twice thermal', [0, 0, 0], 160),
                              ('first code', 'final design', 'round-2 batch, thermal', [0, 0, 0], 1024), ('first code', 'final design', 'round-2 batch, twice thermal', [0, 0, 0], 1024),
                              ('first code', 'final design', 'test, 3 x thermal', [0, 0, 0], 512), ('first code', 'final design', 'test, 4 x thermal', [1, 3, 0], 512),
                              ('second code', 'final design', 'test, thermal', [0, 0, 0], 1024), ('second code', 'final design', 'test, twice thermal', [0, 0, 0], 1024),
                              ('second code', 'final design', 'test, 3 x thermal', [1, 0, 0], 512), ('second code', 'final design', 'test, 4 x thermal', [2, 0, 3], 512),
                              ('first code', 'alternative design', 'round-2 batch, thermal', [0, 0, 0], 1024), ('first code', 'alternative design', 'round-2 batch, twice thermal', [0, 0, 0], 1024),
                              ('first code', 'alternative design', 'test, 3 x thermal', [0, 0, 0], 512), ('first code', 'alternative design', 'test, 4 x thermal', [1, 0, 0], 512),
                              ('second code', 'alternative design', 'test, thermal', [0, 0, 0], 1024), ('second code', 'alternative design', 'test, twice thermal', [0, 0, 0], 1024),
                              ('second code', 'alternative design', 'test, 3 x thermal', [1, 0, 0], 512), ('second code', 'alternative design', 'test, 4 x thermal', [1, 1, 1], 512)]:
    m = W(code, des, case); eq(f'paper counts {code} {des} {case}', m['wrong'], w); eq(f'paper slots {code} {des} {case}', m['n'], n)
# Table B4: lowest right levels, F, fluid speed (final design)
B4 = [('thermal', 'test, thermal', [0.74, 0.76, 0.76], [0.72, 0.77, 0.75], [11.72, 11.83, 11.82], [11.82, 12.06, 12.04], 0.377, 0.357),
      ('twice', 'test, twice thermal', [0.61, 0.70, 0.42], [0.44, 0.47, 0.44], [6.47, 6.28, 6.27], [5.57, 6.16, 6.15], 0.388, 0.375),
      ('3x', 'test, 3 x thermal', [0.10, 0.12, 0.19], [0.20, 0.24, 0.11], [4.05, 3.95, 3.94], [3.87, 3.65, 3.65], 0.411, 0.383),
      ('4x', 'test, 4 x thermal', [0.003, 0.12, 0.11], [0.01, 0.24, 0.09], [3.07, 3.05, 3.05], [2.99, 2.93, 2.93], 0.434, 0.402)]
for lab, case, l1, l2, f1, f2, u1, u2 in B4:
    m1 = W('first code', 'final design', case); m2 = W('second code', 'final design', case)
    for q in range(3):
        rnd(f'Table B4 {lab} lowest first {SCO[q]}', m1['lowest'][q], l1[q], len(str(l1[q]).split('.')[1]))
        rnd(f'Table B4 {lab} lowest second {SCO[q]}', m2['lowest'][q], l2[q], len(str(l2[q]).split('.')[1]))
        rnd(f'Table B4 {lab} F first {SCO[q]}', m1['F'][q], f1[q], len(str(f1[q]).split('.')[1]))
        rnd(f'Table B4 {lab} F second {SCO[q]}', m2['F'][q], f2[q], len(str(f2[q]).split('.')[1]))
    rnd(f'Table B4 {lab} fluid speed first', m1['umax'], u1, 3); rnd(f'Table B4 {lab} fluid speed second', m2['umax'], u2, 3)
# Table B5: wrong slots (row, slot, pair, output[, level])
B5 = {('first code', 'final design', 'test, 4 x thermal'): [(23, 12, [1, 0], 'CARRY', -0.108), (25, 8, [0, 1], 'SUM', -0.064), (28, 7, [0, 1], 'CARRY', -0.013), (31, 10, [0, 1], 'CARRY', -0.035)],
      ('first code', 'alternative design', 'test, 4 x thermal'): [(15, 16, [0, 0], 'SUM', -0.076)],
      ('second code', 'final design', 'test, 3 x thermal'): [('r216', 4, [1, 0], 'SUM')],
      ('second code', 'final design', 'test, 4 x thermal'): [('r309', 5, [0, 0], 'SUM'), ('r314', 2, [0, 1], 'SUM'), ('r304', 1, [0, 0], 'OR'), ('r317', 1, [0, 0], 'OR'), ('r331', 16, [0, 0], 'OR')],
      ('second code', 'alternative design', 'test, 3 x thermal'): [('r230', 3, [0, 0], 'SUM')],
      ('second code', 'alternative design', 'test, 4 x thermal'): [('r313', 10, [0, 1], 'SUM'), ('r302', 7, [0, 1], 'CARRY'), ('r304', 3, [0, 0], 'OR')]}
for key, lst in B5.items():
    got = W(*key)['wrong_slots']
    for e in lst:
        stats['compared'] += 1
        hit = [g for g in got if g[0] == e[0] and g[1] == e[1] and g[2] == e[2] and g[3] == e[3] and (len(e) < 5 or abs(g[4] - e[4]) < 1e-9)]
        if not hit:
            stats['differences'] += 1; diffs.append(f'Table B5 {key}: {e} not found in the recount {got}')
    eq(f'Table B5 {key} number of wrong slots', len(got), len(lst))
# Section 6.4/6.5: axes, read ends, tuning F
m = W('first code', 'final design', 'tuning')
rnd('6.4 first SUM axis', m['th_S'], -2.63, 2); rnd('6.4 first CARRY/OR axis', m['th_C'], 357.5, 1); rnd('6.11 first margin', m['m_S'], 0.198, 3)
for q, v in enumerate([11.96, 11.53, 11.52]):
    rnd(f'6.5 first final F tuning {SCO[q]}', m['F'][q], v, 2)
m = W('second code', 'final design', 'tuning')
rnd('6.11 second margin', m['m_S'], 0.186, 3)
for q, v in enumerate([12.22, 10.97, 10.96]):
    rnd(f'6.5 second final F tuning {SCO[q]}', m['F'][q], v, 2)
for code, vals, tr in [('first code', [13.80, 13.33, 13.33], 42.864), ('second code', [13.18, 13.26, 13.23], 38.864)]:
    m = W(code, 'alternative design', 'tuning')
    eq(f'6.4 {code} alternative read end', m['t_r'], tr)
    for q, v in enumerate(vals):
        rnd(f'6.5 {code} alternative F tuning {SCO[q]}', m['F'][q], v, 2)
# Section 6.7: output cells and ports
for code, cells, prts, gains in [('first code', [11.0, 7.3, 6.9], [13.1, 11.9, 11.9], [0.1514, 0.0705]), ('second code', [10.0, 7.3, 5.9], [12.1, 11.5, 11.5], [0.1611, 0.0721])]:
    mc = W(code, 'final design', 'output cells, thermal'); mp = W(code, 'final design', 'ports in the same rows, thermal')
    for q, nm in enumerate(['SUM', 'CARRY', 'OR']):
        rnd(f'6.7 {code} output cell F {nm}', mc[nm]['F'], cells[q], 1); rnd(f'6.7 {code} port F same rows {nm}', mp['F'][q], prts[q], 1)
        eq(f'6.7 {code} output cell wrong {nm} thermal', mc[nm]['wrong'], 0); eq(f'6.7 {code} output cell wrong {nm} twice', W(code, 'final design', 'output cells, twice thermal')[nm]['wrong'], 0)
    g = W(code, 'final design', 'output cells, link gains'); rnd(f'6.7 {code} g_D', g['g_D'], gains[0], 4); rnd(f'6.7 {code} g_P', g['g_P'], gains[1], 4)
    rnd(f'6.7 {code} output cell fluid speed', mc['umax_cells'], 0.321 if code == 'first code' else 0.315, 3)
# Section 6.8: slot length, 0 wrong of 128 each
for code in ['first code', 'second code']:
    for x in [0.5, 0.75, 1.5]:
        m = W(code, 'final design', f'slot x {x}'); eq(f'6.8 {code} slot x {x} wrong', m['wrong'], [0, 0, 0]); eq(f'6.8 {code} slot x {x} n', m['n'], 128)
# Section 7.1: unequal arm and trim
m = W('first code', 'final design', 'arm B 1 % longer, offset +0.000, noise-free'); rnd('7.1 first residue', m['residue'], 0.0370, 4); rnd('7.1 first m_S', m['m_S'], 0.1694, 4)
rnd('7.1 first lowest right', min(m['lowest_frozen']), 0.85, 2)
m = W('second code', 'final design', 'arm B 1 % longer, offset +0.000, noise-free'); rnd('7.1 second residue', m['residue'], 0.0355, 4); rnd('7.1 second m_S', m['m_S'], 0.1579, 4)
rnd('7.1 second lowest right', min(m['lowest_frozen']), 0.84, 2)
m = W('first code', 'final design', 'arm B 1 % longer, offset +0.050, noise-free'); rnd('7.1 first residue at +0.05', m['residue'], 0.0196, 4)
eq('7.1 first trimmed read end', W('first code', 'final design', 'arm B 1 % longer, trimmed +0.105, tuning')['t_r'], 38.864)
eq('7.1 second trimmed read end', W('second code', 'final design', 'arm B 1 % longer, offset +0.105, tuning')['t_r'], 46.864)
for code, case in [('first code', 'arm B 1 % longer, trimmed +0.105, test, '), ('second code', 'arm B 1 % longer, offset +0.105, test, ')]:
    eq(f'7.1 {code} trimmed thermal wrong', W(code, 'final design', case + 'thermal')['wrong'], [0, 0, 0]); eq(f'7.1 {code} trimmed thermal n', W(code, 'final design', case + 'thermal')['n'], 320)
    eq(f'7.1 {code} trimmed twice wrong', W(code, 'final design', case + 'twice thermal')['wrong'], [0, 0, 0]); eq(f'7.1 {code} trimmed twice n', W(code, 'final design', case + 'twice thermal')['n'], 160)
# Section 4.6: shared seeds
eq('4.6 shared seeds', W('second code', None, 'seeds of job B')['shared_seeds'], 72)

print(f"against the stored records of both codes (gain/r3/r3.json, phase/r3/r3.json): {n_stored['compared']} values compared, {n_stored['differences']} differences")
print(f"against the values printed in the paper: {stats['compared'] - n_stored['compared']} values compared, {stats['differences'] - n_stored['differences']} differences")
for d in diffs:
    print('  DIFFERENCE', d)
