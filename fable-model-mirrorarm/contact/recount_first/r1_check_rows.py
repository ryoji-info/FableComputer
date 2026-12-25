# Checks of the rows themselves (step 4 of the brief): number of rows, seeds, noise sizes, contact values and laws,
# levels, bits, clocks, failed rows, jobs against results, times. My own code; expected values from plan_values.json.
import json, os, hashlib, collections, datetime, re
import numpy as np
from m1_recount import load_rows, group, key_of, PLAN, ADD, FILES, ROWS, HERE

PKG = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))
bad = []
def say(ok, text):
    print(('ok      ' if ok else 'PROBLEM ') + text)
    if not ok:
        bad.append(text)

rows, tr = load_rows()
G = group(rows)
mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
print('rows read', len(rows))

# 1. hashes against ROWS.md, job files against the job stored in the result
md = open(os.path.join(ROWS, '..', 'ROWS.md'), encoding='utf-8').read()
for f in FILES:
    raw = open(os.path.join(ROWS, f + '.json'), 'rb').read()
    h = hashlib.sha256(raw).hexdigest()
    m = re.search(r'`rows/%s\.json` \| (\d+) \| (\w+) \| (\d+) \| (\d+) \| ([\d:]+) \| `([0-9a-f]{64})`' % f, md)
    d = json.loads(raw)
    n = len(d['job']['rows'])
    job = json.load(open(os.path.join(ROWS, f + '.job.json'), encoding='utf-8'))
    tj = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(ROWS, f + '.job.json')))
    tf = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(ROWS, f + '.json')))
    say(m and m.group(6) == h and int(m.group(1)) == n, '%s: hash and number of rows as ROWS.md says (%d rows)' % (f, n))
    say(job == d['job'], '%s: the job file equals the job stored in the result' % f)
    say({k: v for k, v in d['job'].items() if k != 'rows'} == dict(cell='G1', N=99, npp=400, Tset=150.0, nslots=17, feed='top'),
        '%s: cell G1, 99 cells, 400 steps per half period, 17 slots, clock through the top gate' % f)
    say(int(m.group(4)) == sum(d['dead']) == 0 and all(len(d[k]) == n for k in ('umax', 'slow0', 'slow1', 'dead')), '%s: no failed row' % f)
    print('        job file %s, result %s, run time %.0f s, device %s' % (tj.strftime('%H:%M:%S'), tf.strftime('%H:%M:%S'), d['seconds'], d['device']))

say(all(r['finite'] for r in rows), 'every phasor and fluid speed is a finite number')

# 2. levels, bits, bias, clock of every row
ORDER = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]
ch = PLAN['designs']['D']['J_first']
w = collections.Counter()
for r in rows:
    w['bits'] += r['bits'] != [p[0 if r['arm'] == 'A' else 1] for p in ORDER]
    w['levels'] += not (r['lv0'] == [PLAN['levels']['bit0'], 0.0] and r['lv1'] == [PLAN['levels']['bit1'], 0.0])
    w['bias'] += r['J'] != (ch if r['design'] == 'D' else 0.0)
    w['clock'] += r['A'] != r['clock']
for k in ('bits', 'levels', 'bias', 'clock'):
    say(w[k] == 0, 'every row: %s as the plan says' % k)

# 3. the groups of rows against the plan
sets = {key_of(s['design'], s['R'], s['law'], s['rule']): s for s in ADD['sets_with_noise']}
idx = {float(k): v for k, v in ADD['contact_index'].items()}
eidx = {float(k): v for k, v in ADD['law_index_e'].items()}
tp = ADD['test_pairs_both_codes']
expected = {}
for (k, s), m in zip(sets.items(), mine['sets']):
    assert (m['design'], m['R'], m['law'], m['noise_rule']) == (s['design'], s['R'], s['law'], s['rule'])
    for c in s['clocks']:
        expected[(k, round(c, 6), 'tune', 0.0)] = ADD['tuning_pairs']['noise_free']
        expected[(k, round(c, 6), 'tune', 1.0)] = ADD['tuning_pairs']['thermal']
    if s.get('tuning_rows_only'):
        continue
    c = round(m['chosen_clock'], 6)
    expected[(k, c, 'test', 1.0)] = tp['1']
    expected[(k, c, 'test', 2.0)] = tp['2']
    if s['R'] == 0:
        expected[(k, c, 'test', 3.0)] = tp['3_at_contact_0']
        expected[(k, c, 'test', 4.0)] = tp['4_at_contact_0']
    one = [x for x in m['test'] if x['noise_scale'] == 1][0]
    if any(one['wrong'].values()):
        for q in ADD['step_4b']['noise_scales']:
            expected[(k, c, 'quarter', float(q))] = ADD['step_4b']['pairs']
say(set(expected) == set(G), 'the groups of rows (set, clock, kind, noise scale) are exactly those of the plan, with the clock that my recount chose and step 4b exactly where my recount counts a wrong output at thermal noise: %d groups' % len(G))
for g in sorted(set(expected) ^ set(G), key=str):
    print('        only in', 'plan' if g in expected else 'rows', g)
n_wrong_number = [g for g in G if g in expected and (len(G[g]) != expected[g] or sorted(G[g]) != list(range(expected[g])) or any(sorted(p) != ['A', 'B'] for p in G[g].values()))]
say(not n_wrong_number, 'every group has the number of pairs of the plan, numbered from 0, each with an arm A and an arm B')
say(sum(2 * v for v in expected.values()) == len(rows), 'number of rows of the plan %d, number of rows read %d' % (sum(2 * v for v in expected.values()), len(rows)))

# 4. noise size and contact value
def rule_size(s):
    if s['rule'] == 'A':
        return ADD['noise_size_rule_A']['first']
    name = '%g' % s['R'] + ('' if s['law'] == 0 else ' law %g' % s['law'])
    return ADD['noise_sizes_rule_B'][name]['first']
worst = 0.0
for g, D in G.items():
    want = g[3] * rule_size(sets[g[0]])
    for P in D.values():
        for r in P.values():
            worst = max(worst, abs(r['noiseA'] - want))
say(worst < 1e-15, 'noise size of every row = scale x size of plan_values.json (largest difference %.1e)' % worst)
say(all(type(r['R']) in (int, float) and key_of(r['design'], r['R'], r['law'], r['rule']) in sets for r in rows), 'contact value, law and rule of every row belong to a set of the plan')

# 5. seeds
def want_seed(r):
    d = 0 if r['design'] == 'N' else 1
    a = 0 if r['rule'] == 'B' else 1
    rr = idx[float(r['R'])]
    e = eidx[float(r['law'])]
    b = 40000000 * e + 10000 * rr
    arm = 0 if r['arm'] == 'A' else 500
    if r['kind'] == 'tune':
        cc = PLAN['designs'][r['design']]['held_clocks'].index(r['clock'])
        return 7000000 + 100000 * (2 * d + a) + b + 1000 * cc + arm + r['pair']
    m = int(r['scale']) if r['kind'] == 'test' else 1
    wq = 0 if r['kind'] == 'test' else ADD['step_4b']['index_w']['%g' % r['scale']]
    return 8000000 + 100000 * d + b + 1000 * m + 6000000 * wq + arm + r['pair']
noisy = [r for r in rows if r['scale'] > 0]
new = [r for r in noisy if 'src' not in r]
old = [r for r in noisy if 'src' in r]
say(all(r['seed'] == want_seed(r) for r in new), 'seed of every new noisy row (%d) by the formulas of the plan' % len(new))
say(all(r['R'] == 0 for r in old) and all('src' in r for r in rows if r['R'] == 0 and (r['kind'] == 'tune' or r['scale'] > 2)), 'rows that repeat a row of the package (%d noisy ones) only without a contact' % len(old))
cnt = collections.Counter(r['seed'] for r in noisy)
say(max(cnt.values()) == 1, 'every seed is used once: %d noisy rows, %d different seeds' % (len(noisy), len(cnt)))

# seeds of the package: all job files of the first code, and every number under a key with "seed" in any json of the package
def walk(o, key=None):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v, key)
    elif key is not None and 'seed' in key.lower() and isinstance(o, (int, float)) and not isinstance(o, bool):
        yield key, int(o)
pseeds = collections.defaultdict(set)
first_rows = {}
nfile = 0
for dp, dn, fn in os.walk(PKG):
    for f in fn:
        if f.endswith('.json'):
            p = os.path.join(dp, f)
            txt = open(p, encoding='utf-8').read()
            if 'seed' not in txt.lower():
                continue
            nfile += 1
            d = json.loads(txt)
            for k, v in walk(d):
                pseeds[k].add(v)
            if isinstance(d, dict) and 'job' in d and 'rows' in d.get('job', {}) and f != 'first.json' and f != 'first_next.json' and f != 'first_pressure.json':
                for r in d['job']['rows']:
                    if isinstance(r, dict) and 'tag' in r and r.get('noiseA', 0) > 0:
                        first_rows.setdefault(r['tag'], []).append((os.path.relpath(p, PKG), r))
allp = set().union(*pseeds.values())
print('        package: %d json files with seeds; keys %s; %d different numbers' % (nfile, {k: len(v) for k, v in pseeds.items()}, len(allp)))
hit = sorted({r['seed'] for r in new} & allp)
say(not hit, 'no seed of a new row stands under a key "seed..." in any json file of the package')
# the second code makes its seeds as base + 10 r (+ 1): a range test on the bases
bases = sorted(allp)
near = [(r['seed'], b) for r in new for b in () ]
prob = []
for r in old:
    c = [q for (f, q) in first_rows.get(r['src'], []) if q['seed'] == r['seed'] and abs(q['noiseA'] - r['noiseA']) < 1e-15 and q['J'] == r['J'] and q['bits'] == r['bits'] and q['lv0'] == r['lv0'] and q['lv1'] == r['lv1']]
    if not c:
        prob.append(r['tag'])
say(not prob, 'every repeated row has the seed, noise size, bias, bits and levels of the package row named in "src" (%d rows)' % len(old))
sh = collections.Counter()
for r in old:
    q = [q for (f, q) in first_rows[r['src']] if q['seed'] == r['seed']][0]
    sh[(r['design'], r['clock'], r['kind'], r['scale'], 'clock of the package row %g' % q['A'], sorted({f for f, qq in first_rows[r['src']] if qq['seed'] == r['seed']})[0])] += 1
for k, v in sorted(sh.items(), key=str):
    print('        ', v, k)
json.dump(dict(problems=bad), open(os.path.join(HERE, 'r1_check_rows.json'), 'w'), indent=1)
print('PROBLEMS:', len(bad))
