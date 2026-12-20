# Round 3: collect r3\r3.json (list of records: item, design, case, values) from r3\post_*.json and r3\r1.json. New file.
import os, json
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R3 = os.path.join(G, 'r3')


def L(nm):
    p = os.path.join(R3, nm)
    return json.load(open(p)) if os.path.exists(p) else None


def strip(d):
    return {k: v for k, v in d.items() if k not in ('wrong_list',)} if isinstance(d, dict) else d


rec = []
r1 = L('r1.json')
if r1:
    for dn, v in r1.items():
        rec.append(dict(item='R1', design=dn, case='tuning (round-2 rows, OR added)', **{k: v[k] for k in v if k not in ('stored_batches', 'per_tr', 'tune')},
                        F_S=v['tune']['F_S'], F_C=v['tune']['F_C'], F_O=v['tune']['F_O'], wrong_S=v['tune']['wrong_S'], wrong_C=v['tune']['wrong_C'],
                        wrong_O=v['tune']['wrong_O'], n=v['tune']['n']))
        for k, b in v['stored_batches'].items():
            rec.append(dict(item='R2', design=dn, case='stored round-2 batch ' + k, **strip(b), wrong_slots=b['wrong_list']))
r2 = L('post_r2.json')
if r2:
    for dn, v in r2.items():
        for k, b in v.items():
            if k.startswith('n0'):
                rec.append(dict(item='R2', design=dn, case='fresh seeds, noise ' + k, **strip(b), wrong_slots=b['wrong_list']))
        if 'nf_switched_umax_where' in v:
            rec.append(dict(item='R7', design=dn, case='largest fluid speed of the switched noise-free pair', **(v['nf_switched_umax_where'] or {})))
r4c = L('post_r4c.json')
if r4c:
    for s in r4c['scan']:
        rec.append(dict(item='R4', design='D1', case='noise-free, arm B x1.01, offset d = %s' % s['d'], **s))
    rec.append(dict(item='R4', design='D1', case='best d by min(m_S, m_C)', d=r4c['best_d'], mV=r4c['best_d'] * 272.5))
r4 = L('post_r4.json')
if r4:
    rec.append(dict(item='R4', design='D1', case='trimmed, tuning', t_r=r4['t_r'], **r4['axes'], **strip(r4['tune'])))
    for k, b in r4['test'].items():
        rec.append(dict(item='R4', design='D1', case='trimmed, test ' + k, **strip(b), wrong_slots=b['wrong_list']))
r3 = L('post_r3.json')
if r3:
    rec.append(dict(item='R3', design='D1', case='output cells, tuning', gD=r3['gD'], gP=r3['gP'], tr_S=r3['tr_S'], tr_C=r3['tr_C'], tr_O=r3['tr_O'],
                    **r3['axes_out'], **strip(r3['tune'])))
    for k, b in r3['test'].items():
        rec.append(dict(item='R3', design='D1', case='output cells, test ' + k, **strip(b), wrong_slots=b['wrong_list'],
                        umax_out_cells=r3['umax_out_cells'][k], umax_arms=r3['umax_arms'][k]))
        rec.append(dict(item='R3', design='D1', case='ports in the same rows, ' + k, **strip(r3['ports_same_rows'][k])))
r5 = L('post_r5.json')
if r5:
    for k, b in r5.items():
        rec.append(dict(item='R5', design='D1', case=k, **{a: c for a, c in b.items() if a not in ('wrong_list', 'per_tr')}, wrong_slots=b['wrong_list']))
r6 = L('post_r6.json')
if r6:
    for t in r6['table']:
        rec.append(dict(item='R6', design='D1 working point', case=t['tag'], **t))
    for k, v in r6['R7'].items():
        rec.append(dict(item='R7', design='D1', case=k, **v))
a1 = L('post_a1.json')
if a1:
    for k, v in a1.items():
        rec.append(dict(item='A1', design='D1', case='edge ' + k + ', own axes', **{a: c for a, c in v['own'].items()}))
        rec.append(dict(item='A1', design='D1', case='edge ' + k + ', frozen E6 axes', **strip(v['frozen_E6_axes']), wrong_slots=v['frozen_E6_axes']['wrong_list']))
a2 = L('post_a2.json')
if a2:
    for k, v in a2.items():
        rec.append(dict(item='A2', design='D1', case=v['case'], nf_frozen=v['nf_frozen'], m_anew=v['m_anew'], thermal_frozen=strip(v['thermal_frozen']),
                        wrong_slots=v['thermal_frozen']['wrong_list'], thermal_anew_F=v['thermal_anew_F']))
a4 = L('a4_heat_units.json')
if a4:
    for k in ('D1', 'D2'):
        rec.append(dict(item='A4', design=k, case='heat and physical units (arithmetic)', **a4[k]))
gr = L('post_grd.json')
if gr:
    for k, v in gr.items():
        rec.append(dict(item='extra: grid check', design='D1', case=k, **v))
xt = L('post_xtol.json')
if xt:
    for k, v in xt.items():
        rec.append(dict(item='extra: larger tolerances (noise-free)', design='D1', case=k, **v))
json.dump(rec, open(os.path.join(R3, 'r3.json'), 'w'), indent=1, default=float)
print(len(rec), 'records')
