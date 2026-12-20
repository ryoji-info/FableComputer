# threshold from growth scans: usage g_q1an.py file1.json [file2.json ...]  (rows of one cell; grouped by visc)
# J_th by linear interpolation of the rate between the two scanned currents that bracket the zero crossing.
import sys, json, math
import numpy as np
SU = 2.3312   # speed unit / 1e6 m/s ; Fermi velocity = 0.429 units
rows = []
for f in sys.argv[1:]:
    d = json.load(open(f))
    for r, a, fr in zip(d['rows'], d['rate'], d['fr']):
        rows.append((d['cell'], d['N'], bool(r['visc']), r['J'], a, fr))
out = {}
for key in sorted(set((c, N, v) for c, N, v, *_ in rows)):
    rr = sorted([(J, a, fr) for c, N, v, J, a, fr in rows if (c, N, v) == key])
    J = np.array([x[0] for x in rr]); a = np.array([x[1] for x in rr])
    k = np.nonzero((a[:-1] < 0) & (a[1:] >= 0))[0]
    if len(k):
        i = k[0]; Jth = J[i] - a[i] * (J[i + 1] - J[i]) / (a[i + 1] - a[i]); br = (J[i], J[i + 1])
    else:
        Jth = None; br = None
    out[str(key)] = dict(J=J.tolist(), rate=a.tolist(), fr=[x[2] for x in rr], Jth=Jth, bracket=br)
    print(key, 'J_th', Jth, 'bracket', br)
    for x in rr:
        print('   J %.5f rate %+.6f f/f0 %.4f' % x)
print(json.dumps(out))
