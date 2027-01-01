# compare8.py - orchestrating session, Part VIII round 1, the merge: the two codes side by side.
# Reads only the two drivers' result files (and, for a column of expected values, the design program's stored
# predictions). Writes compare8_codes.json and COMPARE8.md beside itself. Standard library only.
# Usage: python -B -X utf8 compare8.py [first result] [second result] [predictions]
#
# What is compared, and how a difference is judged:
#   - numbers without noise (cell, table of clock sizes, unequal arms, trims): the difference itself, in steps;
#   - spreads of reads with noise: ratio second / first with its chance error sqrt(1/(2 n1) + 1/(2 n2)) (normal law),
#     flagged above 3 chance errors;
#   - counts of wrong reads: Fisher's exact test of the two shares, flagged below p = 0.01;
#   - a zero in N reads bounds the rate at about 3 / N (95 %): given for the two codes together.
import datetime
import hashlib
import json
import math
import os
import sys

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
HERE = os.path.dirname(os.path.abspath(__file__))
PART7_STEP = {0.85: (0.578, 0.570), 0.40: (0.400, 0.396)}   # PLAN8 Section 10, expectation 1 (first; second)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest().upper()


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def fkey(x):
    return round(float(x), 2)


def cx(p):
    return complex(p[0], p[1])


def log_comb(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_two_sided(w1, n1, w2, n2):
    """Two-sided Fisher exact test for the shares w1/n1 and w2/n2."""
    if n1 <= 0 or n2 <= 0:
        return None
    tot = w1 + w2
    if tot == 0 or tot == n1 + n2:
        return 1.0
    lo = max(0, tot - n2)
    hi = min(tot, n1)
    den = log_comb(n1 + n2, tot)
    logp = [log_comb(n1, k) + log_comb(n2, tot - k) - den for k in range(lo, hi + 1)]
    obs = logp[w1 - lo]
    p = sum(math.exp(v) for v in logp if v <= obs + 1e-9)
    return min(1.0, p)


def ratio_z(r1, n1, r2, n2):
    if not r1 or not r2 or not n1 or not n2:
        return None, None, None
    ratio = r2 / r1
    err = math.sqrt(1.0 / (2 * n1) + 1.0 / (2 * n2))
    return ratio, err, math.log(ratio) / err


def get_test(pk, scale):
    for t in pk.get('tests', []) or []:
        if t.get('noise_scale') == scale:
            return t
    return None


def find_K(lst, K):
    for p in lst or []:
        if p.get('K') == K:
            return p
    return None


def t0_compare(d1, d2, flags):
    out = []
    for a in d1['T0']:
        fr = fkey(a['friction_ps'])
        b = next((x for x in d2['T0'] if fkey(x['friction_ps']) == fr), None)
        if b is None:
            continue
        e = {'friction_ps': fr}
        e['step'] = {'first': a['step'], 'second': b['step'], 'second_over_first_minus_1': b['step'] / a['step'] - 1,
                     'part_VII_first': PART7_STEP[fr][0], 'part_VII_second': PART7_STEP[fr][1],
                     'first_against_part_VII': a['step'] / PART7_STEP[fr][0] - 1,
                     'second_against_part_VII': b['step'] / PART7_STEP[fr][1] - 1}
        for who, v in (('first', e['step']['first_against_part_VII']), ('second', e['step']['second_against_part_VII'])):
            if abs(v) > 0.03:
                flags.append(f'T0 {fr} ps: step of the {who} code is {100 * v:+.2f} % off Part VII (limit 3 %)')
        e['theta_deg'] = {'first': a['theta_deg'], 'second': b['theta_deg'], 'difference': b['theta_deg'] - a['theta_deg']}
        amp = {}
        for st in ('PH', 'PL', 'NH', 'NL'):
            z1, z2 = cx(a['a'][st]), cx(b['a'][st])
            r = z2 / z1
            amp[st] = {'size_ratio_minus_1': abs(r) - 1, 'angle_deg': math.degrees(math.atan2(r.imag, r.real))}
        e['a_second_over_first'] = amp
        e['mirror'] = {'first': a.get('mirror'), 'second': b.get('mirror')}
        e['zeros'] = {'first': a.get('zeros'), 'second': b.get('zeros')}
        h = {}
        for kind in ('on_off', 'sign'):
            h[kind] = {c: {k: (x.get('histories', {}).get(kind, {}) or {}).get(k) for k in ('largest_along', 'largest_across')}
                       for c, x in (('first', a), ('second', b))}
        e['histories'] = h
        w = {}
        for kind in ('g_plus', 'g_minus'):
            w[kind] = {c: {k: (x.get('weight_change', {}).get(kind, {}) or {}).get(k) for k in ('largest_along', 'largest_across')}
                       for c, x in (('first', a), ('second', b))}
        e['weight_change'] = w
        c1, c2 = a['clock_sizes'], b['clock_sizes']
        if c1.get('g') == c2.get('g'):
            du = [u2 - u1 for u1, u2 in zip(c1['u'], c2['u'])]
            dw = [w2 - w1 for w1, w2 in zip(c1['w'], c2['w'])]
            iu = max(range(len(du)), key=lambda i: abs(du[i]))
            iw = max(range(len(dw)), key=lambda i: abs(dw[i]))
            e['clock_sizes'] = {'largest_u_difference': du[iu], 'at_g': c1['g'][iu], 'largest_w_difference': dw[iw],
                                'at_g_w': c1['g'][iw], 'u_at_g_1': {'first': c1['u'][-1], 'second': c2['u'][-1]},
                                'changing_largest_difference': {'first': c1.get('changing_largest_difference'),
                                                                'second': c2.get('changing_largest_difference')}}
            c1c, c2c = c1.get('changing_largest_difference'), c2.get('changing_largest_difference')
            if c1c is not None and c2c is not None and max(c1c, c2c) > 1e-4 and max(c1c, c2c) > 10 * min(c1c, c2c):
                flags.append(f'T0 {fr} ps: clock sizes that change from slot to slot leave {c1c:.2e} (first) and '
                             f'{c2c:.2e} (second) steps: more than a factor of ten apart')
        else:
            e['clock_sizes'] = {'note': 'the two tables have other clock sizes'}
        io = []
        for x1 in a.get('inner_only', []):
            x2 = next((y for y in b.get('inner_only', []) if fkey(y['outer_level']) == fkey(x1['outer_level'])), None)
            if x2:
                io.append({'outer_level': x1['outer_level'],
                           'step_fraction': {'first': x1['step_fraction'], 'second': x2['step_fraction']},
                           'angle_deg': {'first': x1['angle_deg'], 'second': x2['angle_deg']}})
        e['inner_only'] = io
        out.append(e)
    return out


def set_compare(s1, s2, pred, flags, where, slots_per_row=1):
    # slots_per_row: 16 for the set with unequal arms. There the error of a read is mostly the fixed error of its arms,
    # the same in all 16 slots of a row, so the number of independent values is reads / 16.
    e = {'name': s1['name'], 'size': {'first': s1.get('size'), 'second': s2.get('size')},
         'arm_rows': {'first': s1.get('arm_rows'), 'second': s2.get('arm_rows')},
         'rows_lost': {'first': s1.get('rows_lost'), 'second': s2.get('rows_lost')},
         'step': {'first': s1.get('step'), 'second': s2.get('step')},
         'theta_deg': {'first': s1.get('theta_deg'), 'second': s2.get('theta_deg')},
         'unit': s1.get('unit') or s2.get('unit') or 'step', 'per_K': []}
    is_a8 = s1['name'].startswith('A8')
    Ks = sorted({p.get('K') for p in s1.get('per_K', [])} & {p.get('K') for p in s2.get('per_K', [])})
    for K in Ks:
        p1, p2 = find_K(s1['per_K'], K), find_K(s2['per_K'], K)
        k = {'K': K}
        if is_a8:
            for key in ('reads', 'rms_e_noise_free', 'rms_e_with_noise', 'ratio_dB_noise_free', 'ratio_dB_with_noise'):
                k[key] = {'first': p1.get(key), 'second': p2.get(key)}
            ratio, err, z = ratio_z(p1.get('rms_e_with_noise'), p1.get('reads'), p2.get('rms_e_with_noise'), p2.get('reads'))
            k['rms_e_with_noise_second_over_first'] = {'ratio': ratio, 'chance_error': err, 'z': z}
            if z is not None and abs(z) > 3:
                flags.append(f'{where} {s1["name"]} K={K}: error with noise differs, ratio {ratio:.3f}, {z:+.1f} chance errors')
            e['per_K'].append(k)
            continue
        k['frozen_from_tuning'] = {c: {q: p.get(q) for q in ('tuning_reads', 'spread', 'F_plain', 'F_parity')}
                                   for c, p in (('first', p1), ('second', p2))}
        k['works'] = {'first': p1.get('works'), 'second': p2.get('works')}
        nf = {}
        for c, p in (('first', p1), ('second', p2)):
            n = p.get('noise_free') or {}
            nf[c] = {q: n.get(q) for q in ('reads', 'wrong_plain', 'wrong_parity', 'rms_v_minus_c', 'largest_abs_v_minus_c')}
        k['noise_free'] = nf
        k['tests'] = []
        for scale in (1, 2):
            t1, t2 = get_test(p1, scale), get_test(p2, scale)
            if not t1 or not t2:
                continue
            t = {'noise_scale': scale}
            for c, tt in (('first', t1), ('second', t2)):
                rms = tt.get('rms_v_minus_c')
                t[c] = {'reads': tt.get('reads'), 'wrong_plain': tt.get('wrong_plain'), 'wrong_parity': tt.get('wrong_parity'),
                        'rms_v_minus_c': rms, 'mean_v_minus_c': tt.get('mean_v_minus_c'),
                        'largest_abs_v_minus_c': tt.get('largest_abs_v_minus_c'),
                        'F_plain_of_test_reads': (0.5 / rms) if rms else None,
                        'F_parity_of_test_reads': (1.0 / rms) if rms else None}
            ratio, err, z = ratio_z(t1.get('rms_v_minus_c'), (t1.get('reads') or 0) / slots_per_row,
                                    t2.get('rms_v_minus_c'), (t2.get('reads') or 0) / slots_per_row)
            t['rms_second_over_first'] = {'ratio': ratio, 'chance_error': err, 'z': z, 'independent_values_per_read': 1.0 / slots_per_row}
            if z is not None and abs(z) > 3:
                flags.append(f'{where} {s1["name"]} K={K} scale {scale}: spread differs, ratio {ratio:.3f}, {z:+.1f} chance errors')
            for dec in ('wrong_plain', 'wrong_parity'):
                w1, w2 = t1.get(dec), t2.get(dec)
                if w1 is None or w2 is None:
                    continue
                n1, n2 = t1['reads'], t2['reads']
                p = fisher_two_sided(w1, n1, w2, n2)
                both = {'wrong': w1 + w2, 'reads': n1 + n2, 'fisher_p': p}
                if w1 + w2 == 0:
                    both['rate_bound_95'] = 3.0 / (n1 + n2)
                t[dec + '_together'] = both
                if p is not None and p < 0.01:
                    flags.append(f'{where} {s1["name"]} K={K} scale {scale} {dec}: {w1} of {n1} against {w2} of {n2}, p = {p:.4f}')
            if pred:
                pe = {}
                for c in ('first', 'second'):
                    pp = find_K(((pred.get('programs') or {}).get(c) or {}).get('per_K'), K)
                    if pp:
                        pe[c] = {'spread_at_scale_1': pp.get('spread'), 'F_plain': pp.get('F_plain'), 'F_parity': pp.get('F_parity')}
                if pe:
                    t['design_program_expected'] = pe
            k['tests'].append(t)
        e['per_K'].append(k)
    return e


def u_compare(u1, u2, d1, d2, flags):
    out = {}
    # (a) table: the complex change that a length error makes, y(eps) / y(0), per kind, level set and sign of g
    def table_index(u):
        idx = {}
        for r in u['table']:
            idx[(fkey(r['friction_ps']), r['kind'], r['level_set'], round(float(r['eps']), 3), int(round(float(r['g']))))] = cx(r['y'])
        return idx
    i1, i2 = table_index(u1), table_index(u2)
    worst, n, lost = 0.0, 0, 0
    worst_at = None
    for key, y1 in i1.items():
        fr, kind, ls, eps, g = key
        if eps == 0 or key not in i2:
            continue
        b1, b2 = i1.get((fr, kind, ls, 0.0, g)), i2.get((fr, kind, ls, 0.0, g))
        if not b1 or not b2:
            continue
        dif = abs(i2[key] / b2 - y1 / b1)
        n += 1
        if dif > worst:
            worst, worst_at = dif, {'friction_ps': fr, 'kind': kind, 'level_set': ls, 'eps': eps, 'g': g,
                                    'first': [(y1 / b1).real, (y1 / b1).imag], 'second': [(i2[key] / b2).real, (i2[key] / b2).imag]}
    out['table'] = {'compared': n, 'largest_difference_of_y_eps_over_y_0': worst, 'at': worst_at}
    # (b) cells
    def cell_index(u):
        return {(fkey(r['friction_ps']), round(float(r['eps_P']), 3), round(float(r['eps_N']), 3), r['trit'], int(round(float(r['g'])))):
                (r['v'], r['w']) for r in u['cells']}
    c1, c2 = cell_index(u1), cell_index(u2)
    dv, dw = [], []
    wv = (0.0, None)
    for key, (v1, w1) in c1.items():
        if key in c2 and v1 is not None and c2[key][0] is not None:
            a = c2[key][0] - v1
            b = c2[key][1] - w1
            dv.append(a)
            dw.append(b)
            if abs(a) > abs(wv[0]):
                wv = (a, key)
    if dv:
        out['cells'] = {'compared': len(dv), 'largest_v_difference': wv[0], 'at': list(wv[1]) if wv[1] else None,
                        'rms_v_difference': math.sqrt(sum(x * x for x in dv) / len(dv)),
                        'largest_w_difference': max(dw, key=abs), 'rms_w_difference': math.sqrt(sum(x * x for x in dw) / len(dw))}
        if abs(wv[0]) > 0.02:
            flags.append(f'U cells: v of a cell with unequal arms differs by {wv[0]:+.4f} steps between the codes at {wv[1]}')
    # (c) trim
    def trim_index(u):
        return {(fkey(r['friction_ps']), round(float(r['eps_P']), 3), r['zero']): r for r in u['trim']}
    t1, t2 = trim_index(u1), trim_index(u2)
    rows = []
    for key in sorted(t1):
        if key not in t2:
            continue
        a, b = t1[key], t2[key]
        rows.append({'friction_ps': key[0], 'eps_P': key[1], 'zero': key[2],
                     'd': {'first': a.get('d'), 'second': b.get('d')},
                     'w_left': {'first': a.get('w_left'), 'second': b.get('w_left')},
                     'v_plus_cell': {'first': a.get('v_plus_cell'), 'second': b.get('v_plus_cell')},
                     'v_minus_cell': {'first': a.get('v_minus_cell'), 'second': b.get('v_minus_cell')}})
        da, db = a.get('d'), b.get('d')
        if (da is None) != (db is None):
            flags.append(f'U trim {key}: one code finds a zero and the other does not (first {da}, second {db})')
        elif da is not None and abs(da - db) > 0.02:
            flags.append(f'U trim {key}: shift differs, first {da:+.4f}, second {db:+.4f}')
    out['trim'] = rows
    # (d) counted rows
    cnt = []
    for s1 in u1.get('counted', []):
        s2 = next((x for x in u2.get('counted', []) if x['name'] == s1['name']), None)
        if s2:
            cnt.append(set_compare(s1, s2, None, flags, 'U', slots_per_row=16))
    out['counted'] = cnt
    return out


def tables_compare(d1, d2):
    def tab(d, fr):
        t = d.get('tables', {}).get('clock_sizes', {})
        return t.get(fr) or (t.get('tables') or {}).get(fr) or {}
    out = {}
    for fr in ('0.85', '0.40'):
        a, b = tab(d1, fr), tab(d2, fr)
        out[fr] = {'g_1': {'first': a.get('g_1'), 'second': b.get('g_1')}, 'g_2': {'first': a.get('g_2'), 'second': b.get('g_2')}}
    return out


def fmt(x, nd=4):
    if x is None:
        return '-'
    if isinstance(x, bool):
        return 'yes' if x else 'no'
    if isinstance(x, int):
        return f'{x:,}'
    ax = abs(x)
    if ax != 0 and (ax < 1e-3 or ax >= 1e5):
        return f'{x:.2e}'
    return f'{x:.{nd}f}'


def write_md(res, path):
    L = []
    A = L.append
    A('# Part VIII, round 1: the two codes side by side (merge of the orchestrating session)')
    A('')
    A(f'Made {res["made"]} by `merge\\compare8.py` from the two drivers\' result files alone.')
    A('')
    A(f'- first: `{res["files"]["first"]["path"]}`, written {res["files"]["first"]["time"]}, SHA-256 {res["files"]["first"]["sha256"][:16]}...')
    A(f'- second: `{res["files"]["second"]["path"]}`, written {res["files"]["second"]["time"]}, SHA-256 {res["files"]["second"]["sha256"][:16]}...')
    A('')
    A('How a difference is judged: numbers without noise by the difference itself; spreads with noise by the ratio second over')
    A('first against its chance error (normal law; flagged above 3); counts of wrong reads by Fisher\'s exact test (flagged below')
    A('p = 0.01). A zero in N reads bounds the rate at about 3 / N.')
    A('')
    A('## Flags')
    A('')
    if res['flags']:
        for f in res['flags']:
            A('- ' + f)
    else:
        A('None.')
    A('')
    A('## 1. The cell without noise (T0)')
    A('')
    A('| quantity | 0.85 ps: first; second | 0.40 ps: first; second |')
    A('|---|---|---|')
    t = {e['friction_ps']: e for e in res['T0']}
    def two(fn):
        cells = []
        for fr in (0.85, 0.40):
            e = t.get(fr)
            cells.append(fn(e) if e else '-')
        return cells
    rows = [
        ('step s', lambda e: f'{e["step"]["first"]:.4f}; {e["step"]["second"]:.4f} ({100 * e["step"]["second_over_first_minus_1"]:+.2f} %)'),
        ('step against Part VII\'s code', lambda e: f'{100 * e["step"]["first_against_part_VII"]:+.2f} %; {100 * e["step"]["second_against_part_VII"]:+.2f} %'),
        ('axis theta, degrees', lambda e: f'{e["theta_deg"]["first"]:.2f}; {e["theta_deg"]["second"]:.2f}'),
        ('mirror, largest abs(y_N + y_P), H', lambda e: f'{fmt(e["mirror"]["first"]["H"])}; {fmt(e["mirror"]["second"]["H"])}'),
        ('histories of bursts on or off, along', lambda e: f'{fmt(e["histories"]["on_off"]["first"]["largest_along"])}; {fmt(e["histories"]["on_off"]["second"]["largest_along"])}'),
        ('histories of the sign, along', lambda e: f'{fmt(e["histories"]["sign"]["first"]["largest_along"])}; {fmt(e["histories"]["sign"]["second"]["largest_along"])}'),
        ('a weight that changes, along', lambda e: f'{fmt(e["weight_change"]["g_plus"]["first"]["largest_along"])}; {fmt(e["weight_change"]["g_plus"]["second"]["largest_along"])}'),
        ('a weight that changes, across', lambda e: f'{fmt(e["weight_change"]["g_plus"]["first"]["largest_across"])}; {fmt(e["weight_change"]["g_plus"]["second"]["largest_across"])}'),
        ('table of clock sizes: largest u(second) - u(first)', lambda e: (f'{fmt(e["clock_sizes"].get("largest_u_difference"))} at g = {e["clock_sizes"].get("at_g")}' if 'largest_u_difference' in e['clock_sizes'] else '-')),
        ('clock sizes that change from slot to slot', lambda e: (f'{fmt(e["clock_sizes"]["changing_largest_difference"]["first"])}; {fmt(e["clock_sizes"]["changing_largest_difference"]["second"])}' if 'changing_largest_difference' in e['clock_sizes'] else '-')),
    ]
    for name, fn in rows:
        c = two(fn)
        A(f'| {name} | {c[0]} | {c[1]} |')
    for i in range(3):
        def io(e, i=i):
            if len(e['inner_only']) <= i:
                return '-'
            x = e['inner_only'][i]
            return f'{x["step_fraction"]["first"]:.4f}; {x["step_fraction"]["second"]:.4f}'
        lev = None
        for fr in (0.85, 0.40):
            if t.get(fr) and len(t[fr]['inner_only']) > i:
                lev = t[fr]['inner_only'][i]['outer_level']
        c = two(io)
        A(f'| weight on the inner gate alone, outer gates at {lev}: share of the step | {c[0]} | {c[1]} |')
    A('')
    tb = res['tables']
    A('Clock sizes for one third and two thirds of a step (g_1; g_2): '
      + '; '.join(f'{fr} ps: first {fmt(tb[fr]["g_1"]["first"])}; {fmt(tb[fr]["g_2"]["first"])}, second {fmt(tb[fr]["g_1"]["second"])}; {fmt(tb[fr]["g_2"]["second"])}' for fr in ('0.85', '0.40')) + '.')
    A('')
    A('## 2. Rows with noise: wrong reads and spreads')
    A('')
    A('Wrong reads as "wrong of reads". Spread = root mean square of v - c of the test reads, in the set\'s unit. "z" = how many')
    A('chance errors the two spreads are apart.')
    A('')
    A('| set (size first; second) | K | scale | wrong plain: first; second | wrong parity: first; second | spread: first; second | second / first | z | F plain of the test reads: first; second | design program expected spread: first; second |')
    A('|---|---|---|---|---|---|---|---|---|---|')
    def set_rows(e):
        for k in e['per_K']:
            for tt in k.get('tests', []):
                a, b = tt['first'], tt['second']
                wp = f'{fmt(a["wrong_plain"])} of {fmt(a["reads"])}; {fmt(b["wrong_plain"])} of {fmt(b["reads"])}'
                wq = '-' if a['wrong_parity'] is None else f'{fmt(a["wrong_parity"])} of {fmt(a["reads"])}; {fmt(b["wrong_parity"])} of {fmt(b["reads"])}'
                r = tt['rms_second_over_first']
                de = tt.get('design_program_expected') or {}
                dtxt = '-'
                if tt['noise_scale'] == 1 and de.get('first') and de.get('second'):
                    dtxt = f'{fmt(de["first"]["spread_at_scale_1"])}; {fmt(de["second"]["spread_at_scale_1"])}'
                A(f'| {e["name"]} ({e["size"]["first"]}; {e["size"]["second"]}) | {k["K"]} | {tt["noise_scale"]} | {wp} | {wq} | '
                  f'{fmt(a["rms_v_minus_c"])}; {fmt(b["rms_v_minus_c"])} | {fmt(r["ratio"], 3)} | {fmt(r["z"], 1)} | '
                  f'{fmt(a["F_plain_of_test_reads"], 2)}; {fmt(b["F_plain_of_test_reads"], 2)} | {dtxt} |')
    for e in res['sets']:
        if not e['name'].startswith('A8'):
            set_rows(e)
    A('')
    A('### Unequal arms, counted rows (set U)')
    A('')
    A('| set (size first; second) | K | scale | wrong plain: first; second | wrong parity: first; second | spread: first; second | second / first | z | F plain of the test reads: first; second | design |')
    A('|---|---|---|---|---|---|---|---|---|---|')
    for e in res['U'].get('counted', []):
        set_rows(e)
    A('')
    A('### One slot per activation (A8)')
    A('')
    A('| set (size first; second) | K | reads: first; second | error with noise, steps: first; second | ratio in dB with noise: first; second | ratio in dB without noise: first; second |')
    A('|---|---|---|---|---|---|')
    for e in res['sets']:
        if e['name'].startswith('A8'):
            for k in e['per_K']:
                A(f'| {e["name"]} ({e["size"]["first"]}; {e["size"]["second"]}) | {k["K"]} | {fmt(k["reads"]["first"])}; {fmt(k["reads"]["second"])} | '
                  f'{fmt(k["rms_e_with_noise"]["first"])}; {fmt(k["rms_e_with_noise"]["second"])} | '
                  f'{fmt(k["ratio_dB_with_noise"]["first"], 1)}; {fmt(k["ratio_dB_with_noise"]["second"], 1)} | '
                  f'{fmt(k["ratio_dB_noise_free"]["first"], 1)}; {fmt(k["ratio_dB_noise_free"]["second"], 1)} |')
    A('')
    A('## 3. Reads without noise')
    A('')
    A('| set | K | reads: first; second | wrong plain: first; second | largest abs(v - c): first; second |')
    A('|---|---|---|---|---|')
    for e in res['sets'] + res['U'].get('counted', []):
        if e['name'].startswith('A8'):
            continue
        for k in e['per_K']:
            if k['K'] not in (1, 16, 64):
                continue
            a, b = k['noise_free']['first'], k['noise_free']['second']
            A(f'| {e["name"]} | {k["K"]} | {fmt(a["reads"])}; {fmt(b["reads"])} | {fmt(a["wrong_plain"])}; {fmt(b["wrong_plain"])} | '
              f'{fmt(a["largest_abs_v_minus_c"])}; {fmt(b["largest_abs_v_minus_c"])} |')
    A('')
    A('## 4. Unequal arms without noise')
    A('')
    u = res['U']
    if 'table' in u:
        A(f'- Table of single arms: {u["table"]["compared"]} outputs with a length error compared as y(eps) / y(0); the largest '
          f'difference between the codes is {fmt(u["table"]["largest_difference_of_y_eps_over_y_0"])} (of the arm\'s own output).')
    if 'cells' in u:
        c = u['cells']
        A(f'- Cells: {c["compared"]} compared; v differs by at most {fmt(c["largest_v_difference"])} steps (root mean square '
          f'{fmt(c["rms_v_difference"])}), w by at most {fmt(c["largest_w_difference"])} (root mean square {fmt(c["rms_w_difference"])}).')
    A('')
    A('| friction, ps | eps of arm P | zero cell | shift d: first; second | w left: first; second | v of the +1 cell: first; second |')
    A('|---|---|---|---|---|---|')
    for r in u.get('trim', []):
        A(f'| {r["friction_ps"]} | {r["eps_P"]:+.2f} | {r["zero"]} | {fmt(r["d"]["first"])}; {fmt(r["d"]["second"])} | '
          f'{fmt(r["w_left"]["first"])}; {fmt(r["w_left"]["second"])} | {fmt(r["v_plus_cell"]["first"])}; {fmt(r["v_plus_cell"]["second"])} |')
    A('')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')


def main():
    f1 = sys.argv[1] if len(sys.argv) > 1 else M + r'\first\result8_first.json'
    f2 = sys.argv[2] if len(sys.argv) > 2 else M + r'\second\result8_second.json'
    fp = sys.argv[3] if len(sys.argv) > 3 else M + r'\design\predictions8.json'
    d1, d2 = load(f1), load(f2)
    pred = load(fp) if os.path.exists(fp) else {}
    pred_sets = {s['name']: s for s in pred.get('sets', [])}
    flags = []
    res = {'what': 'Part VIII round 1, merge: the two codes side by side', 'made_by': 'orchestrating session, compare8.py',
           'made': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') + ' JST',
           'files': {'first': {'path': f1, 'time': d1.get('time'), 'sha256': sha256(f1)},
                     'second': {'path': f2, 'time': d2.get('time'), 'sha256': sha256(f2)},
                     'predictions': {'path': fp, 'sha256': sha256(fp) if os.path.exists(fp) else None}}}
    res['T0'] = t0_compare(d1, d2, flags)
    res['tables'] = tables_compare(d1, d2)
    sets = []
    for s1 in d1.get('sets', []):
        s2 = next((x for x in d2.get('sets', []) if x['name'] == s1['name']), None)
        if s2 is None:
            flags.append(f'set {s1["name"]} is in the first code only')
            continue
        sets.append(set_compare(s1, s2, pred_sets.get(s1['name']), flags, 'set'))
    for s2 in d2.get('sets', []):
        if not any(x['name'] == s2['name'] for x in d1.get('sets', [])):
            flags.append(f'set {s2["name"]} is in the second code only')
    res['sets'] = sets
    res['U'] = u_compare(d1['U'], d2['U'], d1, d2, flags) if d1.get('U') and d2.get('U') else {}
    res['flags'] = flags
    with open(os.path.join(HERE, 'compare8_codes.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, allow_nan=False)
    write_md(res, os.path.join(HERE, 'COMPARE8.md'))
    print('flags:', len(flags))
    for x in flags:
        print(' -', x)
    print('written: compare8_codes.json, COMPARE8.md')


if __name__ == '__main__':
    main()
