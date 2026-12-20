# Round 3: job makers. usage: g3_mk.py <what>   (writes r3\runs\<sub>\<name>.job.json; refuses to overwrite). New file.
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g2_mk as M, g2_an as A2
G = os.path.dirname(os.path.dirname(D)); R3 = os.path.join(G, 'r3'); RUNS = os.path.join(R3, 'runs')
TH = 0.0038
DES = json.load(open(os.path.join(R3, 'design3.json')))
TC = 1 / 0.247350
SLOT = 58.58


def lvl(n):
    return round(n * TH, 6)


def save(sub, nm, rows, **kw):
    d = os.path.join(RUNS, sub); os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, nm + '.job.json')
    if os.path.exists(fn):
        raise SystemExit('exists ' + fn)
    job = dict(cell='G1', N=99, npp=400, Tset=150.0, nslots=17, feed='top'); job.update(kw); job['rows'] = rows
    json.dump(job, open(fn, 'w')); print(sub, nm, len(rows))


def rf(dn, pre, n_noisy, seed0, n=1, nf=True, **kw):
    d = DES[dn]
    return M.rows_for(pre, d['f'], 'src', d['s0'], d['s1'], d['A'], n_noisy, seed0, noise=lvl(n), nf=nf, **kw)


def p1():
    rows = rf('D1', 'R2D1', 20, 1100000, 1) + rf('D1', 'R2D1', 10, 1101000, 2, nf=False)
    a3 = rf('D1', 'A3', 1, 1180000, 1, nf=False)                      # A3_A_n0.0038_0, A3_B_n0.0038_0
    i0 = len(rows)
    rows += a3
    tr_rows = [rows.index(next(r for r in rows if r['tag'] == 'R2D1_A_nf')), i0, rows.index(next(r for r in rows if r['tag'] == 'R2D1_B_nf')), i0 + 1]
    # R4 coarse scan: arm B = G1L101 with offset d on both source-side levels, noise-free; plus arm A noise-free (= R2D1_A_nf above)
    for dd in np.round(np.arange(-0.04, 0.1001, 0.01), 3):
        rb = rf('D1', 'x', 0, 0, nf=True, cellB='G1L101', offB=float(dd))[1]
        rb['tag'] = f'R4c{dd:+.3f}_B_nf'; rows.append(rb)
    save('p1', 'p1', rows, track=True, traces=dict(rows=tr_rows, slots=[3, 9], every=8))


def p2():
    save('p2', 'p2', rf('D1', 'R2D1', 32, 1102000, 3, nf=False) + rf('D1', 'R2D1', 32, 1103000, 4, nf=False), track=True)


def p3():
    save('p3', 'p3', rf('D2', 'R2D2', 32, 1112000, 3, nf=True) + rf('D2', 'R2D2', 32, 1113000, 4, nf=False), track=True)


def r6():
    d = DES['D1']; J = d['f'] * M.JTH; rows = []
    for s in np.round(np.arange(-0.30, 0.5001, 0.05), 3):
        s = 0.0 if abs(s) < 1e-9 else float(s)
        rows.append(dict(tag=f'R6s{s:+.2f}', J=J, A=d['A'], bits=[0] * 5, lv0=[float(s), 0.0], lv1=[float(s), 0.0], noiseA=0.0, seed=0))
    for sd in (-0.20, -0.10, 0.10, 0.20, 0.40):
        rows.append(dict(tag=f'R6d{sd:+.2f}', J=J, A=d['A'], bits=[0] * 5, lv0=[0.0, sd], lv1=[0.0, sd], noiseA=0.0, seed=0))
    tags = [r['tag'] for r in rows]
    pr = [tags.index('R6s-0.20'), tags.index('R6s+0.40'), tags.index('R6s+0.00')]
    tend = 150.0 + 4 * SLOT + d['t_r']
    tt = [tend - TC + k * TC / 32 for k in range(32)]
    save('r6', 'r6', rows, nslots=5, track=True, profiles=dict(rows=pr, t=tt), traces=dict(rows=pr, slots=[4, 4], every=2))


def r3():
    d = DES['D1']; tun = A2.load([d['tfile']]); nf, _ = A2.split(tun, d['tpre']); i = d['i_tr']
    ZA, ZB = nf[0]['Z'][i], nf[1]['Z'][i]
    ZD = (ZA - ZB)[A2.K]; ZP = (ZA + ZB)[A2.K]
    gD = d['A'] / np.abs(ZD).max(); gP = d['A'] / np.abs(ZP).max()
    l0, l1 = M.levels('src', d['s0'], d['s1'])
    rows = [dict(tag='R3_nf', noiseA=0.0, seed=0)] + [dict(tag=f'R3_tune_{k}', noiseA=TH, seed=1130000 + k) for k in range(4)]
    rows += [dict(tag=f'R3_n0.0038_{k}', noiseA=TH, seed=1131000 + k) for k in range(20)]
    rows += [dict(tag=f'R3_n0.0076_{k}', noiseA=2 * TH, seed=1132000 + k) for k in range(10)]
    trs = d['t_r']
    job = dict(J=d['f'] * M.JTH, A=d['A'], lv0=l0, lv1=l1, gD=float(gD), gP=float(gP), t_r_arm=trs,
               tr=[trs] + [trs + TC + o for o in (-8.0, -4.0, 0.0, 4.0, 8.0)], rows=rows, design='D1',
               traces=dict(row=0, slots=[3, 9], every=8))
    dd = os.path.join(RUNS, 'r3'); os.makedirs(dd, exist_ok=True); fn = os.path.join(dd, 'r3.job.json')
    if os.path.exists(fn):
        raise SystemExit('exists')
    json.dump(job, open(fn, 'w')); print('r3', len(rows), 'gD', gD, 'gP', gP)


def r5(fs, seed0, nm):
    save('r5', nm, rf('D1', nm, 8, seed0, 1), fs=fs, track=True)


def a12():
    rows = []
    for fm, s0 in (('E3', 1160000), ('EH', 1161000)):
        rr = rf('D1', 'A1' + fm, 8, s0, 1)
        for r in rr:
            r['edge'] = fm
        rows += rr
    d = DES['D1']
    cases = {1: ('A2i', dict(B=dict(A=d['A'] * 1.05))), 2: ('A2ii', dict(A=dict(A=d['A'] * 0.9), B=dict(A=d['A'] * 0.9))),
             3: ('A2iii', dict(A=dict(A=d['A'] * 1.1), B=dict(A=d['A'] * 1.1))), 4: ('A2iv', dict(B=dict(J=d['f'] * M.JTH * 1.02))),
             5: ('A2v', dict(B=dict(dlv=0.02)))}
    for c, (pre, ch) in cases.items():
        rr = rf('D1', pre, 8, 1170000 + 1000 * c, 1)
        for r in rr:
            arm = r['tag'].split('_')[1]
            for k, v in ch.get(arm, {}).items():
                if k == 'dlv':
                    r['lv0'] = [r['lv0'][0] + v, r['lv0'][1]]; r['lv1'] = [r['lv1'][0] + v, r['lv1'][1]]
                else:
                    r[k] = v
        rows += rr
    save('a12', 'a12', rows, track=True)


def r4f(best):
    rows = []
    for dd in (best - 0.015, best - 0.005, best + 0.005, best + 0.015):
        dd = round(dd, 4)
        rb = rf('D1', 'x', 0, 0, nf=True, cellB='G1L101', offB=float(dd))[1]
        rb['tag'] = f'R4f{dd:+.3f}_B_nf'; rows.append(rb)
    save('r4', 'r4f', rows, track=True)


def r4t(dd):
    rows = rf('D1', 'R4T', 8, 1140000, 1, cellB='G1L101', offB=dd)
    rows += rf('D1', 'R4X', 20, 1141000, 1, nf=False, cellB='G1L101', offB=dd) + rf('D1', 'R4X', 10, 1142000, 2, nf=False, cellB='G1L101', offB=dd)
    save('r4', 'r4t', rows, track=True)


if __name__ == '__main__':
    w = sys.argv[1]
    if w in ('r4f', 'r4t'):
        globals()[w](float(sys.argv[2])); raise SystemExit
    if w == 'r5':
        r5(0.5, 1150000, 'R5s050'); r5(0.75, 1151000, 'R5s075'); r5(1.5, 1152000, 'R5s150')
    else:
        globals()[w]()
