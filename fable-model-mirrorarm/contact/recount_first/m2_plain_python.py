# A second implementation of the same rules, in plain Python (no numpy, no import of reader.py), to catch slips of the
# first one. Compares every number of recount_first.json with its own.
import json, math, cmath, os, datetime
ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first2', 'rows')
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['tune_0', 'tune_1', 'test_0', 'test_1', 'test_2', 'test_3', 'test_4', 'quarter_0', 'quarter_1', 'quarter_2']
ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]

# the order of the 17 input pairs as Section 6.1 prints it
ORDER = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1),
         (1, 1), (0, 0)]

store = {}
for f in FILES:
    d = json.load(open(os.path.join(ROWS, f + '.json'), encoding='utf-8'))
    for i, r in enumerate(d['job']['rows']):
        z = [[complex(d['Zre'][i][t][s], d['Zim'][i][t][s]) for s in range(17)] for t in range(5)]
        k = (r['design'], '%g' % r['R'], '%g' % r['law'], r['rule'], '%.3f' % r['clock'], r['kind'], '%g' % r['scale'])
        store.setdefault(k, {})[(r['pair'], r['arm'])] = (z, r['bits'], d['umax'][i], d['slow0'][i], d['slow1'][i], r['noiseA'])

SUMT = [a ^ b for a, b in ORDER]
CART = [a & b for a, b in ORDER]
ORT = [a | b for a, b in ORDER]


def fetch(k):
    g = store[k]
    n = len(g) // 2
    out = []
    for p in range(n):
        A, B = g[(p, 'A')], g[(p, 'B')]
        assert [tuple(x) for x in zip(A[1], B[1])] == ORDER
        out.append((A[0], B[0]))
    umax = max(x[2] for x in g.values())
    slow = min(min(x[3], x[4]) for x in g.values())
    size = {x[5] for x in g.values()}
    assert len(size) == 1
    return out, umax, slow, size.pop()


def best_axis(P, want):
    best = None
    for i in range(720):
        th = math.radians(0.5 * i)
        c, s = math.cos(th), math.sin(th)
        ones = min(P[k].real * c + P[k].imag * s for k in range(1, 17) if want[k])
        zero = max(P[k].real * c + P[k].imag * s for k in range(1, 17) if not want[k])
        if best is None or ones - zero > best[0]:
            best = (ones - zero, 0.5 * i, 0.5 * (ones + zero))
    return best[1], best[2], 0.5 * best[0]


def axes(ZA, ZB):
    D = [ZA[k] - ZB[k] for k in range(17)]
    P = [ZA[k] + ZB[k] for k in range(17)]
    m = [D[k] for k in range(1, 17) if ORDER[k] == (1, 0)]
    th = cmath.phase(sum(m) / len(m))
    v = [D[k].real * math.cos(th) + D[k].imag * math.sin(th) for k in range(17)]
    lo = min(abs(v[k]) for k in range(1, 17) if SUMT[k])
    hi = max(abs(v[k]) for k in range(1, 17) if not SUMT[k])
    return {'SUM': (math.degrees(th), (lo + hi) / 2, (lo - hi) / 2), 'CARRY': best_axis(P, CART), 'OR': best_axis(P, ORT)}


def proj(ZA, ZB, ax, o, k):
    z = ZA[k] - ZB[k] if o == 'SUM' else ZA[k] + ZB[k]
    th = math.radians(ax[o][0])
    return z.real * math.cos(th) + z.imag * math.sin(th)


def level(pairs, nf, ax, t):
    res = {}
    for o, want in (('SUM', SUMT), ('CARRY', CART), ('OR', ORT)):
        sq, n, wrong, low = 0.0, 0, 0, None
        _, c, m = ax[o]
        for ZA, ZB in pairs:
            for k in range(1, 17):
                v = proj(ZA[t], ZB[t], ax, o, k)
                v0 = proj(nf[0][t], nf[1][t], ax, o, k)
                sq += (v - v0) ** 2
                n += 1
                x = abs(v) if o == 'SUM' else v
                bit = 1 if x > c else 0
                if bit != want[k]:
                    wrong += 1
                else:
                    dist = abs(x - c) / m
                    low = dist if low is None or dist < low else low
        res[o] = (wrong, low, m / math.sqrt(sq / n), n)
    return res


mine = json.load(open(os.path.join(HERE, 'recount_first.json'), encoding='utf-8'))
nnum, worst, badcount = 0, (0.0, ''), 0


def cmpf(a, b, what):
    global nnum, worst
    nnum += 1
    r = abs(a - b) / max(abs(a), abs(b), 1e-12)
    if r > worst[0]:
        worst = (r, what)


def cmpi(a, b, what):
    global nnum, badcount
    nnum += 1
    if a != b:
        badcount += 1
        print('COUNT DIFFERS', what, a, b)


for s in mine['sets']:
    k0 = (s['design'], '%g' % s['R'], '%g' % s['law'], s['noise_rule'])
    mf = []
    for c in s['clocks']:
        kc = '%.3f' % c['clock']
        nf, u0, sl0, _ = fetch(k0 + (kc, 'tune', '0'))
        th, u1, sl1, size = fetch(k0 + (kc, 'tune', '1'))
        nf = nf[0]
        best = None
        for t in range(5):
            ax = axes(nf[0][t], nf[1][t])
            lv = level(th, nf, ax, t)
            f = min(lv['SUM'][2], lv['CARRY'][2])
            if best is None or f > best[0]:
                best = (f, t, ax, lv)
        f, t, ax, lv = best
        w = '%s clock %s' % (k0, kc)
        cmpi(ENDS[t], c['read_end'], w + ' read end')
        nl = level([nf], nf, ax, t) if False else None
        z0 = [nf[a][t][k] for a in (0, 1) for k in range(1, 17) if ORDER[k][a] == 0]
        z1 = [nf[a][t][k] for a in (0, 1) for k in range(1, 17) if ORDER[k][a] == 1]
        cmpf(sum(abs(z) for z in z0) / len(z0), c['size0'], w + ' size0')
        cmpf(sum(abs(z) for z in z1) / len(z1), c['size1'], w + ' size1')
        cmpf(1000 + math.degrees(cmath.phase(sum(z1) / sum(z0))), 1000 + c['angle_deg'], w + ' angle')
        un = [abs(nf[0][t][k] - nf[1][t][k]) for k in range(1, 17) if SUMT[k]]
        cmpf(sum(un) / len(un), c['wave_unequal'], w + ' wave')
        for o in ('SUM', 'CARRY', 'OR'):
            cmpf(ax[o][2], c['margin'][o], w + ' margin ' + o)
            cmpf(lv[o][2], c['F'][o], w + ' F ' + o)
            cmpi(lv[o][0], c['wrong_tuning'][o], w + ' wrong ' + o)
            want = {'SUM': SUMT, 'CARRY': CART, 'OR': ORT}[o]
            wn = 0
            for k in range(1, 17):
                v = proj(nf[0][t], nf[1][t], ax, o, k)
                v = abs(v) if o == 'SUM' else v
                wn += (1 if v > ax[o][1] else 0) != want[k]
            cmpi(wn, c['wrong_noise_free'][o], w + ' wrong without noise ' + o)
        cmpi(lv['SUM'][3], c['slots_tuning'], w + ' slots')
        cmpf(u1, c['speed_thermal'], w + ' speed')
        cmpf(u0, c['speed_noise_free'], w + ' speed nf')
        cmpf(min(sl0, sl1), c['slowest_wave'], w + ' slowest')
        ok = all(ax[o][2] > 0 for o in ax) and u1 <= 0.386 and min(sl0, sl1) >= 0.429
        cmpi(ok, c['admissible'], w + ' admissible')
        mf.append((f, ok, c['clock'], t, ax, nf))
    good = [x for x in mf if x[1]] or mf
    pick = max(good, key=lambda x: x[0])
    cmpi(pick[2], s['chosen_clock'], str(k0) + ' chosen clock')
    for q in s['test']:
        kind = 'test' if q['noise_scale'] >= 1 else 'quarter'
        pr, u, _, size = fetch(k0 + ('%.3f' % pick[2], kind, '%g' % q['noise_scale']))
        lv = level(pr, pick[5], pick[4], pick[3])
        w = '%s test x%g' % (k0, q['noise_scale'])
        cmpi(size, q['A_n'], w + ' size')
        cmpi(len(pr), q['pairs'], w + ' pairs')
        for o in ('SUM', 'CARRY', 'OR'):
            cmpi(lv[o][0], q['wrong'][o], w + ' wrong ' + o)
            cmpi(lv[o][3], q['slots'], w + ' slots')
            cmpf(1 + lv[o][1], 1 + q['lowest_right'][o], w + ' lowest right ' + o)
            cmpf(lv[o][2], q['F'][o], w + ' F ' + o)
        cmpf(u, q['speed'], w + ' speed')
print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
print('numbers compared', nnum, 'counts that differ', badcount, 'largest relative difference of the other numbers', worst)
