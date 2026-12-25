# Step 5: the noise itself, from the stored rows alone. Compared with the linear thermal noise at rest of the stored reference calculations.
# Per arm: d = Z(noisy) - Z(noise-free pair), same slot; spread per quadrature = sqrt(mean |d|^2 / 2), the mean over the pairs taken off per slot (sample variance).
import os; import json, math
import numpy as np
from scipy.stats import norm
import my_reader as R
import recount_main as M

FD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mirror', 'fdt_mirror.json'), encoding='utf-8'))
DC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mirror', 'design_choice.json'), encoding='utf-8'))['designs']
LD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first', 'lin_designs.json'), encoding='utf-8'))
ME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount_first.json'), encoding='utf-8'))
NF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'contact', 'ref', 'noise_fdt.json'), encoding='utf-8'))
W = 0.686
A, B = np.array(R.A_BITS), np.array(R.B_BITS)

rest = {}                                                              # 1 um, (bit 0, bit 1)
for n, r in (('QB0', 0.0), ('QB150', 150.0), ('QV150', 150.0)):
    k = NF['contacts_ohm_um'].index(r)
    rest[n] = tuple(NF['sigma'][l]['pres']['wave'][k] for l in ('-0.20', '+0.40')); rest[n + 'p'] = rest[n]
for n, c in (('M50', 'c50'), ('M220', 'c220')):
    rest[n] = (FD['sigma'][c]['bit0'], FD['sigma'][c]['bit1'])
rest_driver = {}
for d in DC:
    rest[d['name']] = (d['expected']['noise_read_1um_bit0'], d['expected']['noise_read_1um_bit1'])
    v = [x for x in LD if x['design'] == d['name']]; rest_driver[d['name']] = tuple(next(x['model'] for x in v if x['bit'] == b) for b in (0, 1))
print('linear thermal noise at rest, per quadrature, W = 1 um (bit 0, bit 1):')
for n, v in rest.items():
    print('   %-7s %.6f %.6f %s' % ((n,) + v + (('driver\'s linear values %.6f %.6f' % rest_driver[n]) if n in rest_driver else '',)))


def arms(F, kind, c, n, z0a, z0b):
    """d (pair, end, slot 1..16) for the arms A and B, nan where there is no valid read"""
    ia, ib = F.pick(kind, c, n)
    return F.z[ia] - z0a[None], F.z[ib] - z0b[None]


def rms_q(d):
    """per quadrature, the mean over the pairs taken off per slot; and its chance (one standard deviation)"""
    ok = np.isfinite(d.real); n = ok.sum(0)
    m = np.where(ok, d, 0).sum(0) / np.maximum(n, 1); e = np.where(ok, np.abs(np.where(ok, d, 0) - m) ** 2, 0)
    dof = (n - 1).clip(0).sum()
    if dof < 20:
        return np.nan, np.nan, 0
    s2 = e.sum() / dof / 2
    # chance: fourth moment
    x = np.where(ok, np.abs(np.where(ok, d, 0) - m) ** 2 / 2, np.nan); se = np.nanstd(x) / math.sqrt(ok.sum())
    return math.sqrt(s2), se / 2 / math.sqrt(s2), int(ok.sum())


out = {}
print('\nA. spread of ONE ARM per quadrature over the linear value at rest (n x 1/sqrt(0.686) x value of the bit), at the read end of the tuning, clock on')
print('set     clock  end    n    bit 0 (over rest)        bit 1 (over rest)        | after the clock (54.864, next bit the same): bit 0, bit 1 over rest')
sets = [s for s in ME['sets'] + ME['extra_sets_pressure_kept']]
for s in sets:
    n0 = s['name']; T = M.Rows('tune_' + n0); c = s['chosen_clock']; q = next(x for x in s['clocks'] if x['clock'] == c); j = R.READ_ENDS.index(q['read_end'])
    i0, k0 = T.pick('tune', c, 0.0); za, zb = T.z[i0[0]], T.z[k0[0]]
    for t in s['test']:
        n = t['noise_scale']; F = M.Rows(('half_' if n == 0.5 else 'test_') + n0)
        da, db = arms(F, 'half' if n == 0.5 else 'test', c, n, za, zb)
        r = []; late = []
        for b in (0, 1):
            ref = rest[n0][b] / math.sqrt(W) * n
            d = np.concatenate([da[:, j][:, A[1:] == b], db[:, j][:, B[1:] == b]], 1); x = rms_q(d); r.append((x[0], x[0] / ref, x[1] / ref, x[2]))
            # read end 54.864: clock off since 46.864; slots whose next slot has the same bit (the last slot has no switch)
            ka = np.array([A[i] == b and (i == 16 or A[i + 1] == b) for i in range(1, 17)]); kb = np.array([B[i] == b and (i == 16 or B[i + 1] == b) for i in range(1, 17)])
            d = np.concatenate([da[:, 4][:, ka], db[:, 4][:, kb]], 1); x = rms_q(d); late.append((x[0] / ref, x[1] / ref))
        out[(n0, n)] = (r, late)
        print('%-7s %.3f  %.3f %-4g %s  %s  | %s' % (n0, c, q['read_end'], n, '%.5f %.3f +- %.3f' % r[0][:3], '%.5f %.3f +- %.3f' % r[1][:3], '  '.join('%.3f +- %.3f' % v for v in late)))

print('\nB. scaling with the noise scale: spread per arm (both bits, clock on) at n over n x spread at n = 1; and after the clock')
for s in sets:
    n0 = s['name']
    for n in (0.5, 2.0):
        if (n0, n) in out:
            a, b = out[(n0, n)], out[(n0, 1.0)]
            print('   %-7s n = %-3g  clock on: bit 0 %.3f, bit 1 %.3f; after the clock: %.3f, %.3f' % (n0, n, a[0][0][0] / b[0][0][0] / n, a[0][1][0] / b[0][1][0] / n, a[1][0][0] / b[1][0][0], a[1][1][0] / b[1][1][0]))

print('\nC. spread of the PORTS along their axes (margin / F; about the noise-free pair, thresholds frozen) against two arms at rest: sqrt(mean over the slots of sigma_A^2 + sigma_B^2) x n / sqrt(0.686);')
print('   and the number of wrong outputs expected from a normal distribution of that spread around the noise-free value of each slot')
for s in sets:
    n0 = s['name']; T = M.Rows('tune_' + n0); c = s['chosen_clock']; q = next(x for x in s['clocks'] if x['clock'] == c); j = R.READ_ENDS.index(q['read_end'])
    i0, k0 = T.pick('tune', c, 0.0); cal = R.calibrate(T.z[i0[0]][j], T.z[k0[0]][j], A[1:], B[1:]); v0 = R.project(T.z[i0[0]][j], T.z[k0[0]][j], cal)
    sg = np.array(rest[n0]) / math.sqrt(W); pred = math.sqrt(np.mean(sg[A[1:]] ** 2 + sg[B[1:]] ** 2))
    for t in s['test']:
        n = t['noise_scale']; sp = [t['spread'][o] for o in R.OUT]
        # expected wrong outputs
        ex = []
        for o in R.OUT:
            th = cal[o][1]; x = t['spread'][o]
            if o == 'SUM':
                one = A[1:] != B[1:]; p = np.where(one, norm.cdf((th - v0[o]) / x) - norm.cdf((-th - v0[o]) / x), norm.sf((th - v0[o]) / x) + norm.cdf((-th - v0[o]) / x))
            else:
                one = (A[1:] & B[1:] if o == 'CARRY' else A[1:] | B[1:]).astype(bool); p = np.where(one, norm.cdf((th - v0[o]) / x), norm.sf((th - v0[o]) / x))
            ex.append(p.mean() * t['slots'])
        print('   %-7s n = %-3g  measured SUM %.5f CARRY %.5f OR %.5f; at rest %.5f; ratio %.3f %.3f %.3f | wrong %s, expected %s of %d' % (
            n0, n, sp[0], sp[1], sp[2], pred * n, sp[0] / pred / n, sp[1] / pred / n, sp[2] / pred / n, '/'.join(str(t['wrong'][o]) for o in R.OUT), '/'.join('%.3g' % e for e in ex), t['slots']))

print('\nD. independence and shape at n = 1 (test rows, read end of the tuning): correlation of arm A with arm B, of neighbouring slots, mean fourth power over 3 x square^2 of the real and imaginary part, mean over its chance')
for s in sets:
    n0 = s['name']; T = M.Rows('tune_' + n0); c = s['chosen_clock']; q = next(x for x in s['clocks'] if x['clock'] == c); j = R.READ_ENDS.index(q['read_end'])
    i0, k0 = T.pick('tune', c, 0.0); F = M.Rows('test_' + n0); da, db = arms(F, 'test', c, 1.0, T.z[i0[0]], T.z[k0[0]]); da, db = da[:, j], db[:, j]
    da0, db0 = da - da.mean(0), db - db.mean(0); g = lambda x, y: abs(np.mean(x * np.conj(y))) / math.sqrt(np.mean(np.abs(x) ** 2) * np.mean(np.abs(y) ** 2))
    d = np.concatenate([da0, db0], 1)
    x = np.concatenate([d.real.ravel() / d.real.std(), d.imag.ravel() / d.imag.std()])
    # largest mean over the pairs of a slot, in units of its chance
    al = np.concatenate([da, db], 1); m = al.mean(0); ch = np.sqrt(np.mean(np.abs(al - m) ** 2, 0) / 2 / al.shape[0])
    chi = np.sum(np.abs(m) ** 2 / ch ** 2) / (2 * m.size)
    print('   %-7s A-B %.3f, slot to slot %.3f %.3f (chance %.3f), fourth power %.3f, mean square of (mean of a slot over its chance) %.2f, anisotropy: long/short axis %.3f' % (
        n0, g(da0, db0), g(da0[:, 1:], da0[:, :-1]), g(db0[:, 1:], db0[:, :-1]), 1 / math.sqrt(da0.size), np.mean(x ** 4) / 3, chi,
        (lambda e: math.sqrt(e[1] / e[0]))(np.linalg.eigvalsh(np.cov(np.stack([d.real.ravel(), d.imag.ravel()]))))))
