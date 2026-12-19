# -*- coding: utf-8 -*-
"""compare_noisefree.py -- same settings, same numbers: every noise-free row of the stored results that has a twin with
exactly the same settings in another stored job (another machine or device) is compared, slot phasor by slot phasor and
largest |u| by largest |u|. Needs only Python 3 and numpy; reads ha/res (cloud processor), ha/r11_out (workstation:
graphics processor or processor, as the field 'device' of each file says) and ha/cal.

usage: python compare_noisefree.py            prints the pairs per group and the largest difference of each group"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HA = os.path.join(HERE, '..', 'ha')
TOP = ['N', 'npp', 'C', 'levels', 'links', 'cell', 'cw', 'axis', 'P0', 'slot']
SET = ['p', 'pcell', 'loss', 'deg', 'shift', 'penv', 'streams']


def load(folder):
    out = {}
    for fn in sorted(os.listdir(os.path.join(HA, folder))):
        if fn.endswith('.json'):
            d = json.load(open(os.path.join(HA, folder, fn), encoding='utf-8'))
            if isinstance(d, dict) and 'runs' in d and 'nslots' in d:
                out['%s/%s' % (folder, fn[:-5])] = d
    return out


def key(o, r):
    return json.dumps([[o.get(k) for k in TOP], o['nslots'], [r.get(k) for k in SET]], sort_keys=True)


def Z(r):
    return np.array(r['Zre']) + 1j * np.array(r['Zim'])


jobs = load('res')
jobs.update(load('r11_out'))
dev = {j: ('cloud cpu' if j.startswith('res/') else 'workstation ' + o['device']) for j, o in jobs.items()}
idx = {}
for j, o in jobs.items():
    for b, r in enumerate(o['runs']):
        if r.get('noiseA', 0.0) == 0.0:
            idx.setdefault(key(o, r), []).append((j, b, r))
res = {}
for k, lst in idx.items():
    for i in range(len(lst)):
        for m in range(i + 1, len(lst)):
            (ja, a, ra), (jb, b, rb) = lst[i], lst[m]
            if ja == jb:
                continue
            g = ' vs '.join(sorted([dev[ja], dev[jb]]))
            d = max(float(np.abs(Z(ra) - Z(rb)).max()), float(np.abs(np.array(ra['umax']) - np.array(rb['umax'])).max()))
            res.setdefault(g, []).append((d, '%s row %d vs %s row %d' % (ja, a, jb, b)))
for g, lst in sorted(res.items()):
    worst = max(lst)
    print('%-44s %3d pairs of noise-free rows; largest difference of a slot phasor or a largest |u|: %.1e (%s)' % (g, len(lst), worst[0], worst[1]))
print('\nall pairs: %d; largest difference: %.1e' % (sum(len(v) for v in res.values()), max(max(v)[0] for v in res.values())))
