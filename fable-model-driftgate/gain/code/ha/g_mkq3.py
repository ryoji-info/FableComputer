# job maker for the matrix Q3, Q4, Q6, Q7, Q8 (continuous wave). usage: g_mkq3.py out.json cell N npp Jth_visc Jth_inv [sgates 0/1]
import sys, json
out, cell, N, npp, Jv, Ji = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
sg = len(sys.argv) > 7 and sys.argv[7] == '1'
FR = [0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10]
rows = []
for visc, Jt in ((True, Jv), (False, Ji)):
    for jf in (0.0, 0.7):
        for fr in FR:
            rows.append(dict(q='Q3', J=jf * Jt, jf=jf, visc=visc, A=0.002, fr=fr))
for A in (0.003, 0.004, 0.005, 0.006, 0.007, 0.008, 0.01, 0.012, 0.015, 0.0197, 0.025, 0.03, 0.05):
    rows.append(dict(q='Q4', J=0.7 * Jv, jf=0.7, visc=True, A=A, fr=1.0))
if sg:
    for s in (-0.2, -0.1, -0.05, 0.05, 0.1, 0.2):
        rows.append(dict(q='Q6', case=f'both {s:+.2f}', J=0.7 * Jv, jf=0.7, visc=True, A=0.002, sig=[s, s]))
    for s in (-0.1, 0.1):
        rows.append(dict(q='Q6', case=f'source {s:+.2f}', J=0.7 * Jv, jf=0.7, visc=True, A=0.002, sig=[s, 0.0]))
        rows.append(dict(q='Q6', case=f'drain {s:+.2f}', J=0.7 * Jv, jf=0.7, visc=True, A=0.002, sig=[0.0, s]))
    for jf in (0.0, 0.7):
        rows.append(dict(q='Q7', case='source S gate', J=jf * Jv, jf=jf, visc=True, A=0.0, gs=[0.002, 0.0, 0.0]))
        rows.append(dict(q='Q7', case='drain S gate', J=jf * Jv, jf=jf, visc=True, A=0.0, gs=[0.0, 0.002, 0.0]))
        rows.append(dict(q='Q8', case='top gate', J=jf * Jv, jf=jf, visc=True, A=0.0, gs=[0.0, 0.0, 0.002]))
json.dump(dict(cell=cell, N=N, npp=npp, Tset=100.0, Tdrv=300.0, rows=rows), open(out, 'w'), indent=0)
print(len(rows), 'rows')
