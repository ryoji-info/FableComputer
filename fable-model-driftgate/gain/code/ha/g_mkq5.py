# job maker Q5: usage g_mkq5.py out.json cell N npp J A1
import sys, json
out, cell, N, npp, J, A = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
rows = [dict(J=J, visc=True, A=A, bits=[1, 0, 0, 1, 1, 0], tag='Q5')]
json.dump(dict(cell=cell, N=N, npp=npp, Tset=100.0, nslots=6, rows=rows), open(out, 'w'))
