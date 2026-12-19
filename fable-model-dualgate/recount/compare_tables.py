# -*- coding: utf-8 -*-
"""compare_tables.py -- the independent recount (recount.py) against the study's own reader (ha/ha_tab.py), number by
number, on every stored result of the first code (ha/res and ha/r11_out). ha_tab is imported, not run, so nothing is
written. Prints how many numbers were compared and every difference. Needs Python 3 and numpy. A few seconds.

usage: python compare_tables.py"""
import contextlib
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HA = os.path.normpath(os.path.join(HERE, '..', 'ha'))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import recount as R          # noqa: E402
import json                  # noqa: E402
os.environ['HA_OUT'] = os.path.join(HA, 'res')
_argv = sys.argv
sys.argv = ['ha_tab.py', 'none']
sys.path.insert(0, HA)
import ha_tab as T           # noqa: E402
sys.argv = _argv

NOISE = {'none': 0.0, 'thermal 0.0038': 0.0038, 'twice thermal 0.0076': 0.0076}
compared, diffs = 0, []


def same(a, b, tol):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, float) or isinstance(b, float):
        if a != a and b != b:
            return True
        return abs(float(a) - float(b)) <= tol
    return a == b


def cmp(title, theirs, mine, pairs):
    global compared
    for kt, km, tol in pairs:
        compared += 1
        if not same(theirs[kt], mine[km], tol):
            diffs.append('%s: %s = %s (ha_tab), %s = %s (recount)' % (title, kt, theirs[kt], km, mine[km]))


for folder in ('res', 'r11_out'):
    T.RES = os.path.join(HA, folder)
    jobs = {}
    for fn in sorted(os.listdir(T.RES)):
        if fn.endswith('.json'):
            d = json.load(open(os.path.join(T.RES, fn), encoding='utf-8'))
            if isinstance(d, dict) and 'links' in d and 'runs' in d:
                jobs[fn[:-5]] = (R.kind(d), d)
    for name, (k, d) in jobs.items():
        if k == 'half_adder':
            mine = {c['noiseA']: c for c in R.half_adder(name, d)}
            for t in T.ha1([name]):
                c = mine.pop(NOISE[t['noise']])
                cmp('%s/%s %s' % (folder, name, t['noise']), t, c,
                    [('seeds', 'rows', 0), ('n', 'n', 0), ('carry_gate', 'carry_gate', 0), ('carry_f1', 'carry_f1', 0), ('carry_f2', 'carry_f2', 0),
                     ('or_gate', 'or_gate', 0), ('sum_gate', 'sum_gate', 0), ('sum_f1', 'sum_f1', 0), ('sum_f2', 'sum_f2', 0), ('umax', 'umax', 1e-12),
                     ('margin', 'margin', 1e-9), ('dead', 'dead', 0)])
                cmp('%s/%s %s lowest' % (folder, name, t['noise']), t['lows'], c,
                    [('SUM gate', 'low_sum_gate', 1e-12), ('SUM after 2 f', 'low_sum_f2', 1e-12), ('CARRY after 2 f', 'low_carry_f2', 1e-12)])
            if mine:
                diffs.append('%s/%s: groups only in the recount: %s' % (folder, name, list(mine)))
        elif k == 'program':
            mine = {(c['mode'], c['noiseA']): c for c in R.program(name, d)}
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                T.pg([name])
            for line in buf.getvalue().split('\n'):
                c_ = [x.strip() for x in line.strip('| \n').split('|')]
                if len(c_) < 9 or c_[1] not in NOISE:
                    continue
                g, f1, f2, n = map(int, re.match(r'(\d+) / (\d+) / (\d+) of (\d+)', c_[3]).groups())
                w, m = map(int, re.match(r'(\d+) of (\d+)', c_[4]).groups())
                t = dict(rows=int(c_[2]), n=n, gate=g, f1=f1, f2=f2, w=w, m=m, umax=float(c_[6]), margin=float(c_[7].rstrip(' %')), low=float(c_[8]))
                c = mine.pop((c_[0], NOISE[c_[1]]))
                cmp('%s/%s %s %s' % (folder, name, c_[0], c_[1]), t, c,
                    [('rows', 'rows', 0), ('n', 'n', 0), ('gate', 'gate', 0), ('f1', 'f1', 0), ('f2', 'f2', 0), ('m', 'after_switch_n', 0),
                     ('w', 'after_switch_wrong', 0), ('umax', 'umax', 5e-5), ('margin', 'margin', 0.05), ('low', 'low_gate', 0.005)])
            if mine:
                diffs.append('%s/%s: groups only in the recount: %s' % (folder, name, list(mine)))
        elif k == 'accumulator':
            mine = R.accumulator(name, d)
            for t in T.acc2([name], show=False):
                m = [c for c in mine if c['pL'] == t['pL'] and c['ratio'] == t['ratio'] and c['lossW'] == t['lossW'] and c['pattern'] == t['pat']
                     and c['noiseA'] == NOISE[t['noise']]]
                if len(m) != 1:
                    diffs.append('%s/%s: no single recount group for %s' % (folder, name, (t['pL'], t['ratio'], t['lossW'], t['noise'], t['pat'])))
                    continue
                mine.remove(m[0])
                cmp('%s/%s L %g ratio %g W %g %s %s' % (folder, name, t['pL'], t['ratio'], t['lossW'], t['noise'], t['pat']), t, m[0],
                    [('rows', 'rows', 0), ('n', 'n', 0), ('wi', 'reads_wrong', 0), ('nt', 'updates_n', 0), ('wt', 'updates_wrong', 0),
                     ('wc', 'carry_c1_wrong', 0), ('ws', 'sum_s1_wrong', 0), ('umax', 'umax', 1e-12), ('margin', 'margin', 1e-9)])
            if mine:
                diffs.append('%s/%s: groups only in the recount: %d' % (folder, name, len(mine)))
print('%d numbers compared, %d differences' % (compared, len(diffs)))
print('\n'.join(diffs) if diffs else 'THE RECOUNT AGREES WITH THE STUDY\'S READER EVERYWHERE')
