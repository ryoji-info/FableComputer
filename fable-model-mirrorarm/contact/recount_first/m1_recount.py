# The recount: reads the stored phasors of the first code's rows with noise with my own reader and writes
# recount_first.json (layout of result_schema.md, part 3) and recount_first_details.json (all read ends, axes, thresholds,
# spreads, wrong slots, variants).
import json, os, sys, hashlib, datetime, collections
import numpy as np
import reader as R

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2', 'rows')
PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common', 'plan_values.json'), encoding='utf-8'))
ADD = PLAN['added_2026_12_23']
FILES = ['tune_0', 'tune_1', 'test_0', 'test_1', 'test_2', 'test_3', 'test_4', 'quarter_0', 'quarter_1', 'quarter_2']
OUT = ('SUM', 'CARRY', 'OR')


def load_rows():
    rows = []
    for f in FILES:
        d = json.load(open(os.path.join(ROWS, f + '.json'), encoding='utf-8'))
        Z = np.array(d['Zre'], dtype=float) + 1j * np.array(d['Zim'], dtype=float)
        assert Z.shape == (len(d['job']['rows']), 5, 17), (f, Z.shape)
        assert np.allclose(d['tr'], [38.864, 42.864, 46.864, 50.864, 54.864], rtol=0, atol=1e-9)
        for i, r in enumerate(d['job']['rows']):
            q = dict(r)
            q.update(file=f, i=i, Z=Z[i], umax=d['umax'][i], slow0=d['slow0'][i], slow1=d['slow1'][i], dead=d['dead'][i],
                     finite=bool(np.isfinite(Z[i]).all() and np.isfinite(d['umax'][i])))
            rows.append(q)
    return rows, [float(x) for x in d['tr']]


def key_of(design, R_, law, rule):
    return (design, round(float(R_), 6), round(float(law), 6), rule)


def group(rows):
    G = {}
    for q in rows:
        k = (key_of(q['design'], q['R'], q['law'], q['rule']), round(q['clock'], 6), q['kind'], float(q['scale']))
        P = G.setdefault(k, {}).setdefault(q['pair'], {})
        assert q['arm'] not in P, ('two rows with the same place', k, q['pair'], q['arm'])
        P[q['arm']] = q
    return G


def as_pairs(D):
    out = []
    for p in sorted(D):
        A, B = D[p]['A'], D[p]['B']
        out.append((A['Z'], B['Z'], A['bits'], B['bits']))
    return out


def all_rows(D):
    return [D[p][a] for p in sorted(D) for a in sorted(D[p])]


def main():
    rows, tr = load_rows()
    G = group(rows)
    used = set()
    result = dict(code='first', made_by='recount', sets=[])
    details = dict(code='first', made_by='recount', read_ends=tr, sets=[])
    say = []
    for s in ADD['sets_with_noise']:
        k = key_of(s['design'], s['R'], s['law'], s['rule'])
        name = '%s R=%g law=%g rule %s' % (s['design'], s['R'], s['law'], s['rule'])
        say.append('')
        say.append('== ' + name)
        clocks, det, An = [], [], None
        for c in s['clocks']:
            nfD = G.get((k, round(c, 6), 'tune', 0.0))
            thD = G.get((k, round(c, 6), 'tune', 1.0))
            if not nfD or not thD:
                say.append('  clock %.3f: rows missing' % c)
                clocks.append(dict(clock=c, missing=True))
                continue
            used.add((k, round(c, 6), 'tune', 0.0))
            used.add((k, round(c, 6), 'tune', 1.0))
            nfp = as_pairs(nfD)
            thp = as_pairs(thD)
            assert len(nfp) == 1
            ends, i = R.tune_clock(nfp[0], thp)
            e = ends[i]
            R1 = all_rows(thD)
            R0 = all_rows(nfD)
            An = sorted({r['noiseA'] for r in R1})
            assert len(An) == 1
            An = An[0]
            v1 = max(r['umax'] for r in R1)
            v0 = max(r['umax'] for r in R0)
            slow = min(min(r['slow0'], r['slow1']) for r in R1 + R0)
            failed = sum(1 for r in R1 + R0 if r['dead'] or not r['finite'])
            why = []
            if any(e['wrong_noise_free'].values()) or any(e['frozen'][o]['m'] <= 0 for o in OUT):
                why.append('wrong output without noise: ' + ', '.join(
                    '%s margin %.4f' % (o, e['frozen'][o]['m']) for o in OUT if e['frozen'][o]['m'] <= 0 or e['wrong_noise_free'][o]))
            if v1 > R.SPEED_LIMIT:
                why.append('fluid speed %.4f over %.3f' % (v1, R.SPEED_LIMIT))
            if slow < R.WAVE_LIMIT:
                why.append('slowest wave %.4f under %.3f' % (slow, R.WAVE_LIMIT))
            if failed:
                why.append('%d rows failed' % failed)
            w = e['waves']
            clocks.append(dict(clock=c, read_end=tr[i], size0=w['size0'], size1=w['size1'], angle_deg=w['angle_deg'],
                               wave_unequal=w['wave_unequal'],
                               margin={o: e['frozen'][o]['m'] for o in OUT}, F=e['level']['F'],
                               wrong_tuning=e['level']['wrong'], slots_tuning=e['level']['slots'],
                               wrong_noise_free=e['wrong_noise_free'], speed_thermal=v1, speed_noise_free=v0,
                               slowest_wave=slow, rows_failed=failed, admissible=not why, why_not='; '.join(why)))
            det.append(dict(clock=c, chosen_end=i, ends=ends, speed_thermal=v1, speed_noise_free=v0))
        # rule 9
        have = [j for j, c in enumerate(clocks) if not c.get('missing')]
        mF = {j: min(clocks[j]['F']['SUM'], clocks[j]['F']['CARRY']) for j in have}
        adm = [j for j in have if clocks[j]['admissible']]
        pick = max(adm or have, key=lambda j: mF[j]) if have else None
        note = ''
        if pick is not None:
            if not adm:
                note = 'none admissible, best one anyway'
            elif pick == len(s['clocks']) - 1:
                note = 'at the end of the list'
        cc = clocks[pick]['clock'] if pick is not None else None
        for j in have:
            c = clocks[j]
            say.append('  clock %.3f end %.3f  size %.4f %.4f angle %6.2f wave %.4f  margin %.4f %.4f %.4f  F %6.3f %6.3f %6.3f  '
                       'wrong nf %s th %s of %d  speed %.4f (nf %.4f) %s %s' % (
                           c['clock'], c['read_end'], c['size0'], c['size1'], c['angle_deg'], c['wave_unequal'],
                           c['margin']['SUM'], c['margin']['CARRY'], c['margin']['OR'], c['F']['SUM'], c['F']['CARRY'], c['F']['OR'],
                           '/'.join(str(c['wrong_noise_free'][o]) for o in OUT), '/'.join(str(c['wrong_tuning'][o]) for o in OUT),
                           c['slots_tuning'], c['speed_thermal'], c['speed_noise_free'], 'admissible' if c['admissible'] else 'NOT: ' + c['why_not'],
                           '<== chosen' if j == pick else ''))
        say.append('  chosen %s %s' % (cc, note))
        # test rows
        tests, tdet = [], []
        if pick is not None and not s.get('tuning_rows_only'):
            t = det[have.index(pick)]
            i = t['chosen_end']
            fr = t['ends'][i]['frozen']
            nfp = as_pairs(G[(k, round(cc, 6), 'tune', 0.0)])[0]
            for kind, scales in (('test', (1.0, 2.0, 3.0, 4.0)), ('quarter', (0.5, 0.25))):
                for sc in scales:
                    kk = (k, round(cc, 6), kind, sc)
                    if kk not in G:
                        continue
                    used.add(kk)
                    D = G[kk]
                    pr = as_pairs(D)
                    lv = R.read_level(pr, nfp, fr, i)
                    rr = all_rows(D)
                    az = sorted({r['noiseA'] for r in rr})
                    assert len(az) == 1
                    ps = sorted(D)
                    for x in lv['wrong_list']:
                        x['pair'] = ps[x['pair']]
                    tests.append(dict(noise_scale=(int(sc) if sc >= 1 else sc), A_n=az[0], pairs=len(pr), slots=lv['slots'],
                                      wrong=lv['wrong'], lowest_right=lv['lowest_right'], F=lv['F'],
                                      speed=max(r['umax'] for r in rr),
                                      rows_failed=sum(1 for r in rr if r['dead'] or not r['finite'])))
                    tdet.append(dict(noise_scale=sc, spread=lv['spread'], wrong_list=lv['wrong_list'], F_SUM_with_sizes=lv['F_SUM_with_sizes'],
                                     nearest_to_threshold=lv['nearest_to_threshold']))
                    x = tests[-1]
                    say.append('  %s x%-4g size %.6f pairs %d slots %d wrong %d/%d/%d lowest right %.3f %.3f %.3f F %.3f %.3f %.3f speed %.4f failed %d' % (
                        kind, sc, x['A_n'], x['pairs'], x['slots'], x['wrong']['SUM'], x['wrong']['CARRY'], x['wrong']['OR'],
                        x['lowest_right']['SUM'], x['lowest_right']['CARRY'], x['lowest_right']['OR'], x['F']['SUM'], x['F']['CARRY'],
                        x['F']['OR'], x['speed'], x['rows_failed']))
        works = None
        one = [x for x in tests if x['noise_scale'] == 1]
        if one:
            c = clocks[pick]
            works = (not any(c['wrong_noise_free'].values())) and (not any(one[0]['wrong'].values()))
        say.append('  works: %s' % works)
        RB = ADD['noise_sizes_rule_B'].get({0: '%g' % s['R'], 0.5: '%g law 0.5' % s['R'], 0.26: '%g law 0.26' % s['R']}[s['law']], {})
        r0 = R_bit(s['R'], s['law'], 0.80)
        r1 = R_bit(s['R'], s['law'], 1.40)
        result['sets'].append(dict(design=s['design'], R=s['R'], law=s['law'], R_bit0=round(r0, 2), R_bit1=round(r1, 2),
                                   noise_rule=s['rule'], A_n=An, clocks=clocks, chosen_clock=cc, chosen_note=note, test=tests, works=works))
        details['sets'].append(dict(name=name, clocks=det, test=tdet, chosen_clock=cc))
    left = [g for g in G if g not in used]
    say.append('')
    say.append('groups of rows that no set of the plan uses: %d' % len(left))
    for g in left:
        say.append('   %s pairs %d' % (g, len(G[g])))
    def plain(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))
    p = os.path.join(HERE, 'recount_first.json')
    json.dump(result, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, default=plain)
    q = os.path.join(HERE, 'recount_first_details.json')
    json.dump(details, open(q, 'w', encoding='utf-8', newline='\n'), indent=1, default=plain)
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    for f in (p, q):
        say.append('%s  %s  %s' % (hashlib.sha256(open(f, 'rb').read()).hexdigest(), now, os.path.basename(f)))
    return say


def R_bit(R_, law, h):
    return float(R_) * h ** (-float(law))


if __name__ == '__main__':
    say = main()
    txt = '\n'.join(say)
    print(txt)
    open(os.path.join(HERE, 'm1_recount.log'), 'w', encoding='utf-8', newline='\n').write(txt + '\n')
