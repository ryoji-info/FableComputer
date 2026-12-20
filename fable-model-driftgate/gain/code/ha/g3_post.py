# Round 3: analyses. usage: g3_post.py r2 | r4c | r4 | r3 | r5 | r6 | a1 | a2 | a3 ...   Writes r3\post_<what>.json (and npz files). New file.
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g3_an as A
G = os.path.dirname(os.path.dirname(D)); R3 = os.path.join(G, 'r3'); RUNS = os.path.join(R3, 'runs')
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
DES = json.load(open(os.path.join(R3, 'design3.json')))
SLOT = 58.58; TC = 1 / 0.247350; TSET = 150.0
AXK = ('th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C', 'th_O', 'c_O', 'm_O')


def jd(x):
    return json.dumps(x, indent=1, default=float)


def save(nm, obj):
    json.dump(obj, open(os.path.join(R3, 'post_' + nm + '.json'), 'w'), indent=1, default=float)


def ld(*paths):
    return A.load([os.path.join(RUNS, p + '.json') for p in paths if os.path.exists(os.path.join(RUNS, p + '.json'))])


def raw(p):
    return json.load(open(os.path.join(RUNS, p + '.json')))


def stored_nf(dn):
    d = DES[dn]; rows = A.load([d['tfile']]); nf, _ = A.split(rows, d['tpre']); return nf


def where(tu, fs=1.0):
    """classify a time (absolute) within its slot (slot scale fs): burst window on, switching edge, or other."""
    S = SLOT * fs; ts = (tu - TSET) % S
    tags = []
    if 0 <= ts <= 0.8 * S:
        tags.append('burst on')
    if abs(ts - 54.0 * fs) <= 3.0 * fs:
        tags.append('switching edge')
    return ts, (', '.join(tags) if tags else 'between bursts')


def track_of(files, prefix):
    out = []
    for f in files:
        d = raw(f)
        if 'trk_u' not in d:
            continue
        for b, r in enumerate(d['job']['rows']):
            if r['tag'].startswith(prefix):
                out.append((d['trk_u'][b], r['tag'], d['trk_x_nm'][b], d['trk_t'][b]))
    return out


def trk_summary(files, prefix, key=None, fs=1.0):
    tr = [t for t in track_of(files, prefix) if key is None or key in t[1]]
    if not tr:
        return None
    u, tag, x, t = max(tr)
    ts, wh = where(t, fs)
    return dict(umax=u, row=tag, x_nm=x, t=t, slot=int((t - TSET) // (SLOT * fs)), t_in_slot=ts, phase_of_slot=wh)


def r2():
    out = {}
    for dn, files, pre in (('D1', ['p1/p1', 'p2/p2'], 'R2D1'), ('D2', ['p3/p3'], 'R2D2')):
        d = DES[dn]; ax = d['axes']; i = d['i_tr']; nf = stored_nf(dn)
        rows = ld(*files)
        res = A.test(rows, pre, ax, i, nf_rows=nf)
        nfn, _ = A.split(rows, pre)
        if nfn is not None:
            res['repro_nf'] = dict(maxdZ_A=float(np.abs(nfn[0]['Z'] - nf[0]['Z']).max()), maxdZ_B=float(np.abs(nfn[1]['Z'] - nf[1]['Z']).max()),
                                   note='noise-free pair re-run with g3_row.py (hook on) against the stored round-2 tuning pair')
        for k in list(res):
            if k.startswith('n'):
                res[k]['umax_where'] = trk_summary(files, pre, '_' + k + '_')
        out[dn] = res
        for k, v in sorted(res.items()):
            if k.startswith('n'):
                print(dn, k, 'n', v['n'], 'wrong S/C/O', v['wrong_S'], v['wrong_C'], v['wrong_O'],
                      'low', [round(v['lowest_right_' + o], 3) if v['lowest_right_' + o] is not None else None for o in 'SCO'],
                      'F', [round(v['F_' + o], 2) for o in 'SCO'], 'umax %.4f' % v['umax'], v['umax_where'])
                for w in v['wrong_list'][:40]:
                    print('    wrong', w)
            else:
                print(dn, k, v)
    out['D1']['nf_switched_umax_where'] = trk_summary(['p1/p1'], 'R2D1', '_nf')
    save('r2', out)


def r4_rows(files):
    rows = ld(*files); by = {r['tag']: r for r in rows}
    return by


def r4_eval(ZA, ZB, ax, i):
    a2 = A.axes(ZA, ZB); chk = A.noisefree_check(ax, ZA, ZB)
    return dict(m_S=a2['m_S'], m_C=a2['m_C'], m_O=a2['m_O'], score=min(a2['m_S'], a2['m_C']), **chk)


def r4c():
    d = DES['D1']; ax = d['axes']; i = d['i_tr']
    by = r4_rows(['p1/p1', 'r4/r4f'])
    ZA = by['R2D1_A_nf']['Z'][i]
    out = []
    eq = A.stored_nf if False else None
    nf = stored_nf('D1')
    out.append(dict(d=None, tag='equal arms (stored)', **r4_eval(nf[0]['Z'][i], nf[1]['Z'][i], ax, i)))
    for t, r in sorted(by.items()):
        if t.startswith('R4c') or t.startswith('R4f'):
            dd = float(t[3:9]); e = r4_eval(ZA, r['Z'][i], ax, i)
            out.append(dict(d=dd, mV=dd * 272.5, tag=t, umax=r['umax'], **e))
    for o in out:
        print(o['tag'], 'd', o['d'], 'resid_eq %.4f' % o['resid_eq_max'], 'm_S %.4f m_C %.4f m_O %.4f' % (o['m_S'], o['m_C'], o['m_O']),
              'frozen: all right', o['all_right'], 'low S/C/O %.3f %.3f %.3f' % (o['low_S'], o['low_C'], o['low_O']))
    sc = [o for o in out if o['d'] is not None]
    best = max(sc, key=lambda o: o['score'])
    print('best d', best['d'], best['mV'], 'mV')
    save('r4c', dict(scan=out, best_d=best['d']))


def r4():
    d = DES['D1']; rows = ld('r4/r4t')
    t = A.tune(rows, 'R4T'); b = t['best']; i = b['i_tr']
    nf, _ = A.split(rows, 'R4T')
    ax = {k: b[k] for k in AXK}
    test = A.test(rows, 'R4X', ax, i, nf_rows=nf)
    for k in test:
        test[k]['umax_where'] = trk_summary(['r4/r4t'], 'R4X', '_' + k + '_')
    out = dict(t_r=TR[i], axes=ax, tune={k: b[k] for k in b if k not in ax}, umax_tune=t['umax'], test=test,
               per_tr=[dict(t_r=TR[p['i_tr']], m_S=p['m_S'], m_C=p['m_C'], m_O=p['m_O'], F_S=p.get('F_S'), F_C=p.get('F_C')) for p in t['per_tr']])
    print('R4 tune t_r', TR[i], 'm', [round(ax['m_' + o], 4) for o in 'SCO'], 'F', [round(b['F_' + o], 2) for o in 'SCO'], 'wrong', b['wrong_S'], b['wrong_C'], b['wrong_O'])
    for k, v in test.items():
        print(' test', k, 'n', v['n'], 'wrong S/C/O', v['wrong_S'], v['wrong_C'], v['wrong_O'], 'low', [v['lowest_right_' + o] for o in 'SCO'],
              'F', [round(v['F_' + o], 2) for o in 'SCO'], 'umax', round(v['umax'], 4), v['wrong_list'][:10])
    save('r4', out)


def r3():
    d = raw('r3/r3'); job = d['job']; axd = DES['D1']['axes']
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])             # (B,C,ntr,nsl)
    tags = [r['tag'] for r in job['rows']]; b0 = tags.index('R3_nf')
    tune = [n for n, t in enumerate(tags) if t.startswith('R3_tune')]
    lv = {'n0.0038': [n for n, t in enumerate(tags) if t.startswith('R3_n0.0038')], 'n0.0076': [n for n, t in enumerate(tags) if t.startswith('R3_n0.0076')]}
    K = A.K

    def axo(WD, WP):
        a = A.axes(np.zeros(17, complex), np.zeros(17, complex)) if False else None
        # SUM on WD as on Z_D, CARRY and OR on WP as on Z_P: reuse g3_an.axes with ZA = (WP + WD)/2, ZB = (WP - WD)/2
        return A.axes(0.5 * (WP + WD), 0.5 * (WP - WD))

    def judge(ax, kS, kC, rr):
        # SUM from X_S at read end kS; CARRY and OR from X_C at read end kC
        def pair(n):
            WD = Z[n, 2, kS]; WP = Z[n, 3, kC]
            return 0.5 * (WP + WD), 0.5 * (WP - WD)
        return A.judge(ax, pair(b0), [pair(n) for n in rr], [tags[n] for n in rr])

    ntr = Z.shape[2]; per = []
    for k in range(1, ntr):
        a = axo(Z[b0, 2, k], Z[b0, 3, k])
        j = judge(a, k, k, tune) if min(a['m_S'], a['m_C'], a['m_O']) > 0 else None
        per.append(dict(k=k, tr=job['tr'][k], m_S=a['m_S'], m_C=a['m_C'], m_O=a['m_O'],
                        F_S=j['F_S'] if j else None, F_C=j['F_C'] if j else None, F_O=j['F_O'] if j else None))
    def pick(o):
        c = [(p['F_' + o], p['k']) for p in per if p['m_' + o] > 0 and p['F_' + o] is not None]
        if not c:   # margins of the other outputs may be <= 0 at that end: evaluate this output alone
            for p in per:
                if p['m_' + o] > 0:
                    a = axo(Z[b0, 2, p['k']], Z[b0, 3, p['k']])
                    for oo in 'SCO':
                        a['m_' + oo] = max(a['m_' + oo], 1e-12)
                    c.append((judge(a, p['k'], p['k'], tune)['F_' + o], p['k']))
        return max(c)[1] if c else None
    kS, kC, kO = pick('S'), pick('C'), pick('O')
    aS = axo(Z[b0, 2, kS], Z[b0, 3, kS]); aC = axo(Z[b0, 2, kC], Z[b0, 3, kC]); aO = axo(Z[b0, 2, kO], Z[b0, 3, kO])
    ax = dict(th_S=aS['th_S'], c_S=aS['c_S'], m_S=aS['m_S'], th_C=aC['th_C'], c_C=aC['c_C'], m_C=aC['m_C'], th_O=aO['th_O'], c_O=aO['c_O'], m_O=aO['m_O'])
    # OR may sit at another read end than CARRY: judge OR separately at kO
    def judge_all(rr):
        j1 = judge(ax, kS, kC, rr); j2 = judge(ax, kS, kO, rr)
        for key in ('wrong_O', 'spread_O', 'F_O', 'lowest_right_O', 'lowest_all_O'):
            j1[key] = j2[key]
        j1['wrong_list'] = [w for w in j1['wrong_list'] if w['output'] != 'O'] + [w for w in j2['wrong_list'] if w['output'] == 'O']
        return j1
    res = dict(gD=job['gD'], gP=job['gP'], tr=job['tr'], per_end=per, tr_S=job['tr'][kS], tr_C=job['tr'][kC], tr_O=job['tr'][kO], axes_out=ax,
               tune=judge_all(tune), test={k: judge_all(rr) for k, rr in lv.items()})
    port = {}
    for k, rr in lv.items():
        port[k] = A.judge(axd, (Z[b0, 0, 0], Z[b0, 1, 0]), [(Z[n, 0, 0], Z[n, 1, 0]) for n in rr], [tags[n] for n in rr])
    res['ports_same_rows'] = port
    um = np.array(d['umax'])
    res['umax_arms'] = {k: float(um[rr][:, :2].max()) for k, rr in lv.items()}
    res['umax_out_cells'] = {k: float(um[rr][:, 2:].max()) for k, rr in lv.items()}
    res['umax_out_cells_nf'] = float(um[b0, 2:].max())
    res['dead'] = int(np.sum(d['dead']))
    print(jd({k: v for k, v in res.items() if k not in ('tune',)})[:6000])
    save('r3', res)


def r5():
    out = {}
    for nm, fs in (('R5s050', 0.5), ('R5s075', 0.75), ('R5s150', 1.5)):
        p = 'r5/' + nm
        if not os.path.exists(os.path.join(RUNS, p + '.json')):
            continue
        rows = ld(p); t = A.tune(rows, nm); b = t['best']
        out[nm] = dict(fs=fs, slot_ps=fs * SLOT * 0.24735, t_r=TR[b['i_tr']] * fs, **{k: b[k] for k in AXK},
                       **{k: b[k] for k in ('F_S', 'F_C', 'F_O', 'wrong_S', 'wrong_C', 'wrong_O', 'n', 'spread_S', 'spread_C', 'spread_O',
                                            'lowest_right_S', 'lowest_right_C', 'lowest_right_O', 'wrong_list')},
                       umax=t['umax'], umax_where=trk_summary([p], nm, '_n', fs),
                       per_tr=[dict(t_r=TR[q['i_tr']] * fs, m_S=q['m_S'], m_C=q['m_C'], m_O=q['m_O'], F_S=q['F_S'], F_C=q['F_C'], F_O=q['F_O']) for q in t['per_tr']])
        o = out[nm]
        print(nm, 't_r %.3f' % o['t_r'], 'm', [round(o['m_' + x], 4) for x in 'SCO'], 'F', [round(o['F_' + x], 2) for x in 'SCO'],
              'wrong', o['wrong_S'], o['wrong_C'], o['wrong_O'], 'of', o['n'], 'umax %.4f' % o['umax'])
    save('r5', out)


def r6():
    d = raw('r6/r6'); rows = d['job']['rows']; tags = [r['tag'] for r in rows]
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])               # (B,5,5)
    i = DES['D1']['i_tr']; b0 = tags.index('R6s+0.00'); z0 = Z[b0, i, 4]
    tab = []
    for b, t in enumerate(tags):
        z = Z[b, i, 4]
        ts, wh = where(d['trk_t'][b])
        tab.append(dict(tag=t, absZ=float(abs(z)), phase_deg_vs_unshifted=float(np.degrees(np.angle(z / z0))), gain_dB_vs_unshifted=float(20 * np.log10(abs(z) / abs(z0))),
                        absZ_5ends=[float(abs(Z[b, k, 4])) for k in range(5)], phase_5ends_vs_unshifted=[float(np.degrees(np.angle(Z[b, k, 4] / Z[b0, k, 4]))) for k in range(5)],
                        umax=d['umax'][b], umax_x_nm=d['trk_x_nm'][b], umax_t_in_slot=ts, umax_slot=int((d['trk_t'][b] - TSET) // SLOT), umax_when=wh,
                        slowest=d['slow0'][b], dead=d['dead'][b]))
        print('%-10s |Z| %.4f  phase %+7.2f deg  %+6.2f dB  umax %.4f at x %.0f nm, slot %d +%.1f (%s)  slowest %.4f' % (
            t, abs(z), tab[-1]['phase_deg_vs_unshifted'], tab[-1]['gain_dB_vs_unshifted'], d['umax'][b], d['trk_x_nm'][b], tab[-1]['umax_slot'], ts, wh, d['slow0'][b]))
    # R7
    t = np.array(d['tr_t']); y = np.array(d['tr_y']); clk = np.array(d['tr_clock']); trr = d['tr_rows']
    tend = TSET + 4 * SLOT + DES['D1']['t_r']; m = (t >= tend - TC) & (t < tend)
    r7 = {}
    for n, b in enumerate(trr):
        r7[tags[b]] = dict(absZ=float(abs(Z[b, i, 4])), phase_deg=float(np.degrees(np.angle(Z[b, i, 4]))), y_min=float(y[m, n].min()), y_max=float(y[m, n].max()),
                           mean_h_minus_hs_drain=float((y[m, n] + clk[m, n]).mean()), umax=d['umax'][b], umax_x_nm=d['trk_x_nm'][b],
                           umax_t_in_slot=where(d['trk_t'][b])[0], umax_slot=int((d['trk_t'][b] - TSET) // SLOT), umax_when=where(d['trk_t'][b])[1])
    z0_, z1_ = Z[tags.index('R6s-0.20'), i, 4], Z[tags.index('R6s+0.40'), i, 4]
    r7['pair'] = dict(phase_diff_deg=float(np.degrees(np.angle(z1_ / z0_))), absZ1_minus_Z0=float(abs(z1_ - z0_)), t_r=DES['D1']['t_r'])
    print(jd(r7))
    save('r6', dict(table=tab, R7=r7))


def a1():
    d = DES['D1']; ax = d['axes']; i = d['i_tr']; nfD = stored_nf('D1')
    out = {}
    for fm in ('E3', 'EH'):
        pre = 'A1' + fm; rows = ld('a12/a12'); t = A.tune(rows, pre); b = t['best']
        nf, _ = A.split(rows, pre)
        fro = A.test(rows, pre, ax, i, nf_rows=nfD)['n0.0038']
        out[fm] = dict(own=dict(t_r=TR[b['i_tr']], **{k: b[k] for k in AXK}, F_S=b['F_S'], F_C=b['F_C'], F_O=b['F_O'], wrong=[b['wrong_S'], b['wrong_C'], b['wrong_O']], umax=t['umax'],
                                umax_where=trk_summary(['a12/a12'], pre, '_n')),
                       frozen_E6_axes=dict(n=fro['n'], wrong_S=fro['wrong_S'], wrong_C=fro['wrong_C'], wrong_O=fro['wrong_O'],
                                           low=[fro['lowest_right_' + o] for o in 'SCO'], wrong_list=fro['wrong_list'],
                                           nf_check=A.noisefree_check(ax, nf[0]['Z'][i], nf[1]['Z'][i])))
        o = out[fm]
        print(fm, 'own: t_r', o['own']['t_r'], 'm', [round(o['own']['m_' + x], 4) for x in 'SCO'], 'F', [round(o['own']['F_' + x], 2) for x in 'SCO'],
              'wrong', o['own']['wrong'], 'umax %.4f' % o['own']['umax'], '| frozen E6 axes: wrong', fro['wrong_S'], fro['wrong_C'], fro['wrong_O'], 'of', fro['n'],
              'nf', o['frozen_E6_axes']['nf_check'])
    save('a1', out)


def a2():
    d = DES['D1']; ax = d['axes']; i = d['i_tr']; nfD = stored_nf('D1')
    rows = ld('a12/a12'); out = {}
    names = {'A2i': "arm B's clock +5 %", 'A2ii': 'both clocks -10 %', 'A2iii': 'both clocks +10 %', 'A2iv': "arm B's bias current +2 %",
             'A2v': "arm B's source-side levels +0.02 (5.45 mV)"}
    for pre, txt in names.items():
        nf, lv = A.split(rows, pre)
        ZA, ZB = nf[0]['Z'][i], nf[1]['Z'][i]
        chk = A.noisefree_check(ax, ZA, ZB); anew = A.axes(ZA, ZB)
        fro = A.test(rows, pre, ax, i, nf_rows=nfD)['n0.0038']
        own = A.test(rows, pre, anew, i, nf_rows=nf)['n0.0038']
        out[pre] = dict(case=txt, nf_frozen=chk, m_anew={k: anew[k] for k in ('m_S', 'm_C', 'm_O')},
                        thermal_frozen=dict(n=fro['n'], wrong_S=fro['wrong_S'], wrong_C=fro['wrong_C'], wrong_O=fro['wrong_O'],
                                            low=[fro['lowest_right_' + o] for o in 'SCO'], wrong_list=fro['wrong_list'], umax=fro['umax']),
                        thermal_anew_F=[own['F_' + o] for o in 'SCO'])
        print(pre, txt, '| nf frozen: all right', chk['all_right'], 'low S/C/O %.3f %.3f %.3f' % (chk['low_S'], chk['low_C'], chk['low_O']),
              'resid %.4f' % chk['resid_eq_max'], '| m anew', [round(anew['m_' + o], 4) for o in 'SCO'],
              '| thermal frozen wrong', fro['wrong_S'], fro['wrong_C'], fro['wrong_O'], 'of', fro['n'], 'low', [round(x, 3) if x else x for x in out[pre]['thermal_frozen']['low']],
              'umax %.4f' % fro['umax'], 'F anew', [round(x, 2) for x in out[pre]['thermal_anew_F']])
    save('a2', out)


def a3():
    d = raw('p1/p1'); rows = d['job']['rows']; idx = d['tr_rows']; tags = [rows[k]['tag'] for k in idx]
    y = np.array(d['tr_y']); clk = np.array(d['tr_clock']); sg = np.array(d['tr_sig']); t = np.array(d['tr_t'])
    k = {tg: n for n, tg in enumerate(tags)}
    kAn, kAt, kBn, kBt = k['R2D1_A_nf'], k['A3_A_n0.0038_0'], k['R2D1_B_nf'], k['A3_B_n0.0038_0']
    arr = dict(t=t, clock=clk[:, kAn], sA_nf=sg[:, kAn, 0], sB_nf=sg[:, kBn, 0], sA_th=sg[:, kAt, 0], sB_th=sg[:, kBt, 0],
               yA_nf=y[:, kAn], yB_nf=y[:, kBn], yA_th=y[:, kAt], yB_th=y[:, kBt],
               diff_nf=y[:, kAn] - y[:, kBn], sum_nf=y[:, kAn] + y[:, kBn], diff_th=y[:, kAt] - y[:, kBt], sum_th=y[:, kAt] + y[:, kBt],
               Tset=TSET, slot=d['S'], dt_step=d['dt'], t_r=DES['D1']['t_r'])
    p3 = os.path.join(RUNS, 'r3', 'r3.json')
    if os.path.exists(p3):
        e = json.load(open(p3)); te = np.array(e['tr_t']); ye = np.array(e['tr_y'])
        arr.update(t_out=te, yXS_nf=ye[:, 2], yXC_nf=ye[:, 3], yA_r3_nf=ye[:, 0], yB_r3_nf=ye[:, 1])
    np.savez(os.path.join(R3, 'traces_D1.npz'), **arr)
    print('traces', {a: np.shape(v) for a, v in arr.items()})
    r = raw('r6/r6'); pr = r['prof_rows']; tg = [r['job']['rows'][b]['tag'] for b in pr]
    dh = np.array(r['prof_dh']); u = np.array(r['prof_u']); hs = np.array(r['prof_hs']); x = np.array(r['prof_x_nm'])
    import g_engine as GE
    lens = GE.E.CELLS['G1'][0]
    np.savez(os.path.join(R3, 'profiles_D1.npz'), t=np.array(r['prof_t']), x_nm=x[0], states=np.array(tg),
             dh_s020m=dh[:, 0], u_s020m=u[:, 0], hs_s020m=hs[0, 0], dh_s040p=dh[:, 1], u_s040p=u[:, 1], hs_s040p=hs[0, 1],
             dh_s000=dh[:, 2], u_s000=u[:, 2], hs_s000=hs[0, 2],
             gate_edges_nm=np.array([0.0, lens[0], lens[0] + lens[1], sum(lens)]), t_read_end=TSET + 4 * SLOT + DES['D1']['t_r'], carrier_period=TC)
    print('profiles', dh.shape, x.shape, tg)


def grd():
    """extra: D1's noise-free pair at finer resolution against N = 99, npp = 400 (frozen axes and axes anew, t_r index of D1)."""
    d = DES['D1']; ax = d['axes']; i = d['i_tr']; nf = stored_nf('D1'); out = {}
    a0 = A.axes(nf[0]['Z'][i], nf[1]['Z'][i])
    out['N99_npp400'] = dict(m_S=a0['m_S'], m_C=a0['m_C'], m_O=a0['m_O'], absZA=[float(abs(z)) for z in nf[0]['Z'][i][[1, 4]]])
    for nm in ('grd_n99_p800', 'grd_n199_p800'):
        p = 'grd/' + nm
        if not os.path.exists(os.path.join(RUNS, p + '.json')):
            continue
        rows = ld(p); n2, _ = A.split(rows, nm.upper())
        ZA, ZB = n2[0]['Z'][i], n2[1]['Z'][i]
        a = A.axes(ZA, ZB); chk = A.noisefree_check(ax, ZA, ZB)
        out[nm] = dict(m_S=a['m_S'], m_C=a['m_C'], m_O=a['m_O'], frozen=chk, umax=max(n2[0]['umax'], n2[1]['umax']),
                       max_rel_dZ=float(np.abs(ZA - nf[0]['Z'][i]).max() / np.abs(nf[0]['Z'][i]).max()),
                       dphase_deg_slot4=float(np.degrees(np.angle(ZA[4] / nf[0]['Z'][i][4]))))
    print(jd(out)); save('grd', out)


def xtol():
    d = DES['D1']; ax = d['axes']; i = d['i_tr']; rows = ld('xtol/xtol'); out = {}
    pres = sorted({r['tag'].rsplit('_', 2)[0] for r in rows})
    for pre in pres:
        nf, _ = A.split(rows, pre); ZA, ZB = nf[0]['Z'][i], nf[1]['Z'][i]
        chk = A.noisefree_check(ax, ZA, ZB); a = A.axes(ZA, ZB)
        out[pre] = dict(frozen=chk, m_anew={k: a[k] for k in ('m_S', 'm_C', 'm_O')}, umax=max(nf[0]['umax'], nf[1]['umax']))
        print(pre, 'all right', chk['all_right'], 'low S/C/O %.3f %.3f %.3f' % (chk['low_S'], chk['low_C'], chk['low_O']), 'resid %.4f' % chk['resid_eq_max'],
              'm anew', [round(a['m_' + o], 4) for o in 'SCO'], 'umax %.4f' % out[pre]['umax'])
    save('xtol', out)


for w in sys.argv[1:]:
    globals()[w]()
