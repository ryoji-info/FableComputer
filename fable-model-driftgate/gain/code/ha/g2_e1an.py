# Round 2, E1: tuning of the switched candidates by BRIEF4's rule. usage: g2_e1an.py  -> r2\e1_tune.json
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import g2_an as A
R2 = os.path.join(os.path.dirname(os.path.dirname(D)), 'r2'); E1 = os.path.join(R2, 'runs', 'e1')
C = json.load(open(os.path.join(E1, 'candidates.json')))
rows = A.load([os.path.join(E1, f) for f in ('e1a.json', 'e1b.json') if os.path.exists(os.path.join(E1, f))])
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
out = []
for c, (f, s0, s1, Ac) in C.items():
    if not any(r['tag'].startswith(c + '_') for r in rows):
        continue
    t = A.tune(rows, c); b = t['best']
    adm = [b['m_S'] > 0 and b['m_C'] > 0, t['umax'] <= 0.386, min(t['slowest_s0'], t['slowest_s1']) >= 0.429]
    out.append(dict(cand=c, f=f, s0=s0, s1=s1, A_clk=Ac, t_r=TR[b['i_tr']], m_S=b['m_S'], m_C=b['m_C'], spread_S=b['spread_S'], spread_C=b['spread_C'],
                    F_S=b['F_S'], F_C=b['F_C'], wrong_S=b['wrong_S'], wrong_C=b['wrong_C'], umax=t['umax'], slowest_s0=t['slowest_s0'],
                    slowest_s1=t['slowest_s1'], admissible=all(adm), adm_parts=adm,
                    per_tr=[(TR[d['i_tr']], round(d['F_S'], 2), round(d['F_C'], 2)) for d in t['per_tr']]))
    o = out[-1]
    print(f"{c} f{f} {s0:+.2f}/{s1:+.2f} A{Ac} tr {o['t_r']} m {o['m_S']:.4f}/{o['m_C']:.4f} sp {o['spread_S']:.4f}/{o['spread_C']:.4f} "
          f"F {o['F_S']:.2f}/{o['F_C']:.2f} w {o['wrong_S']}/{o['wrong_C']} umax {o['umax']:.3f} slow {o['slowest_s0']:.3f}/{o['slowest_s1']:.3f} adm {o['admissible']} {adm}")
    print('    ', o['per_tr'])
json.dump(out, open(os.path.join(R2, 'e1_tune.json'), 'w'), indent=1)
