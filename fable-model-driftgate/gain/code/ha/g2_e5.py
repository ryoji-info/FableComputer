# Round 2, E5: unequal arms. make: g2_e5.py make out.job.json f gates s0 s1 A off1,off2,...   an: g2_e5.py an res.json i_tr
# Arm A = G1; arm B = G1L101 (every stretch x 1.01) with an offset added to both levels of its source-side S gate. Noise-free rows only.
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g2_mk as M, g2_an as A


def make(out, f, ga, s0, s1, Ac, offs):
    rA = M.rows_for('E5', f, ga, s0, s1, Ac, 0, 0)
    rows = [rA[0]]                                                      # arm A nf, G1
    ref = dict(rA[1]); ref['tag'] = 'ref_B_nf'; rows.append(ref)        # arm B nf, G1 (equal arms)
    for o in offs:
        rb = M.rows_for('x', f, ga, s0, s1, Ac, 0, 0, cellB='G1L101', offB=o)[1]
        rb['tag'] = f'o{o:+.4f}_B_nf'; rows.append(rb)
    json.dump(dict(cell='G1', N=99, npp=400, Tset=150.0, nslots=17, feed='top', rows=rows), open(out, 'w')); print(out, len(rows))


def an(fn, i):
    rows = A.load([fn]); by = {r['tag']: r for r in rows}
    ZA = by['E5_A_nf']['Z'][i]
    a = A.BITS_A[A.K]; b = A.BITS_B[A.K]; eq = a == b
    ax0 = A.axes(ZA, by['ref_B_nf']['Z'][i])
    out = []
    for t, r in by.items():
        if t == 'E5_A_nf':
            continue
        ZB = r['Z'][i]
        ZD = (ZA - ZB)[A.K]
        ax = A.axes(ZA, ZB)
        vS0, vC0 = A.vals(ax0, ZA, ZB)
        out.append(dict(tag=t, off=0.0 if t.startswith('ref') else float(t[1:8]), resid_eq_max=float(np.abs(ZD[eq]).max()),
                        resid_eq_mean=float(np.abs(ZD[eq]).mean()), diff_ne_min=float(np.abs(ZD[~eq]).min()),
                        m_S=ax['m_S'], m_C=ax['m_C'], th_S=ax['th_S'], th_C=ax['th_C'],
                        umax=r['umax'], slow0=r['slow0'], slow1=r['slow1']))
    out.sort(key=lambda d: (d['tag'] != 'ref_B_nf', d['off']))
    for d in out:
        print(f"{d['tag']:14s} off {d['off']:+.4f} ({d['off'] * 272.5:+.2f} mV) resid_eq max {d['resid_eq_max']:.4f} mean {d['resid_eq_mean']:.4f} "
              f"diff_ne min {d['diff_ne_min']:.4f} m_S {d['m_S']:.4f} m_C {d['m_C']:.4f}")
    json.dump(out, open(fn.replace('.json', '_an.json'), 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'make':
        a = sys.argv
        make(a[2], float(a[3]), a[4], float(a[5]), float(a[6]), float(a[7]), [float(x) for x in a[8].split(',')])
    else:
        an(sys.argv[2], int(sys.argv[3]))
