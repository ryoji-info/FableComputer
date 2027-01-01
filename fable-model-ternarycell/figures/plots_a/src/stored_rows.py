# stored_rows.py - a small reader of the stored arm rows of the two codes, for the figures F5 and F6.  Written from the study's plan
# (PLAN8.md, Sections 1.2, 1.3 and 2) and the two files ROWS8.md that say how a row file is laid out; it uses no program of the codes.
# Needs numpy.
#
# One arm row = one arm (kind P or N) of one cell over 17 slots; slot 0 is not counted.  Its output y in a slot is a phasor: half the
# difference of what the two read strips see (right end less left end), taken over the carrier period that ends at the read end 42.864,
# against the clock on the right half of the top gate of arm P.
#   cell      z = y(P) + y(N)                                  (the N arm has the clock halves exchanged, so its y is the opposite)
#   axis      a_X = mean of y / g over the counted slots with |g| = 1 of all rows WITHOUT noise of the tuning groups, X = PH, PL, NH, NL
#             S = ((a_PH + a_NL) - (a_PL + a_NH)) / 2,   step s = |S|,   axis theta = arg S
#   read      Z = sum of z over the K cells of a read;  v = Re(Z exp(-i theta)) / s  along the axis,  w = Im(...) / s  across it
#   count     c = sum of trit x q;  q = 2b - 1 (sign of the burst) or b (burst on or off) = the clock factor g in these sets
#   nearest   the integer nearest to v (halves go up)
#   parity    n = number of cells of the read whose trit is not 0;  n - 2 round((n - v) / 2)
#   reads of K cells: the cells of all groups stand one after the other (16 in a group); a read is a run of K of them that begins at a
#   multiple of K, so no arm row is used twice
import json
import os

import numpy as np

END = 1                          # index of the read end 42.864 among the three stored ones


class Rows:
    """the rows of one set and one kind of row, as arrays [cell, slot 1 to 16]; y and lev have the kinds P, N in front"""

    def __init__(self, y, trit, g, lev, files, lost):
        self.y, self.trit, self.g, self.lev, self.files, self.lost = y, trit, g, lev, files, lost


def _first(root, name, part, groups, note):
    what = {'tune0': 'tune_nf', 'tune1': 'tune_n1', 'test1': 'test_n1', 'test2': 'test_n2'}[part]
    for g in groups:
        rel = 'model/first/rows/%s/%s_g%02d.json' % (name, what, g)
        note(rel)
        for r in json.load(open(os.path.join(root, *rel.split('/')), encoding='utf-8'))['rows']:
            assert r['set'] == name and r['what'] == what and r['group'] == g
            re_, im_ = r['y_re'][END], r['y_im'][END]
            y = [complex(a, b) if a is not None else complex('nan') for a, b in zip(re_, im_)]
            yield g, r['cell'], r['kind'], y, r['trit'], r['g'], r['levels'], r['lost']


def _second(root, name, part, groups, note):
    for g in groups:
        rel = 'model/second/rows/%s_%s_g%02d.json' % (name, part, g)
        note(rel)
        for r in json.load(open(os.path.join(root, *rel.split('/')), encoding='utf-8'))['rows']:
            assert r['set'] == name and r['part'] == part and r['group'] == g
            y = [complex(q[END][0], q[END][1]) if q[END][0] is not None else complex('nan') for q in r['y']]
            yield g, r['cell'], r['kind'], y, r['trit'], r['g'], r['states'], r['lost']


def load(root, code, name, part, ngroups, note=lambda rel: None):
    """code: 'first' or 'second'; part: tune0 (without noise), tune1, test1, test2; groups 1 to ngroups"""
    G = range(1, ngroups + 1)
    y = np.full((2, 16 * ngroups, 17), np.nan, dtype=complex)
    trit = np.zeros((16 * ngroups, 17)); gg = np.zeros((16 * ngroups, 17)); lev = np.zeros((2, 16 * ngroups, 17), dtype='U1')
    seen, lost = set(), 0
    for g, cell, kind, yy, t, f, lv, dead in (_first if code == 'first' else _second)(root, name, part, G, note):
        i, k = 16 * (g - 1) + cell - 1, 'PN'.index(kind)
        assert (i, k) not in seen
        if (i, 1 - k) in seen:
            assert list(t) == list(trit[i]) and list(f) == list(gg[i])             # both arms of a cell have the same weight and input
        seen.add((i, k)); lost += bool(dead)
        y[k, i], trit[i], gg[i], lev[k, i] = yy, t, f, list(lv)
    assert len(seen) == 32 * ngroups
    return Rows(y[:, :, 1:], trit[:, 1:], gg[:, 1:], lev[:, :, 1:], ngroups, lost)


def axis(r):
    """step, axis and the mean outputs of the four arm states, from rows without noise"""
    a = {}
    for k, kind in enumerate('PN'):
        for lv in 'HL':
            m = (r.lev[k] == lv) & (np.abs(r.g) == 1)
            a[kind + lv] = complex((r.y[k][m] / r.g[m]).mean())
    S = ((a['PH'] + a['NL']) - (a['PL'] + a['NH'])) / 2
    return dict(step=abs(S), theta=float(np.angle(S)), a=a)


def reads(r, ax, K):
    """all reads of K cells: v, w (steps), count c, number n of cells with a weight; reads with a lost arm row are left out"""
    z = (r.y[0] + r.y[1]) * np.exp(-1j * ax['theta']) / ax['step']
    m = z.shape[0] // K
    Z = z[:m * K].reshape(m, K, -1).sum(1)
    c = (r.trit * r.g)[:m * K].reshape(m, K, -1).sum(1)
    n = (r.trit[:m * K].reshape(m, K, -1) != 0).sum(1)
    ok = ~np.isnan(Z)
    first = np.repeat(np.arange(m)[:, None], Z.shape[1], 1)
    slot = np.repeat(np.arange(1, Z.shape[1] + 1)[None], m, 0)
    return dict(v=Z.real[ok], w=Z.imag[ok], c=c[ok], n=n[ok], read=first[ok], slot=slot[ok])


def nearest(v):
    return np.floor(v + 0.5)


def parity(v, n):
    return n - 2 * np.floor((n - v) / 2 + 0.5)


def summary(q, sign):
    """counts and spreads of a set of reads"""
    e = q['v'] - q['c']
    out = dict(reads=int(e.size), wrong_plain=int((nearest(q['v']) != q['c']).sum()), wrong_parity=int((parity(q['v'], q['n']) != q['c']).sum()) if sign else None,
               mean=float(e.mean()), rms=float(np.sqrt((e ** 2).mean())), rms_across=float(np.sqrt((q['w'] ** 2).mean())), largest=float(np.abs(e).max()))
    return out
