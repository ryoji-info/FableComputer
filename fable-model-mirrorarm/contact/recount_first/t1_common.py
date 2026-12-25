# Small helpers of my tests on Part VI's stored rows (read only).
import json, os
import numpy as np

P = (os.environ.get('DRIFTGATE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'fable-model-driftgate'))


def load(rel):
    d = json.load(open(os.path.join(P, rel), encoding='utf-8'))
    Z = np.array(d['Zre']) + 1j * np.array(d['Zim'])
    return {r['tag']: (Z[i], r, d['umax'][i], min(d['slow0'][i], d['slow1'][i]), d['dead'][i])
            for i, r in enumerate(d['job']['rows'])}


def pair(T, pre, suf):
    A, B = T[pre + '_A_' + suf], T[pre + '_B_' + suf]
    return (A[0], B[0], A[1]['bits'], B[1]['bits'])


def speed(T, pre, sufs):
    return max(max(T[pre + '_A_' + s][2], T[pre + '_B_' + s][2]) for s in sufs)


class Checker:
    def __init__(self):
        self.n = 0
        self.bad = 0

    def value(self, name, got, want, dig):
        self.n += 1
        ok = abs(got - want) <= 0.5 * 10 ** (-dig) + 1e-9
        self.bad += not ok
        print('  %-46s got %.5f printed %.*f %s' % (name, got, dig, want, 'ok' if ok else 'DIFFERS'))

    def same(self, name, got, want):
        self.n += 1
        ok = got == want
        self.bad += not ok
        print('  %-46s got %s printed %s %s' % (name, got, want, 'ok' if ok else 'DIFFERS'))
