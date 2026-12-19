# -*- coding: utf-8 -*-
"""count_sum_errors_by_input.py -- the count of Section 5.6 of the paper: every wrong SUM output (SUM gate, first and
second follower) in the five large batches of the full half adder on the 2/2/2 stack (Table 4 of the paper without
the split-loss variant), sorted by the input set of its slot and by the kind of error. Needs only Python 3 and numpy.
It reads the stored slot phasors in ha/r11_out with the read rules R1 to R4 (the helpers of recount.py, same folder).

usage: python count_sum_errors_by_input.py [job ...]      (default: the five batches below)"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import recount as R

JOBS = ['r11_ha1_x0.95_f0_s64', 'r11_ha1long_x0.95_f0', 'r11_ha1_x0.85_f0_s64', 'r11_ha1_x1.05_f0_s64', 'r11_ha1_x0.95_f0_MC159_s16']
OUTS = ((7, 'gate'), (10, 'f1'), (11, 'f2'))


def count(name):
    job = json.load(open(os.path.join(HERE, '..', 'ha', 'r11_out', name + '.json'), encoding='utf-8'))
    th, L1 = R.axis(job, 0)
    res = {}
    for r in job['runs']:
        lv = (R.phasors(r) * np.exp(-1j * th)).real / L1
        a, b = R.driven_bits(r, 0) > 0, R.driven_bits(r, 1) > 0
        xor = np.where(a ^ b, 1, -1)
        for cell, lab in OUTS:
            for j in np.nonzero(R.wrong_mask(lv[cell], xor, bool(r.get('dead', False))))[0]:
                k = (R.noise_name(r.get('noiseA', 0.0)), lab, '(%d,%d)' % (a[j], b[j]), 'FALSE read as TRUE' if xor[j] < 0 else 'TRUE read as FALSE')
                res[k] = res.get(k, 0) + 1
    return res


def main():
    jobs = sys.argv[1:] or JOBS
    total = {}
    for name in jobs:
        res = count(name)
        print(name)
        for k in sorted(res):
            print('   noise %-14s %-4s inputs %s  %-18s %4d' % (k + (res[k],)))
            kk = (k[2], k[3]); total[kk] = total.get(kk, 0) + res[k]
        if not res:
            print('   no wrong SUM output')
    n = sum(total.values())
    eq = sum(v for (inp, kind), v in total.items() if inp in ('(0,0)', '(1,1)') and kind == 'FALSE read as TRUE')
    print('\nall jobs: %d wrong SUM outputs (gate, f1 and f2 together)' % n)
    for k in sorted(total):
        print('   inputs %s  %-18s %4d' % (k + (total[k],)))
    print('FALSE read as TRUE with equal inputs: %d (inputs (0,0): %d; (1,1): %d); TRUE read as FALSE: %d; wrong with unequal inputs: %d' % (
        eq, total.get(('(0,0)', 'FALSE read as TRUE'), 0), total.get(('(1,1)', 'FALSE read as TRUE'), 0),
        sum(v for (i, k), v in total.items() if k == 'TRUE read as FALSE'), sum(v for (i, k), v in total.items() if i in ('(0,1)', '(1,0)'))))


if __name__ == '__main__':
    main()
