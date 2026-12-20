# job maker for the S-gate maps (C3a, C3d). usage: g_mkmap.py out.json cell N npp J A step smax [Tset Tdrv]
import sys, json
import numpy as np
out, cell, N, npp, J, A, step, smax = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])
Tset = float(sys.argv[9]) if len(sys.argv) > 9 else 100.0
Tdrv = float(sys.argv[10]) if len(sys.argv) > 10 else 300.0
n = int(round(smax / step))
sv = [round(k * step, 6) for k in range(-n, n + 1)]
rows = [dict(J=J, visc=True, A=A, fr=1.0, sig=[s1, s2]) for s1 in sv for s2 in sv]
json.dump(dict(cell=cell, N=N, npp=npp, Tset=Tset, Tdrv=Tdrv, sv=sv, rows=rows), open(out, 'w'))
print(len(rows), 'rows')
