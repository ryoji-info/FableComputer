# The recount: reads the row files of the first code (rows2\) with my own reader and writes recount_first.json.
# Written before any result file of the first code was opened.
import json, os, sys, time, hashlib, math
import numpy as np
import my_reader as R

ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'rows2')
HERE = os.path.dirname(os.path.abspath(__file__))
A, B = R.A_BITS[1:], R.B_BITS[1:]
MAIN = ('QB0', 'QB150', 'QV150', 'M50', 'M220', 'MC1', 'MC2')
KEPT = ('QB0p', 'QB150p', 'QV150p')
CONTACT = {(0.165, 50.0): 'c50', (0.7258, 220.0): 'c220'}


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, np.ndarray):
        return clean(x.tolist())
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer, int)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return float(x) if math.isfinite(x) else None
    return x


class Rows:
    def __init__(self, name, read='V'):
        d = json.load(open(os.path.join(ROWS, name + '.json'), encoding='utf-8'))
        self.name, self.job, self.r = name, d['job'], d['job']['rows']
        assert tuple(self.job['read_ends']) == R.READ_ENDS and self.job['slots'] == 17
        def c(k):
            return np.array(d[k + '_re' if k[0] == 'Y' else k + 're'] if k not in ('Zright', 'Zleft') else d[k + '_re'], float) \
                + 1j * np.array(d[k + '_im' if k[0] == 'Y' else k + 'im'] if k not in ('Zright', 'Zleft') else d[k + '_im'], float)
        L = 'Z' if read == 'V' else 'Y'
        if self.job['geometry'] == 'mirror':
            z = (c(L + 'right') - c(L + 'left')) / 2               # plan, section 2: the odd part of the two ends
        else:
            z = c(L)
        self.stored_odd_difference = float(np.nanmax(np.abs(z - c(L))))
        # a failed row must have no numbers after the failure and numbers before it
        self.z = z[:, :, 1:]                                       # counted slots 1 ... 16
        self.umax, self.umean = np.array(d['umax'], float), np.array(d['umean'], float)
        self.hmin, self.dead = np.array(d['hmin'], float), np.array(d['dead'], bool)
        self.dead_t = np.array(d['dead_t'], float)
        # a read counts only if its read period ended before the row failed (the density reached zero): the stored file may hold
        # numbers after the failure, where a row went on after its density had been below zero
        ends = self.job['Tset'] + self.job['slot'] * np.arange(1, 17)[None, None, :] + np.array(R.READ_ENDS)[None, :, None]
        late = self.dead[:, None, None] & (ends > np.where(self.dead, self.dead_t, np.inf)[:, None, None])
        self.numbers_after_failure = np.isfinite(self.z.real) & late
        self.z_loose = self.z.copy()
        self.z = np.where(late, np.nan + 1j * np.nan, self.z)
        for k, r in enumerate(self.r):
            want = R.A_BITS if r['arm'] == 'A' else R.B_BITS
            assert list(want) == r['bits'], (name, k)

    def pick(self, kind, clock, scale):
        """Indices of arm A and arm B, in the order of the pair number; each pair must be there exactly once."""
        out = []
        for arm in 'AB':
            i = [k for k, r in enumerate(self.r) if r['kind'] == kind and r['clock'] == clock and r['noise_scale'] == scale and r['arm'] == arm]
            i.sort(key=lambda k: self.r[k]['pair'])
            assert [self.r[k]['pair'] for k in i] == list(range(len(i))), (self.name, kind, clock, scale)
            out.append(i)
        assert len(out[0]) == len(out[1])
        return out

    def clocks(self, kind):
        return sorted({r['clock'] for r in self.r if r['kind'] == kind})


def nmax(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(x.max()) if x.size else None


def tune_clock(F, clock):
    ia0, ib0 = F.pick('tune', clock, 0.0)
    ia, ib = F.pick('tune', clock, 1.0)
    assert len(ia0) == 1
    ends, j, f = R.tune(F.z[ia0[0]], F.z[ib0[0]], F.z[ia], F.z[ib], A, B)
    e = ends[j]; al = ia + ib; nf = ia0 + ib0
    q = {'clock': clock, 'read_end': e['read_end'], **{k: e['sizes'][k] for k in ('size0', 'size1', 'angle_deg', 'wave_unequal')},
         'margin': {n: e['cal'][n][2] for n in R.OUT}, 'F': {n: e['count'][n]['F'] for n in R.OUT},
         'wrong_tuning': {n: e['count'][n]['wrong'] for n in R.OUT}, 'slots_tuning': e['count']['SUM']['decided'],
         'wrong_noise_free': e['noise_free_wrong'],
         'speed_thermal': nmax(F.umax[al]), 'speed_noise_free': nmax(F.umax[nf]),
         'speed_thermal_mean_40fs': nmax(F.umean[al]), 'speed_noise_free_mean_40fs': nmax(F.umean[nf]),
         'rows_failed': int(F.dead[al + nf].sum()),
         'axis_deg': {n: e['cal'][n][0] for n in R.OUT}, 'threshold': {n: e['cal'][n][1] for n in R.OUT},
         'spread': {n: e['count'][n]['spread'] for n in R.OUT}, 'lowest_right_tuning': {n: e['count'][n]['lowest_right'] for n in R.OUT},
         'smaller_F': min(e['count']['SUM']['F'], e['count']['CARRY']['F']),
         'smaller_F_by_read_end': dict(zip(map(str, R.READ_ENDS), f)),
         'margin_by_read_end': {str(x['read_end']): {n: x['cal'][n][2] for n in R.OUT} for x in ends},
         'F_by_read_end': {str(x['read_end']): {n: x['count'][n]['F'] for n in R.OUT} for x in ends},
         'other_readings_of_the_sizes': {k: e['sizes'][k] for k in ('size0_of_mean', 'size1_of_mean', 'wave_from_means', 'Z0_mean', 'Z1_mean')},
         'lowest_density': float(np.nanmin(F.hmin[al + nf]))}
    why = []
    if max(q['wrong_noise_free'].values()) > 0:
        why.append('wrong output without noise')
    if q['rows_failed']:
        why.append('%d rows failed' % q['rows_failed'])
    if q['speed_noise_free'] is None or q['speed_noise_free'] > R.LIMIT_NOISE_FREE:
        why.append('fluid speed without noise %.4f over 0.36' % q['speed_noise_free'])
    q['admissible'], q['why_not'] = not why, '; '.join(why)
    base = max(q['wrong_noise_free'].values()) == 0 and not q['rows_failed']
    q['admissible_by_largest_speed_with_noise_0.386'] = bool(base and q['speed_thermal'] <= R.LIMIT_WITH_NOISE)
    q['admissible_by_40fs_mean_speed_0.386'] = bool(base and q['speed_thermal_mean_40fs'] <= R.LIMIT_WITH_NOISE)
    return q, {'cal': e['cal'], 'v0': e['v0'], 'j': j}


def choose(cl, key='admissible'):
    ad = [q for q in cl if q[key]]
    if ad:
        return max(ad, key=lambda q: q['smaller_F'])['clock'], True
    return max(cl, key=lambda q: q['smaller_F'])['clock'], False


def test_rows(F, kind, clock, scale, fz):
    ia, ib = F.pick(kind, clock, scale)
    if not ia:
        return None
    j = fz['j']; za, zb = F.z[ia][:, j], F.z[ib][:, j]
    miss = ~np.isfinite(za.real) | ~np.isfinite(zb.real)
    v = R.project(za, zb, fz['cal'])
    c = R.count(v, fz['v0'], fz['cal'], A, B, missing=miss)
    al = ia + ib
    out = {'noise_scale': scale, 'W_um': 0.686 / scale ** 2, 'pairs': len(ia), 'slots': c['SUM']['decided'],
           'wrong': {n: c[n]['wrong'] for n in R.OUT}, 'lowest_right': {n: c[n]['lowest_right'] for n in R.OUT},
           'F': {n: c[n]['F'] for n in R.OUT}, 'speed': nmax(F.umax[al][~F.dead[al]]), 'rows_failed': int(F.dead[al].sum()),
           'slots_planned': 16 * len(ia), 'slots_without_a_read': int(miss.sum()),
           'spread': {n: c[n]['spread'] for n in R.OUT}, 'mean_shift': {n: c[n]['mean_shift'] for n in R.OUT},
           'speed_mean_40fs': nmax(F.umean[al][~F.dead[al]]) if (~F.dead[al]).any() else None,
           'rows_with_speed_over_0.429': int((F.umax[al][~F.dead[al]] > 0.429).sum()),
           'rows_with_speed_over_0.386': int((F.umax[al][~F.dead[al]] > 0.386).sum()),
           'lowest_density_of_rows_that_did_not_fail': float(F.hmin[al][~F.dead[al]].min()) if (~F.dead[al]).any() else None,
           'wrong_slots': {n: c[n]['wrong_list'] for n in R.OUT} if max(c[n]['wrong'] for n in R.OUT) <= 60 else 'more than 60'}
    if miss.any():
        z0a, z0b = np.where(np.isfinite(za.real), za, 0), np.where(np.isfinite(zb.real), zb, 0)
        # 1. an arm without a phasor is read as zero
        cz = R.count(R.project(z0a, z0b, fz['cal']), fz['v0'], fz['cal'], A, B, missing=np.zeros(miss.shape, bool))
        # 2. pairs with a failed row are left out
        good = ~(F.dead[ia] | F.dead[ib])
        cg = R.count({n: v[n][good] for n in R.OUT}, fz['v0'], fz['cal'], A, B) if good.any() else None
        # 3. the stored numbers as they are: numbers after the failure are used, null is read as zero
        la, lb = F.z_loose[ia][:, j], F.z_loose[ib][:, j]
        finite = np.isfinite(la.real) & np.isfinite(lb.real)
        cl = R.count(R.project(np.where(np.isfinite(la.real), la, 0), np.where(np.isfinite(lb.real), lb, 0), fz['cal']), fz['v0'], fz['cal'], A, B,
                     missing=np.zeros(miss.shape, bool))
        cf = R.count(R.project(la, lb, fz['cal']), fz['v0'], fz['cal'], A, B, missing=~finite)
        out['slots_with_a_number_after_the_failure'] = int((finite & miss).sum())
        out['other_readings_of_failed_rows'] = {
            'stored_numbers_as_they_are_null_read_as_zero': {'slots': 16 * len(ia), 'wrong': {n: cl[n]['wrong'] for n in R.OUT}, 'F': {n: cl[n]['F'] for n in R.OUT},
                                                             'lowest_right': {n: cl[n]['lowest_right'] for n in R.OUT}},
            'every_slot_with_two_stored_numbers': {'slots': cf['SUM']['decided'], 'wrong': {n: cf[n]['wrong'] for n in R.OUT}, 'F': {n: cf[n]['F'] for n in R.OUT},
                                                   'lowest_right': {n: cf[n]['lowest_right'] for n in R.OUT}},
            'missing_slot_counts_as_wrong': {'slots': 16 * len(ia), 'wrong': {n: c[n]['wrong'] + int(miss.sum()) for n in R.OUT}},
            'missing_phasor_read_as_zero': {'slots': 16 * len(ia), 'wrong': {n: cz[n]['wrong'] for n in R.OUT}, 'F': {n: cz[n]['F'] for n in R.OUT},
                                            'lowest_right': {n: cz[n]['lowest_right'] for n in R.OUT}},
            'without_the_pairs_with_a_failed_row': None if cg is None else {'pairs': int(good.sum()), 'slots': cg['SUM']['decided'],
                                            'wrong': {n: cg[n]['wrong'] for n in R.OUT}, 'F': {n: cg[n]['F'] for n in R.OUT},
                                            'lowest_right': {n: cg[n]['lowest_right'] for n in R.OUT}}}
        out['failed_rows'] = [{'arm': F.r[k]['arm'], 'pair': F.r[k]['pair'], 'seed': F.r[k]['seed'], 'time': float(F.dead_t[k]),
                               'slot': float((F.dead_t[k] - F.job['Tset']) / F.job['slot'])} for k in al if F.dead[k]]
    return out


def header(F, name):
    r = F.r[0]
    q = F.job['geometry'] == 'quarter'
    return {'name': name, 'geometry': F.job['geometry'], 'design': None if q else ('M0' if name.startswith('M5') or name.startswith('M2') else name),
            'contact': None if q else CONTACT.get((r['gc'], r['lc']), 'g_c %g over %g nm' % (r['gc'], r['lc'])),
            'R_ohm_um': r['R'] if q else None, 'form': r['form'], 'noise': 'thermal, section 4 of the plan', 'W_um': r['W_um'],
            'cells': F.job['cells'], 'steps_per_half_period': F.job['steps_per_half_period'], 'source_end': r['end'] if q else None,
            'fast_at_the_first_clock': r['fast'], 'levels_bit0': r['lv0'], 'levels_bit1': r['lv1']}


def whole_set(name, read='V'):
    F = Rows('tune_' + name, read)
    s = header(F, name)
    cl, fz = [], {}
    for c in F.clocks('tune'):
        q, z = tune_clock(F, c); cl.append(q); fz[c] = z
    s['clocks'] = cl
    ch, ok = choose(cl)
    s['chosen_clock'] = ch
    s['chosen_note'] = ('none admissible, best one anyway' if not ok else 'at the end of the list' if len(cl) > 1 and ch == cl[-1]['clock'] else '')
    a1, o1 = choose(cl, 'admissible_by_largest_speed_with_noise_0.386'); a2, o2 = choose(cl, 'admissible_by_40fs_mean_speed_0.386')
    s['clock_by_the_first_rule_largest_speed_with_noise_0.386'] = a1 if o1 else None
    s['clock_by_the_40fs_mean_speed_0.386'] = a2 if o2 else None
    s['test'] = []
    odd = [F.stored_odd_difference]
    for kind in ('test', 'half'):
        p = os.path.join(ROWS, '%s_%s.json' % (kind, name))
        if not os.path.exists(p):
            continue
        G = Rows(kind + '_' + name, read); odd.append(G.stored_odd_difference)
        s['%s_rows_are_at_the_clocks' % kind] = G.clocks(kind)
        for scale in sorted({r['noise_scale'] for r in G.r}):
            if ch in G.clocks(kind):
                s['test'].append(test_rows(G, kind, ch, scale, fz[ch]))
    s['largest_difference_of_the_stored_arm_output_from_mine'] = max(odd)
    t1 = [t for t in s['test'] if t['noise_scale'] == 1.0]
    nf = next(q for q in cl if q['clock'] == ch)['wrong_noise_free']
    s['works'] = bool(t1 and max(nf.values()) == 0 and max(t1[0]['wrong'].values()) == 0 and t1[0]['slots_without_a_read'] == 0) if t1 else None
    return s, fz


def other_clocks(name, fz, read='V'):
    p = os.path.join(ROWS, 'more_%s.json' % name)
    if not os.path.exists(p):
        return None
    G = Rows('more_' + name, read)
    kinds = sorted({r['kind'] for r in G.r}); assert len(kinds) == 1
    return {'set': name, 'clocks': [{'clock': c, 'test': [test_rows(G, kinds[0], c, n, fz[c]) for n in sorted({r['noise_scale'] for r in G.r})]}
                                    for c in G.clocks(kinds[0])]}


def check_file(kind, name, read='V'):
    """step, same, own, fine: the whole procedure inside one file."""
    F = Rows('%s_%s' % (kind, name), read)
    s = header(F, name); s['check'] = kind
    c = F.clocks('tune'); assert len(c) == 1
    q, fz = tune_clock(F, c[0]); s['clocks'] = [q]; s['chosen_clock'] = c[0]
    s['test'] = [test_rows(F, 'test', c[0], 1.0, fz)]
    return s


def main():
    t0 = time.time()
    out = {'code': 'first', 'made_by': 'recount', 'read': 'part A of the plan (Zre, Zim; mirrored arm from its two ends)',
           'how_failed_rows_are_read': 'a phasor counts only if its read period ended before the density of its row reached zero (dead_t); '
                                       'a slot without such a phasor in one of the two arms is not decided: "wrong", "slots", F and lowest right use the decided slots; '
                                       '"slots_without_a_read" gives the others; "other_readings_of_failed_rows" gives the counts under three other readings; '
                                       '"works" needs all planned slots of the thermal test rows decided and right',
           'sets': [], 'extra_sets_pressure_kept': [], 'other_admissible_clocks': [], 'checks_cells_and_steps': [], 'sets_with_part_VI_read_y': []}
    for n in MAIN:
        s, fz = whole_set(n); out['sets'].append(s)
        m = other_clocks(n, fz)
        if m:
            out['other_admissible_clocks'].append(m)
    for n in KEPT:
        out['extra_sets_pressure_kept'].append(whole_set(n)[0])
    for k in ('step', 'same', 'own', 'fine'):
        for n in MAIN + KEPT:
            if os.path.exists(os.path.join(ROWS, '%s_%s.json' % (k, n))):
                out['checks_cells_and_steps'].append(check_file(k, n))
    for n in MAIN + KEPT:
        out['sets_with_part_VI_read_y'].append(whole_set(n, 'y')[0])
    p = os.path.join(HERE, 'recount_first.json')
    if os.path.exists(p) and '--again' not in sys.argv:
        sys.exit('recount_first.json is there already; nothing written')
    txt = json.dumps(clean(out), indent=1, allow_nan=False)
    open(p, 'w', encoding='utf-8', newline='\n').write(txt)
    print('written', p, len(txt), 'sha256', hashlib.sha256(txt.encode('utf-8')).hexdigest(), time.strftime('%Y-%m-%d %H:%M:%S'), '%.1f s' % (time.time() - t0))
    return out


def f3(d, k='%.3f'):
    return ' / '.join('-' if d[n] is None else k % d[n] for n in R.OUT)


def show(s, w=print):
    w('=== %s %s %s contact %s R %s form %s cells %s; chosen clock %s %s; works %s; first rule: %s, 40-fs mean: %s' % (s['name'], s.get('check', ''), s['geometry'], s['contact'], s['R_ohm_um'],
      s['form'], s['cells'], s['chosen_clock'], s.get('chosen_note', ''), s.get('works'), s.get('clock_by_the_first_rule_largest_speed_with_noise_0.386'), s.get('clock_by_the_40fs_mean_speed_0.386')))
    for q in s['clocks']:
        w('  clock %.3f end %.3f sizes %.4f %.4f angle %.2f wave %.4f margin %s F %s wrong %s nf %s speed th %.4f nf %.4f mean th %.4f nf %.4f failed %d adm %s %s' % (
            q['clock'], q['read_end'], q['size0'], q['size1'], q['angle_deg'], q['wave_unequal'], f3(q['margin'], '%.4f'), f3(q['F'], '%.2f'),
            '/'.join(str(q['wrong_tuning'][n]) for n in R.OUT), '/'.join(str(q['wrong_noise_free'][n]) for n in R.OUT), q['speed_thermal'], q['speed_noise_free'],
            q['speed_thermal_mean_40fs'], q['speed_noise_free_mean_40fs'], q['rows_failed'], q['admissible'], q['why_not']))
    for t in s['test']:
        show_test(t, w)


def show_test(t, w=print):
    w('    test n=%g pairs %d decided %d no read %d wrong %s lowest %s F %s speed %s mean %s failed %d over0.429 %d' % (t['noise_scale'], t['pairs'], t['slots'],
      t['slots_without_a_read'], '/'.join(str(t['wrong'][n]) for n in R.OUT), f3(t['lowest_right']), f3(t['F'], '%.2f'),
      '-' if t['speed'] is None else '%.4f' % t['speed'], '-' if t['speed_mean_40fs'] is None else '%.4f' % t['speed_mean_40fs'], t['rows_failed'], t['rows_with_speed_over_0.429']))
    o = t.get('other_readings_of_failed_rows')
    if o:
        l = o['stored_numbers_as_they_are_null_read_as_zero']
        w('        slots with a number after the failure %d; stored numbers as they are, null = 0: %s F %s lowest %s' % (t['slots_with_a_number_after_the_failure'],
          '/'.join(str(l['wrong'][n]) for n in R.OUT), f3(l['F'], '%.2f'), f3(l['lowest_right'])))
        z = o['missing_phasor_read_as_zero']; g = o['without_the_pairs_with_a_failed_row']
        w('        missing = wrong: %s of %d; missing phasor = 0: %s F %s lowest %s; without failed pairs: %s' % (
            '/'.join(str(o['missing_slot_counts_as_wrong']['wrong'][n]) for n in R.OUT), o['missing_slot_counts_as_wrong']['slots'],
            '/'.join(str(z['wrong'][n]) for n in R.OUT), f3(z['F'], '%.2f'), f3(z['lowest_right']),
            '-' if g is None else '%s of %d, F %s' % ('/'.join(str(g['wrong'][n]) for n in R.OUT), g['slots'], f3(g['F'], '%.2f'))))


if __name__ == '__main__':
    o = main()
    for g in ('sets', 'extra_sets_pressure_kept'):
        for s in o[g]:
            show(s)
    for m in o['other_admissible_clocks']:
        for c in m['clocks']:
            print('--- more', m['set'], c['clock'])
            for t in c['test']:
                show_test(t)
    for s in o['checks_cells_and_steps']:
        show(s)
    print('######## Part VI read y')
    for s in o['sets_with_part_VI_read_y']:
        show(s)
