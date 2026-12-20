# Round 2: r2\grid.json (BRIEF4 Section 6 keys) and the test section of r2\GRID.md. New file.
import os, json
D = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.join(os.path.dirname(os.path.dirname(D)), 'r2')
g = json.load(open(os.path.join(R2, 'grid_tune.json')))
KEYS = ['point', 'f', 'J', 'gates', 's0', 's1', 'A_clk', 't_r', 'th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'spread_S', 'spread_C', 'F_S', 'F_C',
        'wrong_S_tune', 'wrong_C_tune', 'umax', 'slowest_s0', 'slowest_s1', 'admissible']
recs = []
tests = {}
for o in g['points']:
    r = {k: o[k] for k in KEYS}
    fn = os.path.join(R2, f"test_{o['point']}.json")
    if os.path.exists(fn):
        t = json.load(open(fn))['test']; tests[o['point']] = t
        r['test'] = {('thermal' if k == 'n0.0038' else 'twice_thermal'): v for k, v in t.items()}
    recs.append(r)
json.dump(recs, open(os.path.join(R2, 'grid.json'), 'w'), indent=1)
md = open(os.path.join(R2, 'GRID.md'), encoding='utf-8').read().split('\n## Test rows')[0].rstrip('\n')
L = ['', '## Test rows (BRIEF4 5.3; new seeds; axes, thresholds and t_r frozen from the tuning rows)', '',
     'Files: `r2\\runs\\grid\\test_<point>.json` (jobs `*.job.json`), analyses `r2\\test_<point>.json`. Spread here = against the tuning noise-free row (the same deterministic row). in-model, first code.', '',
     '| point | noise | rows x counted slots | wrong SUM | wrong CARRY | lowest right level SUM / CARRY | spread_S / spread_C | F_S / F_C | umax | margin under 0.429 |',
     '|---|---|---|---|---|---|---|---|---|---|']
for p, t in tests.items():
    for k, nm in (('n0.0038', 'thermal 0.0038'), ('n0.0076', 'twice thermal 0.0076')):
        v = t[k]
        L.append(f"| {p} | {nm} | {v['n_rows']} x 16 = {v['n']} | {v['wrong_S']} of {v['n']} | {v['wrong_C']} of {v['n']} | "
                 f"{v['lowest_right_S']:.3f} / {v['lowest_right_C']:.3f} | {v['spread_S']:.4f} / {v['spread_C']:.4f} | {v['F_S']:.2f} / {v['F_C']:.2f} | "
                 f"{v['umax']:.3f} | {v['margin_ceiling']:.3f} |")
L.append('')
L.append('Lowest right level: the smallest distance of a right decision from its threshold, in units of the margin. Bias: f x 0.11950. Nothing is built.')
open(os.path.join(R2, 'GRID.md'), 'w', encoding='utf-8').write(md + '\n' + '\n'.join(L) + '\n')
print('ok', list(tests))
