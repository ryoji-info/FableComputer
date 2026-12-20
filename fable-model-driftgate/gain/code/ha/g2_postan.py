# Round 2: analyses of E2-E6. usage: g2_postan.py [e2|e4|e5|e6|e3]...   Writes r2\post_<what>.json (and r2\traces_best.npz for e6).
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g2_an as A
R2 = os.path.join(os.path.dirname(os.path.dirname(D)), 'r2'); P = os.path.join(R2, 'runs', 'post')
des = json.load(open(os.path.join(P, 'design.json'))); i = des['i_tr']; ax = des['axes']
tun = A.load([des['tfile']]); nf, _ = A.split(tun, des['tpre'])
TR = [38.864, 42.864, 46.864, 50.864, 54.864]


def ld(*names):
    return A.load([os.path.join(P, n + '.json') for n in names if os.path.exists(os.path.join(P, n + '.json'))])


def e2():
    rows = ld('j1', 'j2')
    res = A.test(rows, 'E2', ax, i, nf_rows=nf)
    json.dump(dict(design=des, E2=res), open(os.path.join(R2, 'post_e2.json'), 'w'), indent=1); print(json.dumps(res, indent=1))


def e4():
    out = {}
    for nm, fs, files in (('E4s035', 0.35, ['j8']), ('E4s050', 0.5, ['j7']), ('E4s075', 0.75, ['j3']), ('E4s100', 1.0, ['j2']), ('E4s150', 1.5, ['j4'])):
        rows = ld(*files)
        if not any(r['tag'].startswith(nm + '_') for r in rows):
            continue
        t = A.tune(rows, nm); b = t['best']
        out[nm] = dict(fs=fs, t_r=TR[b['i_tr']] * fs, m_S=b['m_S'], m_C=b['m_C'], F_S=b['F_S'], F_C=b['F_C'], wrong_S=b['wrong_S'], wrong_C=b['wrong_C'],
                       n=b['n'], umax=t['umax'], spread_S=b['spread_S'], spread_C=b['spread_C'],
                       per_tr=[dict(t_r=TR[d['i_tr']] * fs, m_S=d['m_S'], m_C=d['m_C'], F_S=d['F_S'], F_C=d['F_C'], wS=d['wrong_S'], wC=d['wrong_C']) for d in t['per_tr']])
    json.dump(out, open(os.path.join(R2, 'post_e4.json'), 'w'), indent=1); print(json.dumps(out, indent=1))


def e5t():
    rows = ld('j9', 'j10'); by = {r['tag']: r for r in rows}
    ZA = by['E5_A_nf']['Z'][i]; a = A.BITS_A[A.K]; b = A.BITS_B[A.K]
    out = []
    for t, r in by.items():
        if not t.startswith('E5t'):
            continue
        ZB = r['Z'][i]; ZD = (ZA - ZB)[A.K]; a2 = A.axes(ZA, ZB)
        d = dict(tag=t, lv0=r_lv(t), resid00=float(np.abs(ZD[(a == 0) & (b == 0)]).max()), resid11=float(np.abs(ZD[(a == 1) & (b == 1)]).max()),
                 m_S=a2['m_S'], m_C=a2['m_C'], umax=r['umax'])
        out.append(d); print(f"{t:34s} resid00 {d['resid00']:.4f} resid11 {d['resid11']:.4f} m_S {d['m_S']:.4f} m_C {d['m_C']:.4f}")
    json.dump(out, open(os.path.join(R2, 'post_e5t.json'), 'w'), indent=1)


def r_lv(t):
    return t


def e5(extra=()):
    rows = ld('j2', *extra); by = {r['tag']: r for r in rows}
    ZA = by['E5_A_nf']['Z'][i]
    a = A.BITS_A[A.K]; b = A.BITS_B[A.K]; eq = a == b
    out = []
    for t, r in by.items():
        if not (t.startswith('E5ref') or t.startswith('E5o')):
            continue
        ZB = r['Z'][i]; ZD = (ZA - ZB)[A.K]; a2 = A.axes(ZA, ZB)
        vS, vC = A.vals(ax, ZA, ZB)
        off = 0.0 if t.startswith('E5ref') else float(t[3:10])
        out.append(dict(tag=t, off=off, mV=off * 272.5, resid_eq_max=float(np.abs(ZD[eq]).max()), resid_eq_mean=float(np.abs(ZD[eq]).mean()),
                        ne_min=float(np.abs(ZD[~eq]).min()), m_S=a2['m_S'], m_C=a2['m_C'],
                        design_axes_vS_eq_max=float(np.abs(vS[eq]).max()), design_axes_vS_ne_min=float(np.abs(vS[~eq]).min()),
                        design_axes_wrong_S=int(((np.abs(vS) > ax['c_S']) != (A.TS == 1)).sum()),
                        design_axes_wrong_C=int(((vC > ax['c_C']) != (A.TC_ == 1)).sum()), umax=r['umax']))
    out.sort(key=lambda d: (not d['tag'].startswith('E5ref'), d['off']))
    for d in out:
        print(f"{d['tag']:16s} off {d['off']:+.4f} ({d['mV']:+.2f} mV) resid_eq max {d['resid_eq_max']:.4f} mean {d['resid_eq_mean']:.4f} "
              f"ne_min {d['ne_min']:.4f} m_S {d['m_S']:.4f} m_C {d['m_C']:.4f} | design axes: wrong S {d['design_axes_wrong_S']} C {d['design_axes_wrong_C']}")
    json.dump(out, open(os.path.join(R2, 'post_e5.json'), 'w'), indent=1)


def e5b():
    e5(('j6',))


def e6():
    d = json.load(open(os.path.join(P, 'j1.json')))
    rows = d['job']['rows']; idx = d['tr_rows']; tags = [rows[k]['tag'] for k in idx]
    y = np.array(d['tr_y']); clk = np.array(d['tr_clock']); sg = np.array(d['tr_sig'])
    k = {t.split('_', 1)[1]: n for n, t in enumerate(tags)}      # A_nf, A_n0.0038_0, B_nf, B_n0.0038_0
    np.savez(os.path.join(R2, 'traces_best.npz'), t=np.array(d['tr_t']), clock=clk[:, k['A_nf']],
             sA_nf=sg[:, k['A_nf'], 0], sB_nf=sg[:, k['B_nf'], 0], sA_drain=sg[:, k['A_nf'], 1], sB_drain=sg[:, k['B_nf'], 1],
             yA_nf=y[:, k['A_nf']], yB_nf=y[:, k['B_nf']], yA_th=y[:, k['A_n0.0038_0']], yB_th=y[:, k['B_n0.0038_0']],
             diff_nf=y[:, k['A_nf']] - y[:, k['B_nf']], sum_nf=y[:, k['A_nf']] + y[:, k['B_nf']],
             diff_th=y[:, k['A_n0.0038_0']] - y[:, k['B_n0.0038_0']], sum_th=y[:, k['A_n0.0038_0']] + y[:, k['B_n0.0038_0']],
             Tset=150.0, slot=d['S'], dt_step=d['dt'])
    print('traces', y.shape, tags)


def e3():
    d = json.load(open(os.path.join(P, 'j5.json'))); job = d['job']
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])             # (B,C,ntr,nsl)
    tags = [r['tag'] for r in job['rows']]; b0 = tags.index('E3_nf')
    tune = [n for n, t in enumerate(tags) if t.startswith('E3_tune')]
    lv = {'n0.0038': [n for n, t in enumerate(tags) if t.startswith('E3_n0.0038')], 'n0.0076': [n for n, t in enumerate(tags) if t.startswith('E3_n0.0076')]}
    K = A.K; TS, TC_ = A.TS, A.TC_; a = A.BITS_A[K]; b = A.BITS_B[K]

    def ax_out(WD, WP):
        thS = np.angle(WD[K][(a == 1) & (b == 0)].mean()); vS = (WD[K] * np.exp(-1j * thS)).real
        om = np.abs(vS[TS == 1]).min(); zm = np.abs(vS[TS == 0]).max()
        best = None
        for thd in np.arange(0, 360, 0.5):
            vC = (WP[K] * np.exp(-1j * np.radians(thd))).real; gap = vC[TC_ == 1].min() - vC[TC_ == 0].max()
            if best is None or gap > best[1] + 1e-15:
                best = (thd, gap, 0.5 * (vC[TC_ == 1].min() + vC[TC_ == 0].max()))
        return dict(th_S=float(np.degrees(thS)), c_S=float(0.5 * (om + zm)), m_S=float(0.5 * (om - zm)), th_C=best[0], c_C=float(best[2]), m_C=float(0.5 * best[1]))

    def judge_out(axo, kS, kC, rows_):
        vS0 = (Z[b0, 2, kS][K] * np.exp(-1j * np.radians(axo['th_S']))).real; vC0 = (Z[b0, 3, kC][K] * np.exp(-1j * np.radians(axo['th_C']))).real
        dS, dC, wS, wC, lS, lC = [], [], 0, 0, [], []
        for n in rows_:
            vS = (Z[n, 2, kS][K] * np.exp(-1j * np.radians(axo['th_S']))).real; vC = (Z[n, 3, kC][K] * np.exp(-1j * np.radians(axo['th_C']))).real
            dS.append(vS - vS0); dC.append(vC - vC0)
            wS += int(((np.abs(vS) > axo['c_S']) != (TS == 1)).sum()); wC += int(((vC > axo['c_C']) != (TC_ == 1)).sum())
            levS = np.where(TS == 1, np.abs(vS) - axo['c_S'], axo['c_S'] - np.abs(vS)) / axo['m_S']
            levC = np.where(TC_ == 1, vC - axo['c_C'], axo['c_C'] - vC) / axo['m_C']
            lS += list(levS[levS > 0]); lC += list(levC[levC > 0])
        spS = float(np.sqrt(np.mean(np.concatenate(dS) ** 2))); spC = float(np.sqrt(np.mean(np.concatenate(dC) ** 2)))
        return dict(n=16 * len(rows_), wrong_S=wS, wrong_C=wC, spread_S=spS, spread_C=spC, F_S=axo['m_S'] / spS, F_C=axo['m_C'] / spC,
                    lowest_right_S=float(min(lS)) if lS else None, lowest_right_C=float(min(lC)) if lC else None)
    ntr = Z.shape[2]; outs = []
    for k in range(1, ntr):
        axo = ax_out(Z[b0, 2, k], Z[b0, 3, k]); j = judge_out(axo, k, k, tune) if axo['m_S'] > 0 and axo['m_C'] > 0 else None
        outs.append(dict(k=k, tr=job['tr'][k], axes=axo, tune=j))
    # read end per output separately: largest F of that output on the tuning rows (only ends with a positive noise-free margin of that output)
    def pick(key, mkey):
        c = []
        for o in outs:
            axo = o['axes']
            if axo[mkey] <= 0:
                continue
            jj = judge_out(dict(axo, m_S=max(axo['m_S'], 1e-12), m_C=max(axo['m_C'], 1e-12)), o['k'], o['k'], tune)
            c.append((jj[key], o['k']))
        return max(c)[1] if c else None
    kS = pick('F_S', 'm_S'); kC = pick('F_C', 'm_C')
    res = dict(gD=job['gD'], gP=job['gP'], tr=job['tr'], per_end=[dict(tr=o['tr'], m_S=o['axes']['m_S'], m_C=o['axes']['m_C']) for o in outs])
    if kS is not None and kC is not None:
        axS = ax_out(Z[b0, 2, kS], Z[b0, 3, kS]); axC = ax_out(Z[b0, 2, kC], Z[b0, 3, kC])
        axo = dict(th_S=axS['th_S'], c_S=axS['c_S'], m_S=axS['m_S'], th_C=axC['th_C'], c_C=axC['c_C'], m_C=axC['m_C'])
        res.update(kS=kS, kC=kC, tr_S=job['tr'][kS], tr_C=job['tr'][kC], axes_out=axo, tune=judge_out(axo, kS, kC, tune),
                   test={lvn: judge_out(axo, kS, kC, rr) for lvn, rr in lv.items()})
    # the same rows read at the ports (arm phasors at the design read end k = 0, the design axes, the E3 noise-free row as reference)
    port = {}
    for lvn, rr in lv.items():
        pairs = [(Z[n, 0, 0], Z[n, 1, 0]) for n in rr]
        port[lvn] = A.judge(ax, (Z[b0, 0, 0], Z[b0, 1, 0]), pairs)
    res['ports_same_rows'] = port
    res['umax'] = {lvn: float(np.max(np.array(d['umax'])[rr])) for lvn, rr in lv.items()}
    res['umax_out_cells'] = {lvn: float(np.max(np.array(d['umax'])[rr][:, 2:])) for lvn, rr in lv.items()}
    res['dead'] = int(np.sum(d['dead']))
    json.dump(res, open(os.path.join(R2, 'post_e3.json'), 'w'), indent=1); print(json.dumps(res, indent=1))


for w in sys.argv[1:]:
    globals()[w]()
