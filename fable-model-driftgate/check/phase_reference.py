"""How exact must the phase reference be?  (orchestrating session, 20 December 2026; no model run, numpy only)

Part VI reads each port as the projection of its wave on an axis that is fixed against the clock.  If the reference is off by
phi, or if both arms answer with the same extra phase phi, every port phasor turns by phi against the frozen axes and thresholds.
This script turns the stored phasors of the final design by phi and reads them again with the frozen axes and thresholds
(Appendix C): noise-free rows of both codes, then the stored noisy test rows.  It also reads a pair of two arms that are BOTH 1 %
longer, from the mean phasor of each bit state in the stored noise-free row of the 1 % longer arm B (no row of a longer arm A is
stored, so the small memory from slot to slot is left out there).

usage: python phase_reference.py <top folder of the package's plain form or of a working copy>"""
import importlib.util, os, sys
import numpy as np

TOP = os.path.abspath(sys.argv[1])
spec = importlib.util.spec_from_file_location('recount', os.path.join(TOP, 'recount', 'recount.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
NAMES = ('SUM', 'CARRY', 'OR')


def signed_levels(ax, ZD, ZP):
    """Level of every counted slot in units of the margin: positive = right, 0 = on the threshold."""
    v = R.proj(ax, ZD, ZP)
    s = [np.where(R.MNE, 1, -1) * (np.abs(v[0]) - ax['c_S']) / ax['m_S'], np.where(R.M11, 1, -1) * (v[1] - ax['c_C']) / ax['m_C'],
         np.where(R.MANY, 1, -1) * (v[2] - ax['c_O']) / ax['m_O']]
    return [float(x.min()) for x in s]


def turn(Z, phi):
    return Z * np.exp(1j * np.deg2rad(phi))


def report(code, ax, ZD, ZP, rows):
    print(f'== {code}: SUM axis {ax["th_S"]:.2f}, CARRY/OR axis {ax["th_C"]:.1f}; margins {ax["m_S"]:.4f}/{ax["m_C"]:.4f}/{ax["m_O"]:.4f}')
    print('   noise-free, smallest level of SUM / CARRY / OR in units of the margin, against the error phi of the reference (degrees):')
    for phi in (-20, -15, -10, -5, -2, 0, 2, 5, 10, 15, 20):
        lv = signed_levels(ax, turn(ZD, phi), turn(ZP, phi))
        print('     phi %+4d: %s' % (phi, ' / '.join('%+.3f' % x for x in lv)))
    for q in range(3):
        out = []
        for sgn in (-1, 1):
            phi = 0.0
            while phi < 180 and signed_levels(ax, turn(ZD, sgn * phi), turn(ZP, sgn * phi))[q] > 0:
                phi += 0.05
            out.append('%+.1f' % (sgn * phi) if phi < 180 else 'never')
        print('     %-5s first wrong without noise at phi = %s' % (NAMES[q], ' and '.join(out)))
    one = np.array([ZP[1:][(R.a + R.b) == k].mean() * np.exp(-1j * np.deg2rad(ax['th_C'])) for k in (0, 1, 2)])
    print('   sum port, mean phasor for none / one / two ones against the CARRY axis: along', np.round(one.real, 4), ' across', np.round(one.imag, 4))
    for lab, rr in rows:
        print('   stored noisy test rows read with the turned reference, %s:' % lab)
        for phi in (0, -2, 2, -5, 5, -8, 8, -10, 10, -12, 12, -15, 15):
            c = R.count(ax, (turn(ZD, phi), turn(ZP, phi)), [(turn(x, phi), turn(y, phi)) for x, y in rr])
            print('     phi %+4d: wrong %s of %d' % (phi, '/'.join(str(x) for x in c['wrong']), c['n']))
        lim = []
        for sgn in (-1, 1):                                     # in steps of 0.25 degrees: the last phi without a wrong output
            k = 0
            while k < 80 and sum(R.count(ax, (turn(ZD, sgn * 0.25 * k), turn(ZP, sgn * 0.25 * k)),
                                         [(turn(x, sgn * 0.25 * k), turn(y, sgn * 0.25 * k)) for x, y in rr])['wrong']) == 0:
                k += 1
            lim.append(sgn * 0.25 * (k - 1))
        print('     no wrong output from phi = %+.2f to %+.2f (steps of 0.25)' % tuple(lim))


def both_longer(code, ax, ZA, ZB, ZBL):
    """Mean phasor of each bit state: matched cells (arm B) and the 1 % longer cell (arm B longer), read as a pair of equal arms."""
    bb = R.b
    st = {}
    for nm, Z in (('matched', ZB), ('1 % longer', ZBL)):
        z0, z1 = Z[1:][bb == 0], Z[1:][bb == 1]
        st[nm] = (z0.mean(), z1.mean())
        print('   %-11s bit 0: %.4f at %+7.2f deg (largest distance of a slot from the mean %.4f); bit 1: %.4f at %+7.2f deg (%.4f)' % (
            nm, abs(z0.mean()), np.degrees(np.angle(z0.mean())), np.abs(z0 - z0.mean()).max(), abs(z1.mean()), np.degrees(np.angle(z1.mean())), np.abs(z1 - z1.mean()).max()))
    (m0, m1), (l0, l1) = st['matched'], st['1 % longer']
    print('   the 1 %% longer cell turns bit 0 by %+.2f deg and bit 1 by %+.2f deg, sizes x %.3f and x %.3f' % (
        np.degrees(np.angle(l0 / m0)), np.degrees(np.angle(l1 / m1)), abs(l0 / m0), abs(l1 / m1)))
    for nm, (z0, z1) in st.items():
        A = np.where(R.A_BITS == 1, z1, z0); B = np.where(R.B_BITS == 1, z1, z0)
        print('   both arms %-11s read with the frozen axes: smallest level %s' % (nm, ' / '.join('%+.3f' % x for x in signed_levels(ax, A - B, A + B))))
        axn = R.axes(A - B, A + B)
        print('        axes derived anew: margins %.4f / %.4f / %.4f, SUM axis %.2f, CARRY axis %.1f' % (axn['m_S'], axn['m_C'], axn['m_O'], axn['th_S'], axn['th_C']))


def main():
    d, Z, t = R.lf('r2', 'runs', 'grid', 'gridC.json')
    nfA, nfB = Z[t['G09_A_nf']], Z[t['G09_B_nf']]
    tune = [(Z[t[f'G09_A_n0.0038_{k}']], Z[t[f'G09_B_n0.0038_{k}']]) for k in range(8)]
    (best, _) = R.choose(nfA, nfB, tune); _, j, ax, _c = best
    d1, Z1, t1 = R.lf('r3', 'runs', 'p1', 'p1.json')
    dx, Zx, tx = R.lf('r2', 'runs', 'post', 'x1.json')
    th = [R.ports(Z1[t1[f'R2D1_A_n0.0038_{k}']], Z1[t1[f'R2D1_B_n0.0038_{k}']], j) for k in range(20)]
    thx = [R.ports(Zx[tx[f'X9_A_n0.0038_{k}']], Zx[tx[f'X9_B_n0.0038_{k}']], j) for k in range(64)]
    dy, Zy, ty = R.lf('r2', 'runs', 'post', 'x2.json')
    th2 = [R.ports(Zy[ty[f'X9_A_n0.0076_{k}']], Zy[ty[f'X9_B_n0.0076_{k}']], j) for k in range(64)]
    report('first code', ax, *R.ports(nfA, nfB, j), [('thermal, 320 slots of round 3', th), ('thermal, 1,024 slots of round 2', thx),
                                                          ('twice thermal, 1,024 slots of round 2', th2)])
    both_longer('first code', ax, nfA[j], nfB[j], Z1[t1['R4c+0.000_B_nf']][j])
    A, _d = R.ls('r3', 'runs', 'arm_A.json')
    nA, nB = A[('G09', 'nf', 0, 'A')]['Z'], A[('G09', 'nf', 0, 'B')]['Z']
    tune = [(A[('G09', 'th', r, 'A')]['Z'], A[('G09', 'th', r, 'B')]['Z']) for r in range(1, 9)]
    (best, _) = R.choose(nA, nB, tune); _, j, ax, _c = best
    rr = sorted(set(k[2] for k in A if k[0] == 'D1_test' and k[1] == 'th'))
    th = [R.ports(A[('D1_test', 'th', r, 'A')]['Z'], A[('D1_test', 'th', r, 'B')]['Z'], j) for r in rr]
    rr = sorted(set(k[2] for k in A if k[0] == 'D1_test' and k[1] == 'th2'))
    th2 = [R.ports(A[('D1_test', 'th2', r, 'A')]['Z'], A[('D1_test', 'th2', r, 'B')]['Z'], j) for r in rr]
    report('second code', ax, *R.ports(nA, nB, j), [('thermal, 1,024 slots of round 3', th), ('twice thermal, 1,024 slots of round 3', th2)])
    both_longer('second code', ax, nA[j], nB[j], A[('R4_scan', 'nf', 0, 'B+0.000')]['Z'][j])


main()
