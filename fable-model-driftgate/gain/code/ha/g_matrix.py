# builds matrix.json and MATRIX.md from the runs (Q1-Q4, Q6-Q8; Q5 from runs\q5 if present). usage: g_matrix.py
import json, math, os, glob
import numpy as np
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VF = 0.429
SQK = {'GI': 1.0, 'G0': math.sqrt(0.240009), 'G1': math.sqrt(0.361032)}
recs = []; md = ['# MATRIX (gain role, first code)', '',
                 'All numbers in-model, first code (MacCormack, N = 200 for GI, N = 99 for G0 and G1, 750 steps per half carrier period), '
                 'unless marked. Units of BRIEF3 4.2. Files: runs\\gr*.json (Q1, Q2), runs\\q3\\*.json (Q3, Q4, Q6-Q8), runs\\q5\\*.json (Q5).', '']


def Zc(z):
    return complex(z[0], z[1])


TH = {}
md += ['## Q1 threshold', '', '| cell | visc | J_th | bracket J | M_th = J_th/sqrt(K_S) | bracket M | drift 0.7 J_th / v_F | (sqrt(K_S) - 0.7 J_th) / v_F |', '|---|---|---|---|---|---|---|---|']
Q2 = {}
for cell, N in (('GI', 200), ('G0', 99), ('G1', 99)):
    rows = []
    for f in (f'{R}\\runs\\gr{cell}.json', f'{R}\\runs\\gr{cell}b.json'):
        d = json.load(open(f))
        rows += [(bool(r['visc']), r['J'], a, fr) for r, a, fr in zip(d['rows'], d['rate'], d['fr'])]
    for visc in (True, False):
        rr = sorted([(J, a, fr) for v, J, a, fr in rows if v == visc])
        J = np.array([x[0] for x in rr]); a = np.array([x[1] for x in rr])
        i = np.nonzero((a[:-1] < 0) & (a[1:] >= 0))[0][0]
        Jth = J[i] - a[i] * (J[i + 1] - J[i]) / (a[i + 1] - a[i])
        TH[(cell, visc)] = Jth
        s = SQK[cell]
        rec = dict(cell=cell, visc=visc, q='Q1', case='threshold', J_th=Jth, J_lo=J[i], J_hi=J[i + 1], M_th=Jth / s, M_lo=J[i] / s, M_hi=J[i + 1] / s,
                   drift07_over_vF=0.7 * Jth / VF, slowest07_over_vF=(s - 0.7 * Jth) / VF, rate_lo=a[i], rate_hi=a[i + 1])
        recs.append(rec)
        md.append(f'| {cell} | {"yes" if visc else "no"} | {Jth:.5f} | {J[i]:.5f} .. {J[i+1]:.5f} | {Jth/s:.5f} | {J[i]/s:.5f} .. {J[i+1]/s:.5f} | {0.7*Jth/VF:.4f} | {(s-0.7*Jth)/VF:.4f} |')
        for jf in (0.0, 0.5, 0.7, 0.9):
            k = int(np.argmin(np.abs(J - jf * Jth)))
            Q2[(cell, visc, jf)] = (J[k], a[k], rr[k][2])
md += ['', 'Main-cell rule (BRIEF3 4.3): G0 viscous at 0.7 J_th has its slowest wave below v_F (ratio < 1 above) -> G1 is the main cell. (Inviscid G0 would pass.)', '']
md += ['## Q2 decay (-) or growth (+) rate of a free disturbance, per time unit (fit over t = 40..80 of a seeded run), and its frequency', '',
       '| cell | visc | J/J_th | J | rate | f/f0 |', '|---|---|---|---|---|---|']
for (cell, visc, jf), (J, a, fr) in Q2.items():
    recs.append(dict(cell=cell, visc=visc, q='Q2', case=f'{jf} J_th', J=J, rate=a, f_over_f0=fr))
    md.append(f'| {cell} | {"yes" if visc else "no"} | {jf} | {J:.5f} | {a:+.5f} | {fr:.4f} |')
md.append('')
A1 = {}
for cell in ('GI', 'G0', 'G1'):
    f = f'{R}\\runs\\q3\\{cell}.json'
    if not os.path.exists(f):
        continue
    d = json.load(open(f)); rows = d['job']['rows']
    Z = [Zc(z) for z in d['Z']]; Zm = [Zc(z) for z in d['Zm']]; um = d['umax']; la = d['landau']
    def G(r, z):
        a = r['A'] if r['A'] else max(abs(v) for v in r['gs'])
        return abs(z) / a, math.degrees(math.atan2(z.imag, z.real))
    md += [f'## {cell}', '']
    # Q3
    md += ['### Q3 small-signal continuous wave (A = 0.002): G = |Z|/A and phase (deg, against the drive)', '',
           '| visc | J/J_th | ' + ' | '.join(f'{fr:.2f}' for fr in (0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10)) + ' | regen. gain at carrier (dB) | settle |', '|' + '---|' * 11]
    q3 = {}
    for r, z, zm, u in zip(rows, Z, Zm, um):
        if r['q'] == 'Q3':
            q3[(r['visc'], r['jf'], r['fr'])] = (z, zm, u, r['J'])
    for visc in (True, False):
        for jf in (0.0, 0.7):
            cells_ = []; sett = 0
            for fr in (0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10):
                z, zm, u, J = q3[(visc, jf, fr)]
                g = abs(z) / 0.002; p = math.degrees(math.atan2(z.imag, z.real))
                sett = max(sett, abs(z - zm) / abs(z))
                cells_.append(f'{g:.3f} / {p:+.1f}')
                recs.append(dict(cell=cell, visc=visc, q='Q3', case=f'J={jf} J_th, f={fr} f0', J=J, f_over_f0=fr, G=g, phase_deg=p, umax=u, settle=abs(z - zm) / abs(z)))
            gr = 20 * math.log10(abs(q3[(visc, 0.7, 1.0)][0]) / abs(q3[(visc, 0.0, 1.0)][0]))
            pk = max((abs(q3[(visc, jf, fr)][0]), fr) for fr in (0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10))
            recs.append(dict(cell=cell, visc=visc, q='Q3', case=f'regen J={jf} J_th', regen_dB=gr if jf == 0.7 else 0.0, peak_f_over_f0=pk[1]))
            md.append(f'| {"yes" if visc else "no"} | {jf} | ' + ' | '.join(cells_) + f' | {gr if jf == 0.7 else 0.0:+.2f} | {sett:.1e} |')
    # half-power width of the 0.7 J_th curve (viscous) from the 7 points, quadratic in |Z|^2 near the peak
    md.append('')
    # Q4
    Gss = abs(q3[(True, 0.7, 1.0)][0]) / 0.002
    q4 = [(r['A'], abs(z) / r['A'], math.degrees(math.atan2(z.imag, z.real)), u, abs(z - zm) / abs(z)) for r, z, zm, u in zip(rows, Z, Zm, um) if r['q'] == 'Q4']
    q4 = [(0.002, Gss, math.degrees(math.atan2(q3[(True, 0.7, 1.0)][0].imag, q3[(True, 0.7, 1.0)][0].real)), q3[(True, 0.7, 1.0)][2], 0.0)] + sorted(q4)
    md += ['### Q4 compression at 0.7 J_th (viscous, carrier)', '', '| A | G | G - G_ss (dB) | phase | umax | margin 1 - umax/0.429 | settle |', '|---|---|---|---|---|---|---|']
    for A, g, p, u, s in q4:
        md.append(f'| {A} | {g:.3f} | {20*math.log10(g/Gss):+.2f} | {p:+.1f} | {u:.4f} | {1-u/0.429:+.3f} | {s:.1e} |')
        recs.append(dict(cell=cell, visc=True, q='Q4', case=f'A={A}', A=A, G=g, dG_dB=20 * math.log10(g / Gss), phase_deg=p, umax=u, margin=1 - u / 0.429, settle=s))
    dB = np.array([20 * math.log10(g / Gss) for A, g, *_ in q4]); lA = np.log([x[0] for x in q4])
    k = np.nonzero(dB <= -1.0)[0]
    a1 = None
    if len(k):
        k = k[0]; a1 = float(np.exp(lA[k - 1] + (-1.0 - dB[k - 1]) * (lA[k] - lA[k - 1]) / (dB[k] - dB[k - 1])))
    A1[cell] = a1
    recs.append(dict(cell=cell, visc=True, q='Q4', case='A1', A1=a1))
    md += ['', f'A1 (1 dB below the small-signal G, log-linear interpolation): **{a1:.4g}**' if a1 else 'A1: not reached in the scanned range', '']
    # Q6
    q6 = [(r, z, zm, u, l) for r, z, zm, u, l in zip(rows, Z, Zm, um, la) if r['q'] == 'Q6']
    if q6:
        z0 = q3[(True, 0.7, 1.0)][0]
        md += ['### Q6 static S-gate shift at the fixed current 0.7 J_th (viscous, small signal, carrier)', '',
               '| case | G (dB vs unshifted) | phase shift (deg) | umax | slowest wave against drift | settle |', '|---|---|---|---|---|---|']
        for r, z, zm, u, l in q6:
            gdb = 20 * math.log10(abs(z) / abs(z0)); dp = math.degrees(np.angle(z / z0)); s = abs(z - zm) / abs(z)
            md.append(f'| {r["case"]} | {gdb:+.2f} | {dp:+.1f} | {u:.4f} | {l:.4f} | {s:.1e}{" NOT SETTLED (past threshold?)" if s > 1e-2 else ""} |')
            recs.append(dict(cell=cell, visc=True, q='Q6', case=r['case'], sig=r['sig'], G_dB=gdb, dphase_deg=dp, umax=u, landau=l, settle=s))
        md.append('')
    q78 = [(r, z, zm) for r, z, zm in zip(rows, Z, Zm) if r['q'] in ('Q7', 'Q8')]
    if q78:
        zc = {jf: q3[(True, jf, 1.0)][0] for jf in (0.0, 0.7)}
        md += ['### Q7 / Q8 a swing of 0.002 at the carrier on one S gate / on the top gate (viscous): drain phasor per unit swing', '',
               '| q | case | J/J_th | abs Z / swing | phase (deg) | ratio to the clamp drive of Q3 (size; phase difference) |', '|---|---|---|---|---|---|']
        for r, z, zm in q78:
            g = abs(z) / 0.002; p = math.degrees(math.atan2(z.imag, z.real))
            rr = abs(z) / abs(zc[r['jf']]); dp = math.degrees(np.angle(z / zc[r['jf']]))
            md.append(f'| {r["q"]} | {r["case"]} | {r["jf"]} | {g:.4f} | {p:+.1f} | {rr:.4f}; {dp:+.1f} |')
            recs.append(dict(cell=cell, visc=True, q=r['q'], case=f'{r["case"]} J={r["jf"]} J_th', J=r['J'], G_per_swing=g, phase_deg=p, ratio_to_clamp=rr, dphase_to_clamp_deg=dp,
                             settle=abs(z - zm) / abs(z)))
        md.append('')
# Q5
for f in sorted(glob.glob(f'{R}\\runs\\q5\\*.json')):
    if f.endswith('.job.json'):
        continue
    d = json.load(open(f)); cell = d['job']['cell']; r0 = d['job']['rows'][0]
    aZ = np.array(d['absZ'])[0, 0]; A = r0['A']
    md += [f'### Q5 bursts, {cell}, 0.7 J_th viscous, A = A1 = {A:.4g}, bits {r0["bits"]}', '',
           '| slot | bit | abs Z | abs Z / A |', '|---|---|---|---|']
    for j, (b, z) in enumerate(zip(r0['bits'], aZ)):
        md.append(f'| {j} | {b} | {z:.5f} | {z/A:.3f} |')
    md += [f'', f'largest fluid speed {np.array(d["umax"]).max():.4f} (margin {1-np.array(d["umax"]).max()/0.429:+.3f})', '']
    recs.append(dict(cell=cell, visc=True, q='Q5', case='bits 100110', A=A, absZ=aZ.tolist(), umax=float(np.array(d['umax']).max())))
json.dump(recs, open(f'{R}\\matrix.json', 'w'), indent=0, default=float)
open(f'{R}\\MATRIX.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
print('A1', A1)

