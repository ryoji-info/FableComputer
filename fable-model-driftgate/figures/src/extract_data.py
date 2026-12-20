# extract_data.py - reads the study's stored files and writes fc6_data.json (next to this script), the only data file the
# figure scripts read. Run with any Python that has numpy:
#     python extract_data.py <path of the study folder that holds gain\ and phase\>
# The control without the drift current (F11) is read from control\ in that folder or beside it.
# Every array written here is copied from a stored file named in its "src" field; nothing is computed except
# port phasors (Z_A - Z_B, Z_A + Z_B; BRIEF4 Section 2), projections on the frozen axes (BRIEF4 Section 4) and decimation.
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def find_base():
    """The study (or package) folder: the first argument, or else the nearest folder above this script that holds gain\\ and
    phase\\ (directly or in a sub-folder study3\\)."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    d = HERE
    for _ in range(5):
        for cand in (d, os.path.join(d, 'study3')):
            if os.path.isdir(os.path.join(cand, 'gain')) and os.path.isdir(os.path.join(cand, 'phase')):
                return cand
        d = os.path.dirname(d)
    sys.exit('extract_data.py: give the folder that holds gain\\ and phase\\ as the first argument')


BASE = find_base()
print('reading the stored results under', BASE)
A_BITS = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
B_BITS = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
J = lambda *p: os.path.join(BASE, *p)
out = {'bitsA': A_BITS, 'bitsB': B_BITS}


def cplx(z):
    return [[float(np.real(v)), float(np.imag(v))] for v in z]


# ---------------------------------------------------------------- phasors of the final design (F4, F5)
g = json.load(open(J('gain', 'r2', 'runs', 'grid', 'gridC.json'), encoding='utf-8'))
Z = np.array(g['Zre']) + 1j * np.array(g['Zim'])
tag = {r['tag']: i for i, r in enumerate(g['job']['rows'])}
for t in ('G09_A_nf', 'G09_B_nf'):
    r = g['job']['rows'][tag[t]]
    assert r['lv0'] == [-0.2, 0.0] and r['lv1'] == [0.4, 0.0] and abs(r['A'] - 0.06) < 1e-12 and r['noiseA'] == 0.0
assert g['job']['rows'][tag['G09_A_nf']]['bits'] == A_BITS and g['job']['rows'][tag['G09_B_nf']]['bits'] == B_BITS
d3 = json.load(open(J('gain', 'r3', 'design3.json'), encoding='utf-8'))['D1']
i_tr = d3['i_tr']
zA = Z[tag['G09_A_nf']][i_tr]; zB = Z[tag['G09_B_nf']][i_tr]
out['first'] = dict(src='gain/r2/runs/grid/gridC.json rows G09_A_nf, G09_B_nf, read end index %d (t_r %.3f); axes gain/r3/design3.json D1' % (i_tr, d3['t_r']),
                    t_r=d3['t_r'], ZA=cplx(zA), ZB=cplx(zB), axes=d3['axes'], J=d3['J'])
ph = json.load(open(J('phase', 'r3', 'runs', 'arm_A.json'), encoding='utf-8'))
S = {}
for r in ph['rows']:
    if r['group'] == 'G09' and r['kind'] == 'nf':
        z = np.array(r['Z']); S[r['arm']] = ((z[..., 0] + 1j * z[..., 1]).T, r)
ax2 = json.load(open(J('phase', 'r3', 'runs', 'axes_r3.json'), encoding='utf-8'))['D1']
for arm, bits in (('A', A_BITS), ('B', B_BITS)):
    assert list(S[arm][1]['bits']) == bits and S[arm][1]['s0'] == -0.2 and S[arm][1]['s1'] == 0.4 and S[arm][1]['edge'] == 'E6'
j2 = ax2['j']
out['second'] = dict(src='phase/r3/runs/arm_A.json group G09 kind nf (edge E6), read end index %d (t_r %.3f); axes phase/r3/runs/axes_r3.json D1' % (j2, ax2['t_r']),
                     t_r=ax2['t_r'], ZA=cplx(S['A'][0][j2]), ZB=cplx(S['B'][0][j2]),
                     axes={k: ax2[k] for k in ('th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O')})

# ---------------------------------------------------------------- control curve R6 (F4)
r6 = json.load(open(J('gain', 'r3', 'post_r6.json'), encoding='utf-8'))
cur1 = []
for r in r6['table']:
    side = 'src' if r['tag'].startswith('R6s') else 'drn'
    cur1.append(dict(side=side, s=float(r['tag'][3:]), absZ=r['absZ'], phase=r['phase_deg_vs_unshifted'], dB=r['gain_dB_vs_unshifted'],
                     umax=r['umax']))
out['r6_first'] = dict(src='gain/r3/post_r6.json table (read end 42.864, slot 4)', rows=cur1, R7=r6['R7'])
p3 = json.load(open(J('phase', 'r3', 'r3.json'), encoding='utf-8'))
cur2 = []
for r in p3:
    if r.get('item') == 'R6':
        side = 'src' if r['case'].startswith('s') else 'drn'
        cur2.append(dict(side=side, s=r['s_src'] if side == 'src' else r['s_drain'], absZ=r['absZ_tr'], phase=r['phase_tr'], umax=r['umax']))
r7_2 = [r for r in p3 if r.get('item') == 'R7']
# the unshifted state of the second code is the source-side row with s = 0
out['r6_second'] = dict(src='phase/r3/r3.json items R6 (absZ_tr, phase_tr; read end 42.864, slot 4) and R7', rows=cur2, R7=r7_2)

# ---------------------------------------------------------------- traces (F7), every 4th stored sample (25 per carrier period)
tr = np.load(J('gain', 'r3', 'traces_D1.npz'))
k = slice(None, None, 4)
out['traces'] = dict(src='gain/r3/traces_D1.npz (every 4th sample)', Tset=float(tr['Tset']), slot=float(tr['slot']), t_r=float(tr['t_r']),
                     **{n: np.round(tr[n][k], 6).tolist() for n in ('t', 'clock', 'sA_nf', 'sB_nf', 'yA_nf', 'yB_nf', 'diff_nf', 'sum_nf',
                                                                     'yA_th', 'yB_th', 'diff_th', 'sum_th')})
pr = np.load(J('gain', 'r3', 'profiles_D1.npz'))
out['profiles'] = dict(src='gain/r3/profiles_D1.npz (rest-density profiles of the held states; x in nm)', x_nm=pr['x_nm'].tolist(),
                       hs_bit0=pr['hs_s020m'].tolist(), hs_bit1=pr['hs_s040p'].tolist(), hs_none=pr['hs_s000'].tolist(),
                       gate_edges_nm=pr['gate_edges_nm'].tolist())

# ---------------------------------------------------------------- drift gain without gates (F3; round B: read, not typed)
gm = json.load(open(J('gain', 'matrix.json'), encoding='utf-8'))
pm = json.load(open(J('phase', 'matrix.json'), encoding='utf-8'))


def rec(lst, **kw):
    hits = [r for r in lst if isinstance(r, dict) and all(r.get(k) == v for k, v in kw.items())]
    assert len(hits) == 1, (kw, len(hits))
    return hits[0]


sm = json.load(open(J('gain', 'runs', 'c3d', 'G1_0.5_summary.json'), encoding='utf-8'))
assert sm['cell'] == 'G1' and abs(sm['A'] - 0.002) < 1e-12
out['gain'] = dict(
    src='gain/matrix.json (G1, viscous: Q3 clamp J = 0; Q8 top gate J = 0 and 0.7 J_th, G_per_swing); phase/matrix.json (G1 Q8, G); '
        'gain/runs/c3d/G1_0.5_summary.json (absZ0_over_A: clamp, A = 0.002, 0.5 J_th, no gate shift)',
    first_clamp_J0=rec(gm, cell='G1', visc=True, q='Q3', case='J=0.0 J_th, f=1.0 f0')['G'],
    first_clamp_J07=rec(gm, cell='G1', visc=True, q='Q3', case='J=0.7 J_th, f=1.0 f0')['G'],
    second_clamp_J0=rec(pm, cell='G1', visc='visc', q='Q3', case='J=0.0 Jth')['G'],
    second_clamp_J07=rec(pm, cell='G1', visc='visc', q='Q3', case='J=0.7 Jth')['G'],
    first_top_J0=rec(gm, cell='G1', visc=True, q='Q8', case='top gate J=0.0 J_th')['G_per_swing'],
    first_top_J07=rec(gm, cell='G1', visc=True, q='Q8', case='top gate J=0.7 J_th')['G_per_swing'],
    second_top_J0=rec(pm, cell='G1', q='Q8', case='top gate, J=0.0 Jth')['G'],
    second_top_J07=rec(pm, cell='G1', q='Q8', case='top gate, J=0.7 Jth')['G'],
    first_clamp_J05=sm['absZ0_over_A'])

# ---------------------------------------------------------------- F8: counts and room against noise (final design D1)
p2 = json.load(open(J('gain', 'r3', 'post_r2.json'), encoding='utf-8'))['D1']
f8a = []
for mult, key in ((1, 'n0.0038'), (2, 'n0.0076'), (3, 'n0.0114'), (4, 'n0.0152')):
    r = p2[key]
    f8a.append(dict(mult=mult, noise=float(key[1:]), n=r['n'], wrong=[r['wrong_S'], r['wrong_C'], r['wrong_O']],
                    F=[r['F_S'], r['F_C'], r['F_O']], low=[r['lowest_right_S'], r['lowest_right_C'], r['lowest_right_O']],
                    spread=[r['spread_S'], r['spread_C'], r['spread_O']], umax=r['umax']))
f8b = []
for r in sorted([r for r in p3 if r.get('item') == 'R2' and r.get('design') == 'D1'], key=lambda r: r['mult']):
    m = [ax2['m_S'], ax2['m_C'], ax2['m_O']]
    sp = [r['spread_S'], r['spread_C'], r['spread_O']]
    f8b.append(dict(mult=r['mult'], noise=r['noise'], n=r['slots'], wrong=[r['wrong_S'], r['wrong_C'], r['wrong_O']],
                    F=[mi / si for mi, si in zip(m, sp)], low=[r['lowest_S'], r['lowest_C'], r['lowest_O']], spread=sp, umax=r['umax']))
assert [r['mult'] for r in f8b] == [1, 2, 3, 4]
out['f8'] = dict(src='first code gain/r3/post_r2.json D1 (n, wrong_*, F_*, lowest_right_*, spread_*, umax); second code phase/r3/r3.json '
                     'items R2 design D1 (slots, wrong_*, lowest_*, spread_*, umax) with margins phase/r3/runs/axes_r3.json D1; '
                     'F of the second code = margin / spread (arithmetic)',
                 first=f8a, second=f8b, margins_second=[ax2['m_S'], ax2['m_C'], ax2['m_O']])

# ---------------------------------------------------------------- F9: tolerances
r4c = json.load(open(J('gain', 'r3', 'post_r4c.json'), encoding='utf-8'))
eq = [r for r in r4c['scan'] if r['d'] is None][0]
scan1 = sorted([dict(d=r['d'], m=[r['m_S'], r['m_C'], r['m_O']], resid=r['resid_eq_max'], tag=r['tag'])
                for r in r4c['scan'] if r['d'] is not None], key=lambda r: r['d'])
scan2 = []
for r in p3:
    if r.get('item') == 'R4' and (r['case'].startswith('scan_d') or r['case'].startswith('refine_d')):
        if r['case'].startswith('refine_d+0.1000'):
            continue                     # d = +0.100 is in the coarse scan (job A); the refinement (job B) gives the same to 4 digits
        scan2.append(dict(d=r['d'], m=[r['m_S'], r['m_C'], r['m_O']], resid=r['maxZD_eq'], tag=r['case']))
scan2.sort(key=lambda r: r['d'])
a2 = json.load(open(J('gain', 'r3', 'post_a2.json'), encoding='utf-8'))
tol = []
for k in ('A2i', 'A2ii', 'A2iii', 'A2iv', 'A2v'):
    r = a2[k]
    tol.append(dict(key=k, case=r['case'], all_right=r['nf_frozen']['all_right'],
                    low=[r['nf_frozen']['low_S'], r['nf_frozen']['low_C'], r['nf_frozen']['low_O']],
                    thermal_n=r['thermal_frozen']['n'],
                    thermal_wrong=[r['thermal_frozen']['wrong_S'], r['thermal_frozen']['wrong_C'], r['thermal_frozen']['wrong_O']]))
b2 = {r['case']: r for r in p3 if r.get('item') == 'B2'}
out['f9'] = dict(src='first code gain/r3/post_r4c.json (scan, best_d) and gain/r3/post_a2.json; second code phase/r3/r3.json items R4 '
                     '(scan_d*, refine_d+0.0950 and +0.1050; maxZD_eq) and B2 (allowed_for_10pc); matched margins: post_r4c.json '
                     '"equal arms (stored)" and phase/r3/runs/axes_r3.json D1',
                 scan1=scan1, best1=r4c['best_d'], matched1=[eq['m_S'], eq['m_C'], eq['m_O']],
                 scan2=scan2, matched2=[ax2['m_S'], ax2['m_C'], ax2['m_O']], tol1=tol,
                 b2={k: dict(allowed=v['allowed_for_10pc'], unit=v['unit']) for k, v in b2.items()})

# ---------------------------------------------------------------- F10: where the fluid is fastest (held states, first code)
out['f10'] = dict(src='gain/r3/profiles_D1.npz (dh_*, u_*, t, x_nm, gate_edges_nm); largest values over the whole run: gain/r3/post_r6.json R7',
                  t=pr['t'].tolist(), t_read_end=float(pr['t_read_end']), carrier_period=float(pr['carrier_period']),
                  dh_bit0=np.round(pr['dh_s020m'], 6).tolist(), dh_bit1=np.round(pr['dh_s040p'], 6).tolist(),
                  u_bit0=np.round(pr['u_s020m'], 6).tolist(), u_bit1=np.round(pr['u_s040p'], 6).tolist(),
                  hs_bit0=pr['hs_s020m'].tolist(), hs_bit1=pr['hs_s040p'].tolist(),
                  run_max={k: dict(umax=r6['R7'][k]['umax'], x_nm=r6['R7'][k]['umax_x_nm'], t_in_slot=r6['R7'][k]['umax_t_in_slot'],
                                   when=r6['R7'][k]['umax_when']) for k in ('R6s-0.20', 'R6s+0.40')})
assert list(pr['states']) == ['R6s-0.20', 'R6s+0.40', 'R6s+0.00']

# ---------------------------------------------------------------- F11: the control without the drift current (both codes)
CT = J('control') if os.path.isdir(J('control')) else os.path.join(BASE, '..', 'control')      # in the package; beside the study
chc = json.load(open(os.path.join(CT, 'choice.json'), encoding='utf-8'))
t1 = json.load(open(os.path.join(CT, 'first', 'tune.json'), encoding='utf-8'))
Zc1 = np.array(t1['Zre']) + 1j * np.array(t1['Zim'])
tg1 = {r['tag']: i for i, r in enumerate(t1['job']['rows'])}
t2 = json.load(open(os.path.join(CT, 'second', 'tune.json'), encoding='utf-8'))
Zc2 = {}
for r in t2['rows']:
    if r['kind'] == 'nf':
        z = np.array(r['Z']); Zc2[r['group'], r['arm']] = (z[..., 0] + 1j * z[..., 1]).T
bB = np.array(B_BITS[1:])
two = lambda z: cplx([z[1:][bB == 0].mean(), z[1:][bB == 1].mean()])      # bit 0, bit 1: means over the counted slots of arm B
f11 = {}
for code in ('first', 'second'):
    tn, c = chc[code]['tuning'], chc[code]['choice']
    g = 'C%d' % ([r['clock'] for r in tn].index(c['clock']) + 1)
    z = Zc1[tg1[g + '_B_nf']][c['j']] if code == 'first' else Zc2[g, 'B'][c['j']]
    f11[code] = dict(clock=c['clock'], t_r=c['t_r'], Z=two(z), tuning=[dict(clock=r['clock'], F=r['min_F'], umax=r['umax_tune']) for r in tn])
g9 = [r for r in json.load(open(J('gain', 'r2', 'grid_tune.json'), encoding='utf-8'))['points'] if r['point'] == 'G09'][0]
p9 = [r for r in p3 if r.get('item') == 'R1' and r.get('design') == 'G09'][0]
f11['design'] = dict(first=dict(Z=two(zB), F=min(g9['F_S'], g9['F_C']), umax=g9['umax']),
                     second=dict(Z=two(S['B'][0][j2]), F=min(p9['F_S'], p9['F_C']), umax=p9['umax']))
out['f11'] = dict(src='control/choice.json (tuning tables, choice), control/first/tune.json and control/second/tune.json (noise-free rows of arm B); '
                      'final design: gain/r2/grid_tune.json G09 (F_S, F_C, umax), phase/r3/r3.json R1 G09, phasors as in first and second', **f11)

# ---------------------------------------------------------------- F12: the open step (second code B1; panel (b) Q9 of round 2, both codes)
b1 = json.load(open(J('phase', 'r3', 'runs', 'b1.json'), encoding='utf-8'))
rows11 = [dict(f=r['f'], A=r['A'], shift=r['hL_minus1'], umax=r['umax_run'], usable=r['usable']) for r in b1['rows']]
assert len(rows11) == 20
q1 = json.load(open(J('gain', 'r2', 'runs', 'cw', 'q8q9.json'), encoding='utf-8'))
cases = [c[0] for c in q1['cases']]
q9_first = [dict(A=q1['cases'][i][1], shift=q1['q9']['drain_minus_rest'][i]) for i in (cases.index('q9_0197'), cases.index('q9_040'))]
assert all(q1['cases'][cases.index(c)][2] == 'top' for c in ('q9_0197', 'q9_040'))
q2 = json.load(open(J('phase', 'r2', 'runs', 'q9.json'), encoding='utf-8'))
q9_second = [dict(A=r['A'], shift=r['drain_minus_hs']) for r in q2['rows'] if r['A'] > 0]
out['f12'] = dict(src='phase/r3/runs/b1.json rows (f, A, hL_minus1 = steady drain shift h(L) - 1, umax_run, usable); inset: '
                      'gain/r2/runs/cw/q8q9.json q9.drain_minus_rest (cases q9_0197, q9_040; J = %.5f) and phase/r2/runs/q9.json rows '
                      '(drain_minus_hs; J = %.5f): continuous clock through the top gate of an unshifted cell at 0.7 J_th' % (q1['J'], q2['J']),
                  rows=rows11, q9_first=q9_first, q9_second=q9_second, ceiling=0.429)

json.dump(out, open(os.path.join(HERE, 'fc6_data.json'), 'w'), indent=None, separators=(',', ':'))
print('written', os.path.join(HERE, 'fc6_data.json'), os.path.getsize(os.path.join(HERE, 'fc6_data.json')), 'bytes')
