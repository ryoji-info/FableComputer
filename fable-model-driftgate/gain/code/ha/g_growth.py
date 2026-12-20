# growth/decay rates of a small disturbance vs J (no drive). usage: g_growth.py out.json cell N npp T J1,J2,... [visc list: 1,0]
import os, sys, json, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g_lib as L
out, cell, N, npp, T = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
Js = [float(v) for v in sys.argv[6].split(',')]
vs = [bool(int(v)) for v in (sys.argv[7].split(',') if len(sys.argv) > 7 else ['1', '0'])]
rows = [dict(J=J, visc=v) for v in vs for J in Js]
t0 = time.time()
r = L.growth(cell, N, npp, rows, T=T)
res = dict(cell=cell, N=N, npp=npp, T=T, rows=rows, rate=r['rate'], fr=r['fr'], umax=r['umax'], seconds=time.time() - t0)
json.dump(L.jsonable(res), open(out, 'w'), indent=1)
for rw, a, f in zip(rows, r['rate'], r['fr']):
    print(rw, f'rate {a:+.5f} f/f0 {f:.4f}')
