# F7 - Counts and room against noise.  (a) F against the number of cells on one read, for the two inputs of one bit, both friction times, at
# thermal noise and at twice the noise: both codes, the design program's prediction (a line) and its own rows on the graphics card.
# (b) The wrong reads as counts, for held and for swapped weights.  (c) The spread of swapped against held weights.
# Data: fc8_data.json, block F7.  F is taken from the test reads (0.5 or 1 over the root mean square of read less count).
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc8_common as C
from fc8_common import COL, FS, LW, text, line, rect

D = C.block('F7')
Wd, Hd = 2400, 2870
C.new_scene(Wd, Hd)
SM = FS['small']
FRS = (('0.85', '85'), ('0.40', '40'))
KS = (1, 2, 4, 8, 16, 32, 64, 128)
XCOL = (250, 1420)
CW = 910

# ================================================================== (a) F against the number of cells
C.panel_letter('a', 60, 40, 'Room for errors against the number of cells on one read')
yl = 156
C.nested(76, yl, None, 'circle'); C.nested(116, None, yl, 'circle')
text('thermal noise', 154, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.nested(526, yl, None, 'triangle'); C.nested(566, None, yl, 'triangle')
text('twice the noise', 604, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('small and filled: first code; outline around it: second code', 1040, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
yl += 64
line([(64, yl), (134, yl)], LW['line'], COL['one'], z=2)
text('design program (one program), stored before the codes had a count: falls as 1 over the root of K', 154, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
yl += 64
rect(66, yl - 5, 66, 10, COL['one'], z=2)
text('its own rows, run later', 154, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.dashed((1040, yl), (1120, yl), LW['line'], COL['ink'], dash=16, gap=12, z=2)
text('F = 6.1: 1 wrong read in 10\u2079 (Gaussian estimate)', 1136, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
assert abs(D['F_1e9'] - 6.1) < 0.05

PH, Y1 = 330, 424
for j, (fr, tag) in enumerate(FRS):
    text('friction time %s ps' % fr, XCOL[j] + CW / 2, Y1 - 44, SM, COL['ink'], True, 'CENTER', 'CENTER')
for i, (base, words) in enumerate((('R-SG', ('sign input,', 'parity rule')), ('R-OO', ('bursts on or off,', 'nearest count')))):
    for j, (fr, tag) in enumerate(FRS):
        name = '%s-%s' % (base, tag)
        ch = C.Chart(XCOL[j], Y1 + i * (PH + 48), CW, PH, (0.76, 168), (1, 100), xlog=True, ylog=True, name='F %s' % name)
        ch.frame(KS, (1, 3, 10, 30, 100), 'cells on one read, K' if i == 1 else None, 'F = margin / spread' if j == 0 else None, ylabel_dx=160, xtext=i == 1)
        ch.hline(D['F_1e9'], COL['ink'], LW['line'] - 1, dash=True, z=1.1)
        L = D['line'][name]
        for sc in (1, 2):                                       # the prediction; at twice the noise half of it.  It is c / root K, so the line is straight; drawn on to K = 128
            xs = [q[0] for q in L] + [128]; ys = [q[1] / sc for q in L] + [L[-1][1] / sc / math.sqrt(2)]
            assert all(abs(y * math.sqrt(x) / ys[0] - 1) < 1e-9 for x, y in zip(xs, ys))
            ch.series(xs, ys, COL['one'], LW['line'], z=1.5)
            where = dict(name=ch.name, y0=ch.y0, h=ch.h, yr=list(ch.yr), ylog=True)
            for q in D['own'][name][str(sc)]:                   # the design program's own rows: short grey bars, seen at both sides of the codes' marks
                x, y = ch.P(q['K'], q['F'])
                rect(x - 36, y - 5, 72, 10, COL['one'], z=2.4)
                C.note_mark('F %s noise %d design rows' % (name, sc), 'K=%d' % q['K'], q['F'], x, y, chart=dict(where, x=q['K']))
            shape = 'circle' if sc == 1 else 'triangle'
            for q1, q2 in zip(D['F'][name][str(sc)]['first'], D['F'][name][str(sc)]['second']):
                assert q1['K'] == q2['K']
                x = ch.X(q1['K'])
                C.nested(x, ch.Y(q1['F']), ch.Y(q2['F']), shape)
                for c, q in (('first', q1), ('second', q2)):
                    C.note_mark('F %s noise %d %s' % (name, sc, c), 'K=%d' % q['K'], q['F'], x, ch.Y(q['F']), chart=dict(where, x=q['K']))
        for k, w in enumerate(words):
            C.ptext(w, ch.x0 + ch.w - 16, ch.y0 + 34 + 58 * k, SM, COL['ink'], True, 'RIGHT', 'CENTER')
print('FC8 largest chance error of a mark in (a): %.1f %%' % (100 * max(q['chance'] / q['F'] for n in D['F'] if n[0] == 'R' for s in D['F'][n] for c in D['F'][n][s] for q in D['F'][n][s][c])))

# ================================================================== (b) the counts
YB = Y1 + 2 * PH + 48 + 186
C.panel_letter('b', 60, YB, 'Wrong reads, counted: first code ; second code')
XC = [760 + 104 + i * 194 + (28 if i > 3 else 0) for i in range(8)]
RH = 57
y = YB + 118
text('thermal noise', (XC[0] + XC[3]) / 2, y, SM, COL['ink'], True, 'CENTER', 'CENTER')
text('twice the noise', (XC[4] + XC[7]) / 2, y, SM, COL['ink'], True, 'CENTER', 'CENTER')
line([(XC[0] - 90, y + 32), (XC[3] + 90, y + 32)], LW['thin'], COL['mid'], z=1)
line([(XC[4] - 90, y + 32), (XC[7] + 90, y + 32)], LW['thin'], COL['mid'], z=1)
y += RH + 8
COLS = [(sc, K) for sc in (1, 2) for K in (1, 4, 16, 64)]
text('cells on one read', 60, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
for x, (sc, K) in zip(XC, COLS):
    text('%d' % K, x, y, SM, COL['ink'], True, 'CENTER', 'CENTER')
line([(60, y + 34), (XC[7] + 90, y + 34)], LW['thin'], COL['ink'], z=1)
y += 8
stars = []


def cell(x, y_, a, b, star=False):
    """two counts; a pair with a wrong read stands on a pale ground, in bold"""
    s = '%d ; %d' % (a, b)
    if a + b:
        rect(x - 92, y_ - 26, 184, 52, '#F3E3DE', z=0.1)
        text(s, x, y_, SM, COL['bad'], True, 'CENTER', 'CENTER')
    else:
        text(s, x, y_, SM, COL['ink'], False, 'CENTER', 'CENTER')
    if star:
        text('*', x + C.advance(s, SM, a + b > 0) / 2 + 4, y_ - 6, SM, COL['bad'] if a + b else COL['ink'], False, 'LEFT', 'CENTER')


for head, sets in (('held weights: reads in each code', (('R-SG', 'sign input'), ('R-OO', 'bursts on or off'))), ('swapped weights: reads in each code', (('S-SG', 'sign input'),))):
    y += RH
    rect(60, y - 27, XC[7] + 92 - 60, 54, COL['pale'], z=0.05)
    text(head, 60 + 10, y, SM, COL['mid'], False, 'LEFT', 'CENTER')
    for x, (sc, K) in zip(XC, COLS):
        n = {D['counts']['%s-%s' % (b, t)][str(sc)][c][str(K)]['reads'] for b, _ in sets for _, t in FRS for c in ('first', 'second')}
        n0 = max(n)
        assert D['counts']['%s-85' % sets[0][0]][str(sc)]['first'][str(K)]['reads'] == n0
        text(format(n0, ','), x, y, SM, COL['mid'], False, 'CENTER', 'CENTER')
    for base, word in sets:
        for fr, tag in FRS:
            y += RH
            nm = '%s-%s' % (base, tag)
            text('%s, %s ps' % (word, fr), 60 + 10, y, SM, COL['ink'], False, 'LEFT', 'CENTER')
            for x, (sc, K) in zip(XC, COLS):
                a, b = D['counts'][nm][str(sc)]['first'][str(K)], D['counts'][nm][str(sc)]['second'][str(K)]
                full = D['counts']['%s-85' % sets[0][0]][str(sc)]['first'][str(K)]['reads']
                assert a['reads'] == full
                short = b['reads'] != full
                if short:
                    stars.append((base, K, b['reads']))
                cell(x, y, a['plain'], b['plain'], short)
y += RH + 6
line([(60, y - 34), (XC[7] + 90, y - 34)], LW['thin'], COL['mid'], z=1)
par = [D['counts']['%s-%s' % (b, t)][str(sc)][c][str(K)]['parity'] for b in ('R-SG', 'S-SG') for _, t in FRS for sc in (1, 2) for c in ('first', 'second') for K in (1, 2, 4, 8, 16, 32, 64)]
assert par and set(par) == {0}
text('sign input, parity rule', 60 + 10, y, SM, COL['ink'], True, 'LEFT', 'CENTER')
for x in XC:
    text('0 ; 0', x, y, SM, COL['ink'], True, 'CENTER', 'CENTER')
y += 62
text('All rows but the last: nearest count. Last row: held and swapped weights, both friction times.', 60, y, SM, COL['mid'], False, 'LEFT', 'CENTER')
y += 60
s1, s2 = [n for b, K, n in stars if b == 'R-SG'], [n for b, K, n in stars if b == 'R-OO']
two = [k for k, v in D['lost_rows'].items() if v != {'first': 0, 'second': 0}]                      # the sets in which a code lost arm rows
assert two == ['R-SG-40', 'R-OO-40'] and all(D['lost_rows'][k] == {'first': 0, 'second': 2} for k in two) and len(stars) == 8
assert all(D['counts'][k]['2']['first']['1']['reads'] * 2 / 16 == 1024 for k in two)                # arm rows of a set at twice the noise: two arms and 16 reads for every cell
text('* Second code: 2 of 1,024 arm rows lost in each of the two sets; reads left: %s (sign); %s (on or off).' % (', '.join(format(n, ',') for n in s1), ', '.join(format(n, ',') for n in s2)), 60, y, SM, COL['mid'], False, 'LEFT', 'CENTER')

# ================================================================== (c) swapped against held weights
YC = y + 62
C.panel_letter('c', 60, YC, 'Swapped against held weights: the spread over the root of K')
yl = YC + 112
C.mark(80, yl, 'circle', 1); C.mark(122, yl, 'circle', 2)
text('held weights', 150, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
C.mark(530, yl, 'diamond', 1); C.mark(572, yl, 'diamond', 2)
text('swapped weights', 600, yl, SM, COL['ink'], False, 'LEFT', 'CENTER')
text('sign input, thermal noise; bars: chance error', 1040, yl, SM, COL['mid'], False, 'LEFT', 'CENTER')
for j, (fr, tag) in enumerate(FRS):
    ch = C.Chart(XCOL[j], yl + 100, CW, 270, (0.66, 88), (0.012, 0.024), xlog=True, name='root %s' % fr)
    text('friction time %s ps' % fr, XCOL[j] + CW / 2, yl + 62, SM, COL['ink'], True, 'CENTER', 'CENTER')
    ch.frame(KS[:-1], (0.012, 0.016, 0.020, 0.024), 'cells on one read, K', 'steps' if j == 0 else None, yfmt='%.3f', ylabel_dx=185)
    for kind, shape, dx0 in (('held', 'circle', -46), ('swapped', 'diamond', 16)):
        for c, code, ddx in (('first', 1, 0), ('second', 2, 30)):
            for q in D['root'][fr][kind][c]:
                ch.mark('root %s %s %s' % (fr, kind, c), 'K=%d' % q['K'], q['K'], q['v'], shape, code, r=12, dx=dx0 + ddx, bar=q['chance'])
print('FC8 F7: (b) at %d, (c) at %d, bottom %d of %d' % (YB, YC, yl + 100 + 270 + 22 + 68 + 50, Hd))
C.finish('F7')
