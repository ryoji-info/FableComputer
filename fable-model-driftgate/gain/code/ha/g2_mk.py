# Round 2: job maker for arm rows (BRIEF4 Sections 3 and 5). New file.
import json, sys
JTH = 0.11950                      # my viscous threshold of the unshifted G1 (round 1, MATRIX.md)
BITS_A = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
BITS_B = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
TH = 0.0038
GRID = {   # point: f, gates, s0, s1, A_clk   (BRIEF4 5.1)
    'G01': (0.7, 'src', -0.10, 0.10, 0.0197), 'G02': (0.7, 'src', -0.10, 0.10, 0.040),
    'G03': (0.7, 'src', -0.10, 0.30, 0.0197), 'G04': (0.7, 'src', -0.10, 0.30, 0.040),
    'G05': (0.7, 'src', -0.05, 0.30, 0.040), 'G06': (0.7, 'both', 0.00, 0.40, 0.040),
    'G07': (0.5, 'src', -0.20, 0.20, 0.030), 'G08': (0.5, 'src', -0.20, 0.20, 0.060),
    'G09': (0.5, 'src', -0.20, 0.40, 0.060), 'G10': (0.5, 'src', -0.10, 0.40, 0.060)}


def levels(gates, s0, s1, sd=(0.0, 0.0)):
    if gates == 'both':
        return [s0, s0], [s1, s1]
    return [s0, sd[0]], [s1, sd[1]]


def rows_for(point, f, gates, s0, s1, A, n_noisy, seed0, noise=TH, nf=True, sd=(0.0, 0.0), cellB=None, offB=0.0):
    J = f * JTH
    l0, l1 = levels(gates, s0, s1, sd)
    rows = []
    for arm, bits in (('A', BITS_A), ('B', BITS_B)):
        a0, a1 = list(l0), list(l1)
        if arm == 'B' and offB:
            a0[0] += offB; a1[0] += offB
        base = dict(J=J, A=A, bits=bits, lv0=a0, lv1=a1)
        if arm == 'B' and cellB:
            base['cell'] = cellB
        if nf:
            rows.append(dict(base, tag=f'{point}_{arm}_nf', noiseA=0.0, seed=0))
        for k in range(n_noisy):
            sd_ = seed0 + (0 if arm == 'A' else 500) + k
            rows.append(dict(base, tag=f'{point}_{arm}_n{noise}_{k}', noiseA=noise, seed=sd_))
    return rows


if __name__ == '__main__':
    pass
