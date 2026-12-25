# Step 4, second part, continued: slot 2 of arm A of the noise-free pair has the same history as the held states of bit 0 (rest, then slots 0, 1, 2 with bit 0).
# So its phasor must be equal to the held state of the right contact and form to rounding, also in M50, where the arm remembers earlier slots.
import os; import json
import numpy as np
import my_reader as R
import recount_main as M
H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'held2_first.json'), encoding='utf-8'))['rows']
assert list(R.A_BITS[:3]) == [0, 0, 0]
print('largest |rows - held state| over the read ends 38.864 and 42.864, slot 2 of arm A, read of part A; in brackets: over the size of the held state')
for s in ('QB0', 'QB150', 'QV150', 'M50', 'M220'):
    F = M.Rows('tune_' + s)
    for c in F.clocks('tune'):
        ia, ib = F.pick('tune', c, 0.0); z = F.z[ia[0]][:, 1]              # counted slot number 2 = index 1
        r = {}
        for h in H:
            if abs(h['clock'] - c) < 1e-9 and h['bit'] == 0:
                w = np.array([complex(*v) for v in h['Z']])
                k = '%s %s %s' % (h['geometry'], h['contact'] if h['geometry'] == 'mirror' else 'R%s' % h['R_ohm_um'], h['form'])
                r[k] = (np.abs(z - w)[:2].max(), np.abs(z - w)[:2].max() / np.abs(w[:2]).max())
        o = sorted(r, key=lambda k: r[k][0])
        print('%-6s %.3f  %s' % (s, c, ';  '.join('%s %.1e (%.1e)' % ((k,) + r[k]) for k in o)))
