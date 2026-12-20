# analysis of a half-adder burst run (g_burst.py on a g_mkha.py job), read rule of NOTES.md.  usage: g_haan.py res.json SUM|CARRY [roff] [out.json]
import sys, json, math
import numpy as np
d = json.load(open(sys.argv[1])); kind = sys.argv[2]
roff = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
outp = sys.argv[4] if len(sys.argv) > 4 else None
job = d['job']; rows = job['rows']; bits = job['bits_ab']; C = job['C']; nsl = job['nslots']
oc = 2 if kind == 'SUM' else C - 1
truth = np.array([(a ^ b) if kind == 'SUM' else (a & b) for a, b in bits])
scan = d['roff_scan']; k = scan.index(roff)
Zs = np.array(d['Zs_re']) + 1j * np.array(d['Zs_im'])          # (nscan, B, C, nsl)
aZ = np.abs(Zs[k])                                             # (B, C, nsl)
um = np.array(d['umax'])
tags = [r['tag'] for r in rows]
res = dict(kind=kind, roff=roff, file=sys.argv[1])
print(f'{kind} roff {roff}  slots {nsl}  truth {truth.tolist()}')
for drv in ('A1', 'A2'):
    i = tags.index(f'nf_{drv}'); A = rows[i]['A']
    on = aZ[i, oc][truth == 1]; off = aZ[i, oc][truth == 0]
    thr = math.sqrt(on.min() * off.max()) if off.max() > 0 else on.min() / 2
    ratio = on.min() / off.max() if off.max() > 0 else float('inf')
    print(f' drive {drv} A={A}: noise-free output |Z| per slot: {np.round(aZ[i, oc], 5).tolist()}')
    print(f'   weakest on {on.min():.5f} strongest off {off.max():.5f} ratio {ratio:.3f} ({20*math.log10(ratio):.1f} dB) threshold {thr:.5f}; umax {um[i].max():.4f}')
    print(f'   all cells, noise-free |Z|/A: ' + ' | '.join(str(np.round(aZ[i, c] / A, 2).tolist()) for c in range(C)))
    r = dict(A=A, nf=aZ[i, oc].tolist(), on_min=on.min(), off_max=off.max(), ratio=ratio, thr=thr, umax=float(um[i].max()),
             cells_nf=aZ[i].tolist())
    for lvl, nm in ((0.0038, 'n1'), (0.0076, 'n2')):
        idx = [j for j, t in enumerate(tags) if t.startswith(f'{nm}_{drv}_')]
        if not idx:
            continue
        wrong = 0; dev = {0: [], 1: []}; vals = []
        for j in idx:
            v = aZ[j, oc]; rd = (v > thr).astype(int)
            wrong += int((rd != truth).sum())
            for s in range(nsl):
                dev[truth[s]].append(v[s] - aZ[i, oc][s]); vals.append((v[s], truth[s]))
        sp = {t: float(np.sqrt(np.mean(np.square(dev[t])))) for t in (0, 1)}
        dist = min(((v - thr) * (1 if t else -1)) / sp[t] for v, t in vals)
        n = len(idx) * nsl
        print(f'   noise {lvl}: {len(idx)} rows x {nsl} slots = {n}: wrong {wrong} of {n}; spread on {sp[1]:.5f} off {sp[0]:.5f}; smallest distance {dist:.2f} spreads; umax {um[idx].max():.4f}')
        r[nm] = dict(level=lvl, rows=len(idx), slots=n, wrong=wrong, spread_on=sp[1], spread_off=sp[0], min_dist=dist, umax=float(um[idx].max()))
    res[drv] = r
i = tags.index('noclock')
print(f' no clock: output |Z| per slot {np.round(aZ[i, oc], 6).tolist()} (largest {aZ[i, oc].max():.2e}); all cells max {aZ[i].max():.2e}; umax {um[i].max():.4f}')
res['noclock_max'] = float(aZ[i].max())
# read-offset scan, noise-free A1 ratio
for kk, ro in enumerate(scan):
    a = np.abs(Zs[kk])[tags.index('nf_A1'), oc]
    on = a[truth == 1]; off = a[truth == 0]
    print(f'   roff {ro:+5.1f}: A1 noise-free worst ratio {on.min() / max(off.max(), 1e-30):.3f}')
if outp:
    json.dump(res, open(outp, 'w'), default=float)
