# Noise-free pairs of the mirrored sets on several grids: the driver's base grid, its finer grids, and my own program on two grids.
# Distance: |Z - Z'| over the 32 counted slots of both arms at the read ends 38.864 and 42.864, over the mean size.
import json, os
import numpy as np
import my_reader as R
import recount_main as M
HERE = os.path.dirname(os.path.abspath(__file__)) + '\\'
sets = {s['name']: s for s in json.load(open(HERE + 'recount_first.json', encoding='utf-8'))['sets']}


def pair(name, clock):
    F = M.Rows(name); ia, ib = F.pick('tune', clock, 0.0)
    assert len(ia) == 1, (name, ia)
    return np.stack([F.z[ia[0]][:2], F.z[ib[0]][:2]]), max(float(F.umax[ia[0]]), float(F.umax[ib[0]])), '%d cells, %d steps' % (F.job['cells'], F.job['steps_per_half_period'])


def dist(a, b):
    d = np.abs(a - b); s = np.abs(b).mean(); return '%.1f %% largest, %.1f %% mean' % (100 * d.max() / s, 100 * d.mean() / s)


for n, own in (('M50', [('own_M_198.npz', 'M0 c50 V')]), ('M220', [('own_M_198.npz', 'M0 c220 V')]), ('MC1', [('own_MC_230.npz', 'MC1 c250 V'), ('own_MC_460.npz', 'MC1 c250 V')]), ('MC2', [('own_MC_230.npz', 'MC2 c250 V'), ('own_MC_460.npz', 'MC2 c250 V')])):
    c = sets[n]['chosen_clock']; base = pair('tune_' + n, c); fine = pair('fine_' + n, c)
    print('%s, clock %.3f' % (n, c))
    for k in ('tune_', 'step_', 'same_', 'fine_'):
        if not os.path.exists(os.path.join(M.ROWS, k + n + '.json')):
            continue
        x = pair(k + n, c); print('   driver %-6s %-22s speed %.4f | against its base grid %-32s | against its finest %s' % (k[:-1], x[2], x[1], dist(x[0], base[0]), dist(x[0], fine[0])))
    for f, lab in own:
        d = np.load(HERE + f); i = [j for j, l in enumerate(d['label']) if str(l).startswith(lab) and ('%.3f' % c) in str(l)]
        assert len(i) == 2, (f, lab, [str(l) for l in d['label']])
        z = np.stack([d['Z'][i[0]][:2, 1:], d['Z'][i[1]][:2, 1:]])
        print('   my own %-29s speed %.4f | against its base grid %-32s | against its finest %s' % (f, max(d['umax'][i]), dist(z, base[0]), dist(z, fine[0])))
