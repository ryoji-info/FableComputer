# Package HA read-out (rules R1-R8 of RUNLOG, fixed before any run). usage: ha_tab.py ha1|pg|acc <resname> [...]
import sys, os, json, math, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get('HA_OUT', os.path.join(D, 'res'))
UC = 0.429


def load(name):
    return json.load(open(f'{RES}/{name}.json'))


def Zr(r):
    return np.array(r['Zre']) + 1j * np.array(r['Zim'])          # (C, nslots)


def calib(out, src, bits_of):
    r0 = [r for r in out['runs'] if r.get('noiseA', 0.0) == 0.0][0]
    Z = Zr(r0)[src]; b = np.array(bits_of(r0), dtype=float)
    m = np.mean(b * Z)
    return math.atan2(m.imag, m.real), abs(m)


def levels(r, th, L1):
    return (Zr(r) * np.exp(-1j * th)).real / L1


def nwrong(lv, exp):
    lv = np.asarray(lv); exp = np.asarray(exp)
    bad = ~np.isfinite(lv) | (lv == 0) | (np.sign(lv) != exp)
    return int(bad.sum())


def lowest_right(lv, exp):
    lv = np.asarray(lv); exp = np.asarray(exp)
    ok = np.isfinite(lv) & (np.sign(lv) == exp)
    return float(np.min(np.abs(lv[ok]))) if ok.any() else float('nan')


def noise_label(a):
    return 'none' if a == 0 else ('thermal 0.0038' if abs(a - 0.0038) < 1e-9 else ('twice thermal 0.0076' if abs(a - 0.0076) < 1e-9 else f'{a:g}'))


def ha1(names):
    rows_out = []
    for name in names:
        out = load(name)
        th, L1 = calib(out, 0, lambda r: [s[0] for s in r['sets']])
        grp = {}
        for r in out['runs']:
            grp.setdefault(r['noiseA'], []).append(r)
        for nA, rs in sorted(grp.items()):
            acc = dict(n=0, carry_g=0, carry_f=[0, 0], or_g=0, sum_g=0, sum_f=[0, 0], low=dict(), um=0.0, umcell=None, dead=0)
            lows = {k: [] for k in ('CARRY gate', 'CARRY after 2 f', 'OR gate', 'SUM gate', 'SUM after 2 f')}
            for r in rs:
                lv = levels(r, th, L1); s = np.array(r['sets']); a, b = s[:, 0], s[:, 1]
                AND = np.where((a > 0) & (b > 0), 1, -1); OR = np.where((a > 0) | (b > 0), 1, -1); XOR = np.where(a != b, 1, -1)
                acc['n'] += len(a)
                acc['carry_g'] += nwrong(lv[4], AND); acc['carry_f'][0] += nwrong(lv[8], AND); acc['carry_f'][1] += nwrong(lv[9], AND)
                acc['or_g'] += nwrong(lv[5], OR)
                acc['sum_g'] += nwrong(lv[7], XOR); acc['sum_f'][0] += nwrong(lv[10], XOR); acc['sum_f'][1] += nwrong(lv[11], XOR)
                lows['CARRY gate'].append(lowest_right(lv[4], AND)); lows['CARRY after 2 f'].append(lowest_right(lv[9], AND))
                lows['OR gate'].append(lowest_right(lv[5], OR)); lows['SUM gate'].append(lowest_right(lv[7], XOR)); lows['SUM after 2 f'].append(lowest_right(lv[11], XOR))
                um = np.array(r['umax']); acc['dead'] += int(r['dead'])
                if um.max() > acc['um']:
                    acc['um'] = float(um.max()); acc['umcell'] = int(um.argmax())
            row = dict(job=name, cell=out.get('cell', 's2_2_2'), grid=f"MC{out['N']}", xo=rs[0]['xo'], p=rs[0]['p'], fan_db=rs[0].get('fan_db'), noise=noise_label(nA),
                       seeds=len(rs), n=acc['n'], carry_gate=acc['carry_g'], carry_f1=acc['carry_f'][0], carry_f2=acc['carry_f'][1], or_gate=acc['or_g'],
                       sum_gate=acc['sum_g'], sum_f1=acc['sum_f'][0], sum_f2=acc['sum_f'][1], umax=acc['um'], umax_cell=acc['umcell'],
                       margin=100 * (1 - acc['um'] / UC), lows={k: float(np.nanmin(v)) for k, v in lows.items()}, dead=acc['dead'], theta1=math.degrees(th), L1=L1)
            rows_out.append(row)
    return rows_out


CN = ['a', 'b', 'T', 'F', 'AND (CARRY gate)', 'OR', 'F2', 'XOR (SUM gate)', 'C1', 'C2', 'S1', 'S2']


def print_ha1(rows):
    print('| grid | cell | depth x onset (p) | fan-out branch loss | noise | rows (seeds) | wrong CARRY: gate / f1 / f2 (of n) | wrong OR gate | wrong SUM: gate / f1 / f2 (of n) | largest abs(u) from t = 0 (cell) | margin to 0.429 | lowest right level (L1): CARRY gate; after 2 f; OR; SUM gate; after 2 f | mark |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        lo = r['lows']
        print(f"| {r['grid']} | {r['cell']} | {r['xo']:g} ({r['p']:.4f}) | {10 + r['fan_db']:g} dB | {r['noise']} | {r['seeds']} | {r['carry_gate']} / {r['carry_f1']} / {r['carry_f2']} of {r['n']} | {r['or_gate']} of {r['n']} | "
              f"{r['sum_gate']} / {r['sum_f1']} / {r['sum_f2']} of {r['n']} | {r['umax']:.4f} ({CN[r['umax_cell']]}) | {r['margin']:.1f} % | "
              f"{lo['CARRY gate']:.2f}; {lo['CARRY after 2 f']:.2f}; {lo['OR gate']:.2f}; {lo['SUM gate']:.2f}; {lo['SUM after 2 f']:.2f} | COMPUTED, ha_engine {r['grid']}{'' if not r['dead'] else ', DEAD ROWS %d' % r['dead']} |")


def pg(names):
    for name in names:
        out = load(name)
        th, L1 = calib(out, 0, lambda r: [s[0] for s in r['sets']])
        print(f'{name}: theta1 {math.degrees(th):.2f} deg, L1 {L1:.4f}')
        print('| mode | noise | rows | wrong at gate / f1 / f2 (of n) | wrong in the first slot after a program switch (gate; of n) | wrong where AND and OR differ (gate; of n) | largest abs(u) | margin | lowest right level gate (L1) | mark |')
        print('|---|---|---|---|---|---|---|---|---|---|')
        grp = {}
        for r in out['runs']:
            grp.setdefault((r['mode'], r['noiseA']), []).append(r)
        for (mode, nA), rs in grp.items():
            n = w = w1 = w2 = nsw = wsw = ndf = wdf = 0; um = 0.0; low = []
            for r in rs:
                lv = levels(r, th, L1); s = np.array(r['sets']); pr = np.array(r['prog'])
                exp = np.sign(s[:, 0] + s[:, 1] + pr)
                n += len(exp); w += nwrong(lv[3], exp); w1 += nwrong(lv[4], exp); w2 += nwrong(lv[5], exp)
                sw = np.r_[False, pr[1:] != pr[:-1]]
                nsw += int(sw.sum()); wsw += nwrong(lv[3][sw], exp[sw])
                df = s[:, 0] != s[:, 1]
                ndf += int(df.sum()); wdf += nwrong(lv[3][df], exp[df])
                um = max(um, max(r['umax'])); low.append(lowest_right(lv[3], exp))
            print(f'| {mode} | {noise_label(nA)} | {len(rs)} | {w} / {w1} / {w2} of {n} | {wsw} of {nsw} | {wdf} of {ndf} | {um:.4f} | {100 * (1 - um / UC):.1f} % | {min(low):.2f} | COMPUTED, ha_engine MC{out["N"]} |')


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'ha1':
        rows = ha1(sys.argv[2:])
        print_ha1(rows)
        json.dump(rows, open(f'{RES}/tab_ha1_' + '_'.join(sys.argv[2:]) + '.json', 'w'), indent=1)
    if w == 'pg':
        pg(sys.argv[2:])


def acc(names):
    for name in names:
        out = load(name)
        th, L1 = calib(out, 1, lambda r: r['bseq'])            # source b (cell 1), noise-free row(s): first noise-free row
        print(f'{name}: theta1 {math.degrees(th):.2f} deg, L1 {L1:.4f}')
        print('| latch depth (x onset) | write loss | L -> gate loss | noise | b pattern | rows | wrong a_j vs ideal (of n) | wrong transitions a_{j+1} = a_j XOR b_j (of n) | wrong CARRY at C1 (of n) | wrong SUM at S1 (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |')
        print('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        grp = {}
        for r in out['runs']:
            pat = 'hold' if all(x == -1 for x in r['bseq']) else 'toggle'
            grp.setdefault((r['pL'], r['lossW'], r['lossL'], r['noiseA'], pat), []).append(r)
        ZLs = {}
        for (pL, lW, lL, nA, pat), rs in grp.items():
            if nA == 0:
                for r in rs:
                    ZLs.setdefault((pL, lW, lL), []).append(np.mean(np.abs(Zr(r)[0])))
        for (pL, lW, lL, nA, pat), rs in grp.items():
            ZL = np.mean(ZLs.get((pL, lW, lL), [np.nan]))
            n = wi = nt = wt = wc = ws = 0; um = 0.0; umc = None; lmin, lmax = 9.0, 0.0; per = []
            for r in rs:
                Z = Zr(r); lvL = (Z[0] * np.exp(-1j * th)).real / ZL; lv = levels(r, th, L1)
                b = np.array(r['bseq']); m = len(b)
                ideal = np.zeros(m, dtype=int); ideal[0] = r['a0']
                for j in range(m - 1):
                    ideal[j + 1] = ideal[j] if b[j] < 0 else -ideal[j]
                n += m; wi += nwrong(lvL, ideal)
                aread = np.sign(lvL)
                expn = np.where(b[:-1] < 0, aread[:-1], -aread[:-1])
                nt += m - 1; wt += nwrong(lvL[1:], expn)
                andx = np.where((aread > 0) & (b > 0), 1, -1); xorx = np.where(aread != b, 1, -1)
                wc += nwrong(lv[8], andx); ws += nwrong(lv[9], xorx)
                lmin = min(lmin, float(np.min(np.abs(lvL)))); lmax = max(lmax, float(np.max(np.abs(lvL))))
                u = np.array(r['umax'])
                if u.max() > um:
                    um = float(u.max()); umc = int(u.argmax())
                per.append(''.join('+' if x > 0 else '-' for x in lvL))
            print(f"| {pL / 0.1481:.2f} ({pL:.4f}) | {lW:g} dB | {lL + 3:g} dB | {noise_label(nA)} | {pat} | {len(rs)} | {wi} of {n} | {wt} of {nt} | {wc} of {n} | {ws} of {n} | {lmin:.2f} / {lmax:.2f} | {um:.4f} ({umc}) | {100 * (1 - um / UC):.1f} % | COMPUTED, ha_engine MC{out['N']} |")
            print('   read a_j per row:', ' '.join(per[:4]), ' ideal of row 0:', ''.join('+' if x > 0 else '-' for x in
                  (lambda r: [r['a0']] + [0] * 0)(rs[0])), '... b:', ''.join('+' if x > 0 else '-' for x in rs[0]['bseq']))


if __name__ == '__main__' and sys.argv[1] == 'acc':
    acc(sys.argv[2:])


def acc2(names, show=True):
    """accumulator with write enable: one update every `every` slots; L read at the update slots; a_{k+1} = a_k XOR b_{every k}."""
    res = []
    for name in names:
        out = load(name)
        th, L1 = calib(out, 1, lambda r: r['bseq'])
        if show:
            print(f'{name}: theta1 {math.degrees(th):.2f} deg, L1 {L1:.4f}')
            print('| latch depth (x onset) | pump during write (x hold depth) | write loss | noise | b pattern | rows | wrong a_k vs ideal (of n) | wrong updates a_{k+1} = a_k XOR b_k (of n) | wrong CARRY at C1 / SUM at S1, update slots (of n) | latch level min / max (ZL) | largest abs(u) (cell) | margin | mark |')
            print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        grp = {}
        for r in out['runs']:
            ev = r.get('every', 1); bu = r['bseq'][::ev]
            pat = 'hold' if all(x == -1 for x in bu) else 'toggle'
            grp.setdefault((r['pL'], r.get('ratio', 1.0), r['lossW'], r['noiseA'], pat), []).append(r)
        ZLs = {}
        for k, rs in grp.items():
            if k[3] == 0:
                for r in rs:
                    ZLs.setdefault(k[:3], []).append(np.mean(np.abs(Zr(r)[0])))
        for (pL, ratio, lW, nA, pat), rs in grp.items():
            ZL = np.mean(ZLs.get((pL, ratio, lW), [np.nan]))
            n = wi = nt = wt = wc = ws = 0; um = 0.0; umc = None; lmin, lmax = 9.0, 0.0; per = []; idl = []
            for r in rs:
                ev = r.get('every', 1)
                Z = Zr(r); lvL = ((Z[0] * np.exp(-1j * th)).real / ZL)[::ev]; lv = levels(r, th, L1)[:, ::ev]
                b = np.array(r['bseq'])[::ev]; m = len(b)
                ideal = [r['a0']]
                for j in range(m - 1):
                    ideal.append(ideal[-1] if b[j] < 0 else -ideal[-1])
                n += m; wi += nwrong(lvL, ideal)
                aread = np.sign(lvL); expn = np.where(b[:-1] < 0, aread[:-1], -aread[:-1])
                nt += m - 1; wt += nwrong(lvL[1:], expn)
                andx = np.where((aread > 0) & (b > 0), 1, -1); xorx = np.where(aread != b, 1, -1)
                wc += nwrong(lv[8], andx); ws += nwrong(lv[9], xorx)
                lmin = min(lmin, float(np.min(np.abs(lvL)))); lmax = max(lmax, float(np.max(np.abs(lvL))))
                u = np.array(r['umax'])
                if u.max() > um:
                    um = float(u.max()); umc = int(u.argmax())
                per.append(''.join('+' if x > 0 else '-' for x in lvL)); idl.append(''.join('+' if x > 0 else '-' for x in ideal))
            row = dict(job=name, pL=pL, ratio=ratio, lossW=lW, noise=noise_label(nA), pat=pat, rows=len(rs), wi=wi, n=n, wt=wt, nt=nt, wc=wc, ws=ws, lmin=lmin, lmax=lmax,
                       umax=um, umc=umc, margin=100 * (1 - um / UC), reads=per, ideal=idl)
            res.append(row)
            if show:
                print(f"| {pL / 0.1481:.2f} ({pL:.4f}) | {ratio:g} | {lW:g} dB | {noise_label(nA)} | {pat} | {len(rs)} | {wi} of {n} | {wt} of {nt} | {wc} / {ws} of {n} | {lmin:.2f} / {lmax:.2f} | {um:.4f} ({umc}) | {100 * (1 - um / UC):.1f} % | COMPUTED, ha_engine MC{out['N']} |")
                for a_, b_ in list(zip(per, idl))[:2]:
                    print(f'   read {a_}  ideal {b_}')
    return res


if __name__ == '__main__' and sys.argv[1] == 'acc2':
    acc2(sys.argv[2:])
