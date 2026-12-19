# -*- coding: utf-8 -*-
"""recount.py -- an independent recount of the first code's stored results. Needs only Python 3 and numpy.

It does not import the study's table reader (ha/ha_tab.py). It was written from the read rules R1 to R8 as they are
written in ha/RUNLOG.txt (quoted in MODEL.md, section 9) and from the layout of the result files that ha/ha_run.py
writes. It reads the stored slot phasors and prints, per job and noise level, the counts that the paper quotes:
wrong CARRY and wrong SUM at the gate and after one and two followers, the OR gate, the margin to the velocity
ceiling and the lowest right SUM level; for the programmable gate and the accumulator their own counts.

usage:  python recount.py                 every stored result: ha/r11_out (large batches) and ha/res (small runs)
        python recount.py large|small     only one of the two folders
        python recount.py ... --json <file>   also write every count as JSON (compare_tables.py reads it)
Runs in a few seconds and writes nothing unless --json is given.

How the rules are applied here (R1 to R8, ha/RUNLOG.txt):
 R1  the stored Z of a cell in a slot is already the drain phasor of R1 (ha_run.py computes it while running).
 R2  axis theta1 and unit L1 from the FIRST row of the job that has no noise: theta1 = arg(m), L1 = |m|, with
     m = mean over its slots of bit_j * Z_src,j; bit_j are the bits driven into the source cell src (taken from the
     row's own 'streams'); src = cell 0 (a) in the half adder and the programmable gate, cell 1 (b) in the accumulator.
     level = Re(Z exp(-i theta1)) / L1 for every cell.
 R3  level > 0 reads TRUE, level < 0 FALSE, the same for every cell.
 R4  a level of exactly 0, a non-finite level, or any output of a row marked dead counts as wrong.
 R5  expected: CARRY gate and its followers a AND b; OR gate a OR b; SUM gate and its followers a XOR b;
     programmable gate MAJ(a, b, P); accumulator a_(k+1) = a_k XOR b_k from the written a_0, counted against the
     ideal sequence and per update against the register's own read in the slot before.
 R6  register (cell 0 of the accumulator): level = Re(Z_L exp(-i theta1)) / ZL, ZL = mean |Z_L| over the slots of the
     noise-free row(s) with the same register setting.
 R7  margin = 1 - umax / 0.429, umax = the largest stored |u| of any cell in any row of the group (from t = 0).
 R8  lowest right level = the smallest |level| among the outputs that are right, in units of L1.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HA = os.path.join(HERE, '..', 'ha')
CEIL = 0.429
# the half adder (ha/ha_jobs.py, HA_LK): cell numbers and the 13 links the files must have
HA_LINKS = [[0, 4], [1, 4], [3, 4], [0, 5], [1, 5], [2, 5], [5, 7], [4, 7], [6, 7], [4, 8], [8, 9], [7, 10], [10, 11]]
PG_LINKS = [[0, 3], [1, 3], [2, 3], [3, 4], [4, 5]]
AC_LINKS = [[0, 4], [1, 4], [3, 4], [0, 5], [1, 5], [2, 5], [5, 7], [4, 7], [6, 7], [4, 8], [7, 0], [7, 9]]


def phasors(row):
    return np.asarray(row['Zre'], float) + 1j * np.asarray(row['Zim'], float)


def driven_bits(row, cell):
    for st in row['streams']:
        if st[2] == cell:
            return np.asarray(st[0], float)
    raise KeyError('no stream drives cell %d' % cell)


def axis(job, src):
    ref = next(r for r in job['runs'] if r.get('noiseA', 0.0) == 0.0)
    m = np.mean(driven_bits(ref, src) * phasors(ref)[src])
    return math.atan2(m.imag, m.real), abs(m)


def wrong_mask(level, expect, dead):
    level = np.asarray(level, float)
    w = ~np.isfinite(level) | (level == 0.0) | (np.sign(level) != np.asarray(expect))
    return np.ones_like(w) if dead else w


def low_right(level, expect, dead):
    ok = ~wrong_mask(level, expect, dead)
    return float(np.min(np.abs(np.asarray(level)[ok]))) if ok.any() else float('nan')


def noise_name(a):
    return {0.0: 'none', 0.0038: 'thermal', 0.0076: 'twice thermal'}.get(round(a, 6), '%g' % a)


def groups(job, key):
    g = {}
    for r in job['runs']:
        g.setdefault(key(r), []).append(r)
    return g


def half_adder(name, job):
    assert job['links'] == HA_LINKS, name
    th, L1 = axis(job, 0)
    out = []
    for nA, rows in sorted(groups(job, lambda r: round(r.get('noiseA', 0.0), 6)).items()):
        c = dict(job=name, noiseA=nA, noise=noise_name(nA), rows=len(rows), n=0, carry_gate=0, carry_f1=0, carry_f2=0, or_gate=0,
                 sum_gate=0, sum_f1=0, sum_f2=0, dead=0, umax=0.0, low_sum_gate=np.inf, low_sum_f2=np.inf, low_carry_f2=np.inf,
                 sum_wrong_by_input={})
        for r in rows:
            lv = (phasors(r) * np.exp(-1j * th)).real / L1
            a, b = driven_bits(r, 0) > 0, driven_bits(r, 1) > 0
            AND = np.where(a & b, 1, -1); OR = np.where(a | b, 1, -1); XOR = np.where(a ^ b, 1, -1)
            dead = bool(r.get('dead', False)); c['dead'] += dead
            c['n'] += len(a)
            for cell, k, e in ((4, 'carry_gate', AND), (8, 'carry_f1', AND), (9, 'carry_f2', AND), (5, 'or_gate', OR),
                               (7, 'sum_gate', XOR), (10, 'sum_f1', XOR), (11, 'sum_f2', XOR)):
                w = wrong_mask(lv[cell], e, dead)
                c[k] += int(w.sum())
                if k.startswith('sum'):
                    for j in np.nonzero(w)[0]:
                        kk = '%s (%d,%d) %s' % (k[4:], a[j], b[j], 'FALSE read as TRUE' if e[j] < 0 else 'TRUE read as FALSE')
                        c['sum_wrong_by_input'][kk] = c['sum_wrong_by_input'].get(kk, 0) + 1
            c['low_sum_gate'] = min(c['low_sum_gate'], low_right(lv[7], XOR, dead))
            c['low_sum_f2'] = min(c['low_sum_f2'], low_right(lv[11], XOR, dead))
            c['low_carry_f2'] = min(c['low_carry_f2'], low_right(lv[9], AND, dead))
            c['umax'] = max(c['umax'], float(np.max(r['umax'])))
        c['margin'] = 100.0 * (1.0 - c['umax'] / CEIL)
        c.update(cell=job.get('cell', 's2_2_2'), grid='MC%d' % job['N'], p=rows[0]['p'], slots=job['nslots'])
        out.append(c)
    return out


def program(name, job):
    assert job['links'] == PG_LINKS, name
    th, L1 = axis(job, 0)
    out = []
    for (mode, nA), rows in groups(job, lambda r: (r['mode'], round(r.get('noiseA', 0.0), 6))).items():
        c = dict(job=name, mode=mode, noiseA=nA, noise=noise_name(nA), rows=len(rows), n=0, gate=0, f1=0, f2=0, after_switch_n=0,
                 after_switch_wrong=0, umax=0.0, low_gate=np.inf, dead=0)
        for r in rows:
            lv = (phasors(r) * np.exp(-1j * th)).real / L1
            a, b, P = driven_bits(r, 0), driven_bits(r, 1), driven_bits(r, 2)
            e = np.sign(a + b + P)
            dead = bool(r.get('dead', False)); c['dead'] += dead
            c['n'] += len(e)
            wg = wrong_mask(lv[3], e, dead)
            c['gate'] += int(wg.sum()); c['f1'] += int(wrong_mask(lv[4], e, dead).sum()); c['f2'] += int(wrong_mask(lv[5], e, dead).sum())
            sw = np.r_[False, P[1:] != P[:-1]]
            c['after_switch_n'] += int(sw.sum()); c['after_switch_wrong'] += int(wg[sw].sum())
            c['low_gate'] = min(c['low_gate'], low_right(lv[3], e, dead))
            c['umax'] = max(c['umax'], float(np.max(r['umax'])))
        c['margin'] = 100.0 * (1.0 - c['umax'] / CEIL)
        out.append(c)
    return out


def accumulator(name, job):
    assert job['links'] == AC_LINKS, name
    th, L1 = axis(job, 1)
    setting = lambda r: (r['pL'], r['lossL'], r['lossW'], r.get('every', 1), r.get('ratio', 1.0))
    ZL = {}
    for r in job['runs']:
        if r.get('noiseA', 0.0) == 0.0:
            ZL.setdefault(setting(r), []).append(float(np.mean(np.abs(phasors(r)[0]))))
    out = []
    for key, rows in groups(job, lambda r: setting(r) + (round(r.get('noiseA', 0.0), 6),
                                                          'hold' if all(x < 0 for x in r['bseq'][::r.get('every', 1)]) else 'toggle')).items():
        pL, lossL, lossW, ev, ratio, nA, pat = key
        zl = float(np.mean(ZL[(pL, lossL, lossW, ev, ratio)]))
        c = dict(job=name, pL=pL, lossL=lossL, lossW=lossW, every=ev, ratio=ratio, noiseA=nA, noise=noise_name(nA), pattern=pat, rows=len(rows),
                 n=0, reads_wrong=0, updates_n=0, updates_wrong=0, carry_c1_wrong=0, sum_s1_wrong=0, umax=0.0, dead=0)
        for r in rows:
            Z = phasors(r)
            lvL = ((Z[0] * np.exp(-1j * th)).real / zl)[::ev]
            lv = ((Z * np.exp(-1j * th)).real / L1)[:, ::ev]
            b = np.asarray(r['bseq'], float)[::ev]
            dead = bool(r.get('dead', False)); c['dead'] += dead
            ideal = [r['a0']]
            for bk in b[:-1]:
                ideal.append(-ideal[-1] if bk > 0 else ideal[-1])
            c['n'] += len(b)
            c['reads_wrong'] += int(wrong_mask(lvL, ideal, dead).sum())
            rd = np.sign(lvL)
            nxt = np.where(b[:-1] > 0, -rd[:-1], rd[:-1])
            c['updates_n'] += len(b) - 1
            c['updates_wrong'] += int(wrong_mask(lvL[1:], nxt, dead).sum())
            c['carry_c1_wrong'] += int(wrong_mask(lv[8], np.where((rd > 0) & (b > 0), 1, -1), dead).sum())
            c['sum_s1_wrong'] += int(wrong_mask(lv[9], np.where(rd != b, 1, -1), dead).sum())
            c['umax'] = max(c['umax'], float(np.max(r['umax'])))
        c['margin'] = 100.0 * (1.0 - c['umax'] / CEIL)
        out.append(c)
    return out


def kind(job):
    if job['links'] == HA_LINKS:
        return 'half_adder'
    if job['links'] == PG_LINKS:
        return 'program'
    if job['links'] == AC_LINKS:
        return 'accumulator'
    return None


def f2(x):
    return '%.2f' % x if np.isfinite(x) else '-'


def main():
    args = [a for a in sys.argv[1:]]
    save = None
    if '--json' in args:
        i = args.index('--json'); save = args[i + 1]; del args[i:i + 2]
    which = args[0] if args else 'all'
    folders = {'large': ['r11_out'], 'small': ['res'], 'all': ['r11_out', 'res']}[which]
    res = dict(half_adder=[], program=[], accumulator=[], skipped=[])
    for fo in folders:
        d = os.path.join(HA, fo)
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.json'):
                continue
            job = json.load(open(os.path.join(d, fn), encoding='utf-8'))
            k = kind(job) if isinstance(job, dict) and 'runs' in job and 'links' in job else None
            if k is None:
                res['skipped'].append(fo + '/' + fn)
                continue
            rows = dict(half_adder=half_adder, program=program, accumulator=accumulator)[k](fn[:-5], job)
            for r in rows:
                r['folder'] = fo
            res[k] += rows
    print('INDEPENDENT RECOUNT (numpy only; rules R1-R8 of ha/RUNLOG.txt). Counts, not rates.')
    print('\nHALF ADDER: wrong outputs of n slots; gate / first follower / second follower')
    print('%-8s %-30s %-14s %4s %5s | %-14s | %3s | %-14s | %6s | %s' % ('folder', 'job', 'noise', 'rows', 'n', 'CARRY g/f1/f2', 'OR', 'SUM g/f1/f2', 'margin',
                                                                       'lowest right SUM gate; f2'))
    for c in res['half_adder']:
        print('%-8s %-30s %-14s %4d %5d | %4d %4d %4d | %3d | %4d %4d %4d | %5.1f%% | %s; %s%s' % (
            c['folder'], c['job'], c['noise'], c['rows'], c['n'], c['carry_gate'], c['carry_f1'], c['carry_f2'], c['or_gate'], c['sum_gate'], c['sum_f1'],
            c['sum_f2'], c['margin'], f2(c['low_sum_gate']), f2(c['low_sum_f2']), '  DEAD ROWS %d' % c['dead'] if c['dead'] else ''))
    print('\nPROGRAMMABLE GATE: wrong of n at the gate / f1 / f2; first slots after a program switch')
    for c in res['program']:
        print('%-8s %-20s %-5s %-14s rows %3d | %d / %d / %d of %d | after a switch %d of %d | margin %.1f%% | lowest right gate %s' % (
            c['folder'], c['job'], c['mode'], c['noise'], c['rows'], c['gate'], c['f1'], c['f2'], c['n'], c['after_switch_wrong'], c['after_switch_n'],
            c['margin'], f2(c['low_gate'])))
    print('\nACCUMULATOR: register reads wrong against the ideal sequence; updates wrong against the register\'s own read; CARRY at C1, SUM at S1')
    for c in res['accumulator']:
        print('%-8s %-24s L %.4f %4.1f/%4.1f dB every %d ratio %-6g %-14s %-6s rows %3d | reads %3d of %4d | updates %3d of %4d | C1 %3d S1 %3d of %4d | margin %.1f%%' % (
            c['folder'], c['job'], c['pL'], c['lossL'], c['lossW'], c['every'], c['ratio'], c['noise'], c['pattern'], c['rows'], c['reads_wrong'], c['n'],
            c['updates_wrong'], c['updates_n'], c['carry_c1_wrong'], c['sum_s1_wrong'], c['n'], c['margin']))
    if res['skipped']:
        print('\nnot circuit results (calibration and table files), skipped: %d' % len(res['skipped']))
    if save:
        for k in ('half_adder', 'program', 'accumulator'):
            for c in res[k]:
                for kk, v in list(c.items()):
                    if isinstance(v, float) and not np.isfinite(v):
                        c[kk] = None
        json.dump(res, open(save, 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
