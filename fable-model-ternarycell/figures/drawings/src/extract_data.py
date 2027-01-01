# extract_data.py - reads the stored results of the study behind Part VIII and writes fc8_data.json (next to this script), the only data
# file that the figure scripts F3, F4, F13 and F14 read.  Any Python 3 will do; no other package is needed:
#     python extract_data.py [<folder that holds "model">] [<folder that holds Part VII's "model2" and "model3">] [-list] [-md] [-check]
# Without arguments the script looks for the two folders above its own folder (beside "figures", and in a neighbour folder "part7" or
# "fable-model-mirrorarm").  -list prints every file that was read, its size and the figures that need it (DATA_FILES.md); -md prints the
# table of all numbers (FIGURES.md); -check compares the stored fc8_data.json with the results once more and writes nothing.
#
# Every number is copied out of a stored file and stands beside its source ("src": file, then the key).  Kinds of entries:
#   J  a value out of a JSON file: file and key (the parts of the key are separated by ' / '; a number picks an entry of a list,
#      name=value picks the entry of a list that has it)
#   T  a number out of a text: file and the words around it (a pattern; its groups are the numbers)
#   A  arithmetic on other entries: the rule is written down
#   L  layout of the drawing: a length or a choice that is in no result (why it was taken is written beside it)
# "part7:" in front of a file: Part VII's stored results.  Two values of one friction time each have the names _85 (0.85 ps) and _40 (0.40 ps);
# _first and _second: the two codes.  "label" says what kind of statement the number is.
import cmath
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith('-')]
FLAGS = [a for a in sys.argv[1:] if a.startswith('-')]


def find(tests, given, names=()):
    """the folder that holds all of 'tests': the one given, or one above this script, or a neighbour with one of the names"""
    if given:
        return given
    d = HERE
    for _ in range(6):
        for q in [d] + [os.path.join(d, n) for n in names]:
            if all(os.path.isdir(os.path.join(q, *t.split('/'))) for t in tests):
                return q
        d = os.path.dirname(d)
    sys.exit('extract_data.py: folder with %s not found; name it as an argument' % ' and '.join(tests))


BASE8 = find(['model/first', 'model/design'], ARGS[0] if ARGS else None)
BASE7 = find(['model2', 'model3'], ARGS[1] if len(ARGS) > 1 else None, ('part7', 'fable-model-mirrorarm'))

N = {}
FILES = {}
CACHE = {}
FIG = ['']


def path_of(rel):
    return os.path.join(BASE7, *rel[6:].split('/')) if rel.startswith('part7:') else os.path.join(BASE8, *rel.split('/'))


def load(rel):
    FILES.setdefault(rel, set()).add(FIG[0])
    if rel not in CACHE:
        with open(path_of(rel), encoding='utf-8') as f:
            txt = f.read()
        CACHE[rel] = json.loads(txt) if rel.endswith('.json') else txt
    return CACHE[rel]


def walk(o, key):
    for p in key.split(' / '):
        if isinstance(o, list):
            if '=' in p:
                conds = [c.split('=', 1) for c in p.split(' & ')]
                hit = [q for q in o if all(str(q.get(k)) == v for k, v in conds)]
                if len(hit) != 1:
                    raise KeyError('%s: %d entries' % (p, len(hit)))
                o = hit[0]
            else:
                o = o[int(p)]
        else:
            o = o[p]
    return o


def put(name, value, unit, src, kind, label, note):
    if name in N:
        raise KeyError('two entries with the name ' + name)
    N[name] = dict(value=value, unit=unit, src=src, kind=kind, label=label, note=note, fig=FIG[0])


def J(name, file, key, unit='', label='', note='', k=1.0, digits=None):
    v = walk(load(file), key)
    if k != 1.0:
        v = [q * k for q in v] if isinstance(v, list) else v * k
    if digits is not None:
        v = [round(q, digits) for q in v] if isinstance(v, list) else round(v, digits)
    put(name, v, unit, '%s: %s%s' % (file, key, (' x %g' % k) if k != 1.0 else ''), 'J', label, note)


def T(name, file, pattern, unit='', label='', note=''):
    txt = load(file)
    if not isinstance(txt, str):
        txt = json.dumps(txt, ensure_ascii=False)
    txt = ' '.join(txt.replace('`', '').split())
    m = re.search(pattern, txt)
    if not m:
        raise KeyError('%s: the words were not found in %s: %s' % (name, file, pattern))
    g = [float(q.replace(',', '')) if re.fullmatch(r'[-+]?[\d.,]+(e[-+]?\d+)?', q) else q for q in m.groups()]
    put(name, g[0] if len(g) == 1 else g, unit, '%s: "%s"' % (file, m.group(0)), 'T', label, note)


def A(name, rule, fn, unit='', label='', note='', digits=None):
    v = fn()
    if digits is not None:
        v = [round(q, digits) for q in v] if isinstance(v, (list, tuple)) else round(v, digits)
    put(name, v, unit, 'arithmetic: ' + rule, 'A', label, note)


def L(name, value, unit, why):
    put(name, value, unit, 'layout of the drawing: ' + why, 'L', 'layout of the drawing, not modelled', '')


def V(name):
    return N[name]['value']


OC3 = 'part7:model3/physics/outer_components3.json'
PL8 = 'model/common/plan8_values.json'
R1, R2 = 'model/first/result8_first.json', 'model/second/result8_second.json'
DCH = 'model/design/design_choice8.json'
PHY = 'model/physics/REPORT.md'
OC8 = 'model/physics/outer_components8.json'
LIN = 'model/physics/p3_line8.json'
FLD = 'model/physics/p3_field8.json'
T67 = 'model/physics/p67_8.json'
AR1 = 'model/arch/out/machine8.json'
AR2 = 'model/arch2/result_arch2.json'
PMP, PREP, PPAP, PSRC = 'model/pump/result_pump.json', 'model/pump/REPORT.md', 'model/pump/FOR_THE_PAPER.md', 'model/pump/sources.md'
TWO, ONE_D, ONE_K, FIELD, ARITH = 'in-model, two codes', 'in-model, one program (the design program)', 'kinetic check (one program)', 'field calculation (one program)', 'design arithmetic (one program)'
P7 = 'external (Part VII), the arm as the two codes have it'

# ====================================================================================================== F3: the ternary cell, to scale
FIG[0] = 'F3'
_S, _E, _H = 'arm_A85S_with_strips / sizes_nm / ', 'arm_A85S_with_strips / edges_nm_from_the_middle / as_modelled / ', 'arm_A85S_with_strips / edges_nm_from_the_middle / heights_nm / '
for nm, key in (('inner_S', 'inner_S_gate'), ('gap', 'gap_between_S_gates'), ('outer_S', 'outer_S_gate_each'), ('sheet_length', 'sheet'), ('contact', 'side_contact_along_the_arm'),
                ('strip', 'strip_each'), ('slit', 'slit_between_strip_and_clock_gate'), ('clock_half', 'clock_gate_half_each')):
    J(nm, OC3, _S + 'as_modelled / ' + key, 'nm', P7, 'as modelled')
    J(nm + '_b', OC3, _S + 'as_to_be_built / ' + key, 'nm', 'external (Part VII, kinetic check)', 'as to be built')
J('width', OC3, _S + 'width_of_the_sheet', 'nm', P7, 'not scaled')
J('factor', OC3, _S + 'as_to_be_built / factor', '', 'external (Part VII, kinetic check)', 'every length along the arm times this')
for nm, key in (('e_half', 'half_length_of_the_sheet'), ('e_inner', 'inner_S_gate'), ('e_gap', 'gap_right'), ('e_outer', 'outer_S_gate_right'), ('e_clock', 'clock_gate_right_half'),
                ('e_slit', 'slit_right'), ('e_strip', 'strip_right'), ('e_contact', 'side_contacts')):
    J(nm, OC3, _E + key, 'nm', P7, 'edges from the middle of the arm, as modelled')
J('h_top', OC3, _H + 'strip_and_clock_gate_lower_face', 'nm', P7, '5 nm of hBN between sheet and top gate')
J('h_sheet', OC3, _H + 'sheet', 'nm', P7)
J('h_S', OC3, _H + 'S_gates_upper_face', 'nm', P7, '5 nm of hBN between sheet and S gates')
J('h_back', OC3, _H + 'back_gate_under_the_gap', 'nm', P7, '5 nm below the S gates; the model gives the S gates no thickness')
J('between_arms', OC3, 'strip_over_several_arms / space_between_two_arms_for_a_drawing_nm / value', 'nm', 'layout (Part VII)', 'a reading taken for the drawing; the two codes have no space between arms, because arms do not act on each other there')
for kd in 'PN':
    for h in ('TL', 'TR'):
        J('clock_%s_%s' % (kd, h), PL8, 'arm / kinds / %s / %s' % (kd, h), 'sign', TWO, 'sign of the clock voltage on this half for an input of +1')
for lv in 'HL':
    J('level_%s_in' % lv, PL8, 'arm / level_sets / %s / Si' % lv, 'of the rest density', TWO, 'inner S gate')
    J('level_%s_out' % lv, PL8, 'arm / level_sets / %s / SoL' % lv, 'of the rest density', TWO, 'outer S gates')
for t in ('+1', '-1', '0 zero-high', '0 zero-low'):
    for kd in 'PN':
        J('trit_%s_%s' % (t.replace(' ', '_'), kd), PL8, 'cell / trits / %s / %s' % (t, kd), 'level set', TWO)
T('one_gate_levels', DCH, r'held on the inner S gate alone \(\+([\d.]+) or (-[\d.]+)\); all outer S gates at one common level, \+([\d.]+)', 'of the rest density', ONE_D,
  'the chosen form: inner gate high, inner gate low, all outer gates; both codes ran it without noise (test (e) of T0), rows with noise only the design program')
J('Si_mV', OC3, 'S_gates / inner / volts_above_the_side_contact_mV', 'mV', 'external (Part VII, Table 4)', 'levels -0.20 and +1.00 of the inner gate')
J('So_mV', OC3, 'S_gates / outer_each / volts_above_the_side_contact_mV', 'mV', 'external (Part VII, Table 4)', 'levels +1.00 and +0.20 of an outer gate')
for f, i in (('85', 0), ('40', 1)):
    for c, file in (('first', R1), ('second', R2)):
        J('step_%s_%s' % (f, c), file, 'T0 / %d / step' % i, 'of the rest density', TWO, 'read of a +1 cell with the full burst')
        J('one_gate_%s_%s' % (f, c), file, 'T0 / %d / inner_only / 0 / step_fraction' % i, 'of the step', TWO + ', without noise', 'weight on the inner gate alone, outer gates at +0.20')
        J('one_gate_outer_%s_%s' % (f, c), file, 'T0 / %d / inner_only / 0 / outer_level' % i, 'of the rest density', TWO)
# what a cell reads without noise: the four kinds of cell from the four held outputs of each code (the plan's 1.3); the input -1 gives the same with the other sign (tested)
for f, i in (('85', 0), ('40', 1)):
    for c, file in (('first', R1), ('second', R2)):
        def reads(file=file, i=i):
            t = load(file)['T0'][i]
            a = {k: complex(*v) for k, v in t['a'].items()}
            s = ((a['PH'] + a['NL']) - (a['PL'] + a['NH'])) / 2
            f_ = lambda z: (z * cmath.exp(-1j * cmath.phase(s)) / abs(s)).real
            return [f_(a['PH'] + a['NL']), f_(a['PL'] + a['NH']), f_(a['PH'] + a['NH']), f_(a['PL'] + a['NL'])]
        A('cell_reads_%s_%s' % (f, c), 'held outputs a of %s, T0 / %d: ((a_P + a_N) exp(-i theta) / s, real part) for the weights +1, -1, 0 (both high), 0 (both low); input +1' % (file, i),
          reads, 'steps', TWO + ', without noise', digits=9)


# the largest distance of a noise-free read of one cell from -1, 0 or +1 (1,024 reads per code and friction time: weights held, input = sign of the burst)
for f in ('85', '40'):
    for c, file in (('first', R1), ('second', R2)):
        J('cell_off_%s_%s' % (f, c), file, 'sets / name=R-SG-%s / per_K / K=1 / noise_free / largest_abs_v_minus_c' % f, 'steps', TWO + ', without noise')
        J('cell_reads_n_%s_%s' % (f, c), file, 'sets / name=R-SG-%s / per_K / K=1 / noise_free / reads' % f, 'reads', TWO + ', without noise')


# ====================================================================================================== F4: the row and the unit
FIG[0] = 'F4'
T('unit_cells', DCH, r'(\d+) clock lines by (\d+) rows, (\d+) cells, (\d+) arms', '', ONE_D)
J('pitch_um', LIN, 'pitch_um', 'um', FIELD, 'from cell to cell along a row: two arms of 686 nm and two spaces of 200 nm')
for K in (4, 16):
    J('row_um_%d' % K, LIN, 'rows / strip=plain, 46 x 20 nm & tap=middle & K=%d / length_um' % K, 'um', FIELD, 'length of %d cells' % K)
    J('error_plain_%d' % K, LIN, 'rows / strip=plain, 46 x 20 nm & tap=middle & K=%d / rms_error_as_it_is_steps' % K, 'steps', FIELD, 'error of a count without noise, root mean square, one tap at the middle')
J('error_head_16', LIN, 'rows / strip=head A, 200 x 100 nm & tap=middle & K=16 / rms_error_as_it_is_steps', 'steps', FIELD, 'the same with a thick head on the strip')
J('error_head_B_16', LIN, 'rows / strip=head B, 300 x 150 nm & tap=middle & K=16 / rms_error_as_it_is_steps', 'steps', FIELD, 'the same with a thicker head')
J('error_head_B1_16', LIN, 'rows / strip=head B, return 1 um away & tap=middle & K=16 / rms_error_as_it_is_steps', 'steps', FIELD, 'the same with the return path 1 um away')


def quarter(strip):
    e = walk(load(LIN), 'rows / strip=%s & tap=middle & K=1' % strip)
    w = 2 * math.pi * 1e12
    g = cmath.sqrt((e['r'] + 1j * w * e['l'] * 1e-12) * (1j * w * e['c'] * 1e-15))
    return math.pi / 2 / g.imag


for nm, strip in (('plain', 'plain, 46 x 20 nm'), ('head_A', 'head A, 200 x 100 nm'), ('head_B', 'head B, 300 x 150 nm'), ('head_B1', 'head B, return 1 um away')):
    A('quarter_wave_%s_um' % nm, '%s, strip "%s": pi / 2 / Im sqrt((r + i w l) i w c), w = 2 pi x 1 THz (printed there as whole micrometres)' % (LIN, strip), lambda strip=strip: quarter(strip), 'um', FIELD, digits=2)
J('taps_per_unit', AR2, 'M3_what_taps_do / per_unit_of_256_cells / four taps, each decoded / taps', '', ARITH)
J('mixers_per_unit', AR2, 'M3_what_taps_do / per_unit_of_256_cells / four taps, each decoded / mixers', '', ARITH)
J('tap_um2', AR2, 'M3_what_taps_do / area_of_its_own_um2 / tap_of_4', 'um^2', ARITH, 'area of four cells, 200 nm of space on all sides, as to be built')
J('unit_um2', AR2, 'M3_what_taps_do / unit_um2', 'um^2', ARITH, 'as to be built, 200 nm of space on all sides')
J('unit_um2_physics', T67, 'P7 / unit_um2', 'um^2', 'arithmetic (the physics check)')
A('taps_per_row', 'taps_per_unit / rows of a unit', lambda: V('taps_per_unit') / V('unit_cells')[1], '', ARITH)
A('cells_per_tap', 'cells of a unit / taps_per_unit', lambda: V('unit_cells')[2] / V('taps_per_unit'), '', ARITH)
A('unit_x_um', '32 x (width + between_arms)', lambda: 32 * (V('width') + V('between_arms')) / 1000.0, 'um', ARITH, 'along the rows', digits=2)
A('unit_y_b_um', '16 x (sheet_length_b + between_arms)', lambda: 16 * (V('sheet_length_b') + V('between_arms')) / 1000.0, 'um', ARITH, 'across the rows, as to be built', digits=2)
A('unit_y_um', '16 x (sheet_length + between_arms)', lambda: 16 * (V('sheet_length') + V('between_arms')) / 1000.0, 'um', 'layout', 'across the rows, as modelled', digits=2)


def example(set_, group, slot):
    """one slot of one stored row of 16 cells (first code), read as four runs of 4 cells by the plan's rule 1.3"""
    cut = load('model/first/cut8_%s.json' % set_)
    e = [q for q in cut['ends'] if q['read_end'] == 42.864][0]
    cells = {}
    for r in load('model/first/rows/%s/test_n1_g%02d.json' % (set_, group))['rows']:
        cells.setdefault(r['cell'], {})[r['kind']] = r
    tr = [cells[c]['P']['trit'][slot] for c in range(1, 17)]
    zr = [cells[c]['P']['zero'] for c in range(1, 17)]
    lv = [[cells[c][k]['levels'][slot] for k in 'PN'] for c in range(1, 17)]
    q = [int(cells[c]['P']['g'][slot]) for c in range(1, 17)]
    taps = []
    for t in range(4):
        cs = range(4 * t + 1, 4 * t + 5)
        Z = sum(complex(cells[c][k]['y_re'][1][slot], cells[c][k]['y_im'][1][slot]) for c in cs for k in 'PN')
        z = Z * cmath.exp(-1j * e['theta_rad']) / e['step']
        taps.append(dict(count=sum(tr[c - 1] * q[c - 1] for c in cs), nonzero=sum(1 for c in cs if tr[c - 1]), v=round(z.real, 4), w=round(z.imag, 4)))
    return dict(set=set_, group=group, slot=slot, trits=tr, zero=zr, levels=lv, signs=q, taps=taps, count=sum(t['count'] for t in taps))


put('example', example('R-SG-40', 16, 10), '', 'model/first/rows/R-SG-40/test_n1_g16.json: slot 10 of the 16 cells, read as four runs of 4 cells with the axis and the step of model/first/cut8_R-SG-40.json (rule 1.3 of the plan)',
    'J', 'in-model, one of the two codes (the first): one stored read', 'friction time 0.40 ps, thermal noise, weights on all three S gates of an arm')
for g in (16, 17, 18, 19):
    A('row_trits_g%d' % g, 'trits and level sets of the first 8 cells of model/first/rows/R-SG-40/test_n1_g%02d.json' % g, lambda g=g: [[r['cell'], r['kind'], r['trit'][1], r['levels'][1]] for r in sorted(
        load('model/first/rows/R-SG-40/test_n1_g%02d.json' % g)['rows'], key=lambda r: (r['cell'], 'PN'.index(r['kind']))) if r['cell'] <= 8], '', 'the weights drawn in the unit: trits of four stored rows of the first code')

# for the caption: the counts of 4 cells in both codes (weights held on all three S gates, input = sign of the burst, thermal noise)
for f in ('85', '40'):
    for c, file in (('first', R1), ('second', R2)):
        for nm, key in (('reads', 'reads'), ('wrong_nearest', 'wrong_plain'), ('wrong_parity', 'wrong_parity')):
            J('count4_%s_%s_%s' % (nm, f, c), file, 'sets / name=R-SG-%s / per_K / K=4 / tests / noise_scale=1 / %s' % (f, key), 'reads', TWO, 'test reads of 4 cells, thermal noise')

T('latch_um2', OC8, r'latch of six transistors, ([\d.]+) um2 \[21\]', 'um^2', 'published work (physics check, source 21)', 'a latch of six transistors')
A('latch_side', '1000 x root of latch_um2', lambda: 1000.0 * math.sqrt(V('latch_um2')), 'nm', 'arithmetic on a published area', 'side of a square with the area of a published latch', digits=0)
L('wire', 60.0, 'nm', 'width of each of the two wires of a clock line: free')
L('reader_x', 420.0, 'nm', 'block of a reader in the tier of electronics, along the arms: free')
L('tap_lead', 60.0, 'nm', 'width of the lead from a strip to its tap: free; it leaves the strip towards the space between two rows')
L('reader_y', 560.0, 'nm', 'block of a reader in the tier of electronics, along the row: free')

# ====================================================================================================== F13: tiers and the zigzag
FIG[0] = 'F13'
J('tiers', AR2, 'M7 / tiers', 'tiers', ARITH, 'one block of the language model in each; weights held')
J('tiers_head', AR2, 'M7 / tiers_for_the_output_head', 'tiers', ARITH)
J('tier_cm2', AR2, 'M7 / cm2_per_tier', 'cm^2', ARITH, '200 nm of space on all sides of an arm, as to be built')
A('tier_mm', '10 x root of tier_cm2', lambda: 10.0 * math.sqrt(V('tier_cm2')), 'mm', ARITH, 'side of a square tier', digits=1)
J('tier_cells_M', AR2, 'M7 / cells_per_tier_M', 'million', ARITH, 'cells of a block with linear attention')
J('tier_taps', AR2, 'M7 / taps_per_tier', 'taps', ARITH)
J('hop_values', AR1, 'tiers / between_tiers / values_per_hop', 'values', ARITH, 'what climbs from one tier to the next for one token')
J('hop_MB', AR2, 'M7 / zigzag_MB_per_token', 'MB per token', ARITH, 'all tiers together, 16 bits per value')
T('largest_step', AR1, r'FFN gate and up, ([\d,]+) sums of (\d+) bits over one edge', 'sums, bits', ARITH, 'the matrix step with the most results')
J('edge_lines', AR2, 'M7 / lines / edge_lines_at_1_Gbit_s_at_1219_tokens_per_s / sums', 'lines of 1 Gbit/s', ARITH, 'over edge E for the largest matrix step at 1,219 tokens per second')
J('tap_results_times', AR2, 'M7 / lines / times_more_if_the_tap_results_had_to_leave', 'times', ARITH, 'the results of the taps against the sums: converters and adders have to sit in the units')
J('rate_held', AR2, 'M6 / rows / context=32k / tok_s_held_3TBs', 'tokens per second', ARITH, 'bound of the memory at 3 TB/s and 32 k of context, weights held')
J('rate_swapped', AR2, 'M6 / rows / context=32k / tok_s_swapped_3TBs', 'tokens per second', ARITH, 'the same with swapped weights')
J('step_out_cells', AR1, 'tiers / one_direction_per_tier / out_steps_cells_GDN', 'cells', ARITH, 'matrices from edge S to edge E in one block')
J('step_back_cells', AR1, 'tiers / one_direction_per_tier / back_steps_cells_GDN', 'cells', ARITH, 'matrices from edge E to edge S in one block')
T('steps_text', 'model/arch/REPORT.md', r'Every block has four matrix steps that run (out), (back), (out) and (back)', '', ARITH, 'the order of the four steps; every block ends at the edge where it began')
J('unit_lines', AR2, 'M7 / connections_per_unit / all', 'connections', ARITH, '32 ends of clock lines, 128 strip ends of the taps, 512 held nodes')
J('unit_pitch', AR2, 'M7 / connections_per_unit / pitch_um', 'um', ARITH)
J('pub_pitch', AR2, 'M7 / connections_per_unit / published_um', 'um', 'published work (physics check, source 18)', 'between bonded wafers, 2023 and 2026')
for nm, key in (('bonded', 'P7 / stack / tier=hybrid-bonded wafers: interface 1.2 mm2 K/W measured (source 19), 10 um of silicon 0.1, 2 um of wiring oxide 1.4 & tiers=64 / W_per_cm2_per_tier_for_40_K'),
                ('mono', 'P7 / stack / tier=monolithic, 1 um of oxide per tier & tiers=64 / W_per_cm2_per_tier_for_40_K')):
    J('heat_' + nm, T67, key, 'W/cm^2 in every tier', 'arithmetic on published interfaces (physics check)', '64 tiers cooled from one side, 40 K')
_HB, _HM = 'hybrid-bonded wafers: interface 1.2 mm2 K/W measured (source 19), 10 um of silicon 0.1, 2 um of wiring oxide 1.4', 'monolithic, 1 um of oxide per tier'
for f, ff in (('85', '0.85'), ('40', '0.40')):
    for nm, where in (('in', 'sources in the tiers'), ('out', 'sources outside the stack')):
        k = 'M7 / heat / version=D4 & trimmed=True & friction_ps=%s & target=less than one wrong read per token / tokens_per_s_that_the_heat_allows / %s / ' % (ff, where)
        J('heat_rate_%s_%s_lo' % (nm, f), AR2, k + _HB, 'tokens per second', ARITH, 'what the heat allows, ' + where)
        J('heat_rate_%s_%s_hi' % (nm, f), AR2, k + _HM, 'tokens per second', ARITH, 'what the heat allows, ' + where)
T('line_dB_mm', OC8, r'lines lose ([\d.]+) to ([\d.]+) dB per mm \[P7-2-13\]', 'dB/mm', 'published work (Part VII, source R2-13)')
A('tier_dB', 'line_dB_mm x tier_mm', lambda: [V('line_dB_mm')[0] * 10 * math.sqrt(V('tier_cm2')), V('line_dB_mm')[1] * 10 * math.sqrt(V('tier_cm2'))], 'dB', ARITH, 'loss of a 1-THz line across a tier', digits=0)
for f, ff in (('85', '0.85'), ('40', '0.40')):
    for n in (1, 16):
        k = 'P7 / wave / friction_ps=%s & K=16 & cells_driven=%d / ' % (ff, n)
        J('wave_mV_%d_%s' % (n, f), T67, k + 'mV_per_count', 'mV per count (peak)', FIELD, 'a row of 16 on the gate halves of %d cell(s) of the next tier' % n)
        J('wave_missing_%d_%s' % (n, f), T67, k + 'missing_factor_rms_count', 'times', FIELD, 'what the usual count (root mean square) lacks')
    J('wave_need_%s' % f, T67, 'P7 / wave / friction_ps=%s & K=16 & cells_driven=1 / needed_mV' % ff, 'mV (peak)', ONE_K, 'voltage on each half of the top gate')
A('wave_rms_count', 'root of (2/3 x 16)', lambda: math.sqrt(2 / 3 * 16), 'counts', ARITH, 'usual count of a row of 16 with random weights and signs (as in the physics check)', digits=2)
for f in ('85', '40'):
    A('wave_give_%s' % f, 'wave_mV_1_%s x wave_rms_count' % f, lambda f=f: V('wave_mV_1_' + f) * math.sqrt(2 / 3 * 16), 'mV (peak)', FIELD, 'what the usual count puts on the gate halves of one cell', digits=1)
# Part IV's pumped pair as the hop from tier to tier (lane on Part IV's pump, its final form)
CIRC = 'in-model, one program (Part IV\'s circuit model as extended)'
T('hop_pair_words', PPAP, r'hop between tiers \| (one sign, yes; a number, no) \| sum, scale and curve stay electronic', '', CIRC, 'what a pumped pair can do between two tiers')
_HOP = r'The tap\'s own arms are then a load too, so one pair feeds about (\d) / (\d) cells \(arithmetic\)'
T('hop_cells', PREP, _HOP, 'cells', 'arithmetic on Part IV\'s circuit model as extended (one program)', 'cells of the next tier that a pair can feed while a tap hangs on it, 0.85 and 0.40 ps')
T('hop_F', PREP, r'A loaded pair takes the sign of a tap \(F about (\d) / (\d) in one slot at one count\)', '', CIRC, 'room of that one decision (caption)')
T('hop_missing', PREP, r'Between two matrices of the network the machine needs a sum over (\d+) rows, a scale and a curve, and a pair gives none of them', 'rows', ARITH, 'what stands between two tiers and what a pair does not give (caption)')
T('hop_found', PREP, r'and (no publication was found), by Part IV or in this round, for the pump\'s source at this power, for a pair that a pump at twice its frequency holds on two phases, or for its diode', '', 'published work: none found (Part IV\'s search and this round)',
  'the pumped pair, its diode and the source of its pump')
J('stream_one_slot', AR2, 'M6 / swapped_stream / friction_ps=0.85 & trimmed=True & case=one slot per read (lane physics) / Gbit_s_per_unit', 'Gbit/s', ARITH, 'weights into one unit, one slot per read')
for f, ff, n in (('85', '0.85', 6), ('40', '0.40', 12)):
    k = 'M3_three_forms / rows / form=swapped & version=D4 & trimmed=True & friction_ps=%s & input=back to back / ' % ff
    J('stream_%s' % f, AR2, k + 'weights_Gbit_s_per_unit', 'Gbit/s', ARITH, 'weights into one unit with real reads (%d slots)' % n)
    J('sw_slots_%s' % f, AR2, k + 'slots_per_read', 'slots', ARITH)
    J('sw_units_%s' % f, AR2, k + 'units', 'units', ARITH, 'enough for the memory\'s bound of 369 tokens per second')
    J('sw_cells_mm2_%s' % f, AR2, k + 'cells_mm2', 'mm^2', ARITH, 'area of their cells')
    J('sw_heat_mm2_%s' % f, AR2, k + 'chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2', 'mm^2', ARITH, 'area that the heat of the devices asks for at 100 W/cm2, the 1-THz sources not counted')
T('stack_TB', OC8, r'one memory stack: (\d+) TB/s = (\d+) Tbit/s \[20\]', 'TB/s, Tbit/s', 'published work (physics check, source 20)')
for f in ('85', '40'):
    A('units_per_stack_%s' % f, 'stack_TB / stream_%s' % f, lambda f=f: V('stack_TB')[1] * 1000.0 / V('stream_' + f), 'units', ARITH, 'units that one memory stack can feed with real reads', digits=0)
A('units_per_stack_one_slot', 'stack_TB / stream_one_slot', lambda: V('stack_TB')[1] * 1000.0 / V('stream_one_slot'), 'units', ARITH, 'the same at one slot per read (the physics check gives 4.5 too)', digits=1)

# ====================================================================================================== F14: the outer components, two forms
FIG[0] = 'F14'
PUB = 'published work (physics check; its source numbers in the entry)'
J('line_mW', OC8, 'parts / part=1-THz source of a clock line / numbers / mW_per_16_cells', 'mW', ONE_K, 'taken up by 16 cells while the burst is on, 0.85 ps and 0.40 ps', digits=3)
T('pub_source', OC8, r'diode multipliers ([\d.]+) mW at 1 THz \[P7-2-10\]; InP amplifier ([\d.]+) mW at 0\.85 THz \[12\]; tunnelling diode ([\d.]+) mW at 0\.86 THz \[31\]', 'mW', PUB, 'sources near 1 THz at room temperature')
T('pub_efficiency', OC8, r'([\d.]+) % at ([\d.]+) THz \(the best found\) \[31\]; ([\d.]+) % at 1 THz in silicon \[30\]', '%, THz, %', PUB, 'share of the supply that a source turns into waves')
T('pub_sign_860', OC8, r'on ([\d.]+) THz ([\d.]+) Gbit/s on and off \[31\]', 'THz, Gbit/s', PUB)
T('pub_sign_1020', OC8, r'on ([\d.]+) THz tens of Gbit/s with waveguide mixers \[32\]', 'THz', PUB)
T('pub_mixer', OC8, r'Schottky diodes at ([\d.]+) THz: ([\d.]+) dB lost, (\d+) K, (\d) to (\d) mW of oscillator, in waveguide \[P7-2-20\]', 'THz, dB, K, mW, mW', PUB)
T('mV_count_4', OC8, r'([\d.]+) and ([\d.]+) mV per count from 4 cells', 'mV per count (peak)', FIELD, 'one count of a tap of 4 cells on a strip with 0.5 fF')
T('pub_converter', OC8, r'([\d.]+) GS/s: ([\d.]+) bits, (\d+) mW \[3\]', 'GS/s, bits, mW', PUB)
T('pub_converter_fast', OC8, r'(\d+) GS/s: ([\d.]+) bits for slow, ([\d.]+) for fast inputs, (\d+) mW \[P7-3-41\]', 'GS/s, bits, bits, mW', PUB, 'fast enough for a read of 6 slots (11.5 GS/s)')
J('conv_bits_4', 'model/physics/p3_reader8.json', 'converter / K=4 / effective_bits', 'bits', ARITH, 'for the 5 valid counts of 4 cells')
J('conv_counts_4', 'model/physics/p3_reader8.json', 'converter / K=4 / valid_counts', 'counts', ARITH, 'of one parity, at most, from 4 cells')
T('trim_need', OC8, r'a shift of its inner gate of (\d+) to (\d+) mV rms \(1 % of scatter in the length\), right within 5 mV: about (\d) bits per cell', 'mV, mV, bits', 'design arithmetic; design program')
J('Si_step', OC3, 'S_gates / inner / step_bit0_to_bit1_mV', 'mV', 'external (Part VII, Table 4)', 'from the low to the high level of an inner S gate')
J('edge_ps', OC3, 'S_gates / edge_ps', 'ps', 'external (Part VII)', 'time to change a level between two slots')
T('hold_mV', OC8, r'two levels, 158 and 617 mV, right within (\d) to (\d) mV', 'mV', 'arithmetic on published devices; design program')
T('slow_edge', OC8,r'yes with (\d+) to (\d+) ps \(ordinary logic\)', 'ps', PUB, 'edges of ordinary logic that would do for swapped weights with slow reads')
_ROW = 'M3_energy_by_part / rows / version=D4 & trimmed=True & target=less than one wrong read per token & weights=held & context=32k / friction / %s / '
for f, ff in (('85', '0.85'), ('40', '0.40')):
    r = _ROW % ff
    J('e_slots_' + f, AR2, r + 'slots', 'slots per read', ARITH)
    for nm, key in (('clock', 'arms\' clock'), ('osc', 'oscillators of the mixers'), ('amp', 'amplifiers'), ('conv', 'converters'), ('add', 'adders'), ('mem', 'memory traffic'), ('host', 'host (arithmetic alone)')):
        J('e_%s_%s' % (nm, f), AR2, r + 'from_the_supply / ' + key, 'J per token', ARITH, 'from the supply; 1-THz power at 0.2 % of it')
    J('e_all_' + f, AR2, r + 'sum_supply', 'J per token', ARITH, 'all parts, from the supply')
    A('e_osc_share_' + f, 'e_osc / e_all', lambda f=f: 100 * V('e_osc_' + f) / V('e_all_' + f), '%', ARITH, digits=0)
    k = 'M3_three_forms / rows / form=held & version=D4 & trimmed=True & friction_ps=%s & input=back to back / ' % ff
    J('unit_arms_W_' + f, AR2, k + 'one_unit_reading_W_at_1_THz / arms', 'W at 1 THz', ARITH, 'one unit while it reads')
    J('unit_osc_W_' + f, AR2, k + 'one_unit_reading_W_at_1_THz / oscillators', 'W at 1 THz', ARITH, 'one unit while it reads')
    J('unit_sources_' + f, AR2, k + 'published_sources_of_2_mW_per_unit', 'sources of 2 mW', ARITH)
    J('sign_GBd_' + f, AR2, k + 'symbol_rate_GBd', 'GBd', ARITH, 'new signs on a clock line, reads back to back')
    J('e_all_no_trim_' + f, AR2, (_ROW % ff).replace('trimmed=True', 'trimmed=False') + 'sum_supply', 'J per token', ARITH, 'all parts, from the supply, arms not trimmed')
    A('conv_pJ_' + f, 'e_conv / (weights x 8 bits / 4 cells)', lambda f=f: V('e_conv_' + f) / (walk(load(AR2), 'inputs / products_per_token / value') * 8 / 4.0) * 1e12, 'pJ per read', ARITH, digits=1)
A('osc_sources', 'unit_osc_W / pub_source (diode multipliers)', lambda: 1000.0 * V('unit_osc_W_85') / V('pub_source')[0], 'sources of 2 mW', ARITH, 'for the oscillators of the mixers of one unit while it reads', digits=0)
J('adders_left', AR2, 'M3_what_taps_do / per_unit_of_256_cells / four taps, each decoded / full_adders_per_block_of_32', 'full adders per 32 products', ARITH)
T('adders_direct', 'model/arch2/REPORT.md', r'(\d+) of Part III\'s (\d+) full adders stay', 'full adders per 32 products', ARITH, 'left; Part III\'s adder tree (external)')
J('traffic_held', AR2, 'M6 / rows / context=32k / traffic_held_GB', 'GB per token', ARITH, 'cache and state')
T('slow_GBd', 'model/arch2/REPORT.md', r'the data only set the sign of each line in the pause, at (\d) GBd', 'GBd', ARITH, 'a proposal of the machine arithmetic: one common burst per nanosecond')
T('card_J', 'model/arch2/REPORT.md', r'A whole graphics card takes ([\d.]+) J \(external, Part III\)', 'J per token', 'external (Part III)')

# Part IV's pumped pairs in the place of the read chain (lane on Part IV's pump, its final form; two earlier forms of its energy table are replaced)
PAIR = 'design arithmetic (one program) on Part IV\'s circuit model (external, extended by one program)'
KIN = 'in-model, one program (Part VII\'s kinetic arm and Part IV\'s pair stepped together); ideal step-down'
T('p_laser_eff', PSRC, r'\[33\][^\[]*?wall plug of ([\d.]+e-\d+) in continuous operation, at ([\d.]+) to ([\d.]+) THz', 'share of the supply, THz, THz', 'published work, as Part IV quotes it (its source 33)', 'a difference-frequency laser source')
A('p_laser_pct', '100 x p_laser_eff', lambda: 100.0 * V('p_laser_eff')[0], '%', 'published work, as Part IV quotes it (its source 33)', 'the published kind of pump source, measured at 3.4 THz', digits=8)
T('p_pump_THz', PREP, r'on the supply, at ([\d.]+) THz, twice the carrier of ([\d.]+) THz', 'THz, THz', 'external (Part IV, Sections 6.3 and 11.6)', 'the pump, and the carrier of the pair')
T('p_seed', PREP, r'only a seed of ([\d.]+) mA, about (\d) µW, per pair with the right sign, once per read', 'mA, uW', CIRC, 'what the data have to switch for a line pair')
T('p_reader_set', PREP, r'With a damping resistor of ([\d.]+) / ([\d.]+) Ω in place of ([\d.]+), a supply of ([\d.]+) / ([\d.]+) V and a pump of (\d+) to (\d+) %', 'ohm, ohm, ohm, V, V, %, %', CIRC, 'how the reader pair is set for the arms (caption); in place of Part IV\'s values')
T('p_adders', PREP, r'(\d+) \(taps of 4\) or (\d+) \(taps of 2\) full adders per 32 products stay', 'full adders per 32 products', ARITH, 'left for logic with taps of 4 and of 2 cells')
assert V('p_adders') == V('adders_direct'), 'taps of 4 leave as many adders as in arch2, taps of 2 leave Part III\'s whole tree'
_LINE = 'tables / U2_pair_as_source_of_a_clock_line / rows'
for f, ff, n, pu, cx in (('85', '0.85', 3, 0.25, 0.0), ('40', '0.40', 2, 0.3, 0.35)):
    k = 'tables / U4_table / versions / version=held, taps of 4, trimmed / %s / ' % ff
    J('p_slots_' + f, PMP, k + 'slots_per_read', 'slots per read', PAIR, 'four thresholds, one after another')
    J('p_per_threshold_' + f, PMP, k + 'slots_per_decision', 'slots per decision', PAIR)
    J('p_votes_' + f, PMP, k + 'votes', 'decisions per threshold', PAIR)
    assert V('p_votes_' + f) == 1 and V('p_slots_' + f) == 4 * V('p_per_threshold_' + f), 'slots of a read: four thresholds, each looked at once'
    J('p_set_pump_' + f, PMP, k + 'pump', '% of the supply', PAIR, 'the pump of the reader pair', k=100.0, digits=6)
    J('p_sign_GBd_' + f, PMP, k + 'sign_rate_on_a_line_GBd', 'GBd', PAIR, 'new signs on a clock line, reads back to back')
    J('p_line_pairs_' + f, PMP, k + 'pairs_per_line', 'pairs', PAIR, 'for a clock line of 16 cells')
    J('p_line_cells_' + f, PMP, k + 'cells_per_line_pair', 'cells', PAIR, 'that one pair can feed')
    assert V('p_line_cells_' + f) == n and not any(q['works'] for q in walk(load(PMP), _LINE) if q['friction_ps'] == ff and q['cells'] > n), 'a pair feeds more or fewer cells than written'
    J('p_seed_uA_' + f, PMP, _LINE + ' / friction_ps=%s & cells=%d / seed_for_F67_uA' % (ff, n), 'uA', CIRC, 'current with the right sign that sets the phase of a line pair')
    assert round(V('p_seed_uA_' + f) / 1000.0, 2) == V('p_seed')[0], 'the seed: result file and report'
    # the same pair with kinetic arms on its line: the best of the lane's runs for this number of cells (it varied the pump and the metal of the tank)
    j = 'tables / U2_line_with_kinetic_arms_%s / rows / n=%.1f & pump=%s & cext=%s / ' % (f, n, pu, cx)
    J('p_line_mV_' + f, PMP, j + 'line_mV', 'mV (peak)', KIN, 'on each gate half of its %d cells; needed: wave_need' % n)
    J('p_line_eff_' + f, PMP, j + 'efficiency', '%', KIN, 'share of its direct supply that a pair turns into the wave of its cells', k=100.0)
    J('p_line_pump_' + f, PMP, j + 'pump', '% of the supply', KIN, 'the pump of this run', k=100.0, digits=6)
    assert V('p_line_mV_' + f) == max(q['line_mV'] for q in walk(load(PMP), 'tables / U2_line_with_kinetic_arms_%s / rows' % f) if q['n'] == n) >= V('wave_need_' + f), 'not the best run, or less voltage than needed'
    for nm, key in (('reader', 'reader_pairs'), ('line', 'line_pairs'), ('latch', 'latches'), ('add', 'adders'), ('mem', 'memory'), ('host', 'host')):
        J('p_%s_%s' % (nm, f), PMP, k + 'J / ' + key, 'J per token', PAIR)
    J('p_unit_mW_' + f, PMP, k + 'unit / pump_mW', 'mW at 2.15 THz', PAIR, 'one unit of 256 cells while it reads')
for t, tap in (('', 'taps of 4'), ('_tap2', 'taps of 2')):                 # the sums, each with the efficiency of the pump's source that it assumes
    for f, ff in (('85', '0.85'), ('40', '0.40')):
        k = 'tables / U4_table / versions / version=held, %s, trimmed / %s / ' % (tap, ff)
        J('p_all%s_%s' % (t, f), PMP, k + 'J_without_pump', 'J per token', PAIR, tap + ': all parts without the pump')
        J('p_pump_mJ%s_%s' % (t, f), PMP, k + 'pump_J_at_2THz / all', 'mJ per token at 2.15 THz', PAIR, tap + ': delivered to the pairs', k=1000.0)
        J('p_ideal%s_%s' % (t, f), PMP, k + 'J_ideal_pump', 'J per token', PAIR, tap + ': all parts, pump source without loss')
        J('p_laser%s_%s' % (t, f), PMP, k + 'J_laser_source', 'J per token', PAIR, tap + ': all parts, with the efficiency of the published kind of pump source (measured at 3.4 THz)')
        J('p_card_eff%s_%s' % (t, f), PMP, k + 'efficiency_for_the_card', '%', PAIR, tap + ': efficiency of the pump\'s source at which a token costs 1.95 J', k=100.0)
        # does every sum belong to the efficiency that the picture names?
        for total, eff in ((V('p_ideal%s_%s' % (t, f)), 1.0), (V('p_laser%s_%s' % (t, f)), V('p_laser_eff')[0]), (V('card_J'), V('p_card_eff%s_%s' % (t, f)) / 100.0)):
            assert abs(V('p_all%s_%s' % (t, f)) + V('p_pump_mJ%s_%s' % (t, f)) / 1000.0 / eff - total) < 1e-9 * total, 'a sum of the pumped pairs does not belong to its efficiency'
for f, ff in (('85', '0.85'), ('40', '0.40')):                             # taps of 2 cells, both forms
    k = 'tables / U4_table / versions / version=held, taps of 2, trimmed / %s / ' % ff
    J('p_slots_tap2_' + f, PMP, k + 'slots_per_read', 'slots per read', PAIR, 'taps of 2 cells')
    _V2 = 'M3_versions / rows / version=D2 & friction_ps=%s & trimmed=True / targets / less than one wrong read per token / ' % ff
    J('e_supply_tap2_' + f, AR2, _V2 + 'J_per_token_supply', 'J per token', ARITH, 'taps of 2 cells: reads and clock of the electronic form, from the supply')
    J('e_slots_tap2_' + f, AR2, _V2 + 'slots', 'slots per read', ARITH, 'taps of 2 cells, electronic form')
    A('e_all_tap2_' + f, 'e_supply_tap2 + e_mem + e_host', lambda f=f: V('e_supply_tap2_' + f) + V('e_mem_' + f) + V('e_host_' + f), 'J per token', ARITH, 'taps of 2 cells: all parts of the electronic form, from the supply')
    # (within 1 mJ: the pump lane rounds memory traffic and host to 0.079 and 0.005 J, 0.4 mJ above arch2's 0.0788 and 0.0048)
    assert abs(V('e_all_tap2_' + f) - walk(load(PMP), k + 'electronic / from_the_supply')) < 1e-3, 'arch2 and the pump lane give another energy for the electronic form with taps of 2'
    assert abs(V('e_all_' + f) - walk(load(PMP), 'tables / U4_table / versions / version=held, taps of 4, trimmed / %s / electronic / from_the_supply' % ff)) < 1e-3, 'the same for taps of 4'
# the heat of a tier: (a) from arch2; (b) the same rule for the pairs
_HT = 'M7 / heat / version=D4 & trimmed=True & friction_ps=%s & target=less than one wrong read per token / '
for f, ff in (('85', '0.85'), ('40', '0.40')):
    J('heat_tier_a_' + f, AR2, _HT % ff + 'at_1219_tokens_per_s / sources in the tiers / W_per_cm2_per_tier', 'W/cm^2 in every tier', ARITH, 'form (a) with its 1-THz sources in the tiers, at the memory\'s 1,219 tokens per second')
    A('heat_rule_' + f, 'J_supply of the same entry x rate_held / tiers / tier_cm2: the rule of arch2, tested on its own number', lambda ff=ff: walk(load(AR2), _HT % ff + 'J_supply') * V('rate_held') / V('tiers') / V('tier_cm2'), 'W/cm^2 in every tier', ARITH)
    assert abs(V('heat_rule_' + f) / V('heat_tier_a_' + f) - 1) < 1e-3, 'the rule for the heat of a tier is not that of arch2'
    A('heat_tier_b_' + f, '(p_reader + p_line + p_latch + p_add + p_pump_mJ / 1000) x rate_held / tiers / tier_cm2', lambda f=f: (V('p_reader_' + f) + V('p_line_' + f) + V('p_latch_' + f) + V('p_add_' + f) + V('p_pump_mJ_' + f) / 1000.0) * V('rate_held') / V('tiers') / V('tier_cm2'),
      'W/cm^2 in every tier', PAIR + '; the rule of arch2, applied here', 'form (b) with the pump\'s source outside the tiers and not counted', digits=5)
    A('heat_tier_b_card_' + f, '(p_reader + p_line + p_latch + p_add + p_pump_mJ / 1000 / (p_card_eff / 100)) x rate_held / tiers / tier_cm2', lambda f=f: (V('p_reader_' + f) + V('p_line_' + f) + V('p_latch_' + f) + V('p_add_' + f) + V('p_pump_mJ_' + f) / 10.0 / V('p_card_eff_' + f)) * V('rate_held') / V('tiers') / V('tier_cm2'),
      'W/cm^2 in every tier', PAIR + '; the rule of arch2, applied here', 'the same if the pump\'s source stood in the tiers with the efficiency at which a token costs as much as with the card', digits=3)
T('p_pub_source', PSRC, r'([\d.]+) uW at ([\d.]+) THz, continuous, room temperature', 'uW, THz', 'published work, as Part IV quotes it (its source 34)')

# are the numbers on the pumped pairs those of the lane's final form?  Its report must be no interim form, must be of the same minute as its result
# file, and must state the energies and efficiencies that the pictures show.  If not, check_figures.py fails.
def pump_final():
    rep, res = load(PREP), load(PMP)
    form = re.search(r'this form (\d\d:\d\d) JST', rep)
    two = lambda n, fmt: fmt % (V(n + '_85'), V(n + '_40'))
    words = [two('p_ideal', '%.2f / %.2f'), two('p_ideal_tap2', '%.2f / %.2f'), two('p_laser_tap2', '%.0f / %.0f'), '**%.2f %%** (0.038 to 0.068) / **%.2f %%**' % (V('p_card_eff_85'), V('p_card_eff_40'))]
    return 'interim' not in rep[:3000].lower() and form is not None and (' %s:' % form.group(1)) in res['written'] and all(w in rep for w in words)


A('pump_final', 'model/pump/REPORT.md is no interim form, is of the same minute as result_pump.json, and states the sums p_ideal, p_ideal_tap2 and p_laser_tap2 and the efficiencies p_card_eff', pump_final, 'true or false', 'state of the study')

# free lengths and choices of the drawings
FIG[0] = 'F3'
L('t_top', 20.0, 'nm', 'thickness of the metal of top gate and strips: 20 nm, the value for which Part VII and the physics check work out the resistance of a strip; the model gives no thickness')
L('t_S', 1.0, 'nm', 'thickness of the S gates: 1 nm, as in the field calculation; the model gives no thickness')
L('t_back', 20.0, 'nm', 'thickness of the back gate: free')
L('t_cont', 3.0, 'nm', 'height of the metal of a side contact: free')
L('t_sheet', 0.34, 'nm', 'graphene is drawn as a line 0.34 nm thick (spacing of the layers in graphite)')
L('slit_mid', 10.0, 'nm', 'slit between the two halves of the top gate: the model has a step of the clock voltage there, 10 nm wide')
L('cont_out', 40.0, 'nm', 'how far the metal of a side contact is drawn beyond the edge of the sheet: free, as in Part VII\'s half adder')
L('strip_run', 100.0, 'nm', 'how far the strips are drawn beyond the outer arms of the cell: free (in a row they run on to the next cell)')
L('S_run', 40.0, 'nm', 'how far the gates are drawn beyond the edge of the sheet: free')


def out_json():
    return dict(what='Numbers of the drawings F3, F4, F13 and F14 of Part VIII, copied from the stored results by extract_data.py; "part7:" = Part VII\'s stored results',
                numbers={k: v for k, v in N.items()})


if __name__ == '__main__':
    target = os.path.join(HERE, 'fc8_data.json')
    new = json.dumps(out_json(), indent=1, ensure_ascii=False)
    if '-check' in FLAGS:
        old = open(target, encoding='utf-8').read()
        a, b = json.loads(old)['numbers'], json.loads(new)['numbers']
        bad = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        print('fc8_data.json against the stored results: %d entries, %d differ %s' % (len(b), len(bad), bad[:10]))
        sys.exit(1 if bad else 0)
    with open(target, 'w', encoding='utf-8', newline='\n') as f:
        f.write(new + '\n')
    kinds = {k: sum(1 for e in N.values() if e['kind'] == k) for k in 'JTAL'}
    print('fc8_data.json: %d entries (%d from JSON files, %d from texts, %d arithmetic, %d layout of the drawing), %d files read' % (len(N), kinds['J'], kinds['T'], kinds['A'], kinds['L'], len(FILES)))
    if '-list' in FLAGS:
        for rel in sorted(FILES):
            print('| `%s` | %d | %s |' % (rel, os.path.getsize(path_of(rel)), ', '.join(sorted(FILES[rel]))))
    if '-md' in FLAGS:
        print('| name | value | unit | source | kind of statement |\n|---|---|---|---|---|')
        for k, e in N.items():
            v = json.dumps(e['value'], ensure_ascii=False)
            print('| `%s` | %s | %s | %s%s | %s |' % (k, v if len(v) < 90 else v[:87] + '...', e['unit'], e['src'].replace('|', '/'), (' (%s)' % e['note']) if e['note'] else '', e['label']))
