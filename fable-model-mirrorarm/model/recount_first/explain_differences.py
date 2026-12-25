# Step 3, second part: the fields that differ are recomputed from the rows with the driver's definitions, and with others.
import os; import json, math
import numpy as np
import my_reader as R
import recount_main as M
drv = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'result2_first.json'), encoding='utf-8'))
A, B = R.A_BITS[1:], R.B_BITS[1:]
O = R.OUT
worst = {}


def note(k, x, y):
    if x is None or y is None:
        assert x is None and y is None or (k.startswith('F about')), (k, x, y); return
    worst[k] = max(worst.get(k, 0.0), abs(x - y))


def sizes_arm(z, bit):
    b0, b1 = z[bit == 0].mean(), z[bit == 1].mean()
    return abs(b0), abs(b1), math.degrees(np.angle(b1 / b0)), abs(b1 - b0)


table = []
for s in drv['sets'] + drv['extra_sets_pressure_kept']:
    n = s['name']
    files = [('tune', None)] + [(k, k) for k in s['checks_with_other_cells_and_steps']]
    for kind, chk in files:
        F = M.Rows('%s_%s' % (kind, n)); Fy = M.Rows('%s_%s' % (kind, n), 'y')
        for q in (s['clocks'] if chk is None else [s['checks_with_other_cells_and_steps'][chk]['tuning']]):
            c = q['clock']; j = R.READ_ENDS.index(q['read_end']); ia0, ib0 = F.pick('tune', c, 0.0)
            zb, za = F.z[ib0[0]][j], F.z[ia0[0]][j]
            sb = sizes_arm(zb, B); sa = sizes_arm(za, A)
            for k, x in zip(('size0', 'size1', 'angle_deg', 'wave_unequal'), sb):
                note(k + ' (arm B alone, mean phasors)', x, q[k])
            yb = sizes_arm(Fy.z[ib0[0]][j], B)
            note('wave with Part VI read (arm B alone)', yb[3], q['more']['wave_unequal_with_part_VI_read'])
            note('sizes with Part VI read (arm B alone)', yb[0], q['more']['sizes_with_part_VI_read'][0]); note('sizes with Part VI read (arm B alone)', yb[1], q['more']['sizes_with_part_VI_read'][1])
            if chk is None:
                both = R.sizes(za, zb, A, B)
                pairs = np.abs((za - zb)[A != B])
                table.append((n, c, q['wave_unequal'], sa[3], both['wave_unequal'], pairs.min(), pairs.max()))
    # mean shift and F about the mean: over the slots, of the mean over the pairs
    TF = M.Rows('tune_' + n)
    def tests(q, t, G, T, kind):
        j = R.READ_ENDS.index(q['read_end']); c = q['clock']
        i0, k0 = T.pick('tune', c, 0.0); cal = R.calibrate(T.z[i0[0]][j], T.z[k0[0]][j], A, B); v0 = R.project(T.z[i0[0]][j], T.z[k0[0]][j], cal)
        ia, ib = G.pick(kind, c, t['noise_scale'])
        za, zb = np.nan_to_num(G.z_loose[ia][:, j]), np.nan_to_num(G.z_loose[ib][:, j])
        v = R.project(za, zb, cal)
        for m in O:
            d = v[m].mean(0) - v0[m]
            note('mean shift (rms over the slots)', float(np.sqrt(np.mean(d ** 2))), t['mean_shift'][m])
            sp = math.sqrt(np.mean(np.var(v[m], axis=0, ddof=1)))
            note('F about the mean of the noisy rows', cal[m][2] / sp, t['F_about_the_mean_of_the_noisy_rows'][m])
    byclock = {q['clock']: q for q in s['clocks']}
    for t in s['test']:
        kind = 'half' if t['noise_scale'] == 0.5 else 'test'
        tests(byclock[s['chosen_clock']], t, M.Rows('%s_%s' % (kind, n)), TF, kind)
    for o in s['other_admissible_clocks']:
        G = M.Rows('more_' + n)
        for t in o['test']:
            tests(byclock[o['clock']], t, G, TF, 'test')
    for k, x in s['checks_with_other_cells_and_steps'].items():
        G = M.Rows('%s_%s' % (k, n)); tests(x['tuning'], x['test'], G, G, 'test')
print('largest difference between the driver and my recomputation with its definition:')
for k, v in worst.items():
    print('   %-44s %.2e' % (k, v))
print('\nwave for unequal bits at the read end, noise-free pair: driver (arm B, mean phasors) | arm A alone | mine: mean over the slots with a != b of |Z_A - Z_B| | smallest and largest of those slots')
for t in table:
    print('%-7s %.3f  %.4f  %.4f  %.4f  %.4f ... %.4f' % t)
