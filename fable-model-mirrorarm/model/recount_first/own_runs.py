# Noise-free pairs of the four mirrored sets at their chosen clocks with my own program (own_cell.py), for MC1 and MC2 also with other contacts and the other form.
# usage: own_runs.py M|MC cells steps_per_half_period out.npz
import sys, numpy as np
import own_cell as O
geo, N, npp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rows = []
if geo == 'M':
    for c, a in (('c50', 0.100), ('c220', 0.140)):
        rows += [dict(design='M0', contact=c, form='V', clock=a, bits=b) for b in (O.A_BITS, O.B_BITS)]
else:
    var = (('c250', 'V'), ('c250', 'P'), ('none', 'V'), ('c50', 'V'), ('c220', 'V')) if N < 300 else (('c250', 'V'),)
    for d, a in (('MC1', 0.155), ('MC2', 0.150)):
        for c, f in var:
            rows += [dict(design=d, contact=c, form=f, clock=a, bits=b) for b in (O.A_BITS, O.B_BITS)]
r = O.run(geo, rows, N, npp)
np.savez(out, Z=r['Z'], ZR=r['ZR'], ZL=r['ZL'], Y=r['Y'], umax=r['umax'], hmin=r['hmin'], label=np.array(['%s %s %s %.3f %s' % (x['design'], x['contact'], x['form'], x['clock'], 'A' if x['bits'] == O.A_BITS else 'B') for x in rows]))
print(geo, N, npp, 'rows', len(rows), 'seconds %.0f' % r['seconds'], 'umax', np.round(r['umax'], 4), 'hmin', np.round(r['hmin'], 3))
