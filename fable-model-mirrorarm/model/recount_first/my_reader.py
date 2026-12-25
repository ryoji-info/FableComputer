# My own reader of half-adder rows. Written from the text of Part VI, Sections 6.1 and 6.2 and Appendix C (rules 1 to 9),
# and from the plan of round 1 (sections 2 and 5, added parts A and B). Nothing is imported from the package or from the
# folder of the first code.
import math
import numpy as np

READ_ENDS = (38.864, 42.864, 46.864, 50.864, 54.864)            # Part VI, Appendix A.4
INPUT_PAIRS = ((0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0),
               (1, 1), (1, 1), (0, 0))                             # Part VI, Section 6.1: slot 0 to 16
A_BITS = np.array([p[0] for p in INPUT_PAIRS])
B_BITS = np.array([p[1] for p in INPUT_PAIRS])
COUNTED = np.arange(1, 17)                                         # slot 0 is not counted
OUT = ('SUM', 'CARRY', 'OR')
LIMIT_NOISE_FREE = 0.36                                            # plan, added part B
LIMIT_WITH_NOISE = 0.386                                           # plan, section 5 (first rule), Appendix C rule 9


def truth(a, b):
    return {'SUM': a != b, 'CARRY': (a == 1) & (b == 1), 'OR': (a == 1) | (b == 1)}


def _scan(zp, ones):
    """Rule 4: the axis, in steps of 0.5 degree, with the widest gap between the smallest projection of 'ones' and the
    largest of all other slots. Returns axis (degrees), threshold, margin."""
    best = None
    for k in range(720):
        th = math.radians(0.5 * k)
        v = zp.real * math.cos(th) + zp.imag * math.sin(th)        # Re(Z exp(-i th))
        lo = v[ones].min(); hi = v[~ones].max()
        if best is None or lo - hi > best[0]:
            best = (lo - hi, 0.5 * k, 0.5 * (lo + hi))
    return best[1], best[2], 0.5 * best[0]


def calibrate(za, zb, a, b):
    """Rules 2 to 5 on the noise-free pair at one read end. za, zb: the counted slots (16)."""
    t = truth(a, b)
    zd, zp = za - zb, za + zb
    m10 = zd[(a == 1) & (b == 0)].mean()
    th_s = math.atan2(m10.imag, m10.real)
    vs = (zd * np.exp(-1j * th_s)).real
    un = np.abs(vs[t['SUM']]).min(); eq = np.abs(vs[~t['SUM']]).max()
    cal = {'SUM': (math.degrees(th_s), 0.5 * (un + eq), 0.5 * (un - eq))}
    cal['CARRY'] = _scan(zp, t['CARRY'])
    cal['OR'] = _scan(zp, t['OR'])
    return cal


def project(za, zb, cal):
    zd, zp = za - zb, za + zb
    out = {}
    for n in OUT:
        z = zd if n == 'SUM' else zp
        out[n] = (z * np.exp(-1j * math.radians(cal[n][0]))).real
    return out


def level(v, name):
    """The number that is compared with the threshold."""
    return np.abs(v) if name == 'SUM' else v


def count(v, v0, cal, a, b, missing=None):
    """Rule 7. v[name]: [pairs, slots], v0[name]: [slots]; missing: [pairs, slots] True where an arm has no phasor.
    wrong: decided slots whose decision differs from the truth. The spread, F and the lowest right level use decided slots."""
    t = truth(a, b)
    res = {}
    for n in OUT:
        c, m = cal[n][1], cal[n][2]
        x = level(v[n], n)
        ok = np.isfinite(x) if missing is None else ~missing
        dec = x > c
        tr = np.broadcast_to(t[n], x.shape)
        wrong = ok & (dec != tr)
        right = ok & (dec == tr)
        d = (v[n] - v0[n])[ok]
        spread = float(np.sqrt(np.mean(d ** 2))) if d.size else None
        # signed distance on the right side, in margins
        s = np.where(tr, x - c, c - x) / m if m != 0 else np.full(x.shape, np.nan)
        res[n] = {'wrong': int(wrong.sum()), 'decided': int(ok.sum()), 'spread': spread,
                  'F': (m / spread) if spread else None,
                  'lowest_right': float(s[right].min()) if right.any() else None,
                  'wrong_list': [(int(p), int(k)) for p, k in np.argwhere(wrong)],
                  'mean_shift': float(d.mean()) if d.size else None}
    return res


def noise_free_wrong(za, zb, cal, a, b):
    v = project(za, zb, cal)
    t = truth(a, b)
    w = {}
    for n in OUT:
        k = int(((level(v[n], n) > cal[n][1]) != t[n]).sum())
        if cal[n][2] <= 0 and k == 0:                              # rule 6
            k = 1
        w[n] = k
    return w


def sizes(za, zb, a, b):
    """Sizes, angle and wave for unequal bits as means over the counted slots without noise (Part VI, Table 5).
    Several readings of 'mean' are given, because the text does not say which is meant."""
    z = np.concatenate([za, zb]); bit = np.concatenate([a, b])
    z0, z1 = z[bit == 0], z[bit == 1]
    zd = za - zb
    ang = math.degrees(math.atan2((z1.mean() * np.conj(z0.mean())).imag, (z1.mean() * np.conj(z0.mean())).real))
    return {'size0': float(np.abs(z0).mean()), 'size1': float(np.abs(z1).mean()), 'angle_deg': ang,
            'wave_unequal': float(np.abs(zd[a != b]).mean()),
            'size0_of_mean': float(abs(z0.mean())), 'size1_of_mean': float(abs(z1.mean())),
            'wave_from_means': float(abs(z1.mean() - z0.mean())),
            'Z0_mean': [float(z0.mean().real), float(z0.mean().imag)], 'Z1_mean': [float(z1.mean().real), float(z1.mean().imag)]}


def tune(za0, zb0, za, zb, a, b):
    """Rules 1 to 8 for one clock. za0, zb0: [5, 16] noise-free; za, zb: [pairs, 5, 16] with thermal noise.
    Returns the list of the five read ends and the index of the chosen one (largest smaller F of SUM and CARRY)."""
    ends = []
    for j in range(len(READ_ENDS)):
        cal = calibrate(za0[j], zb0[j], a, b)
        v0 = project(za0[j], zb0[j], cal)
        v = project(za[:, j], zb[:, j], cal)
        cnt = count(v, v0, cal, a, b)
        ends.append({'read_end': READ_ENDS[j], 'cal': cal, 'v0': v0, 'noise_free_wrong': noise_free_wrong(za0[j], zb0[j], cal, a, b),
                     'count': cnt, 'sizes': sizes(za0[j], zb0[j], a, b)})
    f = [min(e['count']['SUM']['F'], e['count']['CARRY']['F']) for e in ends]
    return ends, int(np.argmax(f)), f
