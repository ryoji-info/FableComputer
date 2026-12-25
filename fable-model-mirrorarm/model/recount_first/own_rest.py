# Thermal noise at rest with my own linear program, 1,000 samples per carrier period (own_cell.py's table used 200: too few for 396 and 460 cells, short waves fold onto the carrier)
import os; import json
import own_cell as O
res = {}
print('W = 1 um, per quadrature: arm output, right end alone, even part of the two ends')
for g, d, c in (('M', 'M0', 'c50'), ('M', 'M0', 'c220'), ('MC', 'MC1', 'c250'), ('MC', 'MC2', 'c250')):
    for b in (0, 1):
        for N in ((198, 396) if g == 'M' else (230, 460)):
            r = O.rest_noise(g, d, b, c, N, dense=1000); res['%s %s bit%d %d' % (d, c, b, N)] = [float(x) for x in r]
            print('%-4s %-5s bit %d  %3d cells: %.6f %.6f %.6f' % ((d, c, b, N) + tuple(r)), flush=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'own_rest_noise.json'), 'w'), indent=1)
