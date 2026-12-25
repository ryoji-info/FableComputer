# extract_data.py - reads the study's stored files and writes fc7_data.json (next to this script), the only data file the figure
# scripts F1, F5, F6 and F7 read. Run with any Python 3 that has numpy:
#     python extract_data.py [<folder that holds model2\ and model3\>]
# Without an argument the script looks for that folder above its own folder. Every block of fc7_data.json names the stored files it
# comes from ("src"). What is computed here and not copied: the ladder read of F7 (written from the plan of round 3, section 1.1 with
# the amendments A1 and A2) and its checks against both codes' result files. A check that fails stops the script.
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
READ = 42.864                                   # the read end of every set (plan of round 3, amendment A1)


def find_base():
    given = [a for a in sys.argv[1:] if not a.startswith('--')]
    if given:
        return given[0]
    d = HERE
    for _ in range(6):
        if os.path.isdir(os.path.join(d, 'model2')) and os.path.isdir(os.path.join(d, 'model3')):
            return d
        d = os.path.dirname(d)
    sys.exit('extract_data.py: give the folder that holds model2\\ and model3\\ as the first argument')


BASE = find_base()
USED = {}                                       # relative path -> figures that need it (for DATA_FILES.md)


def load(rel, fig):
    USED.setdefault(rel, set()).add(fig)
    return json.load(open(os.path.join(BASE, *rel.split('/')), encoding='utf-8'))


def r6(v):
    return [round(float(x), 6) for x in v]


def near(a, b, tol, what):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = float(np.abs(a - b).max()) if a.size else 0.0
    if a.shape != b.shape or not d <= tol:
        sys.exit('CHECK FAILED: %s: %s against %s (largest difference %g)' % (what, a, b, d))
    return d


# ================================================================ F7: one read, several arms
# An arm row is [bits per slot, output y per slot at the read end 42.864]; a group is one row for every arm of the set.
# Slot 0 is the warm-up and is not counted.
def first_round3(name, kinds, fig='F7'):
    """groups of the first code's round-3 files: {(kind, noise scale, twin of, group): [(arm number, bits, y)]}"""
    out = {}
    for f in kinds:
        d = load('model3/first/rows/%s_%s.json' % (f, name), fig)
        e = d['job']['read_ends'].index(READ)
        for k, r in enumerate(d['rows']):
            assert not d['lost'][k] and r['W_over_W0'] == 1
            y = np.array(d['y_re'][k][e]) + 1j * np.array(d['y_im'][k][e])
            out.setdefault((r['kind'], r['noise_scale'], r['twin_of_scale'], r['group'], r['clock']), []).append((r['arm_number'], r['bits_of_slot'], y))
    return out


def second_round3(name, files, fig='F7'):
    out = {}
    for f in files:
        d = load('model3/second/rows/%s.json' % f, fig)
        e = d['read_ends'].index(READ)
        for r in d['rows']:
            assert r['set'] == name and not r['lost'] and r['W_over_W0'] == 1
            y = np.array([complex(*v[e]) for v in r['y']])
            out.setdefault((r['kind'], r['noise_scale'], None, r['group'], r['clock']), []).append((r['arm_index'], r['bits'], y))
    return out


def first_round2(name, clock, fig='F7'):
    """round 2's pairs of rows A and B (set C0 of round 3 reads them again)"""
    out = {}
    for f in ('tune_%s' % name, 'test_%s_c%.3f' % (name, clock)):
        d = load('model2/first/rows/%s.json' % f, fig)
        e = d['job']['read_ends'].index(READ)
        for k, r in enumerate(d['job']['rows']):
            if abs(r['clock'] - clock) > 1e-9:
                continue
            assert not d['lost'][k]
            y = np.array(d['Z_re'][k][e]) + 1j * np.array(d['Z_im'][k][e])
            out.setdefault((f[:4], r['noise_scale'], None, r['pair'], clock), []).append(('AB'.index(r['arm']), r['bits'], y))
    return out


def second_round2(name, clock, fig='F7'):
    out = {}
    for f in ('tune_%s_01' % name, 'test_%s_01' % name):
        d = load('model2/second/rows/%s.json' % f, fig)
        e = d['read_ends'].index(READ)
        bits = {'A': [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], 'B': [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]}      # Part VI, Appendix C
        for r in d['rows']:
            if abs(r['clock'] - clock) > 1e-9:
                continue
            assert not r['lost']
            y = np.array([complex(*v[e]) for v in r['Z']])
            out.setdefault((r['what'], r['scale'], None, r['pair'], clock), []).append(('AB'.index(r['arm']), bits[r['arm']], y))
    return out


def groups(G, kind, scale, twin=None, n=2):
    """(Z, level, y, bit) of the counted slots of the groups of one kind: arrays [group, slot] and [group, arm, slot]"""
    keys = sorted(k for k in G if k[0] == kind and k[1] == scale and k[2] == twin)
    Y, B = [], []
    for k in keys:
        rows = sorted(G[k], key=lambda t: t[0])
        assert [t[0] for t in rows] == list(range(n)), (k, len(rows))
        Y.append([t[2][1:] for t in rows]); B.append([t[1][1:] for t in rows])
    Y, B = np.array(Y), np.array(B)
    return Y.sum(1), B.sum(1), Y, B


def rule_A2(Y, B, n):
    """axis, thresholds and margins from the single arms of the noise-free tuning groups"""
    y0, y1 = Y[B == 0], Y[B == 1]
    best = None
    for th in np.arange(0.0, 360.0, 0.5):
        p = np.exp(-1j * np.radians(th))
        a0, a1 = (y0 * p).real, (y1 * p).real
        j = np.arange(n + 1)
        L = j * a1.min() + (n - j) * a0.min(); U = j * a1.max() + (n - j) * a0.max()
        m = (L[1:] - U[:-1]) / 2
        if best is None or m.min() > best[0] + 1e-15:
            best = (m.min(), th, (U[:-1] + L[1:]) / 2, m)
    return dict(theta=float(best[1]), c=best[2], m=best[3])


def read_v(Z, th):
    return (Z * np.exp(-1j * np.radians(th))).real


def spread_of(Z, Z0, th):
    return float(np.sqrt(np.mean((read_v(Z, th) - read_v(Z0, th)) ** 2)))


def lowest_right(v, lev, cut):
    d = np.abs(v[..., None] - cut['c']); i = d.argmin(-1)
    q = np.take_along_axis(d, i[..., None], -1)[..., 0] / cut['m'][i]
    k = int(q.argmin())
    return float(q.min()), k


res1 = {s['name']: s for s in load('model3/first/result3_first.json', 'F7')['sets']}
res2 = {s['name']: s for s in load('model3/second/result3_second.json', 'F7')['sets']}
F7 = {'src': 'read end 42.864, wall read. First code: model2/first/rows (two arms: tuning and test pairs of A85-G-85 at the clock 0.185 and A40-G-40 at 0.255), '
             'model3/first/rows (three and seven arms: tune_*, random1_* of G3 and G7, mode1_1_* and mode2_1_* of G3). Second code: model2/second/rows, model3/second/rows. '
             'Axis, thresholds, margins: worked out here by the rule of amendment A2 from the noise-free tuning rows and equal to result3_first.json and result3_second.json; '
             'F of the test rows (for three arms the smallest of the three kinds of test rows, as in the study\'s summary), wrong counts: the result files (tests)', 'sets': {}}
print('F7: own reader against the result files (theta, thresholds, margins, spread of the tuning rows, wrong levels, lowest right)')
for n, base1, base2 in ((2, 'C0, %s at %.3f', 'C0: %s'), (3, 'G3-%s', 'G3-%s'), (7, 'G7-%s', 'G7-%s')):
    for fr, clock, old in (('0.85', 0.185, 'A85-G-85'), ('0.40', 0.255, 'A40-G-40')):
        tag = {'0.85': '85', '0.40': '40'}[fr]
        if n == 2:
            G1, G2 = first_round2(old, clock), second_round2(old, clock)
            n1, n2 = base1 % (old, clock), base2 % old
            q1 = dict(nf=('tune', 0, None), noisy=('tune', 1, None), tests=[('random', ('test', 1, None), None)]); q2 = dict(q1)
        else:
            name = base1 % tag
            G1 = first_round3(name, ('tune', 'random1') + (('mode1_1', 'mode2_1') if n == 3 else ()))
            G2 = second_round3(name, ['tune_%s_01' % name] + ['test_%s_%02d' % (name, i) for i in range(1, 4 if n == 3 else 5)])
            n1 = n2 = name
            # the counted test rows at noise scale 1: random bits; for three arms also the two orders of the program bit.  (name in the result file, rows, the same groups without noise)
            q1 = dict(nf=('tune', 0, 1), noisy=('tune', 1, None), tests=[('random', ('random', 1, None), ('random', 0, 1))] + ([('program_mode_%d' % i, ('mode%d' % i, 1, None), ('mode%d' % i, 0, 1)) for i in (1, 2)] if n == 3 else []))
            q2 = dict(nf=('tune', 0, None), noisy=('tune', 1, None), tests=[(k, (k, 1, None), None) for k in ('random',) + (('program_mode_1', 'program_mode_2') if n == 3 else ())])
        rec = dict(arms=n, friction_ps=float(fr), clock=clock)
        for code, G, q, R in (('first', G1, q1, res1[n1]), ('second', G2, q2, res2[n2])):
            Z0, L0, Y0, B0 = groups(G, *q['nf'], n=n)
            cut = rule_A2(Y0, B0, n)
            what = '%s, %s' % (code, R['name'])
            d1 = near([cut['theta']], [R['theta_deg']], 1e-9, what + ' theta')
            d2 = near(cut['c'], R['thresholds'], 2e-9, what + ' thresholds'); d3 = near(cut['m'], R['margins'], 2e-9, what + ' margins')
            Zt, Lt, _, _ = groups(G, *q['noisy'], n=n)
            sp = spread_of(Zt, Z0, cut['theta']); d4 = near([sp], [R['spread']], 2e-9, what + ' spread')
            ZZ, LL, by_kind = [], [], {}
            for kind, sel, twin in q['tests']:
                Z, L, Y, B = groups(G, *sel, n=n); v = read_v(Z, cut['theta']); got = (v[..., None] > cut['c']).sum(-1)
                r = [u for u in R['tests'] if u['kind'] == kind and u['noise_scale'] == 1]; assert len(r) == 1; r = r[0]
                bad = int((got != L).sum()); low, _ = lowest_right(v, L, cut)
                assert Z.size == r['slots_read'] == r['slots_planned'] == (1024 if kind == 'random' else 512) and bad == r['wrong_level'] == 0, (what, kind, Z.size, bad)
                assert r.get('slots_per_level', None) in (None, [int((L == j).sum()) for j in range(n + 1)])
                near([low], [r['lowest_right']], 5e-6, what + ' lowest right, ' + kind)
                f_ = min(r['F']); assert abs(r.get('F_min', f_) - f_) < 1e-12
                if twin:                                 # the first code ran the same groups without noise: F of the test rows once more
                    Zw, Lw, _, _ = groups(G, *twin, n=n); assert (Lw == L).all()
                    near([float(cut['m'].min() / spread_of(Z, Zw, cut['theta']))], [f_], 1e-6, what + ' F of the test rows, ' + kind)
                ZZ.append(Z.ravel()); LL.append(L.ravel()); by_kind[kind] = dict(F=float(f_), lowest_right=low, slots=int(Z.size), wrong_levels=bad)
            Z, L = np.concatenate(ZZ), np.concatenate(LL); Ftest = min(k['F'] for k in by_kind.values()); low = min(k['lowest_right'] for k in by_kind.values()); wrong = sum(k['wrong_levels'] for k in by_kind.values())
            occ = [int((L0 == j).sum()) for j in range(n + 1)]
            P0, P1 = Y0[B0 == 0].mean(), Y0[B0 == 1].mean()
            c = dict(theta=cut['theta'], c=[float(x) for x in cut['c']], m=[float(x) for x in cut['m']], spread_tuning=sp, F_test=float(Ftest),
                     tests=by_kind, wrong_levels=wrong, slots=int(Z.size), lowest_right=low, P0=[float(P0.real), float(P0.imag)], P1=[float(P1.real), float(P1.imag)], tuning_slots_per_level=occ,
                     test_slots_per_level=[int((L == j).sum()) for j in range(n + 1)])
            if code == 'first':
                c['test'] =dict(re=r6(Z.ravel().real), im=r6(Z.ravel().imag), level=[int(x) for x in L.ravel()])
                c['noise_free'] = dict(re=r6(Z0.ravel().real), im=r6(Z0.ravel().imag), level=[int(x) for x in L0.ravel()])
            rec[code] = c
            print('  %-24s %d arms %s ps: theta %.1f (diff %.0e), thresholds (%.0e), margins (%.0e), spread %.5f (%.0e); test: %d wrong of %d, lowest right %.4f, F %.2f (%s)'
                  % (what, n, fr, cut['theta'], d1, d2, d3, sp, d4, wrong, Z.size, low, Ftest, ', '.join('%s %.2f' % (k, u['F']) for k, u in by_kind.items())))
        F7['sets']['%d_%s' % (n, fr)] = rec

# ================================================================ F5: how the arm works
V = load('model3/common/plan3_values.json', 'F5')
AR = V['arm_A85']
LN = AR['lengths_nm']; b0, b1, one = LN['inner_S'], LN['inner_S'] + LN['gap'], sum(LN.values())
assert (b0, b1, one, AR['stack_nm'], AR['contact']['l_c_nm'], AR['clock']['electrodes'], AR['clock']['form']) == (240.0, 300.0, 385.0, [5, 5, 5], 160.0, {'TL': -1.0, 'TR': 1.0}, 'V')
assert V['arm_A85S']['strip_nm'] == 60.0 and V['arm_A85S']['slit_nm'] == 10.0
LV = [AR['levels']['bit0'], AR['levels']['bit1']]
assert LV == [{'Si': -0.2, 'SoL': 1.0, 'SoR': 1.0}, {'Si': 1.0, 'SoL': 0.2, 'SoR': 0.2}]
WE = V['model']['edges_nm'] / (2 * np.arctanh(0.8))             # nm: a tanh edge that is 10 nm wide from 10 to 90 %


def rest(x, lv):
    """density at rest along the arm for the levels of a bit: 1 + the sum of level x window (plan of round 2, 1.3)"""
    return 1 + lv['Si'] * 0.5 * (1 - np.tanh((np.abs(x) - b0) / WE)) + lv['SoL'] * 0.5 * (1 - np.tanh((x + b1) / WE)) + lv['SoR'] * 0.5 * (1 + np.tanh((x - b1) / WE))


tr = np.load(os.path.join(HERE, 'traces_F6.npz'))               # made by record_traces_F6.py (traces_README.md)
xn, S_, TC_ = tr['x_nm'], float(tr['slot_units']), float(tr['period_units'])
slots, tp = [int(k) for k in tr['slots']], tr['t_profiles']
wave = []
for bit, row, slot in ((0, 1, 5), (1, 0, 6)):                    # arm b in slot 5 and arm a in slot 6: the bit was the same in the slot before
    bits = tr['bits_a'] if row == 0 else tr['bits_b']
    assert bits[slot] == bits[slot - 1] == bit
    k = slots.index(slot); near(tr['rest_density'][row, k], rest(xn, LV[bit]), 1e-12, 'rest density of bit %d' % bit)
    t1 = slot * S_ + float(tr['read_end']); m = (tp >= t1 - TC_ - 1e-9) & (tp < t1 - 1e-9); tm = tp[m]
    assert m.sum() == 40                                         # one carrier period, 40 equal steps
    d_ = tr['h'][m][:, row].astype(float) - tr['rest_density'][row, k]
    w = 2 * np.pi / TC_; H1 = 2j * (np.exp(-1j * w * (tm + 150.0))[:, None] * (d_ - d_.mean(0))).mean(0)      # y = Im(H1 exp(i w t)), t from the start of the run (slot 0 at 150)
    Y1 = H1 - tr['clock_swing'][row, k]                          # the wave of the read, h - h_ref: without the part of the density that follows the clock voltage at once (0 under the strips)
    odd = np.abs(Y1 + Y1[::-1]).max()
    end = H1[-1]; j = int(np.argmax(np.imag(end * np.exp(1j * w * (tm + 150.0)))))
    wave.append(dict(bit=bit, wave=np.round(np.real(Y1 * np.exp(-1j * np.angle(end))), 5).tolist(),
                     end_size=float(abs(end)), end_phase=float(np.degrees(np.angle(end))), not_odd=float(odd), strip=[float(abs(tr['y_strip'][row, slot])), float(np.degrees(np.angle(tr['y_strip'][row, slot])))]))
    print('F5 wave of bit %d: 1-THz part at the end %.4f at %.2f deg, even part of it at most %.1e; strip read of the row %.4f at %.2f deg; whole density at that moment: ends %.3f %.3f, middle %.3f'
          % (bit, abs(end), np.degrees(np.angle(end)), odd, *wave[-1]['strip'], d_[j][0], d_[j][-1], d_[j][len(xn) // 2]))
xf = np.arange(-one, one + 0.25, 0.5)
F5 = dict(src='lengths, levels: model3/common/plan3_values.json (arm_A85, arm_A85S); rest density: worked out from the levels and the 10-nm edges; wave: src/traces_F6.npz (first code, strip-read arm, clock 0.260, 0.85 ps, no noise; '
              'arm b in slot 5 for bit 0, arm a in slot 6 for bit 1): 1-THz part of h - h_ref, the variable of the read; outputs: held states of the final arm at 41 levels, model3/first/c2_tables.json and model3/second/c2_tables.json (arm W1.0000)',
          x_nm=np.round(xn, 4).tolist(), wave=wave, wave_clock=float(tr['clock_amplitude']), x_rest=xf.tolist(), rest=[np.round(rest(xf, lv), 5).tolist() for lv in LV], lengths=LN, contact_nm=160.0, strip_nm=60.0, slit_nm=10.0, levels=LV, outputs={})
held = load('model2/first/held_first.json', 'F5')['rows']; mg = load('model2/merge/merge2.json', 'F5')['summary']
for code in ('first', 'second'):
    for T_ in load('model3/%s/c2_tables.json' % code, 'F5')['tables']:
        if T_['arm'] != 'W1.0000':
            continue
        fr = '%.2f' % T_['friction_ps']; clock = {'0.85': 0.185, '0.40': 0.255}[fr]
        assert T_['clock'] == clock and len(T_['lambda']) == 41
        P0, P1 = complex(*T_['P0']), complex(*T_['P1']); y = [complex(*v) for v in T_['y']]
        assert abs(y[0] - P0) < 1e-12 and abs(y[-1] - P1) < 1e-12
        if code == 'first':                                      # the same held states as round 2 stored
            for b, p in ((0, P0), (1, P1)):
                r = [r for r in held if r['what'] == 'set A85-G-%s' % fr[2:] and r['clock'] == clock and r['bit'] == b]
                near([p.real, p.imag], r[0]['Z'][1], 1e-9, 'held output of bit %d at %s ps' % (b, fr))
        q = mg['A85-G-85' if fr == '0.85' else 'A40-G-40']; i = 0 if code == 'first' else 1
        ang = np.degrees(np.angle(P1 / P0)); near([abs(P0), abs(P1), ang / 100], [q['size0'][i], q['size1'][i], q['angle'][i] / 100], 1.5e-3, 'sizes and angle against merge2.json')
        F5['outputs'].setdefault(fr, {})[code] = dict(clock=clock, P0=T_['P0'], P1=T_['P1'], path=[[round(v.real, 5), round(v.imag, 5)] for v in y], sizes=[abs(P0), abs(P1)], phases=[float(np.degrees(np.angle(P0))), float(np.degrees(np.angle(P1)))], angle=float(ang))
        print('F5 outputs, %s code, %s ps: %.4f at %.2f, %.4f at %.2f, angle %.2f (merge2: %.4f, %.4f, %.2f)' % (code, fr, abs(P0), np.degrees(np.angle(P0)), abs(P1), np.degrees(np.angle(P1)), ang, q['size0'][i], q['size1'][i], q['angle'][i]))

# ================================================================ F6: the slot
hs = res1['HS-85']; nom = hs if hs['clock'] == 0.26 else None
assert nom is not None
th, c_, m_ = nom['theta_deg'], nom['thresholds'], nom['margins']
Z6 = [(tr['y_strip'][2 * i] + tr['y_strip'][2 * i + 1]) * np.exp(-1j * np.radians(th)) for i in (0, 1)]       # no noise, thermal noise
lev = (tr['bits_a'] + tr['bits_b'])[slots]
for z in Z6:
    assert [(int((z[k].real > np.array(c_)).sum())) for k in slots] == lev.tolist()
n4 = slice(None, None, 2)                                       # 25 samples per carrier period
F6 = dict(src='src/traces_F6.npz (first code, set HS-85, test group 17, slots 4 to 7; see traces_README.md); axis and thresholds: model3/first/result3_first.json, set HS-85',
          slots=slots, slot=S_, unit_ps=float(tr['unit_ps']), read_end=float(tr['read_end']), period=TC_, clock_amplitude=float(tr['clock_amplitude']), theta=th, thresholds=c_, margins=m_,
          bits_a=[int(tr['bits_a'][k]) for k in slots], bits_b=[int(tr['bits_b'][k]) for k in slots], bits_before=[int(tr['bits_a'][slots[0] - 1]), int(tr['bits_b'][slots[0] - 1])],
          t=np.round(tr['t'][n4], 4).tolist(), clock=np.round(tr['clock_TR'][n4], 5).tolist(), levels_a=np.round(tr['levels_a'][n4][:, :2], 5).tolist(), levels_b=np.round(tr['levels_b'][n4][:, :2], 5).tolist(),
          right=[np.round(tr['strip_right'][n4][:, i], 5).tolist() for i in range(4)], left=[np.round(tr['strip_left'][n4][:, i], 5).tolist() for i in range(4)],
          read=[[float(z[k].real) for k in slots] for z in Z6], level=lev.tolist(), largest_difference=float(tr['largest_difference']))
assert np.abs(tr['levels_a'][:, 1] - tr['levels_a'][:, 2]).max() == 0 and np.abs(tr['clock_TL'] + tr['clock_TR']).max() == 0
print('F6 reads of slots %s: no noise %s, thermal noise %s; thresholds %s' % (slots, np.round(F6['read'][0], 4).tolist(), np.round(F6['read'][1], 4).tolist(), np.round(c_, 4).tolist()))
USED['model3/first/result3_first.json'].add('F6')
# ================================================================ F1: the cells of the series side by side
p2 = load('model2/common/plan2_values.json', 'F1'); six = p2['arms']['M220']['lengths_nm']                # Part VI's lengths, per half of the first mirrored arm
F1 = dict(src='Part I: Section 5, Eq. (4), and Table 3, row "Logic cell" (L about 576 nm), Section 3.1 (10 nm of hBN under the top gate; the depth of the global back gate is not given). '
              'Part V: Section 3.1 and Table 2 (stack 2/2/2; 109.967, 68.936 and 109.967 nm). Part VI: Section 3.1 (stack 5/5/5; 136.056, 85.290, 136.056 nm) and model2/common/plan2_values.json, arms/M220. '
              'Part VII: model3/common/plan3_values.json, arm_A85 and arm_A85S; model2/design/design_choice2.json',
          part1=dict(length=576.0, hbn=[10.0]), part5=dict(lengths=[109.967, 68.936, 109.967], hbn=[2.0, 2.0, 2.0]),
          part6=dict(lengths=[six['inner_S'], six['gap'], six['outer_S']], hbn=[5.0, 5.0, 5.0]),
          part7=dict(lengths=LN, hbn=[float(v) for v in AR['stack_nm']], contact=160.0, strip=60.0, slit=10.0, contact_ohm_um=AR['contact']['R_c_ohm_um'], levels=LV))
near(F1['part6']['lengths'], [136.056, 85.290, 136.056], 1e-9, "Part VI's lengths in plan2_values.json against its text")
dc = [a for a in load('model2/design/design_choice2.json', 'F1')['arms'] if a['name'] == 'A85'][0]
assert dc['lengths_nm'] == LN and dc['stack_nm'] == AR['stack_nm'] and dc['levels']['bit0'] == LV[0] and dc['levels']['bit1'] == LV[1] and dc['contact']['l_c_nm'] == 160.0 and F1['part7']['contact_ohm_um'] == 150.0
USED['model3/common/plan3_values.json'].add('F1')
print('F1 lengths: Part I %.1f, Part V %.1f, Part VI %.1f, Part VII %.1f nm' % (F1['part1']['length'], sum(F1['part5']['lengths']), sum(F1['part6']['lengths']), 2 * sum(LN.values())))
out = {'F1': F1, 'F5': F5, 'F6': F6, 'F7': F7}
if __name__ == '__main__':
    p = os.path.join(HERE, 'fc7_data.json')
    json.dump(out, open(p, 'w', encoding='utf-8'), separators=(',', ':'))
    print('written fc7_data.json, %d bytes' % os.path.getsize(p))
    print('stored files read: %d' % len(USED))
    if '--files' in sys.argv:
        for k in sorted(USED):
            print('%s | %d | %s' % (k, os.path.getsize(os.path.join(BASE, *k.split('/'))), ', '.join(sorted(USED[k]))))
