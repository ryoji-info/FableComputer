# Round 2: writes r2\GRID.md (table and choice) from r2\grid_tune.json; test part appended by g2_test.py. New file.
import os, json
D = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.join(os.path.dirname(os.path.dirname(D)), 'r2')
d = json.load(open(os.path.join(R2, 'grid_tune.json')))
L = ['# GRID (round 2, first code): the common grid of BRIEF4 Section 5', '',
     'Table and choice written 22:36, 19 December 2026, BEFORE any test row was run. In-model, first code (GSim, MacCormack, N = 99, '
     'npp = 400, viscous, G1, J_th = 0.11950, clock through the top gate, y = h(L,t) - h_ref(L,t)).',
     'Tuning rows: one noise-free row and 8 thermal rows (noise 0.0038, 256-tone set) per arm; 128 counted slots per point. Read rule of '
     'BRIEF4 Section 4 (`code\\ha\\g2_an.py`). Files: `r2\\runs\\grid\\grid{A,B,C}.json` (jobs `*.job.json`), `r2\\grid_tune.json`, `r2\\grid.json`.', '',
     '| point | f | J | gates | s0 | s1 | A_clk | t_r | th_S deg | c_S | m_S | th_C deg | c_C | m_C | spread_S | spread_C | F_S | F_C | wrong S /128 | wrong C /128 | umax thermal | slowest s0 / s1 | admissible |',
     '|' + '---|' * 23]
for o in d['points']:
    L.append(f"| {o['point']} | {o['f']} | {o['J']:.5f} | {o['gates']} | {o['s0']:+.2f} | {o['s1']:+.2f} | {o['A_clk']} | {o['t_r']} | "
             f"{o['th_S']:.1f} | {o['c_S']:.4f} | {o['m_S']:.4f} | {o['th_C']:.1f} | {o['c_C']:.4f} | {o['m_C']:.4f} | {o['spread_S']:.4f} | "
             f"{o['spread_C']:.4f} | {o['F_S']:.2f} | {o['F_C']:.2f} | {o['wrong_S_tune']} | {o['wrong_C_tune']} | {o['umax']:.3f} | "
             f"{o['slowest_s0']:.3f} / {o['slowest_s1']:.3f} | {'yes' if o['admissible'] else 'no'} |")
L += ['', 'F_S / F_C at each of the five read ends (38.864, 42.864, 46.864, 50.864, 54.864):', '']
for o in d['points']:
    L.append('- ' + o['point'] + ': ' + '; '.join(f"{p['t_r']}: {p['F_S']:.2f} / {p['F_C']:.2f}" for p in o['per_tr']))
L += ['', f"**Choice (BRIEF4 5.2): all ten points are admissible; the best point is {d['best']}** (largest min(F_S, F_C)). "
      'Its t_r, axes and thresholds are frozen as in the table. Test rows follow for it and for G01.', '']
open(os.path.join(R2, 'GRID.md'), 'w', encoding='utf-8').write('\n'.join(L))
print('ok')
