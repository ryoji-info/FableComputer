# Package HA-3: onset (FA's rule: growth rate of a 1e-6 seed over carrier periods 20..70, zero by interpolation), amplification axis
# (fit g^2 = c0 + c1 cos 2psi + s1 sin 2psi to the small-signal gain over 12 input phases), and P0 ratio (passive |Z| per unit input) per cell.
import json, numpy as np, math, sys, os
D = os.path.dirname(os.path.abspath(__file__))
TC = 1 / 0.247350
on = json.load(open(f'{D}/res/on159.json')); ax = json.load(open(f'{D}/res/ax99.json'))
out = {}
for cell in ('s2_2_2', 'sinf_2_2'):
    pts = []
    for r in [r for r in on['runs'] if r['cell'] == cell]:
        Z = np.array(r['Zabs_per_period']); k = np.arange(len(Z)); m = (k >= 20) & (Z > 1e-12) & (Z < 2e-3)
        rate = np.polyfit(k[m] * TC, np.log(Z[m]), 1)[0] if m.sum() >= 8 else float('nan')
        pts.append((r['p'], rate, r['umax']))
    pts.sort(); ps = np.array([q[0] for q in pts]); rt = np.array([q[1] for q in pts])
    i = np.where(np.sign(rt[:-1]) * np.sign(rt[1:]) < 0)[0]
    if len(i):
        i = i[0]; o = ps[i] - rt[i] * (ps[i + 1] - ps[i]) / (rt[i + 1] - rt[i]); how = f'interpolated {ps[i]:g}/{ps[i+1]:g}'
    else:
        j = np.argsort(np.abs(rt))[:2]; j.sort(); o = ps[j[0]] - rt[j[0]] * (ps[j[1]] - ps[j[0]]) / (rt[j[1]] - rt[j[0]]); how = 'extrapolated'
    d = dict(onset=float(o), how=how, ps=ps.tolist(), rates=rt.tolist())
    axes = {}
    for p in sorted(set(r['p'] for r in ax['runs'] if r['cell'] == cell and r['kind'] == 'axis')):
        rs = [r for r in ax['runs'] if r['cell'] == cell and r['kind'] == 'axis' and r['p'] == p]
        psi = np.radians([r['axis_deg'] for r in rs]); g = np.array([np.mean(np.abs(np.array(r['Zre'][1:]) + 1j * np.array(r['Zim'][1:]))) / 3e-4 for r in rs])
        A = np.c_[np.ones_like(psi), np.cos(2 * psi), np.sin(2 * psi)]; c = np.linalg.lstsq(A, g ** 2, rcond=None)[0]
        axes[p] = dict(axis_deg=float(math.degrees(0.5 * math.atan2(c[2], c[1])) % 180), gmax=float(g.max()), gmin=float(g.min()))
    pr = [r for r in ax['runs'] if r['cell'] == cell and r['kind'] == 'passive'][0]
    d['axes'] = axes; d['P0num'] = float(np.mean(np.abs(np.array(pr['Zre'][1:]) + 1j * np.array(pr['Zim'][1:]))) / 1e-3)
    out[cell] = d
    print(cell, 'onset %.4f (%s) rates %s' % (o, how, np.round(rt, 5).tolist()), '| axes', {k: round(v['axis_deg'], 2) for k, v in axes.items()},
          'gmax', {k: round(v['gmax'], 1) for k, v in axes.items()}, '| passive |Z|/a %.4f' % d['P0num'])
r = out['sinf_2_2']['P0num'] / out['s2_2_2']['P0num']
out['P0_sinf'] = 4.6898586614279845 * r
print('P0 ratio sinf/s2_2_2 %.4f -> P0(sinf) = 4.68986 x ratio = %.4f ; control axis s2_2_2 at 0.1337: stored 76.894' % (r, out['P0_sinf']))
json.dump(out, open(f'{D}/res/ha3_cal.json', 'w'), indent=1)
