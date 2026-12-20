# continuous-wave job: usage g_cw.py job.json out.json
# job: {cell, N, npp, Tset, Tdrv, rows: [{J, visc, sig, A, fr, phi, gs, tag...}]}
import os, sys, json, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g_lib as L
job = json.load(open(sys.argv[1])); out = sys.argv[2]
t0 = time.time()
r = L.cw(job['cell'], job['N'], job['npp'], job['rows'], Tset=job.get('Tset', 150.0), Tdrv=job.get('Tdrv', 250.0))
res = dict(job=job, Z=r['Z'], Zm=r['Zm'], umax=r['umax'], landau=r['landau'], Zfree=r['Zfree'], dead=r['dead'], seconds=time.time() - t0)
json.dump(L.jsonable(res), open(out, 'w'))
for rw, z, zm, u in zip(job['rows'], r['Z'], r['Zm'], r['umax']):
    a = rw.get('A', 0.002) or max(abs(v) for v in rw.get('gs', [1]))
    print({k: v for k, v in rw.items()}, f'|Z|/A {abs(z)/a:.4f} arg {np.degrees(np.angle(z)):+.2f} settle {abs(z-zm)/max(abs(z),1e-30):.1e} umax {u:.4f}', flush=True)
print('seconds', time.time() - t0)
