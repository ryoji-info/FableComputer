# Round 2: the common grid (BRIEF4 5.2): tune every point, admissibility, the choice. Writes r2\grid_tune.json. New file.
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g2_an as A, g2_mk as M
R2 = os.path.join(os.path.dirname(os.path.dirname(D)), 'r2')
files = [os.path.join(R2, 'runs', 'grid', f'grid{x}.json') for x in 'ABC']
rows = A.load([f for f in files if os.path.exists(f)])
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
out = []
for p, (f, ga, s0, s1, Ac) in M.GRID.items():
    if not any(r['tag'].startswith(p + '_') for r in rows):
        continue
    t = A.tune(rows, p)
    b = t['best']
    adm = (b['m_S'] > 0 and b['m_C'] > 0, t['umax'] <= 0.386, min(t['slowest_s0'], t['slowest_s1']) >= 0.429)
    out.append(dict(point=p, f=f, J=f * M.JTH, gates=ga, s0=s0, s1=s1, A_clk=Ac, t_r=TR[b['i_tr']], th_S=b['th_S'], c_S=b['c_S'],
                    m_S=b['m_S'], th_C=b['th_C'], c_C=b['c_C'], m_C=b['m_C'], spread_S=b['spread_S'], spread_C=b['spread_C'],
                    F_S=b['F_S'], F_C=b['F_C'], wrong_S_tune=b['wrong_S'], wrong_C_tune=b['wrong_C'], umax=t['umax'], umax_nf=t['umax_nf'],
                    slowest_s0=t['slowest_s0'], slowest_s1=t['slowest_s1'], admissible=bool(all(adm)), adm_parts=list(map(bool, adm)),
                    lowest_right_S=b['lowest_right_S'], lowest_right_C=b['lowest_right_C'], dead=t['dead'], zfree=t['zfree'],
                    per_tr=[dict(t_r=TR[d['i_tr']], m_S=d['m_S'], m_C=d['m_C'], F_S=d['F_S'], F_C=d['F_C'], wS=d['wrong_S'], wC=d['wrong_C'])
                            for d in t['per_tr']]))
adm = [o for o in out if o['admissible']]
best = max(adm, key=lambda o: min(o['F_S'], o['F_C']))['point'] if adm else None
json.dump(dict(points=out, best=best), open(os.path.join(R2, 'grid_tune.json'), 'w'), indent=1)
print('point  tr     m_S     m_C   spS    spC    F_S   F_C  wS wC  umax   sl0   sl1  adm')
for o in out:
    print(f"{o['point']} {o['t_r']:6.3f} {o['m_S']:.4f} {o['m_C']:.4f} {o['spread_S']:.4f} {o['spread_C']:.4f} {o['F_S']:5.2f} {o['F_C']:5.2f} "
          f"{o['wrong_S_tune']:2d} {o['wrong_C_tune']:2d} {o['umax']:.3f} {o['slowest_s0']:.3f} {o['slowest_s1']:.3f} {o['admissible']} {o['adm_parts']}")
    print('    ', ' | '.join(f"{d['t_r']:.1f}: {d['F_S']:.2f}/{d['F_C']:.2f}" for d in o['per_tr']))
print('best', best)
