import json, os
import numpy as np
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
A_BITS = [0,0,0,0,1,0,1,0,0,1,0,1,1,1,1,1,0]
B_BITS = [0,0,1,0,0,0,1,1,1,0,1,1,0,0,1,1,0]
d = json.load(open(os.path.join(BASE, 'phase', 'r2', 'runs', 'arm_tune.json'), encoding='utf-8'))
print('second code: um_slot by bit of the slot (mean / max over slots 1..16), noise-free and thermal rows')
for pt in ['G02', 'G04', 'G05', 'G06', 'G08', 'G09', 'G10']:
    for kind in ['nf', 'th']:
        u0 = []; u1 = []; ut = []
        for r in d['rows']:
            if r['point'] != pt or r['kind'] != kind: continue
            um = np.array(r['um_slot']); bits = np.array(r['bits'])
            prev = np.concatenate([[bits[0]], bits[:-1]])
            for k in range(1, 17):
                (u1 if bits[k] == 1 else u0).append(um[k])
        print(f"  {pt} {kind}: bit0 slots mean {np.mean(u0):.3f} max {np.max(u0):.3f} | bit1 slots mean {np.mean(u1):.3f} max {np.max(u1):.3f}")
# noise-free rows in detail for G06
for r in d['rows']:
    if r['point'] == 'G06' and r['kind'] == 'nf':
        print('second G06 nf arm', r['arm'], 'bits', r['bits'])
        print('   um_slot', [round(x, 3) for x in r['um_slot']], 'umax', round(r['umax'], 3))
for r in d['rows']:
    if r['point'] == 'G02' and r['kind'] == 'nf':
        print('second G02 nf arm', r['arm'], 'um_slot', [round(x, 3) for x in r['um_slot']], 'umax', round(r['umax'], 3))
print()
print('first code: umax per row')
for f in ['gridA.json', 'gridB.json', 'gridC.json']:
    g = json.load(open(os.path.join(BASE, 'gain', 'r2', 'runs', 'grid', f), encoding='utf-8'))
    for i, r in enumerate(g['job']['rows']):
        t = r['tag']
        if t.endswith('_nf'):
            print(f"  {t:12s} umax {g['umax'][i]:.3f}  slow0 {g['slow0'][i]:.3f} slow1 {g['slow1'][i]:.3f}")
    for pt in ['G02', 'G06']:
        um = [g['umax'][i] for i, r in enumerate(g['job']['rows']) if r['tag'].startswith(pt) and 'n0.0038' in r['tag']]
        if um: print(f"  {pt} thermal rows umax: min {min(um):.3f} max {max(um):.3f}")
print('first code result keys', [k for k in g.keys() if k not in ('job', 'Zre', 'Zim')])
