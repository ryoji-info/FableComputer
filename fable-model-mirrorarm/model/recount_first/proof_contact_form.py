# Step 4, second part: the contact and the form of every set, proved from the noise-free rows.
# The mean phasor of the slots with bit 0 and with bit 1 (both arms, counted slots) is compared with every stored held state at the same clock.
import os; import json, math
import numpy as np
import my_reader as R
import recount_main as M

H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'held2_first.json'), encoding='utf-8'))['rows']
N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'contact', 'ref2', 'held_swing_N.json'), encoding='utf-8'))['rows']
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mirror', 'design_choice.json'), encoding='utf-8'))['designs']
A, B = R.A_BITS[1:], R.B_BITS[1:]


def bit_means(F, clock, j):
    ia, ib = F.pick('tune', clock, 0.0)
    z = np.concatenate([F.z[ia[0]][j], F.z[ib[0]][j]]); b = np.concatenate([A, B])
    return z[b == 0].mean(), z[b == 1].mean(), max(np.abs(z[b == 0] - z[b == 0].mean()).max(), np.abs(z[b == 1] - z[b == 1].mean()).max())


print('A. against the held states of the first code (held2_first.json; third of three slots, read of part A), at the two read ends where the clock is held, 38.864 and 42.864')
print('   number: mean over the read ends and the two bits of |mean phasor of the rows - held state| / |held state|, in percent; the smallest is marked')
for s in ('QB0', 'QB150', 'QV150', 'M50', 'M220'):
    F = M.Rows('tune_' + s)
    for c in F.clocks('tune'):
        res = {}
        keys = sorted({(r['geometry'], str(r['contact']), str(r['R_ohm_um']), r['form']) for r in H if abs(r['clock'] - c) < 1e-9})
        for k in keys:
            h = {r['bit']: np.array([complex(*z) for z in r['Z']]) for r in H if abs(r['clock'] - c) < 1e-9 and (r['geometry'], str(r['contact']), str(r['R_ohm_um']), r['form']) == k}
            e = []
            for j in (0, 1):
                z0, z1, sc = bit_means(F, c, j)
                e += [abs(z0 - h[0][j]) / abs(h[0][j]), abs(z1 - h[1][j]) / abs(h[1][j])]
            res['%s %s' % (k[0] + (' ' + k[1] if k[0] == 'mirror' else ' R' + k[2]), k[3])] = 100 * np.mean(e)
        o = sorted(res, key=res.get)
        r0 = F.r[0]
        print('   %-6s clock %.3f (file says %s, g_c %g over %g nm, R %g, form %s): %s' % (s, c, F.job['geometry'], r0['gc'], r0['lc'], r0['R'], r0['form'], ', '.join('%s %.2f%s' % (k, res[k], ' <-' if k == o[0] else '') for k in o)))

print('\nB. quarter cells against the reference (contact\\ref2\\held_swing_N.json, another program): size0, size1, angle, wave for unequal bits, speed; read y of Part VI at 38.864 and 42.864')
for s, sw in (('QB150', 'uniform'), ('QV150', 'voltage')):
    F = M.Rows('tune_' + s, 'y')
    for j in (0, 1):
        z0, z1, sc = bit_means(F, 0.4, j); ia, ib = F.pick('tune', 0.4, 0.0)
        me = (abs(z0), abs(z1), math.degrees(np.angle(z1 / z0)), abs(z1 - z0), max(F.umax[ia[0]], F.umax[ib[0]]))
        print('   %-6s rows at %.3f: %.5f %.5f %.3f %.5f speed %.4f' % ((s, R.READ_ENDS[j]) + me))
    for r in N:
        if r['clock'] == 0.4 and r['R'] in (100.0, 150.0, 200.0) and r['law'] == 0.0:
            print('          reference R %5.1f %-8s: %.5f %.5f %.3f %.5f speed %.4f %s' % (r['R'], r['swing'], r['size0'], r['size1'], r['angle_deg'], r['unequal'], r['speed'], '<- the set' if r['R'] == 150 and r['swing'] == sw else ''))

print('\nC. lane C\'s designs against lane C\'s own program (design_choice.json: read y at 42.864, 100 cells per half): size0, size1, wave, speed without noise, margin SUM')
for d in D:
    F = M.Rows('tune_' + d['name'], 'y')
    for e in d['expected_by_clock']:
        c = e['clock']; z0, z1, sc = bit_means(F, c, 1); ia, ib = F.pick('tune', c, 0.0); u = max(F.umax[ia[0]], F.umax[ib[0]])
        cal = R.calibrate(F.z[ia[0]][1], F.z[ib[0]][1], A, B)
        print('   %s clock %.3f rows %.4f %.4f %.4f %.4f %.4f | lane C %.4f %.4f %.4f %.4f %.4f | ratio of the waves %.3f' % (
            d['name'], c, abs(z0), abs(z1), abs(z1 - z0), u, cal['SUM'][2], e['size0'], e['size1'], e['wave_unequal'], e['umax'], e['margin']['SUM'], abs(z1 - z0) / e['wave_unequal']))

print('\nD. symmetry of the mirrored arms without noise: largest |Zright + Zleft| over the noise-free rows (0 for a clock in antiphase on a symmetric arm), beside the size of Zright')
for s in ('M50', 'M220', 'MC1', 'MC2'):
    d = json.load(open(M.ROWS + '\\tune_%s.json' % s, encoding='utf-8')); rr = d['job']['rows']
    i = [k for k, r in enumerate(rr) if r['noise_scale'] == 0]
    r_ = np.array(d['Zright_re'], float)[i] + 1j * np.array(d['Zright_im'], float)[i]; l_ = np.array(d['Zleft_re'], float)[i] + 1j * np.array(d['Zleft_im'], float)[i]
    print('   %-5s by read end: %s beside %.3f ... %.3f at the first two' % (s, ' '.join('%.1e' % np.abs(r_ + l_)[:, j, 1:].max() for j in range(5)), np.abs(r_[:, :2, 1:]).min(), np.abs(r_[:, :2, 1:]).max()))

print('\nE. how much the arms remember of the slot before (noise-free pair, counted slots, read end of the tuning): largest distance of a slot from the mean of its bit, over the wave for unequal bits')
for s in M.MAIN:
    F = M.Rows('tune_' + s)
    ME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
    m = next(x for x in ME['sets'] if x['name'] == s); q = next(x for x in m['clocks'] if x['clock'] == m['chosen_clock'])
    z0, z1, sc = bit_means(F, m['chosen_clock'], R.READ_ENDS.index(q['read_end']))
    print('   %-6s clock %.3f read end %.3f: %.5f of %.4f = %.2f %%' % (s, m['chosen_clock'], q['read_end'], sc, abs(z1 - z0), 100 * sc / abs(z1 - z0)))
