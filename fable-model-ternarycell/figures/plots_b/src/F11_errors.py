# F11 - What errors do in a small ternary network.  (a) Damage (KL divergence from the clean output) against the share of wrong counts, with the
# cases of the unit placed on the curve.  (b) Damage against dense noise (one slot per activation), with the share of positions whose top byte
# changes and Part III's pass line.  (c) Can noise stand for a random seed?  (d) The parity of a count as an error-correcting code.  (e) What
# moves with the size of the network, for three small networks.  Data: fc8_data.json, block F11.
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F11')
Wd, Hd = 2400, 2480
C.new_scene(Wd, Hd)
SM = FS['small']
GREY, DARK, INK = COL['one'], COL['mid'], COL['ink']
WPC, FLC = '#E4E9F0', '#BFC9D6'                       # the two bands: the whitepaper's range (pale), the network's own rounding (darker)

# ================================================================== the label of the whole figure
rect(60, 30, Wd - 120, 124, COL['pale'], z=0.0, r=14)
text('Small ternary networks, trained on the series\u2019 own papers (one program; the smallest network checked by a second).', 90, 64, SM, INK, True, 'LEFT', 'CENTER')
text('None is the 27-billion-parameter language model of the request, which was not run.', 90, 122, SM, INK, False, 'LEFT', 'CENTER')

# ================================================================== (a) wrong counts, (b) dense noise: one KL axis
YT = 190
C.panel_letter('a', 60, YT, 'Damage by wrong counts')
C.panel_letter('b', 1470, YT, 'Damage by dense noise')
Y0, H = YT + 104, 560
KL = (3e-7, 1.0)
KT = [10.0 ** k for k in range(-6, 1)]
fmt = lambda v: C.pow10(int(round(math.log10(v))))
assert D['whitepaper'] == [5e-5, 4e-4]
A = C.Chart(250, Y0, 1150, H, (4e-10, 0.6), KL, xlog=True, ylog=True, name='a')
B = C.Chart(1530, Y0, 800, H, (52.5, 3), KL, ylog=True, name='b')
for ch in (A, B):
    for (lo, hi), col, z in ((D['whitepaper'], WPC, 0.05), (D['floor'], FLC, 0.08)):
        rect(ch.x0, ch.Y(hi), ch.w, ch.Y(lo) - ch.Y(hi), col, z=z)
A.frame([10.0 ** k for k in (-8, -6, -4, -2)], KT, 'share of the reads that are wrong (rows of 16, parity rule)', 'KL divergence, per byte', xfmt=fmt, yfmt=fmt, ylabel_dx=170)
B.frame((50, 40, 30, 20, 10), KT, 'signal to error of a sum, dB', None, ytext=False)
where = lambda ch, x: dict(name=ch.name, y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=True, x=x)
A.series([q['p'] for q in D['sweep']], [q['kl'] for q in D['sweep']], GREY, LW['line'], z=1.8)
for q in D['sweep']:
    A.mark('sweep', 'p=%g' % q['p'], q['p'], q['kl'], 'square', 0, r=12, z=2.4)
for q in D['sweep']:
    if q['p'] in (1e-2, 1e-1):
        text('%.1f %%' % (100 * q['top']), A.X(q['p']) - 24, A.Y(q['kl']) - 32, SM, DARK, False, 'RIGHT', 'CENTER')
SH = {'0.85': 'circle', '0.40': 'triangle'}


def put(ch, x, q, shape, how, series, n=None, dx=0, dy=0):
    """a case on the curve: how = first, second (the arms of a code), fill or open (one program); n: its number in the key"""
    X, Y = ch.X(x), ch.Y(q['kl'])
    if how == 'first':
        C.poly(C.shape_pts(X, Y, shape, 13), COL['code1'], 3.4, 'mark')
    elif how == 'second':
        line(C.shape_pts(X, Y, shape, 16), 4.5, COL['code2'], 3.5, closed=True, check=False)
    else:
        C.marker(X, Y, shape, DARK, r=16, z=3.4, open_=how == 'open')
    C.note_mark(series, 'x=%g' % x, q['kl'], X, Y, chart=where(ch, x))
    if n:
        C.ptext('%d' % n, X + dx, Y + dy, SM, INK, True, 'CENTER', 'CENTER', pad=0, gz=0.4)


cs = D['cases']
put(A, cs['hot']['0.40']['p'], cs['hot']['0.40'], SH['0.40'], 'fill', 'case hot 0.40', 1, 34, 22)
for fr, dx, dy in (('0.85', 40, 26), ('0.40', 12, 44)):
    for c in ('first', 'second'):
        q = cs['one_percent'][fr][c]
        put(A, q['p'], q, SH[fr], c, 'case 1 percent %s %s' % (fr, c), 2 if c == 'second' else None, dx, dy)
for fr, dx, dy in (('0.85', 38, 18), ('0.40', 40, 20)):
    q = cs['two_percent'][fr]
    put(A, q['p'], q, SH[fr], 'fill', 'case 2 percent %s' % fr, 3, dx, dy)
for fr, dx, dy in (('0.85', 4, -44), ('0.40', 40, 6)):
    q = cs['published'][fr]
    put(A, q['p'], q, SH[fr], 'open', 'case published %s' % fr, 4, dx, dy)
# off the scale at the left: the other cases of the arms' own noise
assert max([D['not_expected_hot_85']] + list(D['not_expected'].values())) < 1e-18
C.ptext('1 at 0.85 ps, and cold arms at both:', A.x0 + A.w - 12, A.Y(5.5e-6), SM, INK, False, 'RIGHT', 'CENTER', pad=2)
C.ground(A.x0 + 500, A.Y(5.5e-6) + 28, A.x0 + A.w - 8, A.Y(5.5e-6) + 84, z=0.6)
C.mtext('below 10^{-18}, off this scale', A.x0 + A.w - 12, A.Y(5.5e-6) + 56, SM, INK, False, 'RIGHT', 'CENTER')
# words in the empty corner of (a)
x, y = A.x0 + 26, A.y0 + 32
C.ground(A.x0 + 3, A.y0 + 2, A.x0 + 800, A.y0 + 232, z=0.25)
rect(x, y - 20, 56, 40, WPC, z=0.3)
text('rounding between two runtimes', x + 74, y, SM, INK, False, 'LEFT', 'CENTER')
text('(whitepaper, per token)', x + 74, y + 54, SM, DARK, False, 'LEFT', 'CENTER')
rect(x, y + 108 - 20, 56, 40, FLC, z=0.3)
text('this network\u2019s own rounding', x + 74, y + 108, SM, INK, False, 'LEFT', 'CENTER')
C.mark(x + 28, y + 162, 'square', 0, r=12)
text('wrong counts put in; %: top byte changed', x + 74, y + 162, SM, INK, False, 'LEFT', 'CENTER')
# (b)
B.vline(42.5, COL['bad'], LW['line'], z=1.4)
B.series([q['dB'] for q in D['dense']], [q['kl'] for q in D['dense']], GREY, LW['line'], z=1.8)
for q in D['dense']:
    B.mark('dense', 'dB=%g' % q['dB'], q['dB'], q['kl'], 'square', 0, r=12, z=2.4)
    if q['dB'] in (42.5, 30.0, 20.0, 10.0):
        X, Y = B.X(q['dB']), B.Y(q['kl'])
        text('%.1f %%' % (100 * q['top']), X + 22, Y + 34, SM, DARK, False, 'LEFT', 'CENTER')
for fr in ('0.85', '0.40'):
    q = D['dense_cases'][fr]
    for c in ('first', 'second'):
        put(B, q[c]['dB'], q[c], SH[fr], c, 'dense case %s %s' % (fr, c), 5 if (c == 'first' and fr == '0.85') else None, -20, -44)
    put(B, q['hot']['dB'], q['hot'], SH[fr], 'fill', 'dense case %s hot' % fr, 6, -22, -44)
C.ptext('Part III\u2019s pass', B.X(42.5) + 16, B.y0 + 40, SM, COL['bad'], False, 'LEFT', 'CENTER', pad=2)
C.ptext('line, 42.5 dB', B.X(42.5) + 16, B.y0 + 96, SM, COL['bad'], False, 'LEFT', 'CENTER', pad=2)
C.ptext('one slot per activation,', B.x0 + B.w - 12, B.Y(8e-6), SM, INK, False, 'RIGHT', 'CENTER', pad=2)
C.ptext('read without rounding', B.x0 + B.w - 12, B.Y(8e-6) + 54, SM, INK, False, 'RIGHT', 'CENTER', pad=2)
h85, h40 = D['dense_cases']['0.85']['hot']['top'], D['dense_cases']['0.40']['hot']['top']

# the key of the cases
yk = Y0 + H + 186
KEY = ((1, 'rows of 16, the noise of hot arms: %d wrong of 1.1 \u00d7 10\u00b9\u00b9' % cs['hot']['0.40']['wrong']),
       (2, 'arms 1 % unequal, no trim (arms of the two codes)'),
       (3, 'arms 2 % unequal, no trim (hot arms)'),
       (4, 'taps of 4 cells, published reader, one slot'),
       (5, 'one slot per activation, cold arms (two codes)'),
       (6, 'the same, hot arms: %.1f / %.1f %% of top bytes' % (100 * h85, 100 * h40)))
assert abs(cs['hot']['0.40']['reads'] / 1.1e11 - 1) < 0.01
for i, (n, w) in enumerate(KEY):
    X, Y = (60, 1240)[i // 3], yk + (i % 3) * 56
    text('%d' % n, X, Y, SM, INK, True, 'LEFT', 'CENTER')
    text(w, X + 46, Y, SM, INK, False, 'LEFT', 'CENTER')
Y = yk + 3 * 56 + 4
C.marker(80, Y, 'circle', DARK, r=14); text('0.85 ps', 108, Y, SM, INK, False, 'LEFT', 'CENTER')
C.marker(330, Y, 'triangle', DARK, r=14); text('0.40 ps', 358, Y, SM, INK, False, 'LEFT', 'CENTER')
C.nested(600, Y, None, 'circle', r1=13); line(C.shape_pts(644, Y, 'circle', 16), 4.5, COL['code2'], 3.1, closed=True, check=False)
text('arms of the first code (filled), of the second code (outline)', 678, Y, SM, INK, False, 'LEFT', 'CENTER')

# ================================================================== (c) seeds
YC = Y + 62
C.panel_letter('c', 60, YC, 'Can noise stand for a random seed?')
yy = YC + 116
text('Distance from sampling at temperature 1, KL', 60, yy, SM, INK, True, 'LEFT', 'CENTER')
text('The same output again, of 160 runs', 1470, yy, SM, INK, True, 'LEFT', 'CENTER')
X0, SC = 640, 620 / 0.16
q0, q1 = D['seeds']['kl']
assert (q0['what'], q1['what']) == ('no filter', 'filter')
yb = yy + 64
BH = 40
for i, (w, v0, v1, c0, c1) in enumerate((('best normal noise', q0['equal'], q1['equal'], q0['equal_check'], q1['equal_check']), ('the unit\u2019s own noise, scaled', q0['unit'], q1['unit'], q0['unit_check'], q1['unit_check']))):
    y1 = yb + i * 116
    text(w, 60, y1 + 26, SM, INK, False, 'LEFT', 'CENTER')
    for k, (v, c, dig) in enumerate(((v0, c0, 3 if v0 < 0.1 else 2), (v1, c1, 3))):
        yk_ = y1 + k * (BH + 8) - BH / 2 + 2
        C.pbar(X0, yk_, v * SC, BH, DARK, None if k == 0 else '/', edge=DARK)
        C.marker(X0 + c * SC, yk_ + BH / 2, 'diamond', INK, r=12, z=3, open_=True)
        text('%.*f' % (dig, v), X0 + v * SC + 26, yk_ + BH / 2, SM, INK, False, 'LEFT', 'CENTER')
        C.note_mark('seed bars', '%s %s' % (w, ('no filter', 'filter')[k]), v, X0 + v * SC, yk_ + BH / 2, 'x', dict(name='c', x0=X0, w=0.16 * SC, xr=[0, 0.16]))
line([(X0, yb - 26), (X0, yb + 116 + 76)], LW['thin'], INK, z=2.4, check=False)
yl = yb + 116 + 112
C.pbar(60, yl - 18, 56, 36, DARK); text('no filter', 130, yl, SM, INK, False, 'LEFT', 'CENTER')
C.pbar(390, yl - 18, 56, 36, DARK, '/', edge=DARK); text('top-k 20, top-p 0.95', 460, yl, SM, INK, False, 'LEFT', 'CENTER')
C.marker(990, yl, 'diamond', INK, r=12, open_=True); text('second program', 1016, yl, SM, INK, False, 'LEFT', 'CENTER')
X1, S1 = 1880, 300 / 160.0
for i, (q, w) in enumerate(zip(D['seeds']['again'], ('with a seed', 'with noise, 30 dB', 'with noise, 20 dB'))):
    y1 = yb + 14 + i * 74
    text(w, 1470, y1, SM, INK, False, 'LEFT', 'CENTER')
    C.pbar(X1, y1 - 22, max(q['identical'] * S1, 0.6), 44, DARK)
    text('%d of %d' % (q['identical'], q['runs']), X1 + q['identical'] * S1 + 18, y1, SM, INK, i == 0, 'LEFT', 'CENTER')
    C.note_mark('same again', w, q['identical'], X1 + q['identical'] * S1, y1, 'x', dict(name='c2', x0=X1, w=160 * S1, xr=[0, 160]))
line([(X1, yb - 26), (X1, yb + 14 + 2 * 74 + 40)], LW['thin'], INK, z=2.4, check=False)

# ================================================================== (d) the parity as a code, (e) the size of the network
YD = yl + 64
C.panel_letter('d', 60, YD, 'The parity as a code (arithmetic)')
C.panel_letter('e', 1250, YD, 'Three small networks: what moves with the size')
Y2, H2 = YD + 100, 470
ch = C.Chart(250, Y2, 860, H2, (0.075, 0.51), (1e-12, 1.0), ylog=True, name='d')
ch.frame((0.1, 0.2, 0.3, 0.4, 0.5), [10.0 ** k for k in (-12, -9, -6, -3, 0)], 'noise of a read, steps (rows of 16)', 'share of wrong results', yfmt=lambda v: C.pow10(int(round(math.log10(v)))), ylabel_dx=170)
E1 = lambda s: math.erfc(0.5 / s / math.sqrt(2))
E2 = lambda s: math.erfc(1.0 / s / math.sqrt(2))


def rep(s):
    """nearest count; if its parity is wrong, read again until it is right (the closed form of d3_code.py)"""
    Q = lambda a: 0.5 * math.erfc(a / s / math.sqrt(2))
    good = 1 - 2 * Q(0.5) + sum(2 * (Q(2 * k - 0.5) - Q(2 * k + 0.5)) for k in range(1, 12))
    bad = sum(2 * (Q(2 * k - 0.5) - Q(2 * k + 0.5)) for k in range(1, 12))
    return bad / good


for key, f, col, dash, shape in (('plain', E1, DARK, False, 'square'), ('parity', E2, INK, False, 'circle'), ('detect, repeat', rep, INK, True, 'diamond')):
    for s, v, n in D['codes'][key]:
        if v > 1e-14:
            assert abs(f(s) / v - 1) < 1e-6, (key, s, v, f(s))
    xs = [0.0763 + k * (0.5 - 0.0763) / 160 for k in range(161)]
    xs = [s for s in xs if f(s) >= 1e-12]
    lo, hi = xs[0] - 0.003, xs[0]                                                    # begin the line exactly at the bottom of the chart
    if f(xs[0]) > 1.3e-12 and xs[0] > 0.08:
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(m) < 1e-12 else (lo, m)
        xs = [hi] + xs
    ch.series(xs, [f(s) for s in xs], col, LW['line'] + (1 if key == 'parity' else 0), dash=dash, z=2.0)
    for s, v, n in D['codes'][key]:
        if v >= 1e-12:
            ch.mark('codes %s' % key, 'sigma=%g' % s, s, v, shape, 1 if key != 'plain' else 0, r=11, z=3.0, color=col)
C.ptext('nearest', ch.X(0.082), ch.Y(1.6e-2), SM, DARK, True, 'LEFT', 'CENTER', pad=2)
C.ptext('count', ch.X(0.082), ch.Y(1.6e-2) + 54, SM, DARK, True, 'LEFT', 'CENTER', pad=2)
C.ptext('parity', ch.X(0.2), ch.Y(1.3e-7), SM, INK, True, 'LEFT', 'CENTER', pad=2)
C.ptext('rule', ch.X(0.2), ch.Y(1.3e-7) + 54, SM, INK, True, 'LEFT', 'CENTER', pad=2)
n25 = [n for s, v, n in D['codes']['detect, repeat'] if s == 0.25][0]
tx, ty = ch.X(0.298), ch.Y(1e-12) - 158
C.ptext('read again if the', tx, ty, SM, INK, True, 'LEFT', 'CENTER', pad=2)
C.ptext('parity is wrong', tx, ty + 54, SM, INK, True, 'LEFT', 'CENTER', pad=2)
C.ptext('(%.2f reads at 0.25)' % n25, tx, ty + 108, SM, DARK, False, 'LEFT', 'CENTER', pad=2)

e = C.Chart(1440, Y2, 400, H2, (2.1, 29), (1e-4, 0.3), xlog=True, ylog=True, name='e')
nets = D['sizes']['nets']
mil = [n['parameters'] / 1e6 for n in nets]
e.frame([m for m in mil], [1e-4, 1e-3, 1e-2, 1e-1], 'million parameters', 'KL divergence, per byte', xfmt=lambda v: '%.1f' % v if v < 20 else '%.0f' % v, yfmt=fmt, ylabel_dx=170)
SER = (('p1', '10 % wrong counts', 'square', 0), ('p2', '1 % wrong counts', 'square', 0), ('blocks', '8-bit blocks alone,|form without a zero', 'diamond', 1), ('p3', '0.1 % wrong counts', 'square', 0),
       ('line', 'noise at the pass line', 'triangle', 0), ('one_wrong', 'one wrong read, added up', 'circle', -1))
ys = []
for key, w, shape, code in SER:
    v = [q[0] for q in D['sizes']['series'][key]]
    e.series(mil, v, INK if code == 1 else GREY, LW['line'], dash=code == -1, z=1.8)
    for m, a in zip(mil, v):
        e.mark('sizes %s' % key, 'M=%.2f' % m, m, a, shape, code, r=13, z=2.8)
    ys.append(e.Y(v[-1]))
lab = list(ys)                                                                      # labels at the right ends, at least 54 units apart (a label may have two lines)
rows = [w.count('|') + 1 for _, w, _, _ in SER]
for _ in range(200):
    for i in range(len(lab) - 1):
        d = lab[i + 1] - lab[i]
        if d < 55 * rows[i]:
            lab[i], lab[i + 1] = lab[i] - (55 * rows[i] - d) / 2, lab[i + 1] + (55 * rows[i] - d) / 2
for (key, w, shape, code), y0, y1 in zip(SER, ys, lab):
    line([(e.X(mil[-1]) + 18, y0), (e.x0 + e.w + 6, y1 + 27 * w.count('|'))], LW['thin'], COL['light'], z=1.0, check=False)
    for j, u in enumerate(w.split('|')):
        text(u, e.x0 + e.w + 14, y1 + 54 * j, SM, INK, code == 1, 'LEFT', 'CENTER')
print('FC8 F11: (c) %d, (d) %d, bottom %d of %d' % (YC, YD, Y2 + H2 + 22 + 68 + 50, Hd))
C.finish('F11')
