# Round 2: job maker for E2-E6 of the chosen design. usage: g2_post.py <name> <f> <gates> <s0> <s1> <A> <tuning result file> <tuning prefix>
# Writes r2\runs\post\{j1,j2,j3,j4,j5}.job.json:
#  j1: E2 thermal (64 rows/arm, seeds 500000..) + E6 (nf + 1 thermal row/arm, seed 800000, traces slots 3-9)
#  j2: E2 twice thermal (64 rows/arm, seeds 510000..) + E4 slot 1.0 (nf + 8 thermal, seeds 702000..) + E5 (noise-free, arm B = G1L101 with offsets)
#  j3: E4 slot 0.75 (nf + 8 thermal, seeds 701000..);  j4: E4 slot 1.5 (seeds 703000..)
#  j5: E3 (g2_e3.py): nf + 4 tuning (660000..) + 20 thermal (600000..) + 10 twice thermal (600100..) rows of 4 cells
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g2_mk as M, g2_an as A
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
a = sys.argv
name, f, ga, s0, s1, Ac, tfile, tpre = a[1], float(a[2]), a[3], float(a[4]), float(a[5]), float(a[6]), a[7], a[8]
R2 = os.path.join(os.path.dirname(os.path.dirname(D)), 'r2'); out = os.path.join(R2, 'runs', 'post'); os.makedirs(out, exist_ok=True)
tun = A.load([tfile]); t = A.tune(tun, tpre); b = t['best']; i = b['i_tr']; trs = TR[i]
nf, _ = A.split(tun, tpre)
ZA, ZB = nf[0]['Z'][i], nf[1]['Z'][i]
base = dict(cell='G1', N=99, npp=400, Tset=150.0, nslots=17, feed='top')


def save(nm, rows, **kw):
    fn = os.path.join(out, nm + '.job.json')
    if os.path.exists(fn):
        raise SystemExit('exists ' + fn)
    json.dump(dict(base, rows=rows, **kw), open(fn, 'w')); print(nm, len(rows))


r1 = M.rows_for('E2', f, ga, s0, s1, Ac, 64, 500000, noise=0.0038, nf=False)
r6 = M.rows_for('E6', f, ga, s0, s1, Ac, 1, 800000, noise=0.0038, nf=True)
idx = [len(r1) + k for k in range(4)]                   # E6 rows: A_nf, A_n, B_nf, B_n
save('j1', r1 + r6, traces=dict(rows=idx, slots=[3, 9], every=8))
r2 = M.rows_for('E2', f, ga, s0, s1, Ac, 64, 510000, noise=0.0076, nf=False)
r2 += M.rows_for('E4s100', f, ga, s0, s1, Ac, 8, 702000, noise=0.0038, nf=True)
offs = [-0.04, -0.03, -0.02, -0.01, 0.0, 0.01, 0.02, 0.03, 0.04]
e5 = M.rows_for('E5', f, ga, s0, s1, Ac, 0, 0)
ref = dict(e5[1]); ref['tag'] = 'E5ref_B_nf'
r2 += [e5[0], ref]
for o in offs:
    rb = M.rows_for('x', f, ga, s0, s1, Ac, 0, 0, cellB='G1L101', offB=o)[1]; rb['tag'] = f'E5o{o:+.4f}_B_nf'; r2.append(rb)
save('j2', r2)
save('j3', M.rows_for('E4s075', f, ga, s0, s1, Ac, 8, 701000, noise=0.0038, nf=True), fs=0.75)
save('j4', M.rows_for('E4s150', f, ga, s0, s1, Ac, 8, 703000, noise=0.0038, nf=True), fs=1.5)
# E3
ZD = (ZA - ZB)[A.K]; ZP = (ZA + ZB)[A.K]
gD = Ac / np.abs(ZD).max(); gP = Ac / np.abs(ZP).max()
l0, l1 = M.levels(ga, s0, s1)
rows = [dict(tag='E3_nf', noiseA=0.0, seed=0)] + [dict(tag=f'E3_tune_{k}', noiseA=0.0038, seed=660000 + k) for k in range(4)]
rows += [dict(tag=f'E3_n0.0038_{k}', noiseA=0.0038, seed=600000 + k) for k in range(20)]
rows += [dict(tag=f'E3_n0.0076_{k}', noiseA=0.0076, seed=600100 + k) for k in range(10)]
TCs = 1 / 0.247350
e3 = dict(J=f * M.JTH, A=Ac, lv0=l0, lv1=l1, gD=float(gD), gP=float(gP), t_r_arm=trs,
          tr=[trs] + [trs + TCs + o for o in (-8.0, -4.0, 0.0, 4.0, 8.0)], rows=rows, design=name)
fn = os.path.join(out, 'j5.job.json')
json.dump(e3, open(fn, 'w')); print('j5', len(rows), 'gD', gD, 'gP', gP, 'tr', e3['tr'])
json.dump(dict(name=name, f=f, gates=ga, s0=s0, s1=s1, A=Ac, i_tr=i, t_r=trs, axes={k: b[k] for k in ('th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C')},
               tune_F=[b['F_S'], b['F_C']], tfile=tfile, tpre=tpre), open(os.path.join(out, 'design.json'), 'w'), indent=1)
